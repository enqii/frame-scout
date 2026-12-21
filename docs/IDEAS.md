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

## 2026-12-21

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: neighbor, before and after, as reference, tile, zoom, small, revision,
weights_repo, suggest, vocabulary, flat, structure, cache location, cache folder, offline,
wheelhouse, pip download). Closest existing items are named where they touch an idea.

### 1. Show the photos taken just before and after a result
- **Problem:** a motif rarely appears in one photo only: the shots around a match (same
  folder, minutes apart) often show it too, from another angle or partly hidden, and rank
  far lower. Today the user has to open the folder in Explorer and look through it by hand.
- **Solution sketch:** "Photos around this one" in the "More" menu of a result card opens a
  dialog with the N (e.g. 6) photos before and after it in the same folder, ordered by file
  name (camera numbering) or by modification time, each with its score for the current
  profile if it was ranked, and the usual Match / No match buttons. Only photos already in
  the scan; thumbnails from the cache where they exist, otherwise the "not analyzed" card.
- **Affected:** `framescout_ui` (results card menu, a dialog like "Find similar"), a small
  helper in `framescout_core` for the folder neighbors (tested with `tmp_path`), user guide.
- **Effort:** S–M.
- **Risks:** photos below the result list have no thumbnail yet (show a placeholder or
  decode on demand, which is slow for RAW); file names that do not follow a numbering give
  an arbitrary order (fall back to modification time). Closest: F11 "Find similar" (by
  content, not by position), F61 matches per folder.
- **Hold point:** no.

### 2. "Use as reference image" from a result card
- **Problem:** the best reference images are often found during the search itself: a
  perfect match in the user's own photos is a better example than an image from the web,
  but adding it means finding the file, uploading it in the profile form and saving.
- **Solution sketch:** "Use as reference image" in the "More" menu copies the original photo
  into `references/<profile>/` under the next free `reference-<n>` name through the
  existing reference code (never overwrites) and adds it to the profile in `profiles.json`
  under its lock; the next search uses it (the profile fingerprint changes, the photo
  embeddings stay cached). A notice says that the change takes effect with the next search.
- **Affected:** `framescout_ui` (card menu), `framescout_core/references.py` and
  `framescout_core/profiles.py` (add one reference by path), user guide.
- **Effort:** S–M.
- **Risks:** a reference taken from the same collection ranks itself and its near-duplicates
  first (expected, but explain it); a large RAW file as reference is slow to load and needs
  the RAW decoder; editing `profiles.json` from the results tab must keep the A13/A32
  locking rules. Closest: A20 (marks feeding back into the search automatically), F73
  reference weight; this idea is an explicit one-photo action instead.
- **Hold point:** no new schema (uses the existing reference list); a product decision only
  if it should take the reference weight into account automatically.

### 3. Tiles as extra crops for small motifs
- **Problem:** CLIP sees each photo at 224 px. A small motif in a large photo (a bird in a
  landscape, a car in a street scene, an object on a shelf) is a few pixels in the full image
  and gets a low score; person detection helps only for people.
- **Solution sketch:** an opt-in AI setting "Also search small details" adds a fixed grid of
  overlapping tiles (e.g. 2×2 with 20 % overlap, only for photos larger than about 1500 px)
  as crops next to the full image and the person crops; a photo's score stays its best crop,
  so the card names the tile ("Detail top left") and F45's outline shows it. Tiles are a new
  crop kind in the cache.
- **Affected:** `framescout_engine.py` (crop generation), `framescout_core/signature.py` (the
  setting in the feature cache signature, golden values in `tests/test_signature.py`),
  `framescout_ui/settings.py`, `framescout_scoring` (z-scoring over more crops),
  `docs/ARCHITECTURE.md`, user guide.
- **Effort:** M–L.
- **Risks:** analysis time and cache size grow about fivefold with the setting on; more
  crops mean more chances for a high false positive (texture of a tile matching a text);
  needs a local evaluation set before it is offered (E20, E32).
- **Hold point:** yes – search-quality change and cache signature.

### 4. Pin the downloaded version of each search model
- **Problem:** the model weights are loaded from the Hugging Face Hub by repository name
  (`weights_repo` in `framescout_core/models.py`) without a fixed revision. If a repository
  owner uploads changed weights, a fresh install gets other embeddings under the same
  cache signature: cached rows of an older install and new rows would be mixed silently in
  one ranking, and a search is not reproducible between two PCs.
- **Solution sketch:** add a `weights_revision` (commit hash) per `MODELS` entry and pass it
  to the download, so that every install loads exactly the evaluated files; a later update
  of the weights becomes a deliberate change of that hash (and of the signature, if the
  embeddings change). `Check-FrameScout.bat` could report a cached model whose revision
  differs.
- **Affected:** `framescout_core/models.py`, the model loading in `framescout_engine.py`,
  `framescout_eval.py`, `tests/test_signature.py` if the revision enters the signature,
  `docs/ARCHITECTURE.md`.
- **Effort:** S.
- **Risks:** open_clip's `hf-hub:` loading may not expose a revision argument for every
  model (then load the file via `huggingface_hub` with `revision=` and pass the local path);
  a model already downloaded under another revision is downloaded again once; putting the
  revision into the signature invalidates the cache of all users. Closest: E31/E16 (Hub
  contacts), E60/E64 (detector weights in the signature).
- **Hold point:** yes if the revision enters the cache signature (cache invalidation) or a
  re-download is needed; otherwise not runtime-verifiable without the model download.

### 5. English search text suggestions from an example image
- **Problem:** search texts must be English (E3). Users who are not native speakers, or who
  do not know the name of a thing (a breed, a vehicle type, a plant), write texts that CLIP
  matches poorly, while they often have an example image at hand.
- **Solution sketch:** in the profile form, "Suggest search texts" ranks a fixed English
  vocabulary shipped as a text file (a few thousand everyday nouns and adjectives, e.g.
  objects, animals, vehicles, scenes, colors, materials) against the profile's reference
  images with the search model already in use, and offers the 10 best terms as chips the
  user can add to the custom search texts. Nothing is added without a click; no translation.
- **Affected:** a vocabulary file in `assets/`, a small engine entry point (or reuse of the
  quick search path) to encode the vocabulary once per model and cache it in `.cache`,
  `framescout_ui` profile form, user guide.
- **Effort:** M.
- **Risks:** zero-shot terms are often generic ("photo", "outdoor") or wrong for artwork; the
  vocabulary must stay general-purpose and free of a specific domain; the suggestion needs
  the model loaded in the app process or an engine call (seconds to a minute on CPU).
- **Hold point:** yes – product decision close to the English-only rule (E3: no translation
  or language help without a new user decision) and a new asset.

### 6. Keep the subfolder structure when copying matches
- **Problem:** copying matches is flat. Photos from many event folders end up in one folder,
  their context (which day, which album) is lost, and photos with the same file name from
  different cameras become `name (2).jpg`, `name (3).jpg`.
- **Solution sketch:** an option "Keep subfolders" next to "Copy to folder": each photo is
  copied to `<target>/<path relative to its photo folder>`; with several photo folders, the
  photo folder's own name is the first level. Same rules as today otherwise (never replaces
  a file, "already there" by content, refuses targets inside a photo folder).
- **Affected:** `framescout_core/copying.py` (target path per photo, tests with
  `tmp_path`), `framescout_ui/copy_export.py`, the copy setting in `settings.json`
  (`copy_folders` stays; one new boolean), user guide.
- **Effort:** S–M.
- **Risks:** long Windows paths (target path plus relative path beyond 260 characters, see
  the install path idea of 2026-11-23); two photo folders with the same name need a
  distinct first level; more folders to create means more failure points to report.
- **Hold point:** an additive `settings.json` field only (no migration); otherwise no.

### 7. Analysis cache and model downloads on another drive
- **Problem:** FrameScout keeps `.cache` (model weights of 0.3–1.7 GB per model, the analysis
  cache and thumbnails of a large library) inside its install folder. On a laptop with a
  small system SSD this fills the drive, while the photos and free space are on a second
  drive; moving the install folder breaks `.python` (CLAUDE.md: it cannot be moved).
- **Solution sketch:** a setting "Storage folder" (default: the install folder) that the
  start script and the engine read to place `cache.sqlite3`, thumbnails and the model
  downloads (`TORCH_HOME`, `HF_HOME`, `XDG_CACHE_HOME`, `YOLO_CONFIG_DIR`); "Move storage"
  copies the existing files to the new folder, checks them and only then switches and
  offers to delete the old copy. The storage cleanup and the uninstall instructions name the
  folder.
- **Affected:** `Start-FrameScout.bat`/`.sh`, `framescout_core` (paths, settings),
  `framescout_engine.py` (`--cache-dir` exists for the evaluation tool), storage cleanup,
  `Check-FrameScout.bat`, user guide (uninstalling: one more folder to delete).
- **Effort:** M.
- **Risks:** the clean uninstall is no longer "delete one folder"; a storage folder on a
  removable or network drive that is missing at the start; SQLite on a network share; the
  move must never lose the cache or `marks.json` (marks stay in `results/`).
- **Hold point:** yes – folder layout change and a new setting that the scripts read.

### 8. Offline installation from a prepared package folder
- **Problem:** the installer needs internet for Python, pip packages and (on first search)
  the model weights. Installing on a second PC, a PC without internet, or reinstalling after
  a broken update downloads everything again (about 1–3.5 GB with CUDA).
- **Solution sketch:** `Install-FrameScout.bat prepare <folder>` downloads the portable Python,
  the pinned wheels (`pip download -r requirements/requirements.txt -c
  requirements/constraints.txt`) and the default model weights into one folder;
  `Install-FrameScout.bat offline <folder>` installs from it with `pip install --no-index
  --find-links` and copies the weights into `.cache`. Checksums are the same as online.
- **Affected:** `Install-FrameScout.bat`/`.sh`, `install_torch.py`,
  `framescout_core/portable_python.py`, user guide (installation details).
- **Effort:** M.
- **Risks:** wheels are platform specific (Windows CPU vs CUDA vs Linux): the folder must
  name what it holds; keeping the pins of the folder and the checkout in step; the CUDA
  wheels alone are about 2.5 GB. Closest: I23 (prebuilt movable bundle), which would make
  this unnecessary if it comes first.
- **Hold point:** yes – installer change and downloads; possibly superseded by I23.
