# FrameScout – Feature ideas

Raw feature ideas from the weekly brainstorming run. They are **not** planned work:
an idea becomes work only when the user moves it into `docs/BACKLOG.md` (group F, with an ID)
and `docs/ROADMAP.md`, which `/triage` does together with the user. Each run appends a dated
section; earlier sections are edited only by `/triage`, which adds one line under an
idea's heading: `Disposition: take over → F<n> | discarded: <reason> | parked: <reason>
(<date>)`. An idea without that line has not been triaged yet. A taken-over or discarded
idea is cut to its heading and that line (its text lives in the backlog item; git history
keeps the original); a parked idea keeps its full text.
"Hold point" refers to the hold points in `CLAUDE.md` → "PR workflow".

## 2026-10-27

Checked against `ROADMAP.md`, `BACKLOG.md` and `docs/BACKLOG-DONE.md` (keywords:
negative, duplicate, burst, EXIF, date, re-rank, CSV, integrity, disk space, priority,
exclude, threshold). Closest existing items are named where they touch an idea.

### 1. "Not this" search texts per profile
Disposition: take over → F6; tag decision (2026-11-02)

### 2. Group near-duplicate and burst shots in the results
Disposition: take over → F7; tag decision (2026-11-02)

### 3. Skip loading the person detector when nothing needs analysis
Disposition: take over → F2; roadmap P12 (A) (2026-11-02)

### 4. Exclude subfolders and filter by date
Disposition: take over → F8; tag decision (2026-11-02)

### 5. Export a result list (CSV / file list)
Disposition: take over → F5; roadmap P13 (2026-11-02)

### 6. Backup of `marks.json` and a cache health check
Disposition: take over → F1; roadmap P11 (2026-11-02)

### 7. "Run in the background" (lower priority) option
Disposition: take over → F4; roadmap P12 (C) (2026-11-02)

### 8. Free disk space check before installing and searching
Disposition: take over → F3; roadmap P12 (B) (2026-11-02)

## 2026-11-02

Checked against `ROADMAP.md`, `BACKLOG.md`, `docs/BACKLOG-DONE.md` and the 2026-10-27
ideas (keywords: ad-hoc, quick search, similar, estimate, remaining time, history,
previous run, import, export, share, self-test, repair, verify, undo, manifest). Closest
existing items are named where they touch an idea.

### 1. Quick search over the analyzed photos, without a profile
Disposition: take over → F10; tag decision (2026-11-03)

### 2. "Find similar" from a result card
Disposition: take over → F11; tag decision (2026-11-03)

### 3. Remaining-time estimate and a pre-start summary
Disposition: take over → F12; roadmap P15 (A) (2026-11-03)

### 4. Keep the previous search results
Disposition: take over → F13; tag decision (2026-11-03)

### 5. Export and import a search profile as one file
Disposition: take over → F14; tag decision (2026-11-03)

### 6. "Check installation" self-test
Disposition: take over → F15; roadmap P15 (B) (2026-11-03)

### 7. A copy log and "Undo last copy" for copied matches
Disposition: parked: the app would delete files outside `results/` for the first time, a basic decision first (2026-11-03)
- **Problem:** "Copy marked matches" (A17) copies photos into a target folder that may
  already hold the user's own files. Copying into the wrong folder, or with the wrong
  marks, leaves a mix that is hard to clean up by hand.
- **Solution sketch:** `copy_photos` records every file it actually created (not the
  "already there" ones) with size and hash in `results/copies.json` (one entry per copy
  action, last few kept). "Undo last copy" deletes only files listed there that still have
  the recorded size and hash, never anything else, and reports files it left because they
  changed. Add `copies.json` to `NEVER_DELETED`.
- **Affected:** `framescout_core` (copying module, tested with `tmp_path`), `app.py`
  (results view), user guide "Marking and copying matches", `docs/ARCHITECTURE.md`
  (marks and copying, storage cleanup).
- **Effort:** S–M.
- **Risks:** deleting files is the riskiest action the app could take; the hash check and
  a confirmation dialog are mandatory, and copies into a folder that is also a photo
  source must be handled (the undo removes only the copies, never originals).
- **Hold point:** UX decision (whether the app should ever delete files outside
  `results/`; it does not today).

## 2026-11-09

Checked against `ROADMAP.md`, `BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier ideas
(keywords: breakdown, per text, analyze only, prepare, review, keyboard, full size,
unreviewed, OneDrive, cloud, placeholder, offline, port, 8501, instance, shortcut,
desktop, Start menu). Closest existing items are named where they touch an idea.

### 1. Show which search text matched a result
Disposition: take over → F17; roadmap P25 (B) (2026-11-12)

### 2. Analyze photos ahead of time, without a search
Disposition: take over → F18; roadmap P26 (2026-11-12)

### 3. One-photo review mode with a large preview
Disposition: take over → F19; tag decision, after F24 (2026-11-12)

### 4. Review progress per profile and "jump to the first unmarked photo"
Disposition: take over → F20; roadmap P25 (A) (2026-11-12)

### 5. Warn about cloud-only photos before a search
Disposition: discarded: was F21, closed in the triage; default open, needs real OneDrive (2026-11-16)

### 6. Start: handle a busy port and an already running app
Disposition: take over → F22; roadmap P27 (2026-11-12)

### 7. Optional desktop and Start menu shortcut, removed by the uninstaller
Disposition: discarded: was F23, closed in the triage; first file outside the project folder (2026-11-16)

## 2026-11-12

Single idea added by hand (no brainstorming run); not checked against the earlier ideas.

### 1. UI/UX overall review
Disposition: take over → F24; roadmap P28 (2026-11-12)

## 2026-11-14

Single idea added by hand (no brainstorming run); not checked against the earlier ideas.

### 1. Linux support
Disposition: take over → F47 (and F48); roadmap P47 (2026-11-16)

## 2026-11-16

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: selected profiles, include, upload, example image, history, recent, moved,
relink, rename, orientation, resolution, screenshot, histogram, distribution, archive, backup,
move to another PC).

### 1. Choose which profiles a search runs
Disposition: take over → F49; tag decision (2026-11-16)

### 2. Quick search with an example image
Disposition: take over → F50; tag ready, not on the roadmap (2026-11-16)

### 3. Recent quick search texts
Disposition: take over → F51; tag ready, not on the roadmap (2026-11-16)

### 4. Reuse analyses after the photo library moved
Disposition: take over → F52; tag decision (2026-11-16)

### 5. Filter results by photo size and orientation
Disposition: parked: new cache columns and reflowing pages for a rare need (I47) (2026-11-16)
- **Problem:** large folders contain thumbnails, icons, screenshots and low-resolution web
  images that can rank high but are useless, and users looking for a cover or a print often
  want only portrait or only landscape photos. The results cannot be filtered by either.
- **Solution sketch:** store the decoded width and height (after EXIF orientation) in the
  cache row when a photo is analyzed (new nullable columns; old rows have none and pass every
  filter until they are analyzed again). The results toolbar gets "Orientation: any /
  portrait / landscape / square" and "Smallest edge at least: any / 800 / 1600 / 3000 px";
  filtering happens at display time, like "Hide photos marked as no match".
- **Affected:** `framescout_engine.py` (store dimensions), `results.json` (dimensions per
  result) or a cache lookup in the app, `framescout_ui/results.py`, user guide "Results",
  `docs/ARCHITECTURE.md` (cache, result file).
- **Effort:** M.
- **Risks:** filtered pages reflow like the A24 case; draft decoding (E2) gives the reduced
  size, so the original size must be read from the header, not the decoded image; HTML
  gallery parity (F33).
- **Hold point:** cache/result format change (added columns and fields, no invalidation).

### 6. Score distribution per profile
Disposition: take over → F53; tag decision (2026-11-16)

### 7. Archive all user data for a move or before uninstalling
Disposition: parked: overlaps I19 and F14, decide those first (2026-11-16)
- **Problem:** the uninstaller keeps user data (I19) but leaves it in the FrameScout folder.
  To move to a new PC or a fresh install, a user has to know which files matter
  (`profiles.json`, `references/`, `settings.json`, `results/marks.json`, `results/exports/`)
  and copy them by hand; F14 covers a single profile only.
- **Solution sketch:** "Save my data" in the cleanup/maintenance area writes one ZIP (standard
  library `zipfile`) with these files and a small manifest (format version, FrameScout
  version) to a folder the user chooses, never inside a photo folder and never replacing a
  file. "Restore" reads such a ZIP into an empty install only (refuses when `profiles.json`
  already has profiles), validates profiles like `load_profiles` and rejects path traversal.
  The cache and thumbnails are left out (they can be rebuilt; mention it). The uninstaller's
  final message points to "Save my data".
- **Affected:** new `framescout_core` module (tested with `tmp_path`), `framescout_ui/cleanup.py`
  or a small maintenance section, `framescout_uninstall.py` (message), user guide,
  `docs/ARCHITECTURE.md`.
- **Effort:** M.
- **Risks:** marks follow absolute photo paths (A21), so they only fit if the photos have the
  same paths on the new PC (say so); restore must never overwrite user files; overlaps with
  F14 (shared ZIP code) and A30 (backups).
- **Hold point:** product decision (scope of restore); no new dependency.

## 2026-11-17

Not from a brainstorming run: a size review after I44 (application code 13,139 lines, of
which about 7,900 executable, 2,400 docstrings; tests 15,360). I44 removed about 1,050 lines
(code and tests); the remaining size comes less from rare-case handling than from chains
of follow-up fixes, the breadth of features and the verbosity of docstrings.

### 1. Second simplification round: follow-up chains and leftovers (after I44)
Disposition: take over → F57; tag decision, assessed after F56 (2026-11-17)

### 2. Feature and style review: what FrameScout really needs
Disposition: take over → F56; tag decision, roadmap P54 (2026-11-17)

### 3. Remove the project history from the code and keep it out (rule)
Disposition: take over → F54; roadmap P53 (2026-11-17)

### 4. Test scope: only what is necessary (rule)
Disposition: take over → F55; roadmap P53 (2026-11-17)

## 2026-11-23

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: diagnostic, bug report, redact, template, generated, duplicate profile, copy
profile, small files, file size, AND, must also, new since, newly analyzed, timing, elapsed,
long path, MAX_PATH). The project is in a simplification phase (F56/F57), so the ideas are kept
small; closest existing items are named where they touch an idea.

### 1. Copy a diagnostic summary for a bug report, with personal paths removed
Disposition: take over → F67; roadmap P65 (2026-12-14)

### 2. Show the generated search texts of a profile
Disposition: take over → F58; roadmap P67 (2026-12-14)

### 3. Duplicate a profile
Disposition: take over → F59; roadmap P67 (2026-12-14)

### 4. Skip very small image files when scanning
Disposition: parked: file size is a crude stand-in for resolution and the need was not observed (I47) (2026-12-14)
- **Problem:** large folders contain icons, web thumbnails and app caches (a few KB each) that
  cost analysis time and can rank high, but are never what the user looks for. The parked idea
  "Filter results by photo size and orientation" (2026-11-16, 5) was parked because it needs new
  cache columns.
- **Solution sketch:** a setting "Skip image files smaller than: off / 20 KB / 100 KB" (default
  off). The scan compares the file size it already reads with `stat()` and leaves those files
  out, with one log line ("N small files skipped") and a count in the photo source tab. No
  decoding, no cache change, no result format change.
- **Affected:** `framescout_engine.py` / `framescout_core/photos.py` (scan filter), engine CLI
  option, `framescout_core/settings.py`, `framescout_ui/settings.py`, user guide "Photo source".
- **Effort:** S–M.
- **Risks:** file size is a crude stand-in for resolution (a small, heavily compressed photo is
  skipped; a large PNG icon is not); a skipped photo's existing marks stay but it no longer appears.
- **Hold point:** CLI option added (not breaking); arguably a search-result change, so the
  default stays off.

### 5. A "must also match" text per profile
Disposition: take over → F60; tag decision, designed together with F6 (2026-12-14)

### 6. "Only new photos" in the results
Disposition: parked: overlaps F13 (keep the previous results); decide that first (2026-12-14)
- **Problem:** users who add photos to the same folder after each event re-run the same profile
  and want to look only at the photos that were not there before; today the new ones are mixed
  into the ranking with everything they already reviewed. Marks help only once every old photo
  is marked.
- **Solution sketch:** the engine already knows which photos it analyzed in this run versus took
  from the cache. It writes that as a boolean per result in `results.json`; the results toolbar
  gets "Only new photos" (display-time filter like "Hide no match", ranks unchanged) and the
  progress caption counts them.
- **Affected:** `framescout_engine.py`, `framescout_core/results.py` (one optional field; old
  files read as "not new"), `framescout_ui/results.py`, user guide "Results",
  `docs/ARCHITECTURE.md` (result file).
- **Effort:** M.
- **Risks:** "new" means "analyzed in this run", so a cache cleanup or a model change marks every
  photo new, and a renamed photo counts as new (say so in the hint); filtered pages reflow (A24
  case); HTML gallery parity (F33); overlaps F13 (previous results).
- **Hold point:** result file format change (added field, no invalidation).

### 7. Time per phase at the end of a run
Disposition: parked: until the measurements of roadmap P10 (B) run on the home PC (2026-12-14)
- **Problem:** the measurements open in P10 (B) (E17 thread counts, E18 YOLO batches) and
  any user complaint "the search is slow" need to know where the time goes – decoding, person
  detection, embedding, scoring or gallery export – but the log shows only progress.
- **Solution sketch:** the engine sums the wall time of each phase (decode/preprocess threads,
  detection, forward passes, SQLite commits, scoring, export) with `time.perf_counter` and
  writes one line at the end of `run.log`, e.g. "Time: decode 41 s, detection 63 s, embedding
  22 s, cache 3 s, scoring 1 s, export 9 s (412 photos analyzed)". Not shown in the UI.
- **Affected:** `framescout_engine.py`, `docs/DEVELOPMENT.md` (how to read it).
- **Effort:** S.
- **Risks:** decode and detection run in threads, so phase sums can exceed the wall time; label
  them as summed thread time. No behavior change.
- **Hold point:** none.

### 8. Warn about an install folder with a long path on Windows
Disposition: discarded: not observed; I47 documents such a case as a known limit instead (2026-12-14)

## 2026-11-30

Checked against `ROADMAP.md`, `BACKLOG.md` and `docs/BACKLOG-DONE.md` (keywords: recycle,
hidden, eaDir, thumbnail cache, token, truncate, out of memory, OOM, batch size, fp16,
float16, autocast, bulk, this page, undo, run.log, drive root, home). Closest existing items
are named where they touch an idea.

### 1. Leave out system, recycle bin and thumbnail cache folders in the photo scan
Disposition: take over → F62; roadmap P62 (2026-12-14)

### 2. Report search texts that the search model cuts off
Disposition: take over → F63; roadmap P63 (2026-12-14)

### 3. A smaller batch instead of a failed run when the GPU runs out of memory
Disposition: take over → F70; tag hardware (2026-12-14)

### 4. Half precision on the GPU
Disposition: parked: cache signature and search-quality change, verifiable only on a GPU; overlaps E17/E18 (2026-12-14)
- **Problem:** on CUDA the CLIP model runs in float32, although the cache stores the
  embeddings as float16 anyway. Half precision (`torch.autocast`) would roughly halve the
  GPU memory of a batch and make a large photo collection faster on consumer GPUs.
- **Solution:** an AI setting "Faster GPU mode (half precision)", off by default, used only
  with `--device cuda`; it becomes part of the cache signature, so photos analyzed in
  float32 are not mixed with float16 ones. The evaluation tool compares both modes on the
  user's labelled pool before the default is reconsidered.
- **Affected:** `framescout_engine.py`, `framescout_core/signature.py` and its golden
  values in `tests/test_signature.py`, `framescout_core/settings.py`,
  `framescout_ui/settings.py`, `docs/ARCHITECTURE.md` (cache signature), user guide.
- **Effort:** M.
- **Risks:** scores shift slightly, so results differ from a float32 run; some older GPUs
  gain nothing; a new signature means a new analysis of every photo when the mode changes.
- **Hold point:** yes – cache signature change, search-quality change (small evaluation
  first) and only verifiable on a GPU. Overlaps E17/E18 (performance measurements on the
  home PC).

### 5. "No match" for the rest of a page, with undo
Disposition: take over → F74; tag decision (2026-12-14)

### 6. Keep the log of the previous run
Disposition: take over → F66; roadmap P65 (2026-12-14)

### 7. Ask before searching a whole drive or the user profile folder
Disposition: take over → F64; roadmap P62 (2026-12-14)

## 2026-12-07

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: undo, last mark, per folder, by folder, subfolder, sample, random, sleep,
standby, battery, duplicate profile, copy a profile, all of, combine, install.log, partial).
Closest existing items are named where they touch an idea. Sized with I47 in mind: each idea
is small and names what it would leave out.

### 1. Undo the last mark
Disposition: take over → F65; roadmap P64 (2026-12-14)

### 2. Matches per folder
Disposition: take over → F61; tag decision (2026-12-14)

### 3. Try a profile on a sample before the full analysis
Disposition: take over → F72; tag decision (2026-12-14)

### 4. Keep the PC awake during a long search
Disposition: take over → F71; tag hardware (2026-12-14)

### 5. Duplicate a profile
Disposition: take over → F59; duplicate of 2026-11-23 (3), roadmap P67 (2026-12-14)

### 6. "Must also show" texts per profile (AND search)
Disposition: take over → F60; duplicate of 2026-11-23 (5), tag decision (2026-12-14)

### 7. An install log for failed installs
Disposition: take over → F68; tag ready, not on the roadmap (the .bat change needs a Windows check) (2026-12-14)

## 2026-12-14

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: per folder, album, event, template, generated, best_query, unused,
reference weight, per profile, AND, all of, XMP, sidecar, keyword, video, frame, opencv,
copy, disk space, battery). Closest existing items are named where they touch an idea.

### 1. Which search texts actually find something
Disposition: take over → F75; tag minor (2026-12-14)

### 2. Show the generated search texts in the profile form
Disposition: take over → F58; duplicate of 2026-11-23 (2), roadmap P67 (2026-12-14)

### 3. Matches per folder in the results
Disposition: take over → F61; duplicate of 2026-12-07 (2), tag decision (2026-12-14)

### 4. Reference weight per profile
Disposition: take over → F73; tag decision (2026-12-14)

### 5. "All of these" search texts
Disposition: take over → F60; duplicate of 2026-11-23 (5), tag decision (2026-12-14)

### 6. Free disk space check before copying matches
Disposition: take over → F69; roadmap P66 (2026-12-14)

### 7. Opt-in keywords for marked matches in XMP sidecar files
Disposition: parked: the first feature that would write into the user's photo folders; a product decision first (2026-12-14)
- **Problem:** marks live only in FrameScout's `marks.json`. Users who manage the same
  photos in digiKam, darktable or Lightroom (RAW) have to re-tag the matches there by hand,
  and the marks are lost to them if FrameScout is deleted.
- **Solution sketch:** an explicit "Write keyword to sidecar files" action per profile for the
  photos marked as match: writes a minimal XMP file (`dc:subject` = the profile name)
  **only where no sidecar exists yet**, named the way the chosen program reads it
  (`photo.jpg.xmp` for digiKam/darktable, `photo.xmp` for RAW in Lightroom). Never modifies a
  photo or an existing sidecar; lists what it skipped. XMP is plain XML, so the standard
  library suffices.
- **Affected:** new `framescout_core` module (tested with `tmp_path`), `framescout_ui/copy_export.py`,
  user guide, `docs/ARCHITECTURE.md` (what FrameScout writes where).
- **Effort:** M.
- **Risks:** this is the first feature that writes into the user's photo folders, which
  FrameScout has avoided so far (copies refuse targets inside photo folders); existing
  sidecars are skipped, so photos already managed elsewhere get nothing – merging into an
  existing XMP is out of scope because it can damage the user's edits; new `.xmp` files are
  scanned by other tools and synced by cloud clients.
- **Hold point:** yes – product decision (writing into photo folders at all, which naming).

### 8. Search video files by sampled frames
Disposition: parked: size L, direct use of OpenCV and a new crop kind in the cache; a product decision on scope first (2026-12-14)
- **Problem:** phone and camera folders mix photos with videos; a motif that appears only in
  a clip (a pet, a vehicle, a person at an event) is never found, and the user has no hint
  that a video was skipped.
- **Solution sketch:** an opt-in setting "Include videos" that samples a fixed number of
  frames per video (e.g. one every N seconds, at most 20), analyzes each frame like a photo
  (crop labels `Frame 0:42`), stores them in the cache row of the video and ranks the video
  by its best frame; the card shows the frame's time. OpenCV is already installed as a
  dependency of Ultralytics (`opencv-python` in `requirements/constraints.txt`) and can read
  MP4/MOV without a new download.
- **Affected:** `framescout_core/photos.py` (extensions), `framescout_images` (frame
  decoding), `framescout_engine.py`, thumbnails from the best frame, `framescout_ui` (card,
  open at time not possible: open the file), cache signature (a new crop kind),
  `docs/ARCHITECTURE.md`, user guide, tests with a tiny generated clip (no torch needed).
- **Effort:** L.
- **Risks:** analysis time grows with the frame count (a library with many long videos);
  OpenCV codec support on Windows varies (HEVC from phones may not decode); relying on a
  transitive dependency directly makes it a direct one; memory for 4K frames; the
  "photo" wording across UI and docs.
- **Hold point:** yes – direct use of a dependency, cache format (new crop kind), product
  decision on scope.

## 2026-12-28

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: sort, order, folder, file name, negation, without, verify, checksum, copy2,
crop, reference, threshold, stands out, histogram, OneDrive, sync, cloud, browser, app window,
msedge, headless). Closest existing items are named where they touch an idea.

### 1. Show the results in folder and file order
- **Problem:** the results grid is always in rank order. When a user reviews a whole shoot or
  event, matches of the same scene are scattered over many pages, and a photo next to a match
  (taken a second later) is hard to compare with it.
- **Solution sketch:** a toggle "Order: by score | by folder and file name" in the results
  toolbar that re-sorts the cards already shown (the same set, the top N of the profile), with
  the rank still on each card. Natural sort of `relative` (folder label plus relative path), so
  `IMG_9.jpg` comes before `IMG_10.jpg`. Session state only; `results.json` and the HTML gallery
  stay in rank order.
- **Affected:** `framescout_ui/results.py` (toolbar, card order, pager), a small sort key in
  `framescout_core/results.py` with a test, user guide.
- **Effort:** S.
- **Risks:** "jump to the first open photo" (F20) and the pager must follow the chosen order;
  differs from the HTML gallery (F33 parity) unless the gallery gets the same toggle; F61
  (matches per folder) covers part of the need, so the triage may merge them.
- **Hold point:** no (UI only; the gallery question is a small product decision).

### 2. Hint when a search text uses "no", "not" or "without"
- **Problem:** CLIP handles negation poorly: "a dog without a leash" ranks photos *with* a
  leash high, because the word "leash" dominates. Users write such texts naturally and then
  find exactly the photos they wanted to exclude, without knowing why.
- **Solution sketch:** when a profile's motif, features or own search texts contain a whole
  word `no`, `not`, `without`, `non` or `except`, the profile form shows one caption: the search
  model tends to ignore such words; describe what should be visible instead (and, once F6 exists,
  put the unwanted motif into "Not this"). Only a hint: saving and searching are unchanged.
- **Affected:** `framescout_ui/profiles.py` (caption), a word check in `framescout_core/profiles.py`
  with a test, user guide (profiles).
- **Effort:** S.
- **Risks:** false hints on phrases like "no. 7" or a name containing "Not"; E3 decided against a
  language check, so the triage should confirm that a negation hint (English only) is a different
  kind of hint; the wording must stay short (A51 long captions).
- **Hold point:** small product decision (a new hint in the form); no dependency, no search change.

### 3. Check copied matches after copying
- **Problem:** "Copy to folder" (A17) uses `shutil.copy2` and reports success when the copy call
  returns. On a failing USB stick, a full or flaky network share or a cloud-synced target, a file
  can end up shorter or empty without an error, and the user only notices after deleting the
  card or the originals.
- **Solution sketch:** after each copy, compare the size of the target with the source and, as
  an opt-in "Thorough check" for small batches, a SHA-256 of both (standard library). A mismatch
  removes the faulty target file (it was created by this copy, never a pre-existing one), counts
  the photo as "failed – copy did not match" in the summary and keeps the others.
- **Affected:** `framescout_core/copying.py` (`_copy_one`, summary), `framescout_ui/copy_export.py`
  (summary line, opt-in checkbox), tests with `tmp_path` (a patched copy that truncates), user guide.
- **Effort:** S.
- **Risks:** a size check costs one `stat` per file, a hash reads every file twice (slow on a
  network share, hence opt-in); `CLAUDE.md` rule 7 asks for an observed failure: the triage must
  judge whether a silent short copy is likely enough (it would lose the user's copy, not the
  original); the removal must only ever touch the file this copy wrote.
- **Hold point:** no (standard library, no format change).

### 4. Crop a reference image to the motif when adding it
- **Problem:** reference images often show the motif small, among other people, objects or
  background. The reference embedding then also matches that background, and the user has no way
  inside FrameScout to cut the reference down to what matters; they have to crop it in another
  program first.
- **Solution sketch:** after an upload in the profile form, an optional "Crop" step with four
  sliders (left, top, right, bottom in percent) and a live preview drawn with Pillow (already
  installed with Streamlit, no new package); the cropped image is saved as the reference file,
  the original upload is not kept. Existing references stay as they are.
- **Affected:** `framescout_ui/profiles.py` (upload flow), `framescout_core/references.py` (save
  a cropped copy, tested with a tiny generated image), user guide.
- **Effort:** M.
- **Risks:** sliders are clumsy compared to a drag rectangle (a drag widget would be a new
  dependency); a changed reference changes the `search_fingerprint`, so earlier results show as
  changed – correct, but worth a line in the guide; it changes what references contribute to the
  score, which should be checked on a small local evaluation set.
- **Hold point:** yes – search quality (reference contribution; evaluation first) and the UI
  decision sliders vs. a new drag-rectangle dependency.

### 5. "No photo stands out" notice per profile
- **Problem:** the results always show the top N photos, even when the motif is not in the folder
  at all. The scores are scaled per search, so the first card looks like a strong match; users
  then review pages of near-random photos before concluding that nothing is there.
- **Solution sketch:** from the score distribution already stored per profile (F53 `histogram`)
  and the top scores, compute how far the best photos lie above the bulk of the folder (e.g. the
  gap between the best score and the 99th percentile, relative to the spread). Below a cut-off,
  show one caption above the results: "No photo clearly stands out for this profile – the motif
  may be missing, or the search texts may need other words." Never a statement that the motif is
  absent; scores stay heuristics.
- **Affected:** `framescout_scoring` (one function, numpy, tested), `framescout_ui/results.py`
  (caption), user guide ("What the numbers mean").
- **Effort:** S–M.
- **Risks:** the cut-off depends on the model, the folder size and the number of search texts;
  a too eager notice discourages users from reviewing real but subtle matches (small subjects in
  group photos); needs a small local evaluation set with folders with and without the motif;
  must not read as certainty (rule 6).
- **Hold point:** yes – a product decision on how results are interpreted, and an evaluation on
  a local set first (score interpretation).

### 6. Warn when the FrameScout folder is inside a synced cloud folder
- **Problem:** on many Windows PCs "Documents" and "Desktop" are redirected into OneDrive. A
  FrameScout folder there makes the sync client upload `.venv`, `.python` and `.cache` (several
  GB, tens of thousands of files), and `results/marks.json`, `profiles.json` and
  `cache.sqlite3` can get conflict copies (`marks-<PC name>.json`) or be locked during a write,
  which loses marks or breaks the cache. F21 (cloud-only *photos*) is a different case.
- **Solution sketch:** the installer and `Check-FrameScout.bat` check whether the install folder
  lies under `%OneDrive%`, `%OneDriveConsumer%`, `%OneDriveCommercial%` (environment variables
  set by OneDrive) or a folder containing `.dropbox` / Google Drive markers, and print a warning
  that recommends a folder outside them (e.g. `%LOCALAPPDATA%\FrameScout` or `C:\FrameScout`);
  no block, no automatic move. The same check in the app's "Check installation" self-test.
- **Affected:** `Install-FrameScout.bat`/`.sh` (Linux: no-op), `framescout_core/install_check.py`
  (path check, tested with fake environment variables), user guide (installation).
- **Effort:** S.
- **Risks:** a user may deliberately sync results; markers of other sync tools vary, so only the
  well-known ones are named and the rest is a known limit; the warning must not appear for a
  OneDrive folder that is merely next to the install folder.
- **Hold point:** no (standard library, a warning only).

### 7. Open the app in its own window instead of a browser tab
- **Problem:** `Start-FrameScout.bat` opens the app as a tab in the default browser. Users lose
  it among other tabs, close it by accident with the browser, and it does not feel like the
  "simple Windows application" the project aims for (`CLAUDE.md` purpose).
- **Solution sketch:** an opt-in setting "Open in its own window": if Microsoft Edge is present
  (it is on every current Windows), start it with `--app=http://127.0.0.1:<port>` and a separate
  `--user-data-dir` under `.cache/` so it gets its own taskbar entry and no address bar;
  otherwise fall back to the default browser. Today Streamlit opens the browser itself
  (`--server.headless false`) and `framescout_core/app_instance.py` only opens it for an app that
  runs already; with the setting on, the app starts headless and `app_instance` opens the window
  once the port answers. Nothing new is installed.
- **Affected:** `framescout_core/app_instance.py` (browser start, tested with a fake launcher),
  `Start-FrameScout.bat`/`.sh` (Linux: default browser), `framescout_ui/settings.py`, user guide.
- **Effort:** S–M.
- **Risks:** Edge paths differ between installs (look it up via the App Paths registry key or
  `where`); a separate profile in `.cache/` must be removed with the folder (clean uninstall
  holds, since everything lives in the FrameScout folder); behavior on a PC where Edge was
  removed or is managed by a company policy; not runtime-testable in CI.
- **Hold point:** yes – a product decision on the start behavior (and it cannot be verified
  without Windows, so the PR would be "not runtime-tested").
