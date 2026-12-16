"""Search profiles: loading and validating them, reading and saving the app's profiles.json."""
import hashlib
import json
from pathlib import Path

from ._common import (_backup_path, _file_lock, _json_bytes, _previous_content, _publish_new, _publish_via_temp,
                      _read_with_retry, _replace_with_retry)


def create_from_example(target, example):
    """Create target as a copy of example if target does not exist; return True if created.

    Used for profiles.json, the user's working file, which is not in the repository:
    the app creates it from the shipped assets/profiles.example.json on the first start. An
    existing file (even an empty one) is never replaced, and nothing is created if the
    example is missing. The copy is written to a temporary file next to target first and
    only then published under the final name, so a crash or a parallel session never
    sees a half-written target.
    """
    if target.exists():  # the usual case: cheap check, the publish step still guards races
        return False
    try:
        data = example.read_bytes()
    except FileNotFoundError:
        return False
    try:
        _publish_via_temp(target, lambda tmp: tmp.write_bytes(data), _publish_new)
    except FileExistsError:
        return False
    return True


def generic_prompts(name, context='', features=''):
    """English CLIP prompts derived from a profile's name, context and features."""
    subject = name.strip()
    context = f' ({context.strip()})' if context.strip() else ''
    target = subject + context
    prompts = [f'A photograph of {target}.',
               f'An image showing {target}.',
               f'A detailed photo of {target}.',
               f'A scene featuring {target}.']
    if features.strip():
        prompts += [f'A photograph of {target}, with {features.strip()}.',
                    f'An image showing {features.strip()}, depicting {target}.']
    return prompts


def kept_words(text, count, limit):
    """Return the words of text that the search model reads if it cuts text off, else None.

    count(text): the tokens the model's tokenizer makes of text, its start and end tokens
    included; limit: the most tokens the model reads (it silently drops the rest). The
    result is the longest start of text, in whole words joined by single spaces, that fits:
    a word cut in its middle counts as left out.
    """
    if count(text) <= limit:
        return None
    kept = []
    for word in text.split():
        if count(' '.join(kept + [word])) > limit:
            break
        kept.append(word)
    return ' '.join(kept)


def cut_off_warning(profile, cuts, quick=False, shown_words=6):
    """Return the warning for a profile whose search texts the search model cuts off.

    profile: a profile of load_profiles (or quick_profile); cuts: (index, kept) pairs, index
    into profile['prompts'] and kept from kept_words. Each text is named by its source
    (generated, features or custom text, numbered, since texts may share their first words)
    and its first words, with the last words the model still reads, so that it can be found
    and shortened. A quick search's texts are all generated from the one text the user
    typed, so its warning names only that text, with the shortest part the model reads.
    """
    def start(text, shown_chars=60):  # also short for a text without spaces
        shown = ' '.join(text.split()[:shown_words])[:shown_chars]
        return shown + (' …' if len(shown) < len(' '.join(text.split())) else '')

    def read(kept):
        words = kept.split()
        if not words:
            return 'is cut off within its first word'
        return 'is read only up to "' + ('… ' if len(words) > shown_words else '') + ' '.join(words[-shown_words:]) + '"'

    if quick:
        kept = min((kept for _, kept in cuts), key=len)
        return (f'The quick search text is too long for the search model: it {read(kept)} and the rest is left out, '
                'so it searches for less than written. Shorten the text.')
    prompts, generated = profile['prompts'], profile['generated']

    def source(index):
        if index >= generated:
            return f'custom text {index - generated + 1}'
        if index >= 4:  # the two texts with the features follow the four of name and context
            return f'features text {index - 3}'
        return f'generated text {index + 1}'

    texts = '; '.join(f'{source(i)} "{start(prompts[i])}" {read(kept)}' for i, kept in cuts)
    return (f'Profile "{profile["name"]}": the search model reads only the start of a long search text and leaves '
            f'out the rest, so it searches for less than written: {texts}. Shorten the text (the features are part '
            'of the generated texts).')


def query_labels(profile):
    """Return the names of a profile's text queries, in the order framescout_scoring.text_queries builds them.

    profile: a profile of load_profiles (or quick_profile). The generated texts are
    averaged into one query, named after the search motif ('motif "Red car"'); each
    custom text is a query of its own, named in quotes with its white space joined to single
    spaces (the query itself uses the text as written). [] for a profile without
    texts ("Find similar").
    """
    custom = [f'"{" ".join(prompt.split())}"' for prompt in profile['prompts'][profile['generated']:]]
    return ([f'motif "{profile["name"]}"'] if profile['generated'] else []) + custom


def load_profiles(filename):
    """Load and validate the search profiles of a profiles JSON file.

    Returns a list of dicts with the keys "name", "prompts" (generated + custom prompts),
    "generated" (how many of the prompts are generated templates; they are averaged into one
    query) and "refs" (reference image paths, resolved relative to the JSON file's folder).
    Raises ValueError for invalid input and for a file without profiles.
    """
    raw = _read_entries(filename)
    if not raw:
        raise ValueError(f'{filename.name} has no search profiles.')
    _check_entries(raw)
    profiles = []
    for item in raw:
        name = item['name']
        context, features = item.get('context', ''), item.get('features', '')
        prompts, refs = item.get('prompts', []), item.get('reference_images', [])
        generated = generic_prompts(name, context, features)
        profiles.append({'name': name.strip(), 'prompts': generated + prompts, 'generated': len(generated),
                         'refs': [(filename.parent / x).resolve() for x in refs]})
    return profiles


def _read_entries(filename):
    """Return the raw profile list of a profiles JSON file; the v3 format is converted."""
    return _entries_of(filename.read_bytes())


def _entries_of(content):
    """Return the raw profile list of the bytes of a profiles JSON file (see _read_entries)."""
    data = json.loads(content.decode('utf-8-sig'))
    if isinstance(data, dict) and 'profiles' in data:
        raw = data['profiles']
    elif isinstance(data, dict):  # v3 migration: {name: [prompts, ...]}
        raw = [{'name': n, 'prompts': ps} for n, ps in data.items()]
    else:
        raise ValueError('The JSON file must be an object with "profiles" (or the previous v3 format).')
    if not isinstance(raw, list):
        raise ValueError('"profiles" must be a list.')
    return raw


def _check_entries(raw):
    """Raise ValueError unless raw is a list of valid profile dicts with unique names."""
    names = set()
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError('Every profile must be a JSON object.')
        name = item.get('name', '')
        # compare the stripped name: it is the one stored and used as key
        if not isinstance(name, str) or not name.strip() or name.strip().lower() in names:
            raise ValueError(f'Profile name missing or duplicate: {name!r}')
        names.add(name.strip().lower())
        context = item.get('context', '')
        features = item.get('features', '')
        prompts = item.get('prompts', [])
        refs = item.get('reference_images', [])
        if not isinstance(context, str) or not isinstance(features, str) or not isinstance(prompts, list) or not isinstance(refs, list):
            raise ValueError(f'Invalid profile: {name}')
        if any(not isinstance(x, str) or not x.strip() for x in prompts + refs):
            raise ValueError(f'Prompts and reference images must be non-empty strings: {name}')


def read_profiles(filename):
    """Return the profile dicts of the app's profiles JSON file as stored ([] if it is missing).

    Validated like load_profiles(), but an empty list is allowed and unknown keys are
    kept. The previous v3 format {name: [prompts, ...]} is converted, so saving it does
    not lose the profiles. Raises ValueError (including json.JSONDecodeError) for a
    file the app cannot represent, so that the app never saves over it.
    """
    return read_profiles_versioned(filename)[0]


def read_profiles_versioned(filename, attempts=5, retry_delay=0.05):
    """Return (profiles, version) of the app's profiles JSON file, read once.

    profiles as read_profiles() returns them (same errors); version identifies the file's
    exact content (None if it is missing). Pass it to save_profiles(expected=...) so that a
    save based on these profiles never overwrites a change made to the file since. On
    Windows, reading fails for a moment while another session replaces the file, so an
    OSError is retried up to attempts times, retry_delay seconds apart.
    """
    try:
        content = _read_with_retry(filename.read_bytes, attempts, retry_delay)
    except FileNotFoundError:
        return [], None
    raw = _entries_of(content)
    _check_entries(raw)
    return raw, _version_of(content)


class UnknownProfileError(ValueError):
    """require_profile: the name is not a profile of the profiles file (any more), see there."""


def require_profile(filename, name):
    """Raise UnknownProfileError unless name is the name of a profile in the app's profiles JSON file now.

    Marks and saved copy target folders are keyed by the profile name, so a gallery drawn
    before its profile was deleted or renamed (e.g. in another tab) must not save them
    under the old name: a later profile of that name would get them.
    save_marks and save_copy_folder call it under their lock, so a deletion or rename,
    which saves profiles.json first and then changes those files under the same locks,
    never misses such a save. Raises ValueError (naming the file) for an unreadable file and
    OSError like read_profiles.
    """
    filename = Path(filename)
    try:
        profiles = read_profiles(filename)
    except ValueError as exc:
        raise ValueError(f'{filename.name} cannot be read: {exc}') from exc
    if not any(p.get('name') == name for p in profiles):
        raise UnknownProfileError(f'"{name}" is no longer one of your search profiles (renamed or deleted)')


class ProfilesChangedError(ValueError):
    """save_profiles refused a save: the file changed since the profiles it is based on were read."""


# the default of save_profiles(expected=...): save without comparing versions
_UNCHECKED = object()
# seconds save_profiles waits for another session's save
PROFILES_LOCK_TIMEOUT = 5.0


def save_profiles(filename, profiles, expected=_UNCHECKED, lock_timeout=PROFILES_LOCK_TIMEOUT, attempts=5,
                  retry_delay=0.05):
    """Write profiles to filename as {"profiles": [...]} (other top-level keys are kept), with a .bak.

    expected: the version (read_profiles_versioned) of the file the profiles are based on;
    if the file's content differs from it now (another tab, session or a text editor
    changed, created or deleted it), nothing is written and ProfilesChangedError is raised.
    The comparison and the writes happen under a RunLock on <filename>.lock (the
    file stays, empty), so no other save can come in between; OSError if that lock is not
    free within lock_timeout seconds. Without expected, the file is saved unchecked.
    Returns the version of the saved file, the expected version of the next save based on
    these profiles.

    The previous content is copied byte for byte to <filename>.bak first (replacing an
    older backup, so only the state before the latest save is kept); if that fails,
    filename is left unchanged. Both files are written to a temporary file in the same
    folder, flushed to disk and then renamed, so a crash or power loss leaves a complete
    old or new file, never a half-written one. On Windows, reading or replacing a file fails
    while another session reads it at that moment (every app run reads profiles.json), so
    each read and replace is tried up to attempts times, retry_delay seconds apart.
    """
    with _file_lock(filename, lock_timeout):
        previous = _previous_content(filename, attempts, retry_delay)
        if expected is not _UNCHECKED and _version_of(previous) != expected:
            raise ProfilesChangedError(
                f'{filename.name} was changed in another tab or session, or by hand, since this page showed it')
        document = {'profiles': profiles}
        if previous is not None:
            _replace_with_retry(_backup_path(filename), previous, attempts, retry_delay)
            try:
                old = json.loads(previous.decode('utf-8-sig'))
            except ValueError:  # unreadable: nothing to keep (the .bak has it)
                old = None
            # other top-level keys (e.g. hand-added metadata) are kept in their order; a v3
            # file, whose keys are profile names, is not merged
            if isinstance(old, dict) and 'profiles' in old:
                document = {**old, 'profiles': profiles}
        data = _json_bytes(document)
        _replace_with_retry(filename, data, attempts, retry_delay)
    return _version_of(data)


def profiles_changed_notice(shown, current):
    """Return the notice for a page whose profiles file changed since it showed it, or None.

    shown: the version (read_profiles_versioned) the profile forms of the last complete
    page showed; current: the version read now. If another tab, session or a text editor
    changed the file in between, e.g. deleted a profile, a click on a form the page no
    longer shows is not delivered by Streamlit at all; the notice says so instead of the
    page dropping it silently. Such a click leaves no trace, so the notice cannot tell
    whether one was dropped or which: it names the dropped click only as a possibility.
    """
    if shown == current:
        return None
    return ('The search profiles were changed in another tab or session, or by hand, since this page last showed '
            'them; it now shows the current ones. If you just clicked a button of a profile that is no longer '
            'shown here, that click was not carried out: please check the profiles and repeat it if needed.')


def _version_of(content):
    """The version of a profiles file's content (bytes, or None for a missing file)."""
    return None if content is None else hashlib.sha256(content).hexdigest()
