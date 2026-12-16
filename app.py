"""FrameScout: local Streamlit user interface for framescout_engine.py.

This file is the page Streamlit runs: its five tabs, the photo source tab, the search tab and the
results tab.
The other areas are modules of the package framescout_ui.
"""
import sys
import time
from pathlib import Path

import streamlit as st

from framescout_core.app_state import (APP_TABS, PAGE_STYLE, RESULTS_TAB, STATE_LINE_KEY, TOOLTIP_SCRIPT,
                                       button_blocked_text, results_running_text, start_blocked_text, start_needs,
                                       start_needs_line)
from framescout_core.cleanup import cleanup_running, count_text
from framescout_core.models import MODELS
from framescout_core.paths import EXAMPLE_PROFILES_FILE
from framescout_core.photos import broad_folders, distinct_folders, join_scans, remembered_scans, skipped_lines
from framescout_core.profiles import create_from_example, read_profiles_versioned
from framescout_core.quick import QUICK_DIR, QUICK_QUERY_MAX
from framescout_core.results import RESULTS_FILE
from framescout_core.run_status import start_summary
from framescout_core.settings import AI_SETTINGS, engine_command
from framescout_core.signature import CACHE_FILE
from framescout_ui.cleanup import cleanup_signature, show_cache_check, show_cleanup
from framescout_ui.common import (BASE, EXAMPLE_PROFILES, PROFILES, QUICK_JSON, RESULTS, convert_user_files, decoders,
                                  file_key, keep_value, open_results_folder, plain, restore_value, supported)
from framescout_ui.profiles import show_profiles
from framescout_ui.results import load_results, show_results
from framescout_ui.review import close_review
from framescout_ui.run import (cached_analyzed_photos, low_space_warning, run_state, show_state_line, show_status,
                               start_run, stop_run)
from framescout_ui.settings import setting_key, show_ai_settings, sync_settings

# the readable formats, in every page run: clearing the cache of decoders() refreshes them
DECODERS = decoders()
SUPPORTED = supported()

st.set_page_config(page_title='FrameScout', page_icon='🔎', layout='wide')
# the whole window width for the result cards, which have a fixed width and fill the rows;
# a width limit for the other tabs
st.markdown(PAGE_STYLE, unsafe_allow_html=True)

# the title at its own width and the state line in the rest of the row, or below the title
# when the rest is narrower than STATE_LINE_MIN_WIDTH (PAGE_STYLE)
header = st.container(horizontal=True, vertical_alignment='bottom', gap='medium')
header.title('🔎 FrameScout', width='content')
# the run state on every tab, filled once the photos are counted (below)
state_area = header.container(key=STATE_LINE_KEY)
st.caption('Local AI search in large photo collections · your images stay on your computer')

# "Find similar" clicked on a result card: its fragment asked this page run to start it.
# Taken at once, so a page run that stops early (e.g. at an unreadable profiles.json) drops it
# instead of leaving it for a later run to start unexpectedly; handled under "Start search"
find_similar_request = st.session_state.pop('find_similar', None)

convert_user_files()
try:
    create_from_example(PROFILES, EXAMPLE_PROFILES)  # first start only; never overwrites
except OSError as exc:  # e.g. a read-only project folder
    st.error(f'Could not create profiles.json from {EXAMPLE_PROFILES_FILE}: {exc}. '
             'Check that the project folder is writable.')
    st.stop()
try:
    profiles, profiles_version = read_profiles_versioned(PROFILES)
except (OSError, ValueError) as exc:
    # never save over a file the app cannot read
    st.error('profiles.json cannot be read, so FrameScout does not change it. Fix it in a text '
             f'editor, or restore the backup profiles.json.bak if there is one.\n\nDetails: {exc}')
    st.stop()
# the version of profiles.json that the profile forms of the last complete page showed.
# A form submit reruns the page and reads the file again; store() saves only if the file is
# still at this version, so an edit based on what the page showed never overwrites a change
# made in another tab or session or by hand. Updated after the forms are shown (below), so
# a run interrupted before them keeps the older version: a save is then refused, not lost;
# and by this session's own successful save (store), so that it never refuses the next one.
profiles_shown = st.session_state.get('profiles_shown', profiles_version)

# whether a search runs, also after a reload or in another tab
active, run_status = run_state()
st.session_state.page_run_state = (active, run_status)
st.session_state.state_line_state = (active, run_status)  # for the state line next to the title

# the settings of the widgets, synchronized with settings.json
settings, seen, shown, settings_taken_over = sync_settings()
# the ones a search uses block its start below; the export separator does not
search_settings_taken_over = [name for name in settings_taken_over if name == 'photo_folders' or name in AI_SETTINGS]
# the folders as the image count, the Start check and the engine use them, with ~ expanded
photo_folders = [Path(folder).expanduser() for folder in settings['photo_folders']]
# a folder listed twice or inside another listed folder is searched once
search_folders, dropped_folders = distinct_folders([folder.resolve() for folder in photo_folders])
# five tabs; start, analysis, progress and Stop in "Search", the results on their own,
# storage maintenance with the settings
p_tab, f_tab, settings_tab, search_tab, results_tab = st.tabs(list(APP_TABS))

with p_tab:
    show_profiles(profiles, profiles_version, profiles_shown, active)

with f_tab:
    st.subheader('Photo collection')
    st.text_area('Local photo folders (one per line, including subfolders)', key=setting_key('photo_folders'),
                 disabled=active, help='One search covers all listed folders, e.g. event folders on several '
                                       'drives. A folder inside another listed folder is searched as part of it.')
    # per listed folder: its photo count, or why it is not searched on its own. The
    # folders are scanned together, as the engine scans them, so the numbers match its
    # log; a photo reached through a link into another listed folder counts once, for the
    # folder it is really in. The count is remembered for this browser session and
    # repeated only when the existing folders, the readable formats or the output folder
    # change, or on "Recount": not on every widget click, which would walk the whole
    # photo tree each time. Whether a folder exists is checked on every page run.
    existing = [folder for folder in search_folders if folder.is_dir()]
    missing_folders = [folder for folder in search_folders if folder not in existing]
    scans, counted_at = remembered_scans(st.session_state.setdefault('photo_count', {}), existing, SUPPORTED,
                                         RESULTS, recount=st.session_state.pop('recount_photos', False))
    folder_scans = list(zip(existing, scans))
    photo_scan = join_scans(scans)
    # the photos counted in the existing folders, None without one: the state line and Start's needs
    photo_count = len(photo_scan.paths) if folder_scans else None
    if len(search_folders) == 1 and folder_scans:
        st.success(f'{len(photo_scan.paths):,} supported image files found.')
    elif folder_scans:
        st.success(f'{len(photo_scan.paths):,} supported image files found in {len(folder_scans)} folders.')
        for folder, scan in folder_scans:
            st.caption(plain(f"{folder}: {count_text(len(scan.paths), 'supported image file', 'supported image files')}"))
    if folder_scans:
        c1, c2 = st.columns([3, 1])
        c1.caption(f"Counted at {time.strftime('%H:%M:%S', time.localtime(counted_at))}. Photos added or removed "
                   'since are counted after "Recount"; a search always reads the folders again.')
        c2.button('Recount', key='recount_button', on_click=st.session_state.__setitem__,
                  args=('recount_photos', True), help='Count the photos in the listed folders again.')
    for _, note in dropped_folders:  # listed twice or inside another listed folder
        st.caption(plain(note))
    if not photo_folders:
        st.warning('Enter a photo folder.')
    elif len(search_folders) == 1 and missing_folders:
        st.warning('The folder does not exist yet. Create it or choose an existing image folder.')
    else:
        for folder in missing_folders:
            st.warning(plain(f'{folder} does not exist (e.g. a disconnected drive); the search leaves it out.'))
    # a missing decoder is named only if the folders have files of it
    for line in skipped_lines(photo_scan, DECODERS):
        st.caption(line)
    st.caption('Supports JPG, PNG, WebP, BMP, TIFF, AVIF, HEIC/HEIF and camera RAW (DNG, CR2, CR3, NEF, ARW, ORF, '
               'RW2, RAF, PEF, SRW; a RAW file next to a JPEG or HEIC of the same name is skipped). '
               'FrameScout searches local files and does not download images from online services.')

with state_area:
    show_state_line(active, photo_count)

with settings_tab:
    model_missing = show_ai_settings(settings, seen, shown, active, photo_count)
    # storage maintenance is rarely used and neither search nor results; disabled during a run
    st.divider()
    st.subheader('Storage')
    with st.expander('Clean up storage'):
        show_cleanup(settings, active)
        st.divider()
        show_cache_check(active)

with search_tab:
    st.subheader('Start search')
    # what a search needs, with what is missing and the tab to fix it in. At least one
    # listed folder must exist (as sorted out in the Photo source tab, without asking the file
    # system again); the engine leaves out the others with a note. A search
    # model without its package would only fail in the engine; how to install it is
    # shown in the tab "Settings", which the blocked line names
    needs = start_needs(len(profiles), photo_count, bool(photo_folders), MODELS[settings['model']].label,
                        model_missing)
    cleaning = active and cleanup_running(RESULTS)  # a cleanup holding the run lock is no search
    start_blocked = start_blocked_text(needs, active, cleaning)
    c1,c2 = st.columns([1,1])
    with c1:
        start = st.button('▶ Start search', type='primary', width='stretch', disabled=bool(start_blocked))
    with c2:
        # a cleanup holding the run lock is no search to stop
        stop = st.button('■ Stop search', disabled=not active or cleaning, width='stretch',
                         help='Stops the running search, also an analysis started with "Analyze photos now" or a '
                              'quick search. Photos analyzed so far are kept in the cache.')
    st.caption(plain(start_needs_line(needs)))
    if start_blocked and active:
        st.caption(plain(start_blocked))  # show_status below shows what runs
    elif start_blocked:
        st.warning(plain(start_blocked))
    # a listed folder that is a whole drive or the home folder: a search or an analysis there
    # also analyzes program icons, browser caches and screenshots, so its start asks once
    # per browser session and set of these folders (ask_broad), whatever other folders are listed. The quick search and "Find similar"
    # analyze nothing and never ask
    broad = broad_folders(existing, Path.home().resolve())
    broad_key = tuple(map(str, broad))

    def start_engine(notice='run_notice', **search):
        """Start the engine with the current settings: search is profiles=..., quick_query=..., like=...
        or analyze_only=True.

        notice: the session key of the note shown where the click was, if the start failed. A
        search with profiles or an analysis of broad folders not confirmed yet asks first.
        """
        what = 'analysis' if search.get('analyze_only') else 'search'
        if search_settings_taken_over:
            # the page showed other values until this click: never start with settings the
            # user has not seen
            st.session_state[notice] = (f'The {what} was not started: another tab or window changed these settings '
                                        'meanwhile: ' + ', '.join(search_settings_taken_over) + '. Check the settings '
                                        'shown now and start again.')
            st.rerun()
        if broad and (search.get('profiles') or search.get('analyze_only')) and \
                st.session_state.get('broad_confirmed') != broad_key:
            st.session_state.broad_ask = what
            st.rerun()
        cmd = engine_command(sys.executable, BASE / 'framescout_engine.py', search_folders, RESULTS, settings,
                             st.session_state[setting_key('device')], **search)
        st.session_state.pop('cleanup_scan', None)  # the search changes what a cleanup finds
        st.session_state.pop('cache_check', None)  # and the cache a check looked at
        try:
            problem = start_run(cmd, analyze_only=bool(search.get('analyze_only')))
        except Exception as exc:
            problem = f'Start failed: {exc}'
        # kept for the next page run: the state may have changed, which reruns the page
        st.session_state[notice] = problem
        st.rerun()
    # the search or analysis whose start a click on its question confirmed in the last page run
    confirmed_start = st.session_state.pop('broad_start', None)

    def confirm_broad(kind, key):
        """The click on "Yes" of ask_broad: start the search or analysis of kind once the page runs again."""
        st.session_state.broad_confirmed = key
        st.session_state.broad_start = kind
        st.session_state.pop('broad_ask', None)

    def ask_broad(kind, blocked):
        """The question of start_engine about broad folders under the button of kind ('search' or 'analysis')."""
        if st.session_state.get('broad_ask') != kind:
            return
        if active or not broad:  # a run started meanwhile, or the folders changed
            st.session_state.pop('broad_ask')
            return
        st.warning(plain(', '.join(broad_key) + (' is a whole drive or your home folder' if len(broad) == 1 else
                                                 ' are whole drives or your home folder') +
                         f'. The {kind} also analyzes program icons, browser caches and screenshots there, can take '
                         'hours and makes the feature cache gigabytes larger. A subfolder such as your pictures '
                         f'folder is usually enough. Start the {kind} anyway?'))
        c1, c2 = st.columns(2)
        c1.button(f'Yes, start the {kind}', type='primary', key=f'broad_yes_{kind}', disabled=bool(blocked),
                  on_click=confirm_broad, args=(kind, broad_key))
        c2.button('Cancel', key=f'broad_cancel_{kind}', on_click=st.session_state.pop, args=('broad_ask', None))
    if start or confirmed_start == 'search':
        start_engine(profiles=PROFILES)
    ask_broad('search', start_blocked)
    if find_similar_request:
        # the card's button may have been drawn before a search started (its fragment reruns
        # alone): never dropped without a word. Its notes are shown in the tab
        # "Results", where the click was
        if active:
            st.session_state.like_notice = ('"Find similar" was not started: a search is running already. Try again '
                                            'when it has finished.')
        else:
            start_engine(notice='like_notice', like=find_similar_request[0], like_part=find_similar_request[1])
    if stop:
        try:
            st.session_state.run_notice = stop_run()
        except Exception as exc:
            st.session_state.run_notice = f'Stop failed: {exc}'
        st.rerun()
    if st.session_state.get('run_notice'):
        st.warning(st.session_state.pop('run_notice'))
    quick_counts = None  # quick_scope: (analyzed, not analyzed, partners) of a quick search, as the engine counts
    analysis_text = None  # what "Analyze photos now" would do
    analysis_space = None  # and its low disk space warning
    if folder_scans and not active:
        try:
            cache_key = file_key(RESULTS / CACHE_FILE)
        except OSError:  # no cache yet
            cache_key = None
        # photos analyzed with these settings need no new cache rows, so a large, analyzed
        # collection does not keep the warning for good
        quick_counts = cached_analyzed_photos(cache_key, cleanup_signature(settings),
                                              (tuple(map(str, existing)), counted_at), photo_scan)
        # a JPEG/HEIC searched through another file of its shot (its RAW file or another
        # partner) never gets a row of its own, however often it is analyzed: done for a search
        # and an analysis, as for the quick search
        analyzed = quick_counts[0] + quick_counts[2]
        # what the search and the analysis will do
        st.info(start_summary(len(photo_scan.paths), analyzed))
        analysis_text = start_summary(len(photo_scan.paths), analyzed, analysis=True)
        space_warning = low_space_warning(len(photo_scan.paths), settings['top'], len(profiles), settings['model'],
                                          settings['person_detection'], analyzed)
        if space_warning:
            st.warning(space_warning)
        # the analysis writes the cache rows without gallery thumbnails (no profile): its own
        # warning, next to its button
        analysis_space = low_space_warning(len(photo_scan.paths), settings['top'], 0, settings['model'],
                                           settings['person_detection'], analyzed, analysis=True)
    # the analysis of a search without the search, e.g. overnight before the profiles
    # are written; it runs like a search (run lock, status, stop button, low priority). Next
    # to Start, so that start, progress and Stop are in one place
    st.subheader('Analyze ahead')
    # one short sentence, the rest behind the help icon
    st.caption('Analyzes the photos now, e.g. overnight, so that a later search only has to rank them.',
               help='Analyzing the photos is the slow part of a first search. "Analyze photos now" analyzes the '
                    'photos of the listed folders with the current AI settings and keeps the analyses in the cache, '
                    'without searching: no search profile is needed, and the results of the last search stay as '
                    'they are. A later search with the same search model and person detection settings only ranks '
                    'these photos, and the quick search can search them; after a change of these settings, the '
                    'photos are analyzed again. Its progress is shown below and "■ Stop search" stops it; "Keep the '
                    'PC responsive" applies to it as to a search.')
    st.caption(f"Current settings: search model {MODELS[settings['model']].label} · person detection "
               f"{'on' if settings['person_detection'] else 'off'}.")
    if st.session_state.get('analyze_notice'):
        st.warning(st.session_state.pop('analyze_notice'))
    # not gated on the photo count: it is the one remembered for the browser session,
    # while the engine reads the folders again, e.g. for photos added since. Its
    # needs are Start's without a profile, and it says which one is missing
    analyze_blocked = button_blocked_text('Analyze photos now', needs, active, cleaning)
    analyze_now = st.button('Analyze photos now', disabled=bool(analyze_blocked))
    if analyze_blocked:
        st.caption(plain(analyze_blocked))
    if analysis_text:  # also while blocked, e.g. by the search model
        st.info(analysis_text)
    if analysis_space and not active:
        st.warning(analysis_space)
    if analyze_now or confirmed_start == 'analysis':
        start_engine(notice='analyze_notice', analyze_only=True)
    ask_broad('analysis', analyze_blocked)
    show_status(active)
    st.divider()
    # one search text over the photos already analyzed, without a profile and without
    # analyzing; its result goes to results/quick/, the profiles' results and marks stay
    st.subheader('Quick search')
    st.caption('Try a search text without a search profile, over the photos already analyzed: fast, nothing new '
               'is analyzed.',
               help='Only the photos already analyzed with the current AI settings are searched. Its result '
                    f'replaces the previous quick search (folder {QUICK_DIR} in the results folder); the results '
                    'and marks of your search profiles stay as they are. Search texts are in English. Its result '
                    f'appears in the tab "{RESULTS_TAB}", as an entry next to your search profiles; "Find similar" '
                    'on a result card searches the same way by the image similarity with that photo, and its '
                    'result appears there too.')
    # the text stays in the field; Streamlit empties it in the run after the click, in
    # which the field is disabled while the search runs. Only then: a value put into the key
    # resets the field in the browser, which would drop a text typed but not searched for yet
    if active:
        restore_value('quick_query')
    # its needs are Start's without a profile; that nothing is analyzed yet is said by
    # its scope line below
    quick_blocked = button_blocked_text('Quick search', needs, active, cleaning)
    with st.form('quick_search', border=False):
        c1, c2 = st.columns([4, 1], vertical_alignment='bottom')
        c1.text_input('Search text (in English)', key='quick_query', max_chars=QUICK_QUERY_MAX, disabled=active,
                      placeholder='e.g. a red car in the snow')
        quick_start = c2.form_submit_button('Quick search', width='stretch', on_click=keep_value,
                                            args=('quick_query',),
                                            disabled=bool(quick_blocked) or
                                            (quick_counts is not None and not (quick_counts[0] or quick_counts[2])))
    if quick_blocked:
        st.caption(plain(quick_blocked))
    if quick_counts is not None:  # also while blocked, e.g. by the search model
        # a partner searched through another file of its shot counts as searched
        quick_searched = quick_counts[0] + quick_counts[2]
        if not photo_scan.paths:
            st.caption('No supported photos found in these folders: there is nothing to search.')
        elif quick_searched:
            st.caption(f'Searches {quick_searched:,} of {len(photo_scan.paths):,} photos: those analyzed with these '
                       'AI settings.')
        else:
            st.caption('No photo here is analyzed with these AI settings yet, so a quick search finds nothing. '
                       'Start a search with your profiles first: it analyzes them.')
    if quick_start:
        query = ' '.join(str(st.session_state.get('quick_query') or '').split())
        if query:
            start_engine(quick_query=query)
        else:
            st.warning('Type a search text first.')

with results_tab:
    # the results on their own, without the start and status area; while a run is
    # active, e.g. one "Find similar" started here, the tab says so
    running_note = results_running_text(active, run_status, cleaning)
    if running_note:
        st.info(running_note)
    if st.session_state.get('like_notice'):
        st.warning(st.session_state.pop('like_notice'))  # a "Find similar" that could not start
    st.subheader('Results')
    # the galleries of the last complete search, as the engine wrote them, and the last
    # quick search or "Find similar" as an entry of the same selector
    last_results, results_error = load_results()
    if results_error:
        st.warning(f'{RESULTS_FILE} cannot be read, so the results of the last search are not shown here. Starting '
                   f'the search again writes it anew.\n\nDetails: {plain(str(results_error))}')
    quick_results, quick_error = load_results(QUICK_JSON)
    if quick_error:
        st.warning(f'The result file of the last quick search ({QUICK_DIR}/{RESULTS_FILE}) cannot be read, so its '
                   f'results are not shown here. The next quick search writes it anew.\n\n'
                   f'Details: {plain(str(quick_error))}')
    if last_results or quick_results:
        # a copy target must not be in a photo folder of this search or of the next one
        show_results(last_results, quick_results,
                     [*(last_results['photo_folders'] if last_results else []), *map(str, photo_folders)],
                     search_folders, settings['model'], active or not folder_scans)
    else:
        close_review()  # no list to review: its state must not open the dialog over a later one
    if not last_results:
        if RESULTS.is_dir() and (old_pages := sorted(RESULTS.glob('*.html'))):
            # galleries of a search before results.json: listed by file name, since the
            # current profile list may no longer match them
            st.caption('These galleries come from a search by an earlier FrameScout version. Start the search again '
                       'to see its results here.')
            for page in old_pages:
                st.download_button(f'Download {page.name}', page.read_bytes(), file_name=page.name, mime='text/html',
                                   key=f'dl_{page.name}')
                st.caption(f'Open the local gallery: {plain(str(page))}')
            st.button('Open results folder', on_click=open_results_folder)
            if st.session_state.get('gallery_notice'):
                st.warning(plain(st.session_state.pop('gallery_notice')))  # paths: no Markdown
        else:
            st.caption('After the first search with your search profiles, its results appear here'
                       + (' too.' if quick_results else '.'))
    st.caption('The HTML galleries in the results folder link to the local thumbnails and original photos; keep '
               'the results folder together for the complete gallery.')

# the script that hides tooltips left open (TOOLTIP_SCRIPT); last on the page, so the space of
# its element is below everything else
st.html(TOOLTIP_SCRIPT, unsafe_allow_javascript=True)
