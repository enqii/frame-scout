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

## 2026-12-14

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: per folder, album, event, template, generated, best_query, unused,
reference weight, per profile, AND, all of, XMP, sidecar, keyword, video, frame, opencv,
copy, disk space, battery). Closest existing items are named where they touch an idea.

### 1. Which search texts actually find something
- **Problem:** profiles collect custom search texts over time, and a text that never wins
  still costs a query and dilutes the user's sense of what works. F17 shows the best text
  per card, but nobody reads 150 cards to see that a text never wins.
- **Solution sketch:** above a profile's results (next to the F53 histogram), a collapsed
  line per search text: "best text for 37 of the top 150", "best for 0"; texts at 0 get a
  hint "may not help this search". Counted at display time from the cards' existing
  `best_query`; no engine or format change. The generated templates count as one entry
  ("motif …", as `query_labels` already names them).
- **Affected:** `framescout_ui/results.py`, a small counting helper in
  `framescout_core/results.py` (tested), user guide "Results".
- **Effort:** S.
- **Risks:** "best for 0 of the top N" does not mean useless (a text can still lift a photo
  into the top N as a close second); the hint must say "may", never "remove". Quick search
  and results without `best_query` (older runs) show nothing.
- **Hold point:** none (display only, no ranking change).

### 2. Show the generated search texts in the profile form
- **Problem:** FrameScout builds four generic English texts from name and context and two
  from the features (`generic_prompts`), but the profile form never shows them. Users
  write custom texts that repeat a generated one, or do not understand why a name in
  another language or a nickname ranks poorly.
- **Solution sketch:** a collapsed "What FrameScout searches for" under the profile fields
  lists the generated texts and the custom texts as they will be sent, built with the same
  `framescout_core.profiles.generic_prompts` the engine uses, so the preview cannot drift.
  Updates as the fields change; read-only.
- **Affected:** `framescout_ui/profiles.py`, user guide "Search profiles".
- **Effort:** S.
- **Risks:** adds length to a tab already called long (A50), so collapsed by default;
  must not suggest the texts can be edited there.
- **Hold point:** none.

### 3. Matches per folder in the results
- **Problem:** in a library sorted by shoot or event (`2024-07 Lake trip/…`) the user often
  wants to know *which shoots* contain the motif, not only which photos. With 150 cards
  spread over 40 folders this is invisible.
- **Solution sketch:** a "By folder" view in the results toolbar: the first path level below
  each photo folder (from the card's `relative` name), with the count of cards and the best
  rank per folder, sorted by count; a click filters the grid to that folder (display-time
  filter like "Hide photos marked as no match"). No engine or format change.
- **Affected:** `framescout_ui/results.py`, a grouping helper in `framescout_core/results.py`
  (tested), user guide "Results"; HTML gallery parity (F33) is optional.
- **Effort:** S–M.
- **Risks:** a filtered grid reflows pages (the A24 case); flat folders give one group, so the
  view should hide itself when there is only one; counts are of the top N only, not of all
  matches in a folder (say so).
- **Hold point:** none (UX inside the existing results area).

### 4. Reference weight per profile
- **Problem:** `reference_weight` is one global setting, but profiles differ: one has three
  sharp photos of exactly the motif, another has drawings or artwork whose visual match to
  real photos is weak (see README "How reliable are the matches?"). The user must choose one
  weight for both or run them separately.
- **Solution sketch:** an optional per-profile "Weight of reference images" (shown only when
  the profile has references) that overrides the global setting; absent means the global
  value. The engine reads it per profile; `search_fingerprint` and `results.json` record the
  weight used so the gallery says which applied. CLI keeps `--reference-weight` as the default.
- **Affected:** `framescout_core/profiles.py` (validation), `framescout_ui/profiles.py`,
  `framescout_engine.py`, `framescout_scoring` (weight per profile, already a parameter),
  `assets/profiles.example.json`, `docs/ARCHITECTURE.md` (`profiles.json`, result file),
  user guide, tests.
- **Effort:** S–M.
- **Risks:** one more knob in a long form (A50, F56 asks what is really needed); scores of
  two profiles with different weights are even less comparable (already not comparable).
- **Hold point:** yes – `profiles.json` schema (additive optional field) and search quality
  (changes ranking for profiles that use it).

### 5. "All of these" search texts
- **Problem:** custom search texts are alternatives: a crop scores by its best text (OR).
  A motif defined by two things at once ("dog" and "beach", "red car" and "snow") cannot be
  expressed except as one combined sentence, which CLIP often reduces to its strongest
  word, so photos with only one of the two rank high.
- **Solution sketch:** an optional second list per profile, "Must also show", scored as the
  minimum of the z-scored similarities of these texts, combined with the existing text score
  (e.g. averaged) before the reference part. Computed in `framescout_scoring` at query time
  from the cached features; no cache change.
- **Affected:** `framescout_scoring`, `framescout_engine.py` (encode the extra texts),
  `framescout_core/profiles.py`, `framescout_ui/profiles.py`, `search_fingerprint`,
  `docs/ARCHITECTURE.md` "Scoring", user guide, tests.
- **Effort:** M.
- **Risks:** both parts are judged on the same crop, so with person detection the "beach" of
  the full image is not seen in a person crop (use the full image for these texts, or the
  best crop per text – a design question); the gain over a well-written single sentence is
  unproven and needs the evaluation set; overlaps the design of F6 (both add a second text
  list), so decide them together.
- **Hold point:** yes – search-quality change (evaluation first) and `profiles.json` schema.

### 6. Free disk space check before copying matches
- **Problem:** copying the marked matches of a large profile (hundreds of full-size or RAW
  photos) to a nearly full USB stick or drive fails photo by photo with "No space left",
  after part of the work is done; the user then has a half-filled folder and a long failure
  list. Installer and search already warn about low space (F3); copying does not.
- **Solution sketch:** before "Copy to folder", sum the sizes of the photos that are not
  already in the target (the same check `_copy_one` does) and call the existing
  `framescout_core.disk_space.low_space` for the target; if it is too low, say how much is
  needed and free, and let the user copy anyway. Copies are already atomic per file.
- **Affected:** `framescout_core/copying.py` (size sum, tested with `tmp_path`),
  `framescout_ui/copy_export.py`, user guide "Copying".
- **Effort:** S.
- **Risks:** comparing contents to find "already there" photos costs time on large targets
  (estimate by name and size only, say "about"); free space on network shares can be
  reported wrong (the check warns, never blocks).
- **Hold point:** none.

### 7. Opt-in keywords for marked matches in XMP sidecar files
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
