"""The "Check installation" self-test: is the installation in this folder complete and usable?

After a Windows update, a moved folder or an interrupted installation, a search fails with a
traceback in run.log, and nothing says whether to reinstall. Check-FrameScout.bat
(framescout_check.py) and the app's AI settings tab run these checks and name one fix per
problem: the program files are of one FrameScout version, the Python environment
belongs to this folder, the installed package versions are those of requirements/constraints.txt, PyTorch imports (and finds the GPU for a CUDA build), .cache and
results can be written, which model files are downloaded, and the free disk space.

The diagnostic summary for a bug report adds the versions, the settings, the photo count and
the end of the run logs to these checks, with the home folder, the photo folders and the
FrameScout folder replaced by placeholders.

Read-only: nothing is written, downloaded or repaired. The only file operation is a temporary
file that is created and deleted again to see whether a folder can be written (Windows
reports a folder's permissions unreliably otherwise). PyTorch is imported in a subprocess of
the environment's Python, since its import takes seconds and can crash on a broken install.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
from importlib import metadata
from pathlib import Path
from typing import NamedTuple

from .cache_dirs import CACHE_DIR, engine_cache_env, find_yolo_weights
from .cleanup import size_text
from .devices import cuda_hint
from .disk_space import SPACE_RESERVE, _existing_folder, downloaded_models
from .models import MODELS
from .paths import CONSTRAINTS_FILE, REQUIREMENTS_FILE, WINDOWS, script
from .portable_python import PRIVATE_PYTHON
from .settings import AI_SETTINGS, setting_text
from .signature import DEFAULT_YOLO_MODEL

VENV_DIR = '.venv'
# seconds the PyTorch import may take: the first import after an installation can be slow
# while a virus scanner checks the files
TORCH_CHECK_TIMEOUT = 180
# run by the environment's Python with -B (no compiled files written): one JSON line
TORCH_PROBE = ('import json, torch; available = torch.cuda.is_available(); '
               'print(json.dumps({"torch": torch.__version__, "cuda": torch.version.cuda, "available": available, '
               '"gpu": torch.cuda.get_device_name(0) if available else None}))')
REINSTALL = f'Close FrameScout and run {script("Install")} again.'
# one per version in the FrameScout folder; Install- and Start-FrameScout.bat count them too
VERSION_FILE_PATTERN = 'framescout-version-*.txt'
# the lines of each run log the diagnostic summary ends with
SUMMARY_LOG_LINES = 50
_PIN = re.compile(r'\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*==\s*([^\s;#]+)')
_REQUIREMENT_NAME = re.compile(r'\s*([A-Za-z0-9][A-Za-z0-9._-]*)')


class CheckResult(NamedTuple):
    """One check: its name, ok (True fine, False a problem, None information), what was found, the fix."""
    name: str
    ok: object
    text: str
    fix: str


def venv_python(base):
    """The Python of the environment in base (.venv/Scripts/python.exe on Windows)."""
    venv = Path(base) / VENV_DIR
    return venv / 'Scripts' / 'python.exe' if WINDOWS else venv / 'bin' / 'python'


def venv_site_packages(base):
    """The folder the environment in base installs its packages into."""
    venv = Path(base) / VENV_DIR
    if WINDOWS:
        return venv / 'Lib' / 'site-packages'
    found = sorted(venv.glob('lib/python3*/site-packages'))
    return found[-1] if found else venv / 'lib' / 'site-packages'


def _canonical(name):
    """The package name as pip compares it (PEP 503)."""
    return re.sub(r'[-_.]+', '-', name).lower()


def requirement_names(text):
    """Return the package names of the requirements file text (comments and blank lines skipped)."""
    names = []
    for line in text.splitlines():
        match = _REQUIREMENT_NAME.match(line.split('#', 1)[0])
        if match:
            names.append(match[1])
    return names


def installed_versions(site_packages):
    """Return {canonical name: version} of the packages installed in the folder site_packages (read-only)."""
    if not Path(site_packages).is_dir():
        return {}
    versions = {}
    for dist in metadata.distributions(path=[str(site_packages)]):
        name = dist.metadata['Name'] if dist.metadata else None
        if name:
            versions.setdefault(_canonical(name), dist.version)
    return versions


def _read_cfg(path):
    """The key = value lines of a pyvenv.cfg."""
    values = {}
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        key, sep, value = line.partition('=')
        if sep:
            values[key.strip().lower()] = value.strip()
    return values


def check_program_files(base):
    """Are the program files in base of one FrameScout version? More than one version file says no."""
    name = 'Program files'
    found = sorted(path.name for path in Path(base).glob(VERSION_FILE_PATTERN))
    if len(found) <= 1:
        return [CheckResult(name, True, 'Files of one FrameScout version.', '')]
    return [CheckResult(name, False, f'The FrameScout folder holds the version files {", ".join(found)}: files of '
                        'two FrameScout versions, left when a ZIP is extracted over another version.',
                        'Extract the ZIP of the version you want into a new, empty folder, copy profiles.json, '
                        'settings.json and the folders photos, references, results and .cache from this folder '
                        f'into it, then run {script("Install")} there.')]


def check_environment(base):
    """Check that .venv exists and its Python is there and is not the private Python of another folder."""
    name = 'Python environment'
    base = Path(base)
    if not venv_python(base).is_file():
        return [CheckResult(name, False, 'There is no Python environment in .venv.',
                            f'Run {script("Install")}.')]
    try:
        home = Path(_read_cfg(base / VENV_DIR / 'pyvenv.cfg')['home'])
    except (OSError, UnicodeDecodeError, KeyError) as exc:
        return [CheckResult(name, False, f'The file .venv/pyvenv.cfg cannot be read ({exc}).',
                            f'Delete the folder {VENV_DIR} in this folder, then run {script("Install")}.')]
    private = base / PRIVATE_PYTHON
    pythons = [home / 'python.exe', home / 'python', home / 'python3']
    if not any(path.is_file() for path in pythons):
        return [CheckResult(name, False, f'The Python that .venv was created with is missing ({home}): the '
                            'FrameScout folder was moved, or that Python was deleted or uninstalled.',
                            f'Run {script("Install")}; it repairs the environment. Or move the folder back.')]
    # Windows names the private Python's folder itself, Linux its bin folder; the paths
    # are compared as written, so the same folder reached through a link or an 8.3 short name
    # counts as another one
    folder = home.parent if home.name == 'bin' else home
    if folder.name.lower() == PRIVATE_PYTHON and os.path.normcase(folder) != os.path.normcase(private):
        return [CheckResult(name, False, f'.venv uses the private Python of another folder ({home}): the FrameScout '
                            'folder was copied or moved, and it stops working when that folder is deleted.',
                            f'Delete the folder {VENV_DIR} in this folder, then run {script("Install")}.')]
    return [CheckResult(name, True, f'The environment in .venv uses the Python in {home}.', '')]


def check_packages(site_packages, constraints_text, requirements_text):
    """Check that the packages of requirements/requirements.txt are installed and every installed pinned package has its pin.

    A pin of a package that is not installed is no problem unless requirements.txt names it
    (requirements/constraints.txt may pin packages this installation does not need), and a requirement with an
    environment marker is not required either. torch and torchvision count with any build
    label (+cpu, +cu130).
    """
    name = 'Packages'
    installed = installed_versions(site_packages)
    pins = {}
    for line in constraints_text.splitlines():
        match = _PIN.match(line.split('#', 1)[0])
        if match:
            pins[_canonical(match[1])] = match[2]
    # a requirement with an environment marker (";") may not apply to this platform or Python,
    # and the standard library cannot evaluate markers: it is not reported missing
    unconditional = '\n'.join(line for line in requirements_text.splitlines() if ';' not in line.split('#', 1)[0])
    missing = [package for package in requirement_names(unconditional) if _canonical(package) not in installed]
    other = [f'{package} {installed[package]} instead of {version}' for package, version in sorted(pins.items())
             if package in installed and installed[package].partition('+')[0] != version]
    if not missing and not other:
        return [CheckResult(name, True, f'{len(installed)} packages installed, in the versions of '
                            f'{CONSTRAINTS_FILE}.', '')]
    parts = ([f'missing: {", ".join(missing)}'] if missing else []) + (
        [f'other versions: {", ".join(other)}'] if other else [])
    return [CheckResult(name, False, 'Not as the installer installs them: ' + '; '.join(parts) + '.',
                        f'{REINSTALL} It installs the versions of {CONSTRAINTS_FILE}.')]


def check_torch(python, environ, torch_version, run=subprocess.run, timeout=TORCH_CHECK_TIMEOUT, cwd=None):
    """Import PyTorch with the environment's python in a subprocess; for a CUDA build, check that it finds a GPU.

    torch_version is the installed version from the package metadata (None: not installed,
    nothing is run); environ the environment of the subprocess; run is subprocess.run; cwd
    its working folder. The import sees the sys.path the engine gets: with cwd the FrameScout
    folder, the first entry is that folder, as for the engine script, and environ is the
    engine's environment; no -I, since a PYTHONPATH that breaks PyTorch breaks the engine too.
    """
    name = 'PyTorch'
    if torch_version is None:
        return [CheckResult(name, False, 'PyTorch is not installed.', REINSTALL)]
    try:
        result = run([str(python), '-B', '-c', TORCH_PROBE], capture_output=True, text=True, env=environ,
                     timeout=timeout, cwd=None if cwd is None else str(cwd))
        lines = (result.stdout or '').strip().splitlines()
        if result.returncode or not lines:
            raise ValueError(((result.stderr or '').strip().splitlines() or [f'exit code {result.returncode}'])[-1])
        found = json.loads(lines[-1])
    except (subprocess.TimeoutExpired, OSError, ValueError) as exc:
        # one text for every way it fails: the last line of the traceback, or the error
        error = f'no answer within {timeout} seconds' if isinstance(exc, subprocess.TimeoutExpired) else exc
        return [CheckResult(name, False, f'PyTorch {torch_version} does not import: {error}',
                            f'{REINSTALL} If it still fails, delete the folder {VENV_DIR} and run it once more.')]
    cuda_build = torch_version.partition('+')[2].startswith('cu')
    if found.get('available'):
        return [CheckResult(name, True, f'PyTorch {found.get("torch")} works and uses the GPU {found.get("gpu")} '
                            '(CUDA).', '')]
    if cuda_build:
        return [CheckResult(name, False, f'PyTorch {found.get("torch")} with CUDA support works but finds no usable '
                            'NVIDIA GPU, so searches run on the CPU.', cuda_hint(found.get('cuda') or 'cuda'))]
    return [CheckResult(name, True, f'PyTorch {found.get("torch")} (CPU build) works; searches run on the CPU.', '')]


def check_writable(folder, label):
    """Check that the folder (or, if it does not exist yet, its nearest existing parent) can be written.

    A temporary file is created and deleted again; nothing else is written or created.
    """
    name = f'{"Cache" if label == CACHE_DIR else "Results"} folder ({label})'
    existing = _existing_folder(folder)
    try:
        if existing is None:
            raise FileNotFoundError(f'no existing folder on the way to {folder}')
        with tempfile.TemporaryFile(dir=existing):
            pass
    except OSError as exc:
        return [CheckResult(name, False, f'{folder} cannot be written: {exc}.',
                            'Move FrameScout to a folder you can write to (e.g. in your user folder'
                            + (', not in C:\\Program Files' if WINDOWS else '')
                            + ') and check that a virus scanner does not block it.')]
    state = '' if Path(folder).is_dir() else ' (created on first use)'
    return [CheckResult(name, True, f'{folder} can be written{state}.', '')]


def check_models(base, environ):
    """Information only: which search models and whether the person detection model are downloaded.

    A model that is not downloaded is no problem: a search downloads it on first use.
    """
    env = engine_cache_env(environ, base)  # the engine's cache variables, as the app gives them
    downloaded = downloaded_models(base, env)
    found, _ = find_yolo_weights(DEFAULT_YOLO_MODEL, base, base, env)
    have = [MODELS[key].label for key in MODELS if key in downloaded] + (['person detection'] if found else [])
    missing = [f'{MODELS[key].label} ({MODELS[key].download})' for key in MODELS if key not in downloaded] + (
        [] if found else ['person detection'])
    parts = [f'Downloaded: {", ".join(have)}.' if have else 'No model file is downloaded yet.']
    if missing:
        parts.append(f'Not downloaded yet: {", ".join(missing)}; each one is downloaded the first time a search '
                     'uses it (needs internet access).')
    return [CheckResult('Model files', None, ' '.join(parts), '')]


def check_disk_space(base, disk_usage=shutil.disk_usage, reserve=SPACE_RESERVE):
    """Check that the drive of base has at least reserve bytes free."""
    name = 'Free disk space'
    try:
        free = disk_usage(base).free
    except OSError as exc:
        return [CheckResult(name, None, f'The free disk space cannot be determined ({exc}).', '')]
    if free < reserve:
        return [CheckResult(name, False, f'Only {size_text(free)} free on the drive of the FrameScout folder.',
                            f'Free at least {size_text(reserve)} on that drive; a full disk breaks downloads and the '
                            'cache.')]
    return [CheckResult(name, True, f'{size_text(free)} free on the drive of the FrameScout folder.', '')]


def _read_text(path):
    try:
        return Path(path).read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError):
        return ''


def check_installation(base, environ, run=subprocess.run):
    """Run every check for the FrameScout folder base; environ is os.environ (not changed). Returns CheckResults.

    The packages are checked only if .venv has a Python, PyTorch is imported (with the
    environment's Python and the cache variables the engine gets, engine_cache_env) only if the
    environment check found no problem; otherwise they are information "Not checked", so a
    broken environment counts as one problem.
    """
    base = Path(base)
    env = engine_cache_env(environ, base)  # the engine's cache variables, as the app gives them
    environment = check_environment(base)
    results = check_program_files(base) + environment
    site = venv_site_packages(base)
    if venv_python(base).is_file():
        results += check_packages(site, _read_text(base / CONSTRAINTS_FILE), _read_text(base / REQUIREMENTS_FILE))
    else:
        results.append(CheckResult('Packages', None, 'Not checked, since there is no Python environment.', ''))
    if environment[0].ok:
        torch = installed_versions(site).get('torch')
        results += check_torch(venv_python(base), env, torch, run=run, cwd=base)
    else:
        results.append(CheckResult('PyTorch', None, 'Not checked, since the Python environment does not work.', ''))
    results += check_writable(base / CACHE_DIR, CACHE_DIR)
    results += check_writable(base / 'results', 'results')
    results += check_models(base, env)  # engine_cache_env again keeps env as it is
    results += check_disk_space(base)
    return results


def check_lines(results):
    """Return the text lines of results: "[OK]      name: text", a problem with a "Fix:" line below it."""
    tags = {True: '[OK]     ', False: '[PROBLEM]', None: '[INFO]   '}
    lines = []
    for result in results:
        lines.append(f'{tags[result.ok]} {result.name}: {result.text}')
        if result.fix:
            lines.append(f'          Fix: {result.fix}')
    return lines


def redact(text, replacements):
    """Return text with each folder of replacements, [(folder, placeholder)], replaced by its placeholder.

    Longer folders first, so that a photo folder in the home folder gets its own placeholder.
    Each folder also as written with / or \\ and with doubled backslashes (a path in a Python
    repr), case ignored, as Windows ignores it. A folder without a separator once trailing
    separators are stripped (a drive root "D:\\", a relative "photos", "/") is left out, since it
    would also match words such as "Downloaded:"; a match preceded by a letter, digit, . or - or
    followed by one (also after . or -) is part of another name. File names, other folders and
    search texts stay as they are: the user checks the text before posting it.
    """
    forms = []
    for folder, placeholder in replacements:
        folder = str(folder).rstrip('/\\')
        if '/' not in folder and '\\' not in folder:
            continue
        backslashed = folder.replace('/', '\\')
        forms += [(form, placeholder) for form in
                  {folder, folder.replace('\\', '/'), backslashed, backslashed.replace('\\', '\\\\')}]
    for form, placeholder in sorted(forms, key=lambda item: -len(item[0])):
        text = re.sub(r'(?<![\w.-])' + re.escape(form) + r'(?!\w|[.-]\w)', lambda _: placeholder, text, flags=re.IGNORECASE)
    return text


def diagnostic_summary(base, environ, settings, photo_folders, photo_count, logs, run=subprocess.run, home=None):
    """Return the text of a bug report: versions, settings, the installation check and the end of each log.

    settings: the app's settings; photo_folders: the listed folders as the user wrote them;
    photo_count: the photos counted in them (None without an existing one); logs: [(file name,
    text)] of the run logs, the last SUMMARY_LOG_LINES lines of each are shown. The home folder
    (home, default Path.home()), the photo folders and base are replaced by %USERPROFILE% (~
    outside Windows), <photos-1>, ... and <project> (redact). Runs check_installation, so it
    takes as long as the PyTorch import; nothing is written or sent.
    """
    base = Path(base)
    versions = installed_versions(venv_site_packages(base))
    version_files = sorted(path.name for path in base.glob(VERSION_FILE_PATTERN))
    lines = ['FrameScout diagnostic summary',
             f'Version file: {", ".join(version_files) or "none"}',
             f'System: {platform.platform()}, Python {platform.python_version()}',
             'Packages: ' + ', '.join(f'{name} {versions.get(name, "not installed")}' for name in ('torch', 'torchvision')),
             'Settings: ' + ', '.join(f'{name} {setting_text(name, settings[name])}' for name in AI_SETTINGS
                                      if name in settings),
             f'Photo folders: {len(photo_folders)}, photos counted: '
             + ('none (no existing folder)' if photo_count is None else str(photo_count)),
             '', 'Installation check:', *check_lines(check_installation(base, environ, run=run))]
    for name, text in logs:
        tail = text.splitlines()[-SUMMARY_LOG_LINES:]
        lines += ['', f'Last {len(tail)} lines of {name}:', *tail]
    home = Path.home() if home is None else Path(home)
    replacements = [(base, '<project>'), (home, '%USERPROFILE%' if WINDOWS else '~')]
    for number, folder in enumerate(photo_folders, 1):
        replacements.append((folder, f'<photos-{number}>'))
        try:  # the engine logs the folder resolved, e.g. with ~ expanded
            replacements.append((Path(folder).expanduser().resolve(), f'<photos-{number}>'))
        except (OSError, RuntimeError):
            pass
    return redact('\n'.join(lines), replacements)
