"""The status file of a search run, how the app reads it, and the summary the app shows before a run."""
import json
import os
import time
from datetime import datetime
from pathlib import Path

from ._common import _replace_with_retry, _retry


# One search at a time per output folder: the engine holds RUN_LOCK in the output
# folder while it runs and reports its phase and progress in RUN_STATUS, which the
# app reads to show a run again after a browser reload, in another tab or session.
RUN_LOCK = 'run.lock'
RUN_STATUS = 'run-status.json'
# the app's log of the engine's output in the project folder, and the log of the run before,
# kept so that a quick second try does not erase the log of a failure
RUN_LOG = 'run.log'
PREVIOUS_RUN_LOG = 'run.previous.log'
STATUS_FORMAT = 1
# phases in run order; the app writes "starting", the engine the others
PHASE_LABELS = {
    'starting': 'Starting the search',
    'scanning': 'Looking for photos',
    'loading': 'Loading the AI models',
    'analyzing': 'Analyzing photos',
    'scoring': 'Scoring photos',
    'exporting': 'Writing galleries',
    'finished': 'Finished',
    'failed': 'Failed',
    'interrupted': 'Interrupted',
}
FINAL_PHASES = frozenset({'finished', 'failed', 'interrupted'})
# the message of a run whose photos all come from the cache: no person detector is
# loaded, the search only ranks
NOTHING_NEW = 'Nothing new to analyze – ranking only'
# the message while the person detector loads on the first photo the cache does not have:
# the phase stays "analyzing" with its progress
LOADING_DETECTOR = 'Loading the person detector'
# An analysis without a search (the engine's --analyze-only, the app's "Analyze photos
# now"): its status carries "analyze_only": true; it runs the phases up to "analyzing" and
# then finishes without scoring or export, so results.json and the galleries stay as they are.
# The message of one whose photos all come from the cache:
ALL_ANALYZED = 'All photos are analyzed already – nothing new to analyze'
# and of one that analyzed no photo although some could not be read
NONE_ANALYZED = 'No photo newly analyzed – some could not be analyzed, see the log'


def _timestamp():
    return datetime.now().astimezone().isoformat(timespec='seconds')


class StatusReporter:
    """Writes the status file of a search run: process id, phase and progress.

    update() merges the given fields; it writes the file when the phase changes, when force
    is set, and otherwise at most every interval seconds, so a progress update per photo
    costs nothing. The file is replaced atomically (never half-written). Writing is best
    effort: on Windows replacing a file fails while another process has it open (the app
    reads it every two seconds); a failed update is retried with the next one and never
    stops the search. finish() writes the final phase, trying harder. analyze_only: the run
    is an analysis without a search; every write carries "analyze_only": true, a
    search's status has no such field.
    """

    def __init__(self, path, pid, interval=1.0, clock=time.monotonic, retries=20, retry_delay=0.05,
                 analyze_only=False):
        self.path = Path(path)
        self.interval, self.clock, self.retries, self.retry_delay = interval, clock, retries, retry_delay
        started = _timestamp()
        self.state = {'format': STATUS_FORMAT, 'pid': pid, 'phase': None, 'started': started, 'updated': started,
                      'done': 0, 'total': 0, 'new': 0, 'cached': 0, 'errors': 0,
                      'exit_code': None, 'message': None}
        if analyze_only:
            self.state['analyze_only'] = True
        self._written = None  # clock() of the last successful write

    def update(self, phase=None, force=False, **fields):
        """Merge phase and fields into the status; write it if due. Returns True if written now."""
        if phase is not None and phase != self.state['phase']:
            # a new phase starts its own progress count; the analysis counts are kept
            self.state.update(phase=phase, done=0, total=0)
            force = True
        self.state.update(fields)
        if not force and self._written is not None and self.clock() - self._written < self.interval:
            return False
        # a phase change is worth a few retries, a single progress update is not
        return self._write(attempts=1 + self.retries if force else 1)

    def finish(self, phase, exit_code, message=None):
        """Write the final phase (one of FINAL_PHASES) with the exit code; returns True if written."""
        self.state.update(phase=phase, exit_code=exit_code, message=message)
        return self._write(attempts=1 + self.retries)

    def _write(self, attempts):
        self.state['updated'] = _timestamp()
        if not write_status(self.path, self.state, attempts, self.retry_delay):
            return False
        self._written = self.clock()
        return True


def keep_previous_log(log, previous, attempts=5, retry_delay=0.1):
    """Rename the run log log to previous, replacing an older one, before a run writes log anew.

    Returns None (also without a log), or the OSError if it cannot be renamed, e.g. while
    another program holds it open on Windows; the log is then left as it is. The tries are
    retry_delay seconds apart, since every app tab reads the log every two seconds.
    """
    def rename():
        if os.path.exists(log):
            os.replace(log, previous)
    try:
        _retry(rename, attempts, retry_delay)
    except OSError as exc:
        return exc
    return None


def write_status(path, status, attempts=1, retry_delay=0.05):
    """Replace the status file path with the dict status atomically; return True if written.

    Tries up to attempts times, retry_delay seconds apart; never raises OSError.
    """
    data = (json.dumps(status, ensure_ascii=False, indent=1) + '\n').encode('utf-8')
    try:
        _replace_with_retry(path, data, attempts, retry_delay, durable=False)
    except OSError:
        return False
    return True


def stopped_status(status):
    """Return status marked as stopped from the app: phase "interrupted", progress kept.

    terminate()/kill() skips the engine's own final write, so the app writes this instead.
    """
    return {**status, 'phase': 'interrupted', 'exit_code': None, 'message': 'Stopped in the app.',
            'updated': _timestamp()}


def final_status(code, warnings=(), run='search'):
    """Return (phase, message) of the engine's final status for its exit code.

    A finished search carries its warnings (e.g. photos the cache could not be read for)
    as its message, which the app shows with the success note. run: what the failure
    message calls the run, "search" or "analysis" (without a search).
    """
    if code == 0:
        return 'finished', ' '.join(warnings) or None
    if code == 130:
        return 'interrupted', 'Interrupted (Ctrl+C).'
    return 'failed', f'The {run} ended with exit code {code}.'


def read_status(path):
    """Return the status dict of a run (see StatusReporter), or None if missing or unreadable."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):  # ValueError includes JSON and Unicode decoding errors
        return None
    return data if isinstance(data, dict) else None


def run_active(status, held, alive):
    """Return True if a search is running in the output folder of status.

    held: whether the RunLock of that folder is held (lock_held). Without the lock, a run
    counts only while it is being started: the app writes the status "starting" with the
    engine's process id before the engine takes the lock, and alive(pid) tells whether
    that process still runs. A status that is not final (e.g. after kill(), which skips
    the final write) does not count once its process is gone.
    """
    if held:
        return True
    if not status or status.get('phase') in FINAL_PHASES:
        return False
    pid = status.get('pid')
    return isinstance(pid, int) and not isinstance(pid, bool) and bool(alive(pid))


def _count(status, key):
    value = status.get(key)
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def status_fraction(status):
    """Return the progress of the current phase between 0 and 1, or None if it has no count."""
    done, total = _count(status, 'done'), _count(status, 'total')
    if done is None or not total or total < 0:
        return None
    return min(max(done / total, 0.0), 1.0)


def status_text(status):
    """Return the line the app shows for a status: the phase, its progress if it counts.

    A running phase also shows the message of the run (e.g. NOTHING_NEW); the message
    of a final phase is shown by the app in its own line.
    """
    phase = status.get('phase')
    text = _phase_text(status, phase)
    message = status.get('message')
    if phase not in FINAL_PHASES and isinstance(message, str) and message:
        text += f' · {message}'
    return text


def analysis_only(status):
    """Return True if status is the one of an analysis without a search."""
    return isinstance(status, dict) and status.get('analyze_only') is True


def nothing_new_message(analyze_only, errors):
    """Return the engine's message when no photo needed a new analysis, e.g. all came from the cache.

    A search still ranks the photos (NOTHING_NEW). An analysis without a search says
    that all photos are analyzed (ALL_ANALYZED) only if none failed: errors counts the photos
    whose cache row or file could not be read, which are neither in the cache nor analyzed.
    """
    if not analyze_only:
        return NOTHING_NEW
    return NONE_ANALYZED if errors else ALL_ANALYZED


def run_name(status):
    """Return what the app calls the run of status: "analysis" or "search run"."""
    return 'analysis' if analysis_only(status) else 'search run'


def analysis_result_text(status):
    """Return what the app says about a finished analysis without a search: its counts and what it changed."""
    new, cached, errors = (_count(status, k) or 0 for k in ('new', 'cached', 'errors'))
    text = (f"{new:,} photo{'' if new == 1 else 's'} newly analyzed, {cached:,} already in the cache"
            + (f', {errors:,} could not be analyzed (see the log).' if errors else '.'))
    return text + (' The results of the last search stay as they are. A search with the same search model and person '
                   'detection settings uses these analyses and only ranks the photos; after a change of these '
                   'settings, the photos are analyzed again.')


def _phase_text(status, phase):
    if phase == 'starting' and analysis_only(status):
        return 'Starting the analysis'
    label = PHASE_LABELS.get(phase, str(phase))
    done, total = _count(status, 'done'), _count(status, 'total')
    if not total or done is None:
        return label
    if phase == 'analyzing':
        new, cached, errors = (_count(status, k) or 0 for k in ('new', 'cached', 'errors'))
        return f'{label}: {done:,} of {_counted(total, "photo")} · {new:,} new · {cached:,} from cache · {errors:,} errors'
    if phase == 'exporting':
        return f'{label}: {done:,} of {_counted(total, "match")}'
    return f'{label}: {done:,} of {_counted(total, "photo")}'


def _counted(count, noun):
    return f'{count:,} {noun}' + ('' if count == 1 else 'es' if noun.endswith('ch') else 's')


def start_summary(photos, analyzed, analysis=False):
    """Return the summary the run tab shows before a search starts: the photos found and to analyze.

    photos: the photos counted in the folders; analyzed: those with a current cache row of
    the current settings (analyzed_photos). No duration is named: it depends on the photos,
    the device and what else the PC does; the run shows its progress as "N of M photos".
    analysis: the summary next to "Analyze photos now", which neither scores nor writes
    galleries.
    """
    run = 'analysis' if analysis else 'search'
    if photos <= 0:
        # not "all already analyzed": there is nothing to analyze or rank
        return f'No supported photos found in these folders: the {run} has nothing to analyze.'
    analyzed = min(analyzed, photos)
    todo = photos - analyzed
    if not todo and analysis:
        # photos is the count remembered for the browser session: the analysis reads the
        # folders again, so it stays available for photos added since
        return (('The photo is analyzed with these settings already.' if photos == 1 else
                 f'All {photos:,} photos are analyzed with these settings already.')
                + ' Photos added to the folders since they were counted are counted after "Recount"; the analysis '
                  'finds them either way.')
    if not todo:
        return (f'{_counted(photos, "photo")} found, all already analyzed with these settings: the search only ranks them '
                'and writes the galleries.')
    return f'{_counted(photos, "photo")} found · {analyzed:,} already analyzed with these settings · {todo:,} to analyze.'
