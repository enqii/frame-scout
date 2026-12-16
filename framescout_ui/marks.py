"""The marks of gallery photos: reading them, the backup offer, saving a mark."""
import time
from pathlib import Path

import streamlit as st

from framescout_core.cleanup import count_text
from framescout_core.marks import (MARKS_BACKUP, MARKS_FILE, MARK_MATCH, MARK_NO_MATCH, MARK_OPEN, marks_restore_offer,
                                   read_marks, restore_marks, save_marks)

from .common import MARKS, PROFILES, version_key


# the two buttons of the mark control on each gallery card: neither pressed is
# undecided (MARK_OPEN), and a second click on the pressed one takes the mark back
MARK_LABELS = {MARK_MATCH: 'Match', MARK_NO_MATCH: 'No'}
MARK_BY_LABEL = {label: state for state, label in MARK_LABELS.items()}
# the session state key of the mark changes "Undo last mark" can take back: a list of
# (change id, profile, photo, state before, state after), the latest last, at most
# MARK_UNDO_LIMIT; kept only in the browser session, so a reload drops it and nothing new
# is written to disk. The ids count up in MARK_UNDO_COUNT and are never reused, so a
# button press drawn for one change never takes back another
MARK_UNDO = 'mark_undo'
MARK_UNDO_COUNT = 'mark_undo_count'
MARK_UNDO_LIMIT = 10
STATE_NAMES = {MARK_OPEN: 'undecided', MARK_MATCH: 'match', MARK_NO_MATCH: 'no match'}


@st.cache_data(show_spinner=False, max_entries=2)
def cached_marks(path, mtime_ns, size, ino):
    """read_marks, read again only when the file changes, not on every gallery click."""
    return read_marks(Path(path))


def load_marks():
    """Return (marks of all profiles, error or None) of results/marks.json."""
    try:
        return cached_marks(*version_key(MARKS)), None
    except FileNotFoundError:
        return {}, None
    except (OSError, ValueError) as exc:
        return {}, exc


def marks_backup_offer(error):
    """The text offering to restore marks.json.bak, or None if there is nothing to offer.

    error: the error of load_marks, or None. For a damaged marks.json and for a missing one
    whose backup holds marks (marks_restore_offer). This runs on every gallery rerun, so the
    backup is read through cached_marks: again only when it changes.
    """
    offer = marks_restore_offer(MARKS, error, read=lambda backup: cached_marks(*version_key(backup)))
    if offer is None:
        return None
    count, saved = offer
    text = (f"The backup {MARKS_BACKUP} of {time.strftime('%Y-%m-%d %H:%M', time.localtime(saved))} holds "
            f"{count_text(count, 'mark', 'marks')}: the marks as they were before the last change that was saved.")
    if error is None:
        return (f'{MARKS_FILE} does not exist (e.g. it was removed by hand), so no photo is marked. {text} '
                'Restoring it brings these marks back. FrameScout never restores it on its own; your next mark '
                f'starts a new {MARKS_FILE} instead.')
    return (f'{text} Restoring it replaces {MARKS_FILE} and keeps the damaged file next to it as '
            f'{MARKS_FILE}.broken-<date and time>. FrameScout never restores it on its own.')


def restore_marks_backup():
    """Replace the damaged or missing marks.json by its backup (on_click of "Restore marks from backup")."""
    try:
        restored, kept = restore_marks(MARKS)
    except (OSError, ValueError) as exc:
        st.session_state.marks_notice = ('warning', f'The marks were not restored: {exc}')
        return
    text = f"Restored {count_text(restored, 'mark', 'marks')} from {MARKS_BACKUP}."
    if kept:
        text += (f' The damaged file is kept as {kept.name} in the results folder; "Clean up storage" offers it as a '
                 'damaged file set aside once you no longer need it.')
    st.session_state.marks_notice = ('success', text)


def save_photo_mark(profile, photo, state):
    """Save state as the mark of photo of profile and remember the change for "Undo last mark".

    Only for a profile that still exists: a gallery may have been drawn before it was
    deleted or renamed in another tab. Raises like save_marks.
    """
    before = save_marks(MARKS, profile, {photo: state}, profiles_file=PROFILES)[photo]
    if before != state:
        change_id = st.session_state[MARK_UNDO_COUNT] = st.session_state.get(MARK_UNDO_COUNT, 0) + 1
        history = st.session_state.setdefault(MARK_UNDO, [])
        history.append((change_id, profile, photo, before, state))
        del history[:-MARK_UNDO_LIMIT]


def set_mark(profile, photo, key):
    """Save the mark the control key shows for photo of profile (on_change of the control)."""
    # no selection (neither button, or the pressed one clicked again) is "open"
    state = MARK_BY_LABEL.get(st.session_state.get(key), MARK_OPEN)
    try:
        # the run after this callback shows a deleted or renamed profile as no longer a
        # search profile
        save_photo_mark(profile, photo, state)
    except (OSError, ValueError) as exc:
        # the next run shows the saved mark again
        st.session_state.gallery_notice = f'The mark could not be saved: {exc}'


def last_mark(profile):
    """Return the latest mark change of profile "Undo last mark" can take back, or None."""
    return next((change for change in reversed(st.session_state.get(MARK_UNDO, [])) if change[1] == profile), None)


def forget_mark_changes(profile):
    """Drop the mark changes of profile from "Undo last mark" (its profile was deleted or renamed).

    A later profile of the same name must not get a mark of the old one back.
    """
    if MARK_UNDO in st.session_state:
        st.session_state[MARK_UNDO] = [change for change in st.session_state[MARK_UNDO] if change[1] != profile]


def undo_mark(profile, change_id):
    """Take back the mark change change_id of profile (on_click of "Undo last mark").

    Only if it is still the latest change of profile: a second press that arrives before
    the button is drawn again does nothing. The previous state is written back only if the
    mark is still the one this session set; a mark changed since in another tab or session
    stays, with a notice, and every older change of that photo leaves the list as well, since
    taking it back would overwrite that newer mark. After an error the change stays in the
    list, so the user can try again.
    """
    change = last_mark(profile)
    if change is None or change[0] != change_id:
        return
    _, _, photo, before, after = change
    name = Path(photo).name
    try:
        now = save_marks(MARKS, profile, {photo: before}, expected={photo: after}, profiles_file=PROFILES)[photo]
    except (OSError, ValueError) as exc:
        st.session_state.marks_notice = ('warning', f'The mark of {name} was not undone: {exc}')
        return
    st.session_state[MARK_UNDO] = [
        entry for entry in st.session_state[MARK_UNDO]
        if entry[0] != change_id and (now == after or entry[1:3] != (profile, photo))]
    if now == after:
        st.session_state.marks_notice = ('success', f'Undone: {name} is {STATE_NAMES[before]} again.')
    else:
        st.session_state.marks_notice = ('warning', f'The mark of {name} was not undone: it was changed since '
                                                    f'(e.g. in another tab) and is {STATE_NAMES[now]} now.')
