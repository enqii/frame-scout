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
- **Problem:** to report a problem, a user has to collect the FrameScout version, Python and
  torch versions, device, model and the end of `run.log` by hand. `run.log` holds absolute photo
  paths and the user name; pasted into a public issue it leaks personal data.
- **Solution sketch:** "Copy diagnostic summary" next to "Check installation" (F15) builds a
  short text: version file, Python/torch/torchvision versions, CUDA yes/no and GPU name, model,
  person detection on/off, photo count, and the last ~50 lines of `run.log`. Before it is shown,
  the home folder, the photo folders and the project folder are replaced by `%USERPROFILE%`,
  `<photos-1>`, `<project>`. The text is shown in a code box for the user to copy; nothing is
  sent anywhere.
- **Affected:** a small function in `framescout_core/install_check.py` (redaction tested with
  `tmp_path`-style strings), `framescout_ui/settings.py` or the check area, user guide
  "Checking the installation".
- **Effort:** S.
- **Risks:** redaction cannot catch every personal string (e.g. a profile name or a file name
  that contains a person's name); the UI must say "check the text before posting it".
- **Hold point:** none.

### 2. Show the generated search texts of a profile
- **Problem:** name and context are turned into four generic English templates, features into two
  more (`docs/ARCHITECTURE.md` → "Models and prompts"), but the user never sees them. An odd
  ranking (e.g. "Jaguar" with context "car" still ranking animals) is hard to understand, and
  users do not know whether a custom prompt adds anything the templates do not already say.
- **Solution sketch:** a collapsed "Search texts used" area in the profile form lists the
  generated templates and the custom prompts exactly as the engine encodes them, using the same
  function the engine uses (moved to `framescout_core.profiles` if it is not there already). It
  updates while the user types; read-only, no new setting.
- **Affected:** `framescout_core/profiles.py`, `framescout_engine.py` (call the shared function),
  `framescout_ui/profiles.py`, user guide "Search profiles".
- **Effort:** S.
- **Risks:** the engine and the preview must never drift apart (one function, a test that the
  engine's prompt list equals the preview's); keep the area collapsed so the profile tab does not
  get longer (A50).
- **Hold point:** none (no change to the texts themselves).

### 3. Duplicate a profile
- **Problem:** trying a variant of a profile (another context, one more custom prompt, without
  the reference images) means creating a new profile and retyping everything; editing the
  original instead loses the comparison and moves its marks' meaning.
- **Solution sketch:** "Duplicate" in the profile list creates "<name> (copy)" (next free
  suffix) with the same fields; reference images are copied under new unique names like an
  upload (A1), never shared, so deleting one profile's images cannot touch the other's. Marks are
  not copied (they belong to the original profile).
- **Affected:** `framescout_ui/profiles.py`, `framescout_core/profiles.py` and
  `framescout_core/references.py` (copy with a unique name, tested with `tmp_path`), user guide
  "Search profiles".
- **Effort:** S.
- **Risks:** the write must go through the same lock and backup path as every profile save
  (A13, A30); a failed reference copy must not leave a half-created profile.
- **Hold point:** none.

### 4. Skip very small image files when scanning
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
- **Problem:** custom prompts are combined with OR (the best of the queries counts), so
  "dog on a beach" cannot be written as "dog" and "beach" both required; one strong part is
  enough to rank a photo high (a beach without a dog). F6 covers what a motif is *not*; nothing
  covers what it must *also* be.
- **Solution sketch:** an optional "Must also match" text per profile. In `framescout_scoring` a
  crop's text score becomes the minimum of its z-scored main text score and its z-scored score
  for that text, so both must be high; the engine encodes it like a custom prompt, no cache
  change. The "which text matched" line (F17) names the weaker of the two.
- **Affected:** `framescout_scoring/__init__.py`, `framescout_engine.py`, profile validation and
  `search_fingerprint` in `framescout_core/profiles.py`, `framescout_ui/profiles.py`,
  `assets/profiles.example.json`, tests, user guide.
- **Effort:** M.
- **Risks:** CLIP's sense of a second concept on a person crop is weak (the best crop may be a
  person crop without the beach), so the minimum may need the full-image score for the second
  text; overlaps F6 in shape (both should share one design).
- **Hold point:** yes – search-quality change (evaluation set first) and a `profiles.json`
  schema addition.

### 6. "Only new photos" in the results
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
- **Problem:** torch and CUDA wheels install files deep below `.venv\Lib\site-packages`; in a
  folder with a long path (e.g. inside a nested Downloads or synced folder) the install can fail
  on Windows with long path support off, with a pip error that does not name the cause.
- **Solution sketch:** `Install-FrameScout.bat` checks the length of the project path before
  creating `.venv`; above a threshold (e.g. 80 characters) it prints that the install may fail
  and suggests a shorter folder such as `C:\FrameScout`, then continues. The `.sh` script needs
  no such check (Linux has no such limit); the `.bat`/`.sh` parity rule (`CLAUDE.md`) gets a
  stated exception for it.
- **Affected:** `Install-FrameScout.bat`, user guide "Installation details".
- **Effort:** S.
- **Risks:** not observed in this project yet (I47): measure the deepest path of the pinned torch
  build first; if no realistic folder reaches 260 characters, document it as a known limit
  instead.
- **Hold point:** none (warning only, no download).

## 2026-11-30

Checked against `ROADMAP.md`, `BACKLOG.md` and `docs/BACKLOG-DONE.md` (keywords: recycle,
hidden, eaDir, thumbnail cache, token, truncate, out of memory, OOM, batch size, fp16,
float16, autocast, bulk, this page, undo, run.log, drive root, home). Closest existing items
are named where they touch an idea.

### 1. Leave out system, recycle bin and thumbnail cache folders in the photo scan
- **Problem:** a photo folder on a USB disk or NAS share often holds folders that are not
  the user's photos: `$RECYCLE.BIN` and `System Volume Information` on Windows drives,
  `@eaDir` (one set of small JPEG thumbnails per photo, written by Synology NAS) and the
  `.Trash-<uid>` folders Linux file managers create on removable drives. The
  scan walks them all: deleted photos come back as results, and the same shot appears again
  as a low-resolution thumbnail, which costs analysis time and fills the gallery.
- **Solution:** a short fixed list of folder names that
  `scan_each_folder` never enters, unless the user chose that folder itself as a photo
  folder. The log line about the scan names how many such folders were left out. No
  setting; the user's own exclusions stay F8.
- **Affected:** `framescout_core/photos.py` (the scan), `framescout_core/names.py` (the
  list), a scan test, `docs/ARCHITECTURE.md` (search pipeline), user guide.
- **Effort:** S.
- **Risks:** a user who keeps real photos in a folder of that name loses them from the
  search; the list must stay short and name only folders that tools write themselves.
  Cache rows of photos in those folders stay until "Clean up storage".
- **Hold point:** no new dependency, schema or download; it changes which photos are
  searched, so the list itself is a product decision.

### 2. Report search texts that the search model cuts off
- **Problem:** CLIP models read at most 77 tokens of a search text (SigLIP fewer), and
  open_clip silently cuts off the rest. A long custom text, or a generated text with a long
  "features" field, then searches for less than the user wrote, without any notice.
- **Solution:** the engine counts the tokens of each search text with the tokenizer it
  already loads and writes one log line per profile that names the texts which were cut
  and roughly where (the last words kept). The app shows that line like other engine
  warnings. The profile form keeps its hint text; no check before the run.
- **Affected:** `framescout_engine.py` (text encoding), user guide (writing search texts).
- **Effort:** S.
- **Risks:** open_clip's built-in tokenizer and Hugging Face tokenizers (SigLIP) report the
  length differently; the count needs one small helper per tokenizer kind, untestable
  without torch in CI (a pure helper on token lists can be tested).
- **Hold point:** none (a message only; the embeddings do not change).

### 3. A smaller batch instead of a failed run when the GPU runs out of memory
- **Problem:** `--batch-size` is fixed for the whole run. On a GPU with little memory
  (4–6 GB), or when another program uses the GPU, `encode_image` raises a CUDA
  out-of-memory error and the run stops after minutes of work; the user has to guess a
  smaller batch size in the AI settings and start again.
- **Solution:** the embedding loop catches `torch.cuda.OutOfMemoryError`, empties the CUDA
  cache, halves the batch size for the rest of the run and repeats the failed batch; at
  batch size 1 the error stands as today. The log names the new batch size, so the user
  can keep it as a setting. CPU memory errors are not handled (not observed).
- **Affected:** `framescout_engine.py` (the embedding loop of photos and crops),
  `docs/ARCHITECTURE.md` (known quirks), user guide (AI settings).
- **Effort:** S–M.
- **Risks:** a half-finished batch must not be cached twice or skipped; the retry path
  can only be checked on a real GPU.
- **Hold point:** yes – cannot be verified without an NVIDIA GPU (tag `hardware`, home PC).

### 4. Half precision on the GPU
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
- **Problem:** in a large gallery most cards of a later page are not the motif. Marking
  them one by one takes 20+ clicks per page, so users stop marking, and the review
  progress (F20) and "jump to the first open photo" lose their use.
- **Solution:** one button in the results toolbar, "Mark the open photos of this page as
  no match", which only touches photos still open (never a "match"), followed by an "Undo"
  notice that restores exactly those photos. The marks are written in one atomic write,
  like a single mark.
- **Affected:** `framescout_ui/results.py`, `framescout_ui/marks.py`,
  `framescout_core/marks.py` (set several marks at once), a marks test, user guide.
- **Effort:** S–M.
- **Risks:** a mistaken click changes many marks: the undo must survive a rerun (kept in
  `st.session_state`), and "Hide photos marked as no match" reflows the page afterwards
  (A24).
- **Hold point:** a UX decision (another toolbar button after F29's one-row toolbar); no
  schema change, `marks.json` keeps its format.

### 6. Keep the log of the previous run
- **Problem:** `start_run` truncates `run.log` on every start. A user whose search failed
  usually tries again at once, and the second start erases the log of the failure before
  anyone could read it or attach it to a bug report.
- **Solution:** before truncating, `start_run` renames `run.log` to `run.previous.log`
  (replacing the older one). The app's run area offers both logs to open; "Clean up
  storage" treats `run.previous.log` like `run.log`.
- **Affected:** `framescout_ui/run.py` (`start_run`), `framescout_core/cleanup.py`, `.gitignore`, `docs/ARCHITECTURE.md`
  (run lock and status, user data list), user guide.
- **Effort:** S.
- **Risks:** a rename can fail while another program (an editor) holds `run.log` open on
  Windows; then the run starts with the old behavior and a notice. One more user file in
  the project folder.
- **Hold point:** none (no dependency, schema or download); the user data list in
  `CLAUDE.md` would name the new file.

### 7. Ask before searching a whole drive or the user profile folder
- **Problem:** choosing `C:\`, `D:\` or `%USERPROFILE%` as the photo folder by mistake
  starts a scan of hundreds of thousands of files: program icons, browser caches and app
  assets are analyzed, the cache grows by gigabytes and the results fill with screenshots
  and icons. The summary before the start (F12) shows the count, but nothing asks.
- **Solution:** when a photo folder is a drive root or the user's home folder itself, the
  start button asks once for a confirmation ("This searches the whole drive, including
  program files. Choose a photos folder instead?"). Subfolders such as `Pictures` are
  never asked about. The CLI is unchanged.
- **Affected:** `framescout_core/photos.py` or `paths.py` (a pure check), `framescout_ui/run.py`,
  a small test of the check, user guide.
- **Effort:** S.
- **Risks:** users who really keep only photos on a drive (a dedicated photo disk) see one
  extra question; the check must not fire for a mapped network drive that is a photo share
  (asking once is acceptable there).
- **Hold point:** a small UX decision only; no dependency, schema or download.

## 2026-12-07

Checked against `docs/ROADMAP.md`, `docs/BACKLOG.md`, `docs/BACKLOG-DONE.md` and the earlier
ideas (keywords: undo, last mark, per folder, by folder, subfolder, sample, random, sleep,
standby, battery, duplicate profile, copy a profile, all of, combine, install.log, partial).
Closest existing items are named where they touch an idea. Sized with I47 in mind: each idea
is small and names what it would leave out.

### 1. Undo the last mark
- **Problem:** with "Hide photos marked as no match" on, a mis-click on "No" makes the photo
  vanish from the page at once (A24 reflow); finding it again means turning the filter off and
  paging through the results. Marks are user data (`marks.json`, `NEVER_DELETED`).
- **Solution sketch:** the app keeps the last few mark changes of the session in
  `st.session_state` (profile, photo path, old state, new state). An "Undo last mark" button in
  the results toolbar (disabled when the list is empty) writes the old state back through the
  existing marks API under its lock. Nothing new on disk; the list is lost on a browser reload
  (stated in the tooltip). The HTML gallery is left out.
- **Affected:** `framescout_ui/results.py` (button, session list), possibly a small helper in
  `framescout_core` marks module to set a state back; user guide "Marking and copying matches".
- **Effort:** S.
- **Risks:** an undo must not overwrite a mark that another tab changed in between (compare the
  current state with the recorded new state and skip with a notice if they differ).
- **Hold point:** no.

### 2. Matches per folder
- **Problem:** in a large tree (shoots or trips in subfolders) the matches of a profile often
  cluster in a few folders, which is the answer the user actually wants ("which event was the
  red car at?"), but the results only show a flat ranked grid.
- **Solution sketch:** above a profile's results, a collapsed "Matches by folder" list counts the
  shown results (top N of `results.json`) per parent folder, sorted by count, with the best rank
  per folder. Clicking a folder filters the grid to it (display-time filter like "Hide photos
  marked as no match"); "All folders" resets. Pure display logic over `results.json`, no
  engine or format change.
- **Affected:** `framescout_ui/results.py`, a small grouping function in `framescout_core`
  (tested), user guide "Results".
- **Effort:** S–M.
- **Risks:** only reflects the top N, not the whole collection (say so in the caption); the
  filtered grid reflows pages like A24; overlaps F8 (exclude subfolders at search time), which
  this does not replace.
- **Hold point:** no (UX decision on placement only).

### 3. Try a profile on a sample before the full analysis
- **Problem:** on a first search over tens of thousands of photos the analysis runs for hours
  on a CPU before the user sees whether the profile's texts find anything; a bad profile costs
  the whole wait. F18 (analyze ahead) and F10 (quick search) need the analysis to be done.
- **Solution sketch:** an engine option `--sample N` (default off) picks N photos at random
  (fixed seed per folder list, so a second try reuses the same, now cached, photos), analyzes
  and ranks only them and writes the results as usual, labelled "sample of N of M photos". The
  app offers "Try on 500 photos" next to Start. The analyzed rows are normal cache rows, so the
  later full search does not repeat them.
- **Affected:** `framescout_engine.py` (CLI option, photo selection), `framescout_core`
  (settings command line, run status label), `framescout_ui` (button, result caption), CLI
  contract tests, `docs/DEVELOPMENT.md`, user guide.
- **Effort:** M.
- **Risks:** z-scores over a small sample are noisier than over the whole folder (scores are
  relative to the photos searched; say so); a sample result must not be mistaken for the full
  one (caption, and it replaces `results.json` like any search, F13 aside).
- **Hold point:** new CLI option (additive, not breaking); otherwise none.

### 4. Keep the PC awake during a long search
- **Problem:** a CPU analysis of a large folder can take hours; Windows' default sleep timer
  suspends the PC after 15–30 minutes without input, which pauses the run until someone wakes
  the PC, so an overnight search may not progress at all.
- **Solution sketch:** while the engine analyzes (not while it idles), it calls
  `SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)` through `ctypes` (standard
  library, Windows only) and clears it at the end or on a stop; the display may still turn off.
  On Linux/WSL it does nothing (documented). A setting "Keep the PC awake while analyzing"
  (default on) passes `--keep-awake`/`--no-keep-awake`.
- **Affected:** `framescout_engine.py` (small context manager), settings and command line in
  `framescout_core`, `framescout_ui/settings.py`, user guide, `docs/ARCHITECTURE.md`.
- **Effort:** S.
- **Risks:** a laptop on battery could drain; the request ends with the process, so a killed
  engine cannot leave the PC sleepless. Not testable without Windows (unit test with a fake
  `ctypes` call only).
- **Hold point:** runtime check on Windows needed ("not runtime-tested" otherwise); additive
  CLI option.

### 5. Duplicate a profile
- **Problem:** to try a variant of a profile (other search texts, another reference weight)
  the user has to create a new profile and re-enter every field and upload the references
  again, or change the working profile and lose its settings.
- **Solution sketch:** a "Duplicate" button in the profile form creates "<name> (copy)" (next
  free name) with the same fields and the reference images hard-linked or copied into the new
  profile's `references/<slug>/` (the same helper the rename uses), saved through the normal
  locked save of `profiles.json`. Marks are not copied (they belong to the original's results).
- **Affected:** `framescout_ui` profile area, `framescout_core.profiles` (tested with
  `tmp_path`), user guide "Profiles".
- **Effort:** S.
- **Risks:** must never overwrite an existing reference file or profile (existing rules apply);
  a duplicated name with a different slug must not collide (`profile_slugs`).
- **Hold point:** no (no schema change).

### 6. "Must also show" texts per profile (AND search)
- **Problem:** CLIP handles compositions poorly: "a dog on a beach" ranks dogs anywhere and
  empty beaches high. Custom prompts are combined by their best match (OR), so there is no way
  to ask for two things in one photo. F6 covers the opposite ("not this").
- **Solution sketch:** an optional "Must also show" text per profile; in `framescout_scoring` a
  photo's score becomes `min(z_main, z_also)` over the full image (crops are often too tight for
  the second motif), so both must score above average. The text is encoded like a custom
  prompt; no cache change.
- **Affected:** profile validation and `search_fingerprint`, `framescout_scoring`,
  `framescout_engine.py`, profile form, `assets/profiles.example.json`, tests, user guide.
- **Effort:** M.
- **Risks:** combining with crops and reference images needs a clear rule; the min may bury
  photos where one motif is small; best designed together with F6 so both use one mechanism.
- **Hold point:** yes: additive `profiles.json` field (schema change) and search quality
  (needs a local evaluation set, E32/E20).

### 7. An install log for failed installs
- **Problem:** when `Install-FrameScout.bat` fails (download cut off, pip resolver error, proxy),
  the reason scrolls past in a console window that the user closes; reporting the problem
  means running the installer again and copying text by hand.
- **Solution sketch:** the installer appends its own steps and the pip/download output to
  `install.log` in the project folder (overwritten on each run, one previous run kept as
  `install.log.1`) and its final error message names the file. Same in `Install-FrameScout.sh`.
  "Clean up storage" does not touch it (tiny); the user guide's troubleshooting points to it
  and asks to remove the user name from paths before sharing it.
- **Affected:** `Install-FrameScout.bat`/`.sh`, `install_torch.py` (pass-through of its
  output), `.gitignore`, user guide "Troubleshooting", `docs/ARCHITECTURE.md` (project folder
  contents).
- **Effort:** S.
- **Risks:** redirecting output in a `.bat` file can hide progress bars (use a tee-like
  approach in Python for the pip steps instead of batch redirection); the log contains local
  paths and must never be committed.
- **Hold point:** no (Windows runtime check of the `.bat` change needed).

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
