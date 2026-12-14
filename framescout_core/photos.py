"""The photos of a search: which files are read, which are skipped, and RAW previews."""
import collections
import importlib
import os
import time
from pathlib import Path

from .names import AVIF_EXT, EXT, HEIF_EXT, RAW_EXT, is_system_folder
from .paths import script


# A RAW file is skipped when a photo of the same name with one of these extensions is in
# the same folder: cameras write RAW+JPEG pairs of the same shot, which would otherwise
# appear twice in the results.
RAW_PARTNER_EXT = frozenset({'.jpg', '.jpeg'}) | HEIF_EXT
# The engine uses the JPEG preview a RAW file embeds if its longer edge has at least this
# many pixels, and otherwise decodes the sensor data at half size. Some cameras
# embed only a small thumbnail, too small for person crops and the gallery. Changing it
# changes the embeddings of RAW photos: bump framescout_core.signature.ENGINE then.
RAW_PREVIEW_MIN_EDGE = 1024
# LibRaw's sizes.flip (3: rotate 180°, 5: rotate 90° counterclockwise, 6: rotate 90°
# clockwise to make the image upright) as the PIL Image.Transpose method that does it.
RAW_FLIP_TRANSPOSE = {3: 'ROTATE_180', 5: 'ROTATE_90', 6: 'ROTATE_270'}
# how many extensions the log line about skipped files names
SKIPPED_EXTENSIONS_SHOWN = 5

# paths: the photos to analyze, sorted; raw_pairs: the RAW files skipped for a partner of
# the same name, sorted; unsupported: Counter {extension: files} of the other files ('' for
# files without an extension); stats: {path: (mtime_ns, size)} of the paths and raw_pairs as the scan saw them, which the app compares with the cache rows (empty
# by default: a photo without one is looked at when needed). The default is a
# plain dict, so that a scan can be pickled and copied; it is shared, so the stats
# of a scan are never changed. system_folders: how many subfolders the scan left out as
# system, recycle bin or thumbnail cache folders (framescout_core.names.is_system_folder)
PhotoScan = collections.namedtuple('PhotoScan', 'paths raw_pairs unsupported stats system_folders',
                                   defaults=({}, 0))

# Whether this Python environment can read AVIF (Pillow built with libavif), HEIC/HEIF
# (pillow-heif) and camera RAW (rawpy) files.
Decoders = collections.namedtuple('Decoders', 'avif heif raw')
ALL_DECODERS = Decoders(True, True, True)
# per decoder: its extensions, the name of its files in the log, why they are skipped and
# what helps
_INSTALL_HINT = f'Run {script("Install")} again to install it.'
_DECODER_FORMATS = (
    ('avif', AVIF_EXT, 'AVIF', 'this Pillow build cannot read AVIF',
     'The Pillow wheels from PyPI (version 11.3 or later) can.'),
    ('heif', HEIF_EXT, 'HEIC/HEIF', 'pillow-heif is not installed or cannot be loaded', _INSTALL_HINT),
    ('raw', RAW_EXT, 'RAW', 'rawpy is not installed or cannot be loaded', _INSTALL_HINT),
)


def available_decoders(import_module=importlib.import_module):
    """Return the Decoders of this Python environment.

    The packages are imported, not only looked up, so that a package that is installed but
    cannot be loaded (e.g. a blocked DLL) counts as missing in the app as in the engine.
    Any exception of an import counts as missing.
    """
    def loads(name):
        try:
            return import_module(name)
        except Exception:
            return None

    features = loads('PIL.features')
    try:
        avif = bool(features is not None and features.check('avif'))
    except Exception:
        avif = False
    return Decoders(avif, loads('pillow_heif') is not None, loads('rawpy') is not None)


def supported_extensions(decoders=ALL_DECODERS):
    """Return the extensions that can be read with decoders: EXT without those of a missing decoder."""
    extensions = EXT
    for field, formats, *_ in _DECODER_FORMATS:
        if not getattr(decoders, field):
            extensions -= formats
    return extensions


def missing_decoder(suffix, decoders):
    """Return why a file with this extension cannot be read with decoders, or None if that is not the reason."""
    suffix = suffix.lower()
    for field, formats, name, reason, hint in _DECODER_FORMATS:
        if suffix in formats and not getattr(decoders, field):
            return f'{reason}, so {name} files cannot be read. {hint}'
    return None


def _shot(path):
    """The key of the shot a file belongs to: its folder and its name ignoring case and extension."""
    return path.parent, path.stem.casefold()


def _file_stat(path):
    """os.stat of a photo file, or None if it cannot be read."""
    try:
        return os.stat(path)
    except (OSError, ValueError):
        return None


def _file_times(stat):
    """(mtime_ns, size) of a photo file of its _file_stat, as the engine compares them with its cache rows, or None."""
    return None if stat is None else (stat.st_mtime_ns, stat.st_size)


def _real_key(path):
    """The key a folder is walked once by: its _folder_key with all links resolved."""
    try:
        path = os.path.realpath(path)
    except (OSError, ValueError):
        pass
    return _folder_key(path)


def _is_link(entry):
    """True if the directory entry is a symbolic link or a junction (Windows), not a real folder."""
    try:
        return entry.is_symlink() or entry.is_junction()
    except OSError:
        return False


def _shot_pairs(paths):
    """Split the photos of a scan into (photos, RAW files skipped for a partner of the same name)."""
    partners = {_shot(p) for p in paths if p.suffix.lower() in RAW_PARTNER_EXT}
    photos, pairs = [], []
    for p in paths:
        paired = p.suffix.lower() in RAW_EXT and _shot(p) in partners
        (pairs if paired else photos).append(p)
    return photos, pairs


def scan_each_folder(folders, extensions=EXT, exclude=None):
    """Return the PhotoScan of each of folders and its subfolders, scanned together.

    Files inside exclude (the output folder) are left out completely. A RAW file is
    skipped when a file of the same name (ignoring case) with an extension of
    RAW_PARTNER_EXT is in the same folder and is supported itself.

    Folder links (symbolic links and junctions) are followed, so event folders linked into
    one folder are searched, but every folder is walked once, compared by its path with all
    links resolved (_real_key): a link into a folder already walked, e.g. into the same or
    another of folders, or a loop, adds nothing. All real subfolders of all folders are
    walked before any link, so a photo reached both ways is found by its real path, in the
    folder it is really in.

    Files are not de-duplicated: a photo with a hard link or a file link, or in a folder
    reached by two paths that do not resolve to the same one, is found once for each path.
    Such paths are, e.g., one share by drive letter and by UNC path, a bind mount, or a
    link that the server of a network share resolves (the client sees a plain folder; a
    loop of such links is walked until the system rejects the path).

    The output folder exclude is left out wherever its resolved path is reached, also
    through a link; reached by such another path, it is scanned like any folder.

    Subfolders named like system, recycle bin or thumbnail cache folders
    (framescout_core.names.is_system_folder) are not entered, so deleted photos and
    thumbnail copies are not searched; they are counted in system_folders. A listed folder
    itself is always walked, whatever its name.

    The modification time and size of each photo and skipped RAW file are kept in stats:
    the app compares them with the cache rows without reading them again (a RAW file's for
    a quick search).
    """
    exclude_key = None if exclude is None else _real_key(exclude)
    found = [[] for _ in folders]
    unsupported = [collections.Counter() for _ in folders]
    system_folders = [0] * len(folders)
    seen, stats = set(), {}
    real = collections.deque((index, Path(folder)) for index, folder in enumerate(folders))
    links = collections.deque()

    def walk(index, folder):
        key = _real_key(folder)
        if key in seen or (exclude_key is not None and (key == exclude_key or _inside_key(key, exclude_key))):
            return
        try:
            with os.scandir(folder) as listing:
                entries = sorted(listing, key=lambda entry: entry.name)
        except (OSError, ValueError):
            return  # missing or not readable: nothing found, as with Path.rglob
        seen.add(key)
        for entry in entries:
            path = folder / entry.name
            try:
                is_dir = entry.is_dir()
                is_file = not is_dir and entry.is_file()
            except OSError:
                continue
            if is_dir and is_system_folder(entry.name):
                system_folders[index] += 1
            elif is_dir:
                (links if _is_link(entry) else real).append((index, path))
            elif is_file:
                suffix = path.suffix.lower()
                if suffix not in extensions:
                    unsupported[index][suffix] += 1
                    continue
                found[index].append(path)
                times = _file_times(_file_stat(path))
                if times is not None:
                    stats[path] = times

    while real or links:
        walk(*(real.popleft() if real else links.popleft()))
    scans = []
    for paths, counts, left_out in zip(found, unsupported, system_folders):
        photos, pairs = _shot_pairs(paths)
        scans.append(PhotoScan(sorted(photos), sorted(pairs), counts,
                               {p: stats[p] for p in (*photos, *pairs) if p in stats}, left_out))
    return scans


def scan_photos(root, extensions=EXT, exclude=None):
    """Return the PhotoScan of the files in root and its subfolders (see scan_each_folder)."""
    return scan_each_folder([root], extensions, exclude)[0]


def raw_fallbacks(scan):
    """Return {partner: RAW file} of the RAW files scan (a PhotoScan) skipped for a partner.

    Every partner of a skipped RAW file (a JPEG/HEIC of the same name in the same folder)
    maps to it, so the engine can analyze the RAW file instead if the partner cannot be
    decoded. If a partner has several RAW files (e.g. a camera RAW and a DNG made from it),
    it maps to the first one in sorted order: one shot, one fallback.
    """
    raws = {}
    for raw in sorted(scan.raw_pairs):
        raws.setdefault(_shot(raw), raw)
    fallbacks = {}
    for path in scan.paths:
        raw = raws.get(_shot(path))
        if raw is not None and path.suffix.lower() in RAW_PARTNER_EXT:
            fallbacks[path] = raw
    return fallbacks


class RawFallback:
    """The RAW files a search analyzes instead of their partner that cannot be analyzed.

    A partner that fails (cache scan, decoding or storing) is deferred with defer(partner);
    once all photos are done, choose(analyzed) decides each deferred failure with the
    outcome of the whole shot known: the RAW file is analyzed only if no partner of the
    shot was analyzed (e.g. the good JPEG next to a broken HEIC), and only once for
    several failed partners. use(partner, raw) records a RAW file that was analyzed;
    photos(paths) names it in place of its partner, so the shot keeps its place and the
    number of photos stays the same. used: {partner: RAW file} of the analyzed ones.

    A merely truncated JPEG decodes with its missing part gray and is analyzed as it is:
    only a partner that fails falls back to its RAW file.
    """

    def __init__(self, scan):
        self.fallbacks = raw_fallbacks(scan)
        self.failed = []
        self.used = {}

    def defer(self, path):
        """Record a failed photo; True if it is a partner with a RAW file, decided later by choose."""
        if path not in self.fallbacks or path in self.failed:
            return False
        self.failed.append(path)
        return True

    def choose(self, analyzed):
        """Return ({partner: RAW file to analyze instead}, [partners that stay failures]).

        analyzed(path) tells whether a photo of the search was analyzed. The deferred
        failures are decided in the order they were deferred, each one once.
        """
        failed, self.failed = self.failed, []
        # only the other partners of shots with a failure are asked about
        failed_raws = {self.fallbacks[partner] for partner in failed}
        shots_done = {raw for partner, raw in self.fallbacks.items()
                      if raw in failed_raws and partner not in failed and analyzed(partner)}
        chosen, lost = {}, []
        for partner in failed:
            raw = self.fallbacks[partner]
            if raw in shots_done or raw in chosen.values():
                lost.append(partner)
            else:
                chosen[partner] = raw
        return chosen, lost

    def use(self, partner, raw):
        self.used[partner] = raw

    def photos(self, paths):
        return [self.used.get(path, path) for path in paths]


def _folder_key(folder):
    """The text a folder is compared by: case-insensitive where the file system is (Windows)."""
    return os.path.normcase(str(folder))


def _inside_prefix(key):
    """The text every _folder_key of a path inside the folder of key starts with."""
    return key if key.endswith(os.sep) else key + os.sep


def _inside_key(key, parent):
    """True if the folder of key is inside (below) the folder of parent; both are _folder_key texts."""
    return key != parent and key.startswith(_inside_prefix(parent))


def distinct_folders(folders):
    """Return (kept, dropped) of the listed photo folders of a search.

    folders: resolved paths in the order listed. A folder listed twice is searched once, and
    a folder inside another listed folder is searched as part of it, so no photo is found
    twice through the list. A folder whose path below the listed folder passes a system
    folder (is_system_folder) is kept, because the walk of the outer folder leaves that
    out. kept: the folders to search, in list order; dropped: (folder, why) of the others. Folders are compared by their paths (_folder_key); a folder that
    two listed paths reach in other ways (e.g. one share by drive letter and by UNC path)
    is searched once per path.
    """
    unique, dropped, seen = [], [], set()
    for folder in folders:
        key = _folder_key(folder)
        if key in seen:
            dropped.append((folder, f'The photo folder {folder} is listed twice; it is searched once.'))
            continue
        seen.add(key)
        unique.append(folder)
    keys = [_folder_key(f) for f in unique]
    kept = []
    for folder, key in zip(unique, keys):
        parent = next((f for f, k in zip(unique, keys) if _inside_key(key, k) and
                       not any(map(is_system_folder, folder.parts[len(f.parts):]))), None)
        if parent is None:
            kept.append(folder)
        else:
            dropped.append((folder, f'The photo folder {folder} is inside the listed folder {parent}; '
                                    'it is searched as part of it.'))
    return kept, dropped


def output_folder_problem(folders, output):
    """Return why output cannot be the output folder of a search of the photo folders, or None.

    folders and output are resolved paths. Refused: output equal to a photo folder, and a
    photo folder inside output, whose files the scan always leaves out. An output
    folder inside a photo folder is fine: the scan leaves it out.
    """
    key = _folder_key(output)
    for folder in folders:
        if _folder_key(folder) == key:
            return 'The output folder must not be a photo folder.'
        if _inside_key(_folder_key(folder), key):
            return (f'The photo folder {folder} is inside the output folder {output}, whose files a search never '
                    'reads. Choose another output folder or move the photos.')
    return None


def broad_folders(folders, home):
    """Return the photo folders of folders that are a whole drive or the home folder home.

    folders and home are resolved paths. A search of a drive root (also a network share's
    root) or of the home folder itself also analyzes program icons, browser caches and
    screenshots, so the app asks before it starts one; a folder inside them is not asked about.
    """
    home_key = _folder_key(home)
    return [folder for folder in folders if folder.parent == folder or _folder_key(folder) == home_key]


def missing_folders_message(folders):
    """Return the error for a search none of whose photo folders exists."""
    if len(folders) == 1:
        return f'Photo folder does not exist: {folders[0]}'
    return 'None of the photo folders exists: ' + '; '.join(str(f) for f in folders)


def _label_parts(folder):
    anchor = folder.anchor.rstrip('\\/')
    parts = list(folder.parts[1:]) if folder.anchor else list(folder.parts)
    return ([anchor] if anchor else []) + parts or [str(folder)]


def folder_labels(folders):
    """Return the label of each photo folder that the gallery puts before a photo's path.

    One folder has no label (''), so the gallery of a single folder is unchanged. Several
    are labeled by their names; folders of the same name (ignoring case) get as many of
    their last path parts as tell them apart, a drive root its drive (e.g. "D:"). A label
    is never the start of another one ("Event" and "Event/sub"): it gets more of its path
    too, so no two photos of different folders get the same name.
    """
    if len(folders) < 2:
        return [''] * len(folders)
    parts = [_label_parts(f) for f in folders]
    depth = [1] * len(folders)
    while True:
        labels = [os.sep.join(p[-d:]) for p, d in zip(parts, depth)]
        folded = [label.casefold() for label in labels]
        counts = collections.Counter(folded)
        deeper = {i for i in range(len(labels)) if counts[folded[i]] > 1 and depth[i] < len(parts[i])}
        for i, short in enumerate(folded):
            for j, long in enumerate(folded):
                if long.startswith(short + os.sep):
                    # the shorter label gets more of its path, or else the longer one
                    if depth[i] < len(parts[i]):
                        deeper.add(i)
                    elif depth[j] < len(parts[j]):
                        deeper.add(j)
        if not deeper:
            return labels
        for i in deeper:
            depth[i] += 1


def photo_name(path, folders, labels):
    """Return the name the gallery shows for the photo path: its path in its folder, after the folder's label.

    folders and labels as for folder_labels; a photo outside all folders keeps its full path.
    """
    for folder, label in zip(folders, labels):
        try:
            relative = str(path.relative_to(folder))
        except ValueError:
            continue
        return label + os.sep + relative if label else relative
    return str(path)


def scan_folders(folders, extensions=EXT, exclude=None):
    """Return the PhotoScan of several photo folders together (scan_photos of each, joined).

    folders should be distinct_folders' kept list; scan_each_folder walks no folder twice.
    """
    return join_scans(scan_each_folder(folders, extensions, exclude))


def remembered_scans(memory, folders, extensions=EXT, exclude=None, recount=False, clock=time.time,
                     scan=scan_each_folder):
    """Return (scans, counted_at): scan_each_folder of folders, remembered in memory.

    The app counts the photos of the listed folders on every page run; walking a large
    folder tree on a network drive or HDD each time is slow. memory is a dict the app keeps
    per browser session; the scans are taken from it while the folders (in order), the
    extensions and the output folder are the ones it was counted for, and scanned again when
    one of them changes or recount is true (the "Recount" button). A photo added or removed
    in a folder meanwhile is therefore counted only after a recount; counted_at (clock() of
    the count, None without folders) lets the page say how old the count is. Without folders
    (e.g. the only folder's drive disconnected) memory is cleared, so the same folder is
    counted again when it is back. The search itself always scans the folders again.
    """
    folders = list(folders)
    if not folders:
        memory.clear()
        return [], None
    key = (tuple(str(f) for f in folders), frozenset(extensions), None if exclude is None else str(exclude))
    if recount or memory.get('key') != key:
        memory['scans'] = list(scan(folders, extensions, exclude))
        memory['counted_at'] = clock()
        memory['key'] = key
    return memory['scans'], memory['counted_at']


def join_scans(scans):
    """Return one PhotoScan of the PhotoScans of several folders (the app counts each folder on its own)."""
    paths, pairs, unsupported, stats, system_folders = [], [], collections.Counter(), {}, 0
    for scan in scans:
        paths += scan.paths
        pairs += scan.raw_pairs
        unsupported.update(scan.unsupported)
        stats.update(scan.stats)
        system_folders += scan.system_folders
    return PhotoScan(sorted(paths), sorted(pairs), unsupported, stats, system_folders)


def _files(count, kind=''):
    noun = 'file' if count == 1 else 'files'
    return f'{count} {kind} {noun}' if kind else f'{count} {noun}'


def skipped_lines(scan, decoders=ALL_DECODERS):
    """Return the log lines about the files of scan (a PhotoScan) that are not analyzed.

    Files of a missing decoder (see decoders) get one line with the reason, and only if the
    folder has such files; they are not named again as an unsupported extension.
    """
    lines = []
    if scan.system_folders:
        noun = 'folder' if scan.system_folders == 1 else 'folders'
        lines.append(f'{scan.system_folders} system, recycle bin or thumbnail cache {noun} left out '
                     '(e.g. $RECYCLE.BIN, System Volume Information, @eaDir, .Trash-1000).')
    if scan.raw_pairs:
        example = scan.raw_pairs[0].name
        example = f'e.g. {example}' if len(scan.raw_pairs) > 1 else example
        lines.append(f'{_files(len(scan.raw_pairs), "RAW")} skipped: a JPEG or HEIC photo of the same name is in '
                     f'the same folder ({example}).')
    other = collections.Counter(scan.unsupported)
    for field, formats, name, reason, hint in _DECODER_FORMATS:
        if getattr(decoders, field):
            continue
        count = sum(other.pop(suffix, 0) for suffix in formats)
        if count:
            lines.append(f'{_files(count, name)} skipped: {reason}. {hint}')
    other = +other  # drops zero counts
    if other:
        ranked = sorted(other.items(), key=lambda item: (-item[1], item[0]))
        shown = [f'{suffix or "no extension"} {count}' for suffix, count in ranked[:SKIPPED_EXTENSIONS_SHOWN]]
        more = len(ranked) - SKIPPED_EXTENSIONS_SHOWN
        if more > 0:
            shown.append(f'{more} more extension' + ('' if more == 1 else 's'))
        lines.append(f'{_files(sum(other.values()))} skipped (unsupported extension): ' + ', '.join(shown) + '.')
    return lines


def raw_preview_usable(width, height):
    """Return True if an embedded RAW preview of this size is used instead of decoding the sensor data."""
    return max(width, height) >= RAW_PREVIEW_MIN_EDGE


def raw_preview_transpose(preview_orientation, flip):
    """Return how to turn an embedded RAW preview upright.

    'exif' if the preview's own EXIF orientation (preview_orientation, None if it has
    none) says it is turned (2..8): ImageOps.exif_transpose does it. Otherwise the
    Image.Transpose name for LibRaw's flip of the RAW file, or None if it is upright.
    The preview's own orientation wins, so a preview is never turned twice.
    """
    if preview_orientation in range(2, 9):
        return 'exif'
    return RAW_FLIP_TRANSPOSE.get(flip)
