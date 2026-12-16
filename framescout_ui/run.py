"""Starting and stopping the engine, the run status and the checks before a search."""
import os
import subprocess

import psutil
import streamlit as st

from framescout_core.app_state import state_line
from framescout_core.cache_dirs import cache_paths, default_cache_env
from framescout_core.cleanup import cleanup_running
from framescout_core.disk_space import analyzed_paths, app_search_needs, low_space, low_space_lines
from framescout_core.locks import RunLock, lock_held
from framescout_core.models import MODELS
from framescout_core.quick import quick_scope
from framescout_core.run_status import (FINAL_PHASES, PHASE_LABELS, StatusReporter, analysis_only, analysis_result_text,
                                        keep_previous_log, read_status, run_active, run_name, status_fraction,
                                        status_text, stopped_status, write_status)

from .common import BASE, LOCK, LOG, LOW_SPACE_TTL, PREVIOUS_LOG, RESULTS, STATUS, plain
from .settings import AI_LABELS


def engine_alive(pid):
    """Return True if pid is a running FrameScout engine, by its command line."""
    try:
        return any(part.endswith('framescout_engine.py') for part in psutil.Process(pid).cmdline())
    except psutil.Error:
        return False


def run_state():
    """Return (active, status) of the search in the results folder, whichever tab or session started it."""
    status = read_status(STATUS)
    return run_active(status, lock_held(LOCK), engine_alive), status


def start_run(cmd, analyze_only=False):
    """Start the engine with cmd unless a search is running; return None, or a note for the user: why
    it was not started, or that the log of the previous run could not be kept.

    The app holds the engine's run lock while it starts it, so two tabs or sessions cannot
    start at the same time; the status "starting" shows the run until the engine takes the
    lock over. analyze_only: cmd is an analysis without a search, which its status
    says from "starting" on. The log of the run before is kept as PREVIOUS_LOG; if it cannot
    be renamed, the run starts anyway and overwrites it.
    """
    RESULTS.mkdir(parents=True, exist_ok=True)
    lock = RunLock(LOCK)
    # with a timeout: every open tab checks the lock for a moment every two seconds
    if not lock.acquire(timeout=1):
        return 'A search is already running, or the storage is being cleaned up.'
    try:
        current = read_status(STATUS)
        if run_active(current, False, engine_alive):
            return 'Another search is being started.'
        not_kept = keep_previous_log(LOG, PREVIOUS_LOG)
        with LOG.open('w', encoding='utf-8', buffering=1) as log_handle:
            proc = subprocess.Popen(cmd, cwd=str(BASE), env=cache_env(), stdout=log_handle, stderr=subprocess.STDOUT)
        st.session_state.process = proc
        if not StatusReporter(STATUS, proc.pid, analyze_only=analyze_only).update('starting'):
            # without "starting", other tabs would see no run until the engine takes the
            # lock and could start a second one
            end_processes([proc.pid])
            proc.poll()
            return (f'The search was not started: {STATUS} cannot be written (it may be open in another '
                    'program). Try again in a moment.')
        if not_kept:
            return (f'The log of the previous run could not be kept as {PREVIOUS_LOG.name} ({not_kept}), so the new '
                    f'run overwrote {LOG.name}.')
        return None
    finally:
        lock.release()


def stop_run():
    """End the running engine, also one started in another tab or before a reload.

    Returns None, or a note for the user.
    """
    # read again: the page may have been drawn before the engine replaced the app's
    # "starting" status with its own
    status = read_status(STATUS)
    pids = []
    proc = st.session_state.get('process')
    if proc is not None and proc.poll() is None:
        pids.append(proc.pid)
    if status and isinstance(status.get('pid'), int) and engine_alive(status['pid']):
        pids.append(status['pid'])
    ended = end_processes(pids)
    if proc is not None:
        proc.poll()
    if not ended:
        return 'No running search process was found; it may have just ended.'
    # the stopped engine cannot write its final status; mark it under the lock, which
    # Windows may release a moment after the process has ended
    lock = RunLock(LOCK)
    if not lock.acquire(timeout=10):
        return ('The search was stopped, but its lock was not released yet, so it is not marked as stopped; '
                'the page may show it as ended without finishing.')
    try:
        current = read_status(STATUS)
        # only the status of a stopped process: another start may have replaced it meanwhile
        if current and current.get('pid') in ended and current.get('phase') not in FINAL_PHASES:
            if not write_status(STATUS, stopped_status(current), attempts=20):
                return ('The search was stopped, but the status file could not be updated, so the page may show '
                        'it as ended without finishing.')
    finally:
        lock.release()
    return None


def end_processes(pids):
    """Terminate the processes pids with their child processes, kill what is left after 5 s.

    Returns the set of process ids that were found (and ended).
    """
    targets = {}
    for pid in pids:
        try:
            # with child processes: on Windows the venv's python.exe starts the interpreter as one
            process = psutil.Process(pid)
            for x in [process, *process.children(recursive=True)]:
                targets[x.pid] = x
        except psutil.Error:
            pass
    for x in targets.values():
        try:
            x.terminate()
        except psutil.Error:
            pass
    _, remaining = psutil.wait_procs(list(targets.values()), timeout=5)
    for x in remaining:
        try:
            x.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(remaining, timeout=5)
    return set(targets)


def cache_env():
    # a cache variable the user set is kept, as for a manual engine run (engine_cache_env
    # is this copy plus default_cache_env); the project's own cache folders default_cache_env
    # set are created up front, a folder the user named is left to the libraries
    env = os.environ.copy()
    paths = cache_paths(BASE)
    for name in default_cache_env(env, BASE):
        paths[name].mkdir(parents=True, exist_ok=True)
    temp = BASE/'.tmp'
    temp.mkdir(parents=True, exist_ok=True)
    env['TMP'] = env['TEMP'] = str(temp)
    # run.log is written and read as UTF-8; without this the engine writes the ANSI code
    # page of Windows, which garbles e.g. "·" or "ä" in the log
    env['PYTHONIOENCODING'] = 'utf-8'
    return env


@st.cache_data(show_spinner=False, max_entries=2)
def cached_analyzed_photos(cache_key, signature, scan_key, _scan):
    """quick_scope of the photo scan _scan: (photos analyzed, not analyzed, partners searched
    through another file of their shot), counted again only when the cache file (cache_key:
    file_key, or None without one), the settings or the photo count (scan_key)
    change.

    The quick search is counted as the engine counts it, with the RAW files analyzed in place
    of their partner; its first and last count together are the photos a search or an
    analysis need not analyze. The modification times and sizes are the scan's,
    so a photo edited after the count counts as analyzed until "Recount", as an added
    photo is missing until then.
    """
    done = (analyzed_paths(cache_key[0], signature, [*_scan.paths, *_scan.raw_pairs], _scan.stats)
            if cache_key else set())
    return quick_scope(_scan, done)


@st.cache_data(show_spinner=False, max_entries=4, ttl=LOW_SPACE_TTL)
def low_space_warning(photos, top, profile_count, model, person_detection, analyzed=0, analysis=False):
    """Return a warning if a search with these settings may leave little free disk space, else None.

    Counts cache rows for the photos not analyzed yet (analyzed: those with cache rows of
    these settings) and thumbnails in results/, and the downloads of a model or detector
    weights not in the cache folders the engine uses yet (engine_cache_env: .cache/ or a
    folder of the user's cache variables), on the drives they are on (app_search_needs).
    A download folder whose drive does not answer within SPACE_CHECK_TIMEOUT is left out; a
    results drive that does not answer holds the check up until the system gives up on it
    (low_space). An estimate: a warning, never a block; a check that fails (OSError,
    ValueError) gives none.
    analysis: the warning of "Analyze photos now", which writes no gallery
    thumbnails (profile_count 0).
    """
    try:
        low = low_space(app_search_needs(BASE, RESULTS, os.environ, photos, top, profile_count, MODELS[model],
                                         person_detection, analyzed))
    except (OSError, ValueError):
        return None
    if not low:
        return None
    run = 'analysis' if analysis else 'search'
    return (f'Little free disk space. This {run} writes about this much on the drive of\n\n'
            + '\n'.join(f'- {plain(line)}' for line in low_space_lines(low))
            + '\n\nIt stores the analyses of new photos in the feature cache'
            + ('' if analysis else ' and the gallery thumbnails') + ', and '
            f'downloads a search model or the person detector the first time it is used. A full disk can make the '
            f'{run} fail or leave a model download or the cache incomplete. Free some disk space'
            + ('' if analysis else ' or lower "' + AI_LABELS['top'] + '"') + f'. You can still start the {run}.')


@st.fragment(run_every='2s')
def show_state_line(active, photos):
    """The one-line run state next to the title, on every tab, read again every 2 s.

    active: the page run's; photos: the photos counted in the listed folders (None without an
    existing one), as the page run counted them. When a run starts or ends, the whole page
    runs again, as in show_status, so the line never says idle while the tabs show a run or
    the other way round.
    """
    # the state of this page run, read once at its top; fragment-only reruns read it again
    fresh = st.session_state.pop('state_line_state', None)
    now_active, status = fresh if fresh else run_state()
    if now_active != active:
        st.rerun()  # a search started or ended, also in another tab: update the whole page
    st.caption(plain(state_line(now_active, status, photos, cleanup=now_active and cleanup_running(RESULTS))))


@st.fragment(run_every='2s')
def show_status(active):
    """The run status, its progress and the live log, read again every 2 s; active: the page run's."""
    # the state of this page run, read once at its top; fragment-only reruns read it again
    fresh = st.session_state.pop('page_run_state', None)
    now_active, status = fresh if fresh else run_state()
    if now_active != active:
        st.rerun()  # a search started or ended, also in another tab: update the whole page
    if now_active and cleanup_running(RESULTS):
        # "Clean up storage" of another tab holds the run lock, no search runs
        st.info('The storage is being cleaned up or the cache checked in another tab or window. You can start '
                'a search again when it is done.')
    elif now_active:
        # an analysis without a search is named as such: it writes no results
        what = 'analysis' if analysis_only(status) else 'search'
        st.info(f'{what.capitalize()} running. You can reload this page or close the tab: the {what} continues '
                'and is shown again when you come back. Photos that are already analyzed are kept in the cache.'
                + (' The results below stay as they are.' if what == 'analysis' else ''))
    elif status:
        phase = status.get('phase')
        message = status.get('message')
        name = run_name(status)  # "search run" or "analysis"
        if phase == 'finished':
            finished_at = str(status.get('updated', '')).replace('T', ' ')[:19]
            st.success(f'The last {name} finished successfully ({finished_at}).'
                       + (' ' + analysis_result_text(status) if analysis_only(status) else ''))
            if message:  # e.g. photos the cache could not be read for
                st.warning(plain(message))
        elif phase == 'interrupted':
            st.warning(f"The last {name} was interrupted{': ' + message if message else '.'} "
                       'Photos analyzed so far are in the cache; start again to resume.')
        elif phase in FINAL_PHASES:
            st.warning(f"The last {name} failed (exit code {status.get('exit_code')})"
                       f"{': ' + message if message else ''}. See the log for details.")
        else:
            st.warning(f"The last {name} ended during the phase \"{PHASE_LABELS.get(phase, phase)}\" "
                       'without finishing (stopped or crashed). Photos analyzed so far are in the cache; '
                       'see the log for details.')
    if status and status.get('phase') != 'finished':
        # the phase and its progress: analysis, scoring and gallery export
        fraction = status_fraction(status)
        text = status_text(status)
        if fraction is None:
            st.caption(text + (' …' if now_active else ''))
        else:
            st.progress(fraction, text=text)
    if LOG.exists():
        lines = LOG.read_text(encoding='utf-8', errors='replace').splitlines()
        with st.expander('Live log', expanded=now_active):
            st.code('\n'.join(lines[-35:]) or 'No output yet', language='text')
    if PREVIOUS_LOG.exists():
        # the run before the last one, e.g. a failure followed by a quick second try
        lines = PREVIOUS_LOG.read_text(encoding='utf-8', errors='replace').splitlines()
        with st.expander('Log of the run before'):
            st.caption(f'The end of {PREVIOUS_LOG.name} in the FrameScout folder; the file has the whole log.')
            st.code('\n'.join(lines[-35:]) or 'No output', language='text')
