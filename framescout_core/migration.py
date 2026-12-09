"""The one-time conversion of the user's files from the names of earlier versions.

The code reads only the current names, so these files are converted once:
- profiles.json: the profile field "franchise" is "context";
- settings.json: the single "photo_folder" is the list "photo_folders";
- the results folder: the crop label "Gesamtbild" of the feature cache is "Full image", and
  the thumbnail folder "vorschaubilder" is merged into "thumbnails".
The app converts its profiles.json and settings.json at its start, each changed file backed
up as <name>.bak first; the engine converts its output folder under its run lock.
"""
import json
import os
import sqlite3

from ._common import _json_object, _previous_content, _update_locked
from .cleanup import THUMBNAILS_DIR
from .profiles import PROFILES_LOCK_TIMEOUT
from .settings import SETTINGS_LOCK_TIMEOUT
from .thumbnails import FULL_IMAGE_LABEL

OLD_CONTEXT, CONTEXT = 'franchise', 'context'
OLD_PHOTO_FOLDER, PHOTO_FOLDERS = 'photo_folder', 'photo_folders'
OLD_FULL_IMAGE_LABEL = 'Gesamtbild'
OLD_THUMBNAILS_DIR = 'vorschaubilder'
# PRAGMA user_version of a feature cache whose crop labels are converted
CACHE_VERSION = 1


def _renamed(entry, old, new):
    """entry with the key old named new, in its place."""
    return {(new if key == old else key): value for key, value in entry.items()}


def _profiles_update(document):
    """The converted profiles document, or None if it has nothing to convert.

    A profile whose context is missing or blank gets the old field as its context: the app's
    edit form writes an empty context next to the old field of a profile it read before the
    conversion (e.g. from a restored backup). A profile with both names filled keeps both:
    the old one stays an unknown key, so nothing is lost.
    """
    def old(entry):
        if not isinstance(entry, dict) or OLD_CONTEXT not in entry:
            return False
        context = entry.get(CONTEXT, '')
        return isinstance(context, str) and not context.strip()

    def converted(entry):
        return _renamed({key: value for key, value in entry.items() if key != CONTEXT}, OLD_CONTEXT, CONTEXT)

    entries = document.get('profiles')
    if not isinstance(entries, list) or not any(old(entry) for entry in entries):
        return None
    return {**document, 'profiles': [converted(entry) if old(entry) else entry for entry in entries]}


def _settings_update(document):
    """The converted settings document, or None if it has nothing to convert.

    The old folder becomes a list of one (none for an empty one) unless a folder list is
    saved too, which wins; a value that is no folder is dropped (the backup keeps it).
    """
    if OLD_PHOTO_FOLDER not in document:
        return None
    document = dict(document)
    folder = document.pop(OLD_PHOTO_FOLDER)
    if isinstance(folder, str) and PHOTO_FOLDERS not in document:
        document[PHOTO_FOLDERS] = [folder] if folder.strip() else []
    return document


def migrate_user_files(profiles, settings, log, attempts=5, retry_delay=0.05):
    """Convert the app's profiles.json and settings.json of an earlier version; log(message) names each change.

    A changed file is first copied byte for byte to <name>.bak, under the lock the app's
    saves take. A file without old names, a missing one and an unreadable one stay as they
    are (the app reports an unreadable file itself); a file that cannot be converted now
    is logged and tried again at the next start.
    """
    for filename, what, update, timeout in ((profiles, 'profiles file', _profiles_update, PROFILES_LOCK_TIMEOUT),
                                            (settings, 'settings file', _settings_update, SETTINGS_LOCK_TIMEOUT)):
        def parse(content, what=what):
            return _json_object(content, what)

        try:
            # read with retries like every read of these files: on Windows another program may
            # hold the file for a moment, and a skipped conversion is not retried before the next start
            if update(parse(_previous_content(filename, attempts, retry_delay))) is None:
                continue  # the usual case: no lock, no write
            if not _update_locked(filename, parse, update, attempts, retry_delay, timeout, backup=True):
                continue  # converted or changed by another writer in between
        except ValueError:
            continue
        except OSError as exc:
            log(f'{filename.name} could not be converted from the names of an earlier version: {exc}')
            continue
        log(f'{filename.name} converted from the names of an earlier version; the previous file is '
            f'{filename.name}.bak.')


def migrate_results(con, output, log):
    """Convert the feature cache (sqlite3 connection con, after prepare_cache) and the output folder output.

    Called by the engine with the run lock of output held. The crop labels are converted in
    one transaction and the cache is marked (PRAGMA user_version), so later runs do not look
    at the rows again; a cache that cannot be converted (e.g. a damaged page) is logged and
    left unmarked. The thumbnails of the old folder are moved into the thumbnails folder
    (one of the same name there is kept: same name, same photo), then the old folder is
    removed; anything else in it stays and is logged. Galleries of the old folder's time lose
    their pictures until their next search.
    """
    if con.execute('PRAGMA user_version').fetchone()[0] < CACHE_VERSION:
        old, new = json.dumps(OLD_FULL_IMAGE_LABEL), json.dumps(FULL_IMAGE_LABEL)
        try:
            con.execute('UPDATE features SET labels = replace(labels, ?, ?) WHERE instr(labels, ?)', (old, new, old))
            con.execute(f'PRAGMA user_version = {CACHE_VERSION}')
            con.commit()
        except sqlite3.DatabaseError as exc:
            # the update reads every row: a damaged page must not fail every run, since the
            # search leaves out only the photos whose rows cannot be read; the next run tries again
            con.rollback()
            log(f'The crop labels of the cache could not be converted from an earlier version '
                f'(try "Check cache"): {exc}')
    folder = output / OLD_THUMBNAILS_DIR
    if not folder.is_dir():
        return
    thumbs = output / THUMBNAILS_DIR
    try:
        thumbs.mkdir(exist_ok=True)
        for path in folder.iterdir():
            if path.is_file():
                target = thumbs / path.name
                if target.exists():
                    path.unlink()
                else:
                    os.replace(path, target)
        folder.rmdir()
    except OSError as exc:
        log(f'The thumbnail folder {folder} of an earlier version could not be removed: {exc}')
        return
    log(f'The thumbnails of {folder} (an earlier version) were moved to {thumbs}.')
