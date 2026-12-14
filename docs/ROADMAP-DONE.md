# FrameScout – Finished roadmap packages

Packages of [docs/ROADMAP.md](ROADMAP.md) in which every line is done, with their check-off
lines (date, pull request, open follow-up IDs). A package moves here unchanged when its
last line is checked off, at the next `/triage` run (rule: `CLAUDE.md` → "Triage"). The
items are listed in [BACKLOG-DONE.md](BACKLOG-DONE.md), their reports are in the PRs.

### P0 – Foundation and correctness
- [x] Git repository + private GitHub repo (I1)
- [x] (0) PR workflow (`/roadmap` skill, briefs, permission settings, PR template, labels)
      + English docs incl. `CLAUDE.md` update (I6)
- [x] (1) `pytest` scaffold + shared module `framescout_core.py` (slug, `EXT`, profile
      loading/validation) with tests, no model download (A3, A9, part of I2)
      (done 2026-10-21)
- [x] (2) CI: GitHub Action running `pytest` on a Windows runner without torch/model
      download (part of I2) (done 2026-10-21)
- [x] (3) English UI and outputs, neutral example profiles (I7, I5) (done 2026-10-21)
- [x] (4) QuickGELU fix + `ENGINE` bump, cache rebuilt once (E1) (done 2026-10-21)
- [x] (5) Data-loss fixes: unique reference names (A1), robust `read_profiles` + `.bak`
      (A2), E6 (done 2026-10-21)

### P1 – Performance
- [x] Batching across images, parallel decoding, `Image.draft` (E2) (done 2026-10-21)
- [x] Installer option for CUDA torch, YOLO on GPU (A7, I3, E14) (done 2026-10-21; one
      GPU smoke run so far, I11)

### P2 – Robust runs
- [x] Engine writes a status/lock file (PID, phase, progress); the app reconnects after a
      reload and prevents parallel starts (A4, A5) (done 2026-10-21)
- [x] Persist settings in `settings.json` (A8) (done 2026-10-21; A8 itself is partly open)

### P3 – Search quality
- [x] Average the prompt ensemble, normalize scores per profile (E4, E5) (done 2026-10-23;
      evaluation limits: E20)
- [x] Solve the German-language problem: English search terms only, said in the app and
      the README (E3) (done 2026-10-23; multilingual CLIP or an "English search term"
      field were not chosen, multilingual model: E21)

Stronger and multilingual models moved to P4b (user decision in PR #13: evaluate them
on the user's home PC first).

### P3b – Agent context (before further features)
Smaller files to read per change, so implementer and reviewer agents keep less context
(added 2026-10-25 at the user's request, placed before the remaining P4 items); fresh
agents per workflow phase (I17, added 2026-10-26, placed before P4b).
- [x] Reflow `docs/ARCHITECTURE.md` into short lines and sub-sections (I14) (done 2026-10-26)
- [x] Split `framescout_core.py` into a package of modules per area, re-exporting the
      names; no behavior change (I15) (done 2026-10-26)
- [x] Fresh agents for review fixes and documentation updates instead of one growing
      implementer context (I17; workflow change decided by the user on 2026-10-26)
      (done 2026-10-26: `address-review` always a fresh implementer; code implementers
      hand docs to a fresh `docs-update` agent via a "Docs pending:" PR comment)
- [x] Split `BACKLOG.md` by state (open items, finished items, roadmap) so that one file
      is small enough to read (I22) (done 2026-10-27)

### P4 – UX
The item "Result gallery in the app, mark matches/copy them to a folder, "open folder",
ZIP export with thumbnails" is split into three pull requests, in this order (user
decision in PR #14):
- [x] (A) Result gallery in the app: the engine writes `results/results.json`; the app shows
      the last search as a thumbnail grid with "Open", "Folder", "Open gallery in
      browser" and "Open results folder", and marks profiles changed since (A12, part of A8)
      (done 2026-10-23; macOS/Linux untested: A19)
- [x] (B) Mark matches and copy them to a folder (A17) (done 2026-10-25; marks in
      `results/marks.json`, three states; feedback into the search: A20)
- [x] Cleanup of cache/thumbnails/orphaned HTML files and reference files (E7, E11, A14);
      never delete `results/marks.json` (A17) (done 2026-10-25; also E13, E23; HEIC/RAW
      split out into the next item by user decision)
- [x] Optional HEIC/RAW support (E25; new dependencies: a hold point) (done 2026-10-26 in
      PR #26; also AVIF; packages required by user decision, optional extras: E29)
- [x] Turn off Ultralytics' usage analytics and run-time package installs (E27, E28; own
      PR after E25, user decision at the PR #26 hold point) (done 2026-10-26; Hugging Face
      Hub requests per search: E31)
- [x] Several photo folders per search (A25; changes `results.json` and the CLI: a hold point)
      (done 2026-10-26 in PR #28; same folder by another path: A28, junctions: A29)

### P4b – Search models
- [x] Optional stronger models (ViT-B-16, ViT-L-14, SigLIP) with a CPU runtime note (E22;
      investigation, candidates and user decisions recorded there) (plumbing and three
      candidates marked "not evaluated" done 2026-10-26 in PR #31; evaluation: E32)

### P5 – Distribution
- [x] (A) Pinned dependencies (I12) (done 2026-10-26)
- [x] (B) Uninstall script (done 2026-10-27; follow-ups I19, I20, I21)
- [x] (C) Portable Python variant (done 2026-10-27; a private Python 3.14.9 in `.python\`
      for new installations, I20, I21 and I24 done; prebuilt movable bundle: I23)

### P5b – Workflow (added 2026-10-29, user decision in chat)
- [x] Review comments are verified on the PR and posted by the reviewer if the skill posted
      nothing; worktrees and `worktree-agent-*` branches are cleaned up as a fixed step of
      `/roadmap` (I26; open follow-ups: I27, I28, I29) (done 2026-10-29)

### P6 – Safety of user data (added 2026-10-27 from the open backlog)
- [x] (A) Concurrent profile edits no longer overwrite each other (A13) (done 2026-10-27;
      more than one backup generation: A30, deferred by user decision: single `.bak` kept)
- [x] (B) Deleting a profile: ask first, and decide what happens to its marks and copy
      folder (A8, A22; user decision, a stable profile id would be a `profiles.json`
      schema change = hold point) (done 2026-10-27, with A33 from its review; open
      follow-up: A34)
- [x] (C) Clean up unbound cache rows and marks (E8, A21; user decision 2026-10-28:
      renamed/moved photos count as new, no migration; open follow-ups: E37, A35)
      (done 2026-10-28)

### P7 – Offline and nothing outside the project folder
- [x] (A) No Hugging Face Hub request per search once the weights are cached, no symlink
      warning in `run.log` (E16 and E31 describe the same problem: close one as a
      duplicate; E33; check the behavior without internet, the first download must still
      work) (done 2026-10-28; open follow-up: E38)
- [x] (B) Model and config files stay under `.cache/`, also for manual runs (E9, I10; keeps
      the uninstall clean) (done 2026-10-29)

### P8 – Robust runs and galleries
- [x] (A) Skipped photos leave no gaps in the gallery (E12) (done 2026-10-30)
- [x] (B) Stopped runs leave no half-written galleries and temporary files (E24, E26)
      (done 2026-10-30; open follow-ups: E44, E45)
- [x] (C) A RAW file whose JPEG partner is broken is analyzed instead (E30)
      (done 2026-10-30; open follow-up: E46)
- [x] (D) The same photo folder by another path, and junctions inside a folder (A28, A29)
      (done 2026-10-30)

### P9 – App polish
- [x] (A) The photo folder is not scanned on every rerun (A6 and A27 are the same
      problem: close one as a duplicate; how stale a count may be is a UX decision)
      (done 2026-10-30)
- [x] (B) Raise the Streamlit minimum and switch to `width="stretch"` (A10)
      (done 2026-10-30)
- [x] (C) "Hide no match" keeps the pages stable, "Reset to defaults" for the AI settings
      (A24, A26) (done 2026-10-30)

### P11 – Safety of marks and cache (added 2026-11-02)
- [x] Backup of `marks.json` with a restore offer, and a cache health check (F1)
      (done 2026-11-02 in PR #60; follow-ups E50, A40)

### P12 – Lighter runs (added 2026-11-02)
- [x] (A) No person detector load when nothing needs analysis (F2)
      (done 2026-11-02 in PR #62)
- [x] (B) Free disk space check before installing and searching (F3)
      (done 2026-11-02 in PR #64; follow-ups I33, E51)
- [x] (C) "Keep the PC responsive" option, measured together with P10 (B) (F4)
      (done 2026-11-02 in PR #65; the effect is not measured yet: follow-up E52, with E17)

### P13 – Export (added 2026-11-02)
- [x] Export a result list as CSV / file list (F5)
      (done 2026-11-03 in PR #67; follow-ups A41, A42)

### P14 – Hygiene (`minor` items bundled per area, added 2026-11-02)
- [x] (A) Evaluation tool and workflow: E47, E48, I13, I28, I29
      (done 2026-11-03 in PR #68)
- [x] (B) App: A31, A32, A37, A39
      (done 2026-11-03 in PR #69)

### P15 – Orientation during runs (added 2026-11-03)
- [x] (A) Remaining-time estimate and a summary before the start (F12)
- [x] (B) "Check installation" self-test (F15)

### P16 – Hygiene (`minor` items bundled per area, added 2026-11-03)
- [x] (A) Evaluation tool: E36, E49, E51, I25 (done 2026-11-04 in PR #73)
- [x] (B) Engine and cache: E37, E39, E40, E44, E46, E50 (done 2026-11-04 in PR #74)
- [x] (C) App: A34, A38, A40, A41, A42, A43 (done 2026-11-04 in PR #77; A38 not verified in a browser, follow-up A45)
- [x] (D) Installer: I4, I16 (done 2026-11-05 in PR #78)

### P17 – Repository layout (added 2026-11-03)
- [x] Scoring module outside the package (I30) (done 2026-11-05 in PR #79)

### P18 – Repository layout, step 2 (added 2026-11-06)
- [x] Group the loose root files into `requirements/`, `assets/` and `docs/`, update every
      path in installer, CI, tests, skills and docs (I31; kind `code-risky`)

### P19 – Hygiene (`minor` items bundled per area, added 2026-11-06)
- [x] (A) Engine: E53, E54, E56, E57
- [x] (B) App: A44, F16
- [x] (C) Installer: I34, I35, I36 (kind `code-risky`)

### P20 – Cache variables (added 2026-11-06)
- [x] The app and the CLI honour cache variables the user set; the engine sets its defaults
      in `main()`, not on import; a `yolo11n.pt` in the working folder wins (E41, E42, A36;
      kind `code-risky`)

### P21 – Quick search (added 2026-11-06)
- [x] Quick search over the analyzed photos without a profile, result in `results/quick/` (F10)

### P22 – Find similar (added 2026-11-06)
- [x] "Find similar" from a result card, builds on P21 (F11)

### P23 – Workflow fixes (added 2026-11-12)
- [x] Reviewer verifies its findings are on the PR before the label swap; agent worktrees no
      longer block the user's manual test (I37, I38; kind `docs`)

### P24 – Hygiene: engine and core (added 2026-11-12)
- [x] A truncated HEIC/AVIF fails instead of becoming a black image; the quick search counts
      partners and the app's count consistently (E59, E61; done 2026-11-12, PR #96)

### P25 – Results view (added 2026-11-12)
- [x] (A) Review progress per profile and "jump to the first open photo" (F20; done
      2026-11-12, PR #98)
- [x] (B) Show which search text matched a result (F17; kind `code-risky`; done
      2026-11-12, PR #99)

### P26 – Analyze ahead (added 2026-11-12)
- [x] "Analyze photos now" and `--analyze-only` without a search (F18; done 2026-11-13, PR #100)

### P27 – Start (added 2026-11-12)
- [x] Start handles a busy port and an already running app (F22; done 2026-11-13, PR #101)

### P28 – UI/UX review (added 2026-11-12)
- [x] Assess the whole user interface and write the findings down, no rebuild; follow-up PRs
      are decided afterwards (F24; kind `docs`; done 2026-11-13, findings in
      `UI-REVIEW.md`, deleted by I51, follow-ups F27–F33)

### P29 – Detector weights (added 2026-11-12)
- [x] Log which detector weights file was loaded (E60)

### P30 – Mark colors (added 2026-11-13)
- [x] The mark colors apply again with the pinned Streamlit, checked in a browser (A49)

### P31 – Split `app.py` (added 2026-11-13)
- [x] Move the areas of `app.py` into modules without changing behavior, before the UI
      rebuild (A46) (2026-11-13)

### P32 – Run state (added 2026-11-13)
- [x] A state line next to the title and what a search still needs at the Start button (F27) (2026-11-14)

### P33 – Tabs and settings (added 2026-11-13)
- [x] (A) Five tabs: results on their own, storage maintenance in the settings, "Analyze
      ahead" in the search tab (F28) (2026-11-14)
- [x] (B) Group the AI settings (F32) (2026-11-14)

### P34 – Quick search in the results view (added 2026-11-13)
- [x] The result of a quick search or "Find similar" is an entry of the results selector
      (F34) (2026-11-14)

### P35 – Result card (added 2026-11-13)
- [x] One card for both views: equal cells, "Match"/"No" as the main buttons, the other
      actions in a popover, a visible mark state, full window width (F30) (2026-11-15)

### P36 – Results toolbar (added 2026-11-13)
- [x] One toolbar row above the photos, a pager below the grid, copy and export in a
      popover (F29) (2026-11-15)

### P37 – Review dialog (added 2026-11-13)
- [x] One photo at a time with a large preview in a dialog (F19) (2026-11-15)

### P38 – Shrink the backlog archive (added 2026-11-15)
- [x] Reduce `docs/BACKLOG-DONE.md` to one line per ID and adapt the "moved with its report"
      rule (I40; kind `docs`) (done 2026-11-15 in PR #118)

### P39 – Shrink the architecture document (added 2026-11-15)
- [x] Cut `docs/ARCHITECTURE.md` to what the code cannot say (I39; kind `docs`)
      (done 2026-11-15 in PR #119)

### P40 – Rules against unneeded complexity (added 2026-11-15)
- [x] Introduce the rules (a)–(e) in `CLAUDE.md`, the reviewer brief and the PR template (I47;
      kind `docs`)
      (done 2026-11-15 in PR #120)

### P41 – Lighter PR workflow (added 2026-11-15)
- [x] Fold the docs step into the implementer, reduce the labels, shorten the workflow texts
      (I41; kind `docs`; workflow rule change, decided 2026-11-15)
      (done 2026-11-16 in PR #122)

### P42 – Mixed-versions guard (added 2026-11-15)
- [x] Replace the guard by one version file checked by the installer and the start script
      (I42; kind `code-risky`; decided 2026-11-15) (done 2026-11-16 in PR #123)

### P43 – Package structure (added 2026-11-15)
- [x] Flatten `framescout_core/__init__.py` and the `framescout_scoring` package (I45; after P42)
      (done 2026-11-16 in PR #126)

### P44 – Simplify (added 2026-11-16)
- [x] Support Python 3.14 only: one CI job, no version fallbacks, shorter docs (I50; kind `code`)
      (done 2026-11-16 in PR #129)
- [x] Delete or shorten outdated documents: `docs/UI-REVIEW.md`, the closed ideas in
      `docs/IDEAS.md` (I51; kind `docs`; adapts the rule in `CLAUDE.md` → "Triage")
      (done 2026-11-16 in PR #130)

### P45 – Workflow (added 2026-11-16)
- [x] Subagents read their brief themselves instead of the orchestrator copying it (I49; kind `docs`)
      (done 2026-11-16 in PR #131)

### P46 – Interface follow-ups (added 2026-11-16)
- [x] Reasons for the other disabled run buttons (F37; kind `code`)
      (done 2026-11-16 in PR #133)
- [x] Hygiene bundle: pre-search count of partner photos, long captions, popover "More" closes,
      narrower popover "Export and copy" (A48, A51, F41, F43; kind `code`)
      (done 2026-11-16 in PR #134)
- [x] Second browser pass over the parts not looked at; findings become backlog items (A52; kind `docs`)
      (done 2026-11-16 in PR #135)

### P47 – Linux (WSL) (added 2026-11-16; private Python 3.14 like Windows, user decision)
- [x] `ubuntu-latest` in the CI matrix and fix what fails (F47 part 1; kind `code`)
      (done 2026-11-16 in PR #136)
- [x] `.sh` scripts for install, start, check and uninstall with a private Python 3.14 and its
      checksum (F47 part 2; kind `code-risky`; new download approved 2026-11-16)
      (done 2026-11-16 in PR #137)
- [x] Linux driver minimums, uninstaller paths, platform-specific messages (F47 part 3; kind
      `code`; the run in WSL2 is F48, not scheduled)
      (done 2026-11-16 in PR #139)

### P48 – Workflow and tests (added 2026-11-17)
- [x] State machine row for a review with 0 findings in the `/roadmap` skill (I52; kind `docs`) – 2026-11-17
- [x] Fix the cleanup test that fails when the temporary folder is a mount point (I53; kind `code`) – 2026-11-17

### P49 – Simplify the rare-case handling (added 2026-11-17)
- [x] List per module (`cleanup.py`, `uninstall.py`, `install_check.py`, `disk_space.py`) what
      defensive handling would go; the user decides the removal afterwards (I44 step 1; kind `docs`) – 2026-11-17 ([#143](https://github.com/enqii/frame-scout/pull/143))
- [x] Storage cleanup: replace the unbound-photo check by the simple root rule, drop options
      (a)-(f) (I44 step 2; kind `code-risky`; deletion rules and `NEVER_DELETED` stay) – 2026-11-17 ([#146](https://github.com/enqii/frame-scout/pull/146))
- [x] `uninstall.py`: drop `outside_leftovers`, the read-only retry and `_held_open` (I44 step 2;
      kind `code`) – 2026-11-17 ([#148](https://github.com/enqii/frame-scout/pull/148))
- [x] `install_check.py` and `disk_space.py`: drop the model-cache probe, merge the PyTorch
      texts, drop `_same_folder`; simple rule for `low_space` (I44 step 2; kind `code`) – 2026-11-17 ([#149](https://github.com/enqii/frame-scout/pull/149))

### P53 – Rules and project history (added 2026-11-17)
- [x] Rules in `CLAUDE.md` and the `/roadmap` briefs: no project history in code comments and
      docstrings, tests only for what is necessary (F54, F55; kind `docs`)
- [x] Remove the project history from `framescout_core/` and its tests (F54; kind `code`, no
      behavior change) – 2026-11-17 ([#153](https://github.com/enqii/frame-scout/pull/153))
- [x] Remove the project history from the engine, images, scoring, evaluation tool and the other
      root files, and their tests (F54; kind `code`, no behavior change) – 2026-11-17 ([#154](https://github.com/enqii/frame-scout/pull/154))
- [x] Remove the project history from `app.py` and `framescout_ui/`, and their tests (F54; kind
      `code`, no behavior change) – 2026-11-17 ([#155](https://github.com/enqii/frame-scout/pull/155))

### P54 – Feature review (added 2026-11-17)
- [x] List per module the features that could go or shrink, for the user's decision; `/triage`
      names at least one removal candidate per round (F56; kind `docs`) – 2026-11-17 ([#156](https://github.com/enqii/frame-scout/pull/156))

### P50 – Interface follow-ups 2 (added 2026-11-17)
- [x] Hygiene bundle: notices of "Export and copy" behind the popover, dangling " · " in a
      profile title, result cards in a narrow window, height of the "More" button
      (A55, A56, A57, A59; kind `code`) – 2026-11-17 ([#157](https://github.com/enqii/frame-scout/pull/157))
- [x] Tooltips that stay open and the squeezed header at 680–1100 px (A53, A54; kind `code`) – 2026-11-17 ([#158](https://github.com/enqii/frame-scout/pull/158))

### P51 – Excel-friendly CSV (added 2026-11-17)
- [x] "Separator: comma / semicolon" choice for the result export (F9; kind `code`) – 2026-11-17 ([#159](https://github.com/enqii/frame-scout/pull/159))

### P52 – Score distribution (added 2026-11-17)
- [x] Collapsed score histogram per profile with an additive `results.json` field (F53; kind
      `code`; the caption says scores are relative heuristics) – 2026-11-17 ([#160](https://github.com/enqii/frame-scout/pull/160))

### P55 – Browser check of the interface (added 2026-11-17)
- [x] Check the open parts of A52, A53 and A54 in a real browser: page change of the
      results, "Clean up storage" with entries, person crops, a long run, the state line at
      narrow widths (A58; kind `docs`) (done 2026-12-08; findings A60, A61)

### P56 – Simplify without losing a feature (added 2026-11-17)
- [x] Remove the leftovers in `cleanup.py`, the quick search and `run_status.py`: no
      feature lost (F57 C, E, F; kind `code`) (done 2026-12-08 in PR #166)

### P57 – Remove the own uninstaller (added 2026-11-17)
- [x] Remove `framescout_uninstall.py`, `framescout_core/uninstall.py`,
      `Uninstall-FrameScout.bat/.sh` and their tests; README and user guide say that
      uninstalling means deleting the folder, and what stays outside it (I57, F56 (2); kind
      `code-risky`; I19 is closed by it) (done 2026-12-08 in PR #167; finding I58)

### P58 – Simplify the photo scan and the RAW fallback (added 2026-11-17)
- [x] Remove the RAW fallback for truncated JPEGs and the path identities of the photo
      scan (F57 A, B; kind `code`) (done 2026-12-08 in PR #170)

### P59 – Drop the legacy names (added 2026-11-17)
- [x] One migration with a backup, then remove `Gesamtbild`, `results/vorschaubilder/`,
      `LEGACY_PHOTO_FOLDER`, the profile field `franchise` and the CLI option `--character`
      (I43; kind `code-risky`; breaking: `profiles.json` schema and CLI, decided 2026-11-17)
      (done 2026-12-09 in PR #171)
