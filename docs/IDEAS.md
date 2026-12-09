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
