# FrameScout – Backlog

Open work: known weaknesses and ideas, nothing is checked off here. Result of the code
analysis from 2026-10-20 (state v1.1), extended by every pull request since. IDs
(E = engine, A = app, I = installation/project, F = feature, taken over from
[docs/IDEAS.md](IDEAS.md)) are referenced in commits, pull requests and discussions.

- **Finished items** move to [docs/BACKLOG-DONE.md](BACKLOG-DONE.md) as one line
  (ID, title, date, PR link) when their PR is merged; the report is the PR description. An
  item finished without a PR keeps a short report. The ID stays valid (search both files).
- **The order of work** is in [docs/ROADMAP.md](ROADMAP.md). An item in this file that the
  roadmap does not name is not scheduled.
- **A new ID** is the next free number of its group: search both files, e.g.
  `rg -o "\*\*E\d+ " docs/BACKLOG.md docs/BACKLOG-DONE.md`, and take the highest plus one.
- **Status tags** are set by `/triage` (untagged = not triaged yet) and written in
  backticks before the ID, e.g. ``- [ ] `minor` **E39 – …**``:
  `ready` (clear scope, can be implemented now), `decision` (needs a user decision first;
  the item names the question), `hardware` (needs the home PC), `minor` (small or rare;
  bundled into a hygiene PR), `parked` (deliberately not planned now; the item gives the
  reason).
- **Ideas** (`docs/IDEAS.md`) become group F items only through `/triage`.

## Known weaknesses

### Engine (`framescout_engine.py`)

- [ ] `hardware` **E15 – No `Image.draft` with person detection:** since E2 photos are decoded at
      reduced scale only without person detection; with detection they keep full
      resolution, because a person crop in a group photo can be smaller than CLIP's
      224 px input after scaling. Drafting to a larger size (e.g. both edges ≥ 1280 px)
      would speed up the decoding of large photos (≥ ~10 MP), but changes the person crops
      and needs an evaluation with group photos (search quality) and possibly scaling the
      minimum crop size of 35×70 px with the draft factor.
- [ ] `hardware` **E17 – Thread counts are not tuned for small CPUs:** PyTorch uses up to 12 threads
      (`torch.set_num_threads(min(12, …))`, from the logical core count, also when the
      process may use fewer cores), and since E2 up to four decoding threads (two with
      person detection) preprocess crops with torch at the same time, YOLO included. On
      the 24-thread development PC pinned to 4 cores the E2 engine was still faster than
      before (200 photos: 33.5 s → 20.2 s without, 55.1 s → 45.6–47.7 s with person
      detection), but the gain with detection shrinks and timings are noisy (PR #7
      review). Fix idea: measure on a real 4–8 core machine; derive the torch threads from
      the cores the process may use and the decoding threads, or convert crops to tensors
      on the main thread. Measure E52 (the F4 low-priority option) in the same session.
- [ ] `hardware` **E18 – Person detection is still one photo per call:** since E14 YOLO runs on the
      CLIP device, but the decoding threads still call it one photo at a time under a lock,
      and with detection only two decoding threads run (`DETECTION_DECODE_THREADS`, chosen
      for the CPU and the memory of full-resolution photos). On a GPU, detection is fast
      and decoding may become the limit. Passing several photos per call is not a pure
      speed change: Ultralytics pads photos of different shapes in one call to a square
      (`LetterBox(auto=False)`) instead of the smallest rectangle, so the detected boxes
      and the person crops change → needs an evaluation of search quality first, and the
      gain can only be measured on a GPU. **Data (I11, PR #56, RTX 4070, ViT-B/32,
      4997 full-size camera JPEGs, 7 profiles, `--batch-size 16`):** with person detection
      348 s on CUDA (486 s on CPU), without 93 s on CUDA, so detection dominates a CUDA run
      and is the GPU bottleneck. Deferred from the roadmap item "YOLO on
      GPU" (PR #8, user decision).
- [ ] `hardware` **E20 – Search quality is measured on one collection only:** the evaluation of E4/E5
      (PR #11) used about 5,000 studio photos of cosplays from one convention, five
      text-only profiles (Joker, Harley Quinn, 2B, Group photo, Sword) and three with
      reference images, 12–47 hits each, so differences of a few hundredths are noise.
      The ensemble (E4) was not better for every profile (Harley Quinn: text-only AP@40
      0.515 → 0.472). Outdoor, object, animal or landscape photos are not measured; of
      the extra profiles, "Outdoor scene" could not have hits and "Group photo" was
      saturated, because the profiles were chosen without looking at the collection.
      Since 2026-10-26 (PR #32) the repository has reusable, documented tooling for such
      measurements (`framescout_eval.py`, E32) that supports several collections; the
      labels and scripts of PR #11 stay outside the repository. Keep this item open until
      a second, non-cosplay collection has been measured (choose its profiles after
      looking at a sample of the collection: profiles without hits or saturated ones say
      nothing).
      Next evaluation (e.g. for stronger models, E22, or a multilingual one, E21): look at
      a sample of the collection or ask the user first, and use a second, non-cosplay
      collection. The tooling (`evaluate.py`, labelling page, metrics) and the labels
      live outside the repo (now under `.tmp/eval-labels/` in the original checkout);
      consider a reusable, documented version.
- [ ] `decision` **E21 – No multilingual search:** FrameScout supports English search terms only
      (E3, user decision in PR #12: "consider a multilingual CLIP later"). Option: the
      OpenCLIP model `xlm-roberta-base-ViT-B-32` (`laion5b_s13b_b90k`) as an optional
      model choice next to OpenAI CLIP (default). Costs found in PR #12, not verified by a
      run: about 1.47 GB of weights plus about 10 MB of `xlm-roberta-base` config and
      tokenizer on the first use; a new dependency `transformers` (with `tokenizers`;
      Python 3.14 untested); its own image tower, so its own cache signature (`engine_id`, E22)
      and every photo analyzed once more (old rows stay, E11); roughly +1 GB RAM;
      analysis speed per photo about the same (same ViT-B/32 image tower); the default
      reference weight (0.3, E5) was tuned on OpenAI CLIP and must be evaluated again
      (E20). Model card: ImageNet 62.3 % (English), Italian ImageNet 43 % vs 21 % for an
      English B/32; no German figure. Other multilingual OpenCLIP models:
      `ViT-B-16-SigLIP-i18n-256` (about 1.48 GB), `nllb-clip-base` (about 2 GB). Builds
      on the model choice of the roadmap item "Optional stronger models" (E22): one more
      registry entry with `multilingual=True`, and the "in English" hint of the app and
      the user guide depends on the selected model. SigLIP 2 (a candidate of E22) has a
      multilingual tokenizer and training data and may cover this item as well; check
      it with German queries before adding `xlm-roberta-base-ViT-B-32`. A download and a
      new dependency are hold points. **Status after E22 (PR #31):** the registry and its
      `multilingual` flag exist, but all offered models are English-only and the "in
      English" hint does not depend on the model yet.
- [ ] `decision` **E29 – HEIC/RAW support as optional extras:** E25 made `pillow-heif` and `rawpy`
      required in `requirements/requirements.txt` (user decision at the PR #26 hold point; the user may
      want them optional later). Idea: a separate requirements file, a question in
      `Install-FrameScout.bat`, and the engine's existing fallback (formats without their
      package are skipped with a note). Roadmap candidate, not scheduled.
- [ ] `hardware` **E32 – The offered search models are not evaluated:** E22 offers ViT-B/16 and
      ViT-L/14 (DataComp-XL) and SigLIP B/16 next to the default, marked "not evaluated"
      (`SearchModel.evaluated`), because their search quality has not been measured.
      Follow-up PR of E22 (user decision: two PRs). **Tooling delivered 2026-10-26 in
      PR #32** (user decision: that PR builds only the tooling): `framescout_eval.py`
      (`run` / `pool` / `label` / `metrics`, `docs/DEVELOPMENT.md` "Evaluating the search models",
      ARCHITECTURE "Model evaluation tool") computes AP@40 per profile and model, a
      reference-weight sweep per model and supports several collections (E20); the engine
      got `--scores-file`. **Remaining (a later PR):** the user labels a pool on the home PC
      (Core i5-13600K, RTX 4070) for the cosplay collection and a second, non-cosplay one;
      then record the run metrics, choose the reference weight per model (0.3, E5), trim
      `MODELS`, set `evaluated`, and update the labels and the user guide. The tool itself was
      run with real models (E34, done). **First data (2026-11-01, PR #56, raw evidence,
      no conclusion drawn):** the user labelled 6 of 7 profiles of a local studio-event
      photo set (about 1600 pool photos; the profile "armor" was left unlabelled because it
      is very hard to judge). Mean AP@40 at reference weight 0.3: vit-b-32-openai 0.673,
      vit-b-16-datacomp 0.697, vit-l-14-datacomp 0.722, vit-b-16-siglip 0.739; the ranking
      of the models changes per profile, and the profile "group photo" had 146 of 146
      hits, so it is not informative. A second, non-specialized collection is still
      missing. A key trimmed from the registry falls back to the default with
      a warning in a user's `settings.json` (`read_settings`); its cache rows then count as
      "older version" in the cleanup. Search quality is a hold point.
- [ ] `hardware` **E38 – The online fallback and the first download are not runtime-tested:**
      `framescout_core.hub.model_cached` decides from the hub cache whether a model loads
      offline (E16, P7 A). An engine search ran with the default model only; SigLIP
      (`vit-b-16-siglip`) loaded offline with its tokenizer from a complete cache in a
      Python check (PR #41 review), and with an empty cache the offline errors of open_clip
      and of the SigLIP tokenizer were checked to take the fallback (`hub_file_error`). The
      fallback after an incomplete cache (`load_with_hub_fallback` going online and
      downloading what is missing) and the first download into an empty cache were covered
      by unit tests only, since a real run downloads at least 605 MB. Verify on the home PC
      (P10 A, next to E34) and fix what shows up. Found in the PR of E16.
- [ ] `hardware` **E43 – `yolo_weights` returns a path in `.cache/ultralytics/` without creating the folder
      (not verified):** Ultralytics should create the parent folder when it downloads to that
      path, but this was not run; if it does not, the first download fails. Check on the first
      download into an empty cache (P10 A, next to E38) or create the folder in
      `yolo_weights`/the engine. Review of PR #42, finding 10. Since PR #89 (P20) the app still
      pre-creates `.cache/ultralytics` when it sets `YOLO_CONFIG_DIR` itself; a user's own
      `YOLO_CONFIG_DIR` is not pre-created by the app (Ultralytics creates its config folder on import).
- [ ] `hardware` **E52 – The effect of `--low-priority` is not measured:** F4 lowers the engine's
      process priority and keeps one or two cores out of the PyTorch threads (`torch_threads`,
      also for the person detector), but neither the
      slowdown of the search (CPU and GPU) nor the gain in responsiveness of other programs
      (e.g. a second CPU-heavy task running at the same time) was measured. Measure it on the
      home PC together with E17 (P10 B); from the results adjust how many cores
      `torch_threads` leaves free, or also lower the decoding threads (E2), which are not
      reduced now. Found in F4 (PR #65).
- [ ] `decision` **E64 – The feature cache signature still names the detector weights only by
      the name given:** `feature_signature` records `--yolo-model` as given, not which file
      `yolo_weights` loaded (see E60, which only logs the file). A run with fine-tuned weights
      of the same name, or a relative path from another working folder, reuses the person crop
      embeddings of another detector. Option: put the resolved path or a hash of non-cache
      weights into the signature (cache invalidation for those runs: a hold point,
      `ENGINE_TEMPLATE`/`tests/test_signature.py` untouched until decided). Split off from E60.

### App (`app.py`)

- [ ] `parked` **A19 – "Open" and "Folder" are checked on Windows only:** the gallery buttons of P4
      (A) open a photo with `os.startfile` and select it with the shell function
      `SHOpenFolderAndSelectItems` (checked on Windows 11 from the app in a browser,
      also with a space and a comma in the path; `explorer /select,` did not select a file
      with a comma). On macOS (`open`, `open -R`) and Linux (`xdg-open`, which opens the
      folder without selecting the file) they are untested. They act on the computer the
      app runs on, which is the user's own as long as the app listens on `127.0.0.1`.
      The same holds for "Open target folder" of A17, whose default target uses
      `~/Pictures` outside Windows (untested).
- [ ] `decision` **A20 – Marks do not feed back into the search:** marks (A17) are only used to copy
      matches. Photos marked as match could serve as extra reference images and photos
      marked as no match as "not this" examples of a profile, e.g. by lowering the score
      of photos similar to the rejects. This changes search quality, so it needs a local
      evaluation set first (hold point). Out of scope of P4 (B) (user decision on A17).

- [ ] `decision` **A35 – A drive letter now used by another disk counts as reachable:** e.g. a USB
      disk that got the letter of an earlier disk, or a network drive mapped to another
      share; the photos of the earlier disk then look unbound and are offered by "Cache
      entries of unbound photos" and "Marks of unbound photos". The same on POSIX: the root
      of every path is `/`, which always exists, so the photos of an unmounted mount (e.g.
      `/mnt/nas`) look unbound (review of PR #40, findings 1 and 2). Mitigated in PR #40:
      the category lists its folders with their photo counts and its help asks to check
      them, and (user decision) neither category is selected by default any more. Idea:
      record the volume serial number (or mount) per root, which changes the cache or a
      side file (hold point). Found in the PR of E8. Since I44 (PR #146) the photos of a
      missing or empty folder are not checked, so the POSIX case of an empty or missing mount
      point is covered. Remaining: the reused drive letter, another disk mounted at the same
      mount point, and an unmounted mount point that still holds any entry (e.g. a marker
      file or files a sync tool wrote there), which counts as filled (review of PR #146).
- [ ] `decision` **A47 – Decide the frontend framework before distribution (simplification):** a large
      part of `app.py` works around Streamlit's rerun model (session-state keys for every
      widget, fragments, `cached_*` functions keyed by mtime/size, notices carried over
      reruns). Before P5 (distribution) decide once whether Streamlit stays or a small local
      server with a static HTML frontend replaces it (the galleries are HTML already). Notes
      for the decision: size and start time of the bundle, the effort of a rewrite against the
      code that would go away, and what the tests can check then. Product decision and new
      dependency (hold point). Found on 2026-11-12 in a simplification review.
      Triage 2026-11-13: decided separately and later; the UI rebuild P32–P37 stays within
      Streamlit. **Question:** Streamlit or a local server with an HTML frontend.
- [ ] `ready` **A60 – A page change below the results grid leaves the view at the bottom:** after
      "Next page", "Previous page" or "Go to the first undecided photo" below the grid, the
      scroll position stays where it was, so the user sees the last cards of the new page and
      has to scroll up through all 48 to reach its first one (at 420 px width about
      25,000 px). The page box above the grid does not have the problem. Found in the browser
      check of A58.
- [ ] `ready` **A61 – "takes up to under 2 min" in the search summary:** with all photos analyzed, the
      line before a search reads "… writes the galleries, which takes up to under 2 min at
      the speed of earlier searches": the short duration "under 2 min"
      (`framescout_core/estimate.py`, `duration_text`) follows "up to". Found in the browser
      check of A58. Triage 2026-12-14: goes away with the time estimate in roadmap P61 (F57 D).

### Installation / project

- [ ] `parked` **I2 – Tests are incomplete (umbrella; parked: tests are added with each item):**
      open are tests for cache signature reuse and scoring, tests of `app.py` itself (e.g.
      Streamlit's `AppTest`, which needs Streamlit in CI), a repeatable, committed browser
      check (a script or a tool such as Playwright, a new dependency), a test of the `.bat`
      files and a smoke test with real models.
- [ ] `decision` **I9 – CI action pins are updated by hand only:** `.github/workflows/tests.yml`
      pins `actions/checkout` and `actions/setup-python` to commit SHAs (with a version
      comment). That avoids moved tags, but security and runtime updates
      (e.g. a Node.js deprecation on the runners) only arrive when someone bumps
      the SHAs. Options: periodic manual bump, or Dependabot for `github-actions`.
      Dependabot opens its own PRs outside the one-PR-per-roadmap-item workflow, so
      this is a workflow decision → hold point.
- [ ] `hardware` **I11 – The CUDA path is untested on a fresh install and on other GPUs:**
      what remains: a fresh `Install-FrameScout.bat cuda` (about 2.5 GB download; the
      `.venv` already had `cu130`, and only a dry run of the torch step was done), `cu126`
      and the support limits in `framescout_core.torch_build.CUDA_BUILDS` (not verified), other GPUs
      and several GPUs (check which one `cuda`, device 0 in CUDA's order, uses when the
      build cannot use all of them), and the app's device choice with a CUDA build on a
      real search (the settings tab was only seen in headless Edge).
      (partly done: user-approved runs on the home PC from the main checkout, NVIDIA GeForce
      RTX 4070 with 12 GB, driver 616.56, `.venv` with torch 2.14.1+cu130, Python 3.14.
      2026-10-21: 300 synthetic 1600×1200 JPEGs, `--device cuda` and `cpu`, both exit 0,
      embeddings identical up to float16. 2026-11-01, PR #56: 400 synthetic photos (JPEG,
      HEIC, PNG), CUDA 22 s vs CPU 34 s, without person detection 13 s vs 21 s, `--device
      auto` picks CUDA for CLIP and YOLO; then 4997 real full-size JPEGs (about 13 GB) with
      7 profiles: CUDA 348 s, CPU 486 s, CUDA without person detection 93 s. Full-image
      embeddings are identical (minimum cosine 1.000000); YOLO boxes differ slightly
      between devices, so person crops differ (9253 vs 9249 crops; best-matched crops mean
      cosine 0.99977) and the top 20 of a profile overlaps 19 to 20 of 20 between the
      devices. The installer's torch step was run dry (no argument keeps `cu130`, `cuda`
      recognises the RTX 4070 with compute capability 8.9, `cpu` would replace it); all four
      search models and the evaluation tool ran on CUDA with real models. The speed numbers
      feed E18 and P10 (B).)
- [ ] `decision` **I23 – No prebuilt movable bundle:** a user still needs the internet and about
      3 GB (CPU) or 6 GB (CUDA) of downloads, and the FrameScout folder cannot be moved
      after the installation (`.venv` refers to `.python` by absolute path; running the
      installer again after a move downloads all packages again). Option (c) of
      P5 part C, not implemented by user decision: a ZIP with the private Python, `.venv`
      and all packages that runs from any folder (e.g. a relocatable environment without
      absolute paths in `pyvenv.cfg`, or the embeddable package with `._pth`). Notes for a
      decision: the size (a CPU build several hundred MB, a CUDA build several GB); the
      licenses of the redistributed binaries have to be checked and their texts shipped –
      the CUDA runtime libraries in the CUDA wheels of PyTorch (NVIDIA's terms for
      redistribution), codec libraries bundled in wheels such as x265 in `pillow-heif` (GPL)
      and LibRaw in `rawpy` (LGPL/CDDL); who builds and hosts the bundle. Needs a user
      decision. Found on 2026-10-27 in P5 part C.
- [ ] `decision` **I32 – Repository layout, step 3: entry points in a package (breaking):** move `app.py`,
      `framescout_engine.py`, `framescout_eval.py` and
      `install_torch.py` into a package (e.g. `src/framescout/`, started with
      `python -m framescout.engine`). This changes the documented CLI call
      `python framescout_engine.py`, the Streamlit start command and the `.bat` files, so it is
      a hold point (breaking change, folder rename): decide first whether thin wrappers stay in
      the root for a transition period. Best done after I30 and I31 (both done). Found on 2026-10-30 in a
      review of the folder structure.
- [ ] `hardware` **I33 – Measure the CUDA install size for the disk space check:** the
      unpacked size of the CUDA build of PyTorch and pip's peak space use are not measured;
      `TORCH_INSTALL_SPACE['cuda']` (3 GB download, 6 GB installed) is an estimate. Measure on
      the home PC and correct it; could go into the rest of I11. Found in F3 (PR #64).
- [ ] `parked` **I46 – One place for dependencies: `pyproject.toml` with a lock file (simplification):**
      versions live in `requirements/requirements.txt`, `requirements-dev.txt`,
      `constraints.txt`, as constants in `framescout_core/torch_build.py` and
      `portable_python.py`, with tests that compare them. A `pyproject.toml` with a lock file
      (e.g. `uv.lock`) would be one source; `uv` could also download the private Python and
      choose the CPU/CUDA index, replacing parts of `Install-FrameScout.bat`,
      `install_torch.py` and `portable_python.py`. New tool and download in the installer
      (hold point); check the offline behavior, the checksum of the `uv` download and the
      clean uninstall first. Found on 2026-11-12 in a simplification review.
      Triage 2026-11-15: parked until the distribution (P5) is due; new tool in the installer.
- [ ] `minor` **I56 – Project history in `.github/workflows/tests.yml` (F54 rest):** four
      comments still name backlog IDs (F47, E4/E5, I9, I50). The agents' GitHub token has no
      `workflow` scope, so a push that changes a workflow file is rejected; the user removes
      the four IDs by hand (the reasons stay: "on Linux", "which needs numpy", "change the
      SHA and its version comment together", "the private Python that Install-FrameScout.bat
      downloads"). Found on 2026-11-17 in PR #154. Size XS.

- [ ] `ready` **I58 – Streamlit asks for an e-mail address and writes `~/.streamlit` on the first start:**
      `streamlit_args` (`framescout_core/app_instance.py`) runs Streamlit with
      `--server.headless false` but without `--server.showEmailPrompt false`, so the first start
      on a computer without `~/.streamlit/credentials.toml` shows Streamlit's e-mail prompt in the
      start window and waits for Enter, then writes that file into the user profile (seen on the
      WSL2 test machine: a 21-byte file from the day of the first Linux start). It is the one file
      the app writes outside its folder on every computer, so deleting the folder does not remove
      it (the user guide names it). Fix: pass `--server.showEmailPrompt false`; check on Windows
      that no `%USERPROFILE%\.streamlit` appears, then drop it from the user guide's list. Found
      on 2026-12-08 in PR #167. Size XS.

### Features (from [docs/IDEAS.md](IDEAS.md))

- [ ] `decision` **F6 – "Not this" search texts per profile:** a profile "red car" also ranks
      toy cars or posters high; A20 covers rejected marks, but there is no way to say up front
      what a motif is not. Sketch: an optional "Exclude texts" field per profile; in
      `framescout_scoring` a crop's score drops by a weighted z-scored similarity to the best
      exclude text (`z_text - λ·max(0, z_exclude)`); the engine encodes them like custom
      prompts, no cache change. Affected: `app.py`, profile validation and `search_fingerprint`,
      `framescout_scoring`, `framescout_engine.py`, `assets/profiles.example.json`, tests, user
      guide. Risks: CLIP handles negation poorly, so it must be a separate query; a too strong λ
      buries real matches. **Question:** additive optional `profiles.json` field (schema change)
      and search quality (λ tuned on a local evaluation set, E32/E20). Size M.
- [ ] `decision` **F7 – Group near-duplicate and burst shots in the results:** bursts fill
      result pages with the same moment. Sketch: group ranked photos of one folder whose cached
      full-image embeddings have cosine ≥ ~0.95, show the best as the card ("+6 similar",
      expandable); numpy only; toggle "Group similar photos"; marking a group card could offer
      "apply to all in group". Affected: `framescout_scoring`, engine and
      `framescout_core.results.result_card` (additive `group` field in `results.json`, check the
      format-version rule of A25), `app.py` gallery, HTML gallery, tests. Risks: the threshold
      depends on the model; different people in the same pose could merge, so a group must stay
      expandable and never hide a photo. **Question:** gallery behavior and the default on/off.
      Size M.
- [ ] `decision` **F8 – Exclude subfolders and filter by date:** large trees contain folders
      never wanted (`_exports`, `edited`, `Screenshots`), and the user often knows roughly when
      a motif was shot. Sketch: in the "Photo source" tab, folder-name glob patterns to skip and
      a date range (EXIF `DateTimeOriginal` when cheap, else mtime), applied at scan time; the
      cache is untouched; engine options `--exclude`, `--date-from/--date-to`; skip counts in
      the log. Affected: `framescout_core` (scan/filter), `framescout_engine.py`, `app.py`
      (`setting_<name>` widgets), `settings.json`, user guide, tests. Risks: reading EXIF for
      every photo slows the scan (only when a date filter is set); copies inside excluded
      folders vs. the A17 check. **Question:** mtime vs. EXIF as the date; additive CLI options
      and `settings.json` keys. Size M.
- [ ] `decision` **F13 – Keep the previous search results:** every search replaces `results.json`
      and the galleries, so a worse result cannot be compared with the earlier ranking. Sketch:
      before `publish_export` replaces them, move the previous `results.json` and galleries to
      `results/history/<run end timestamp>/`, keep the last N runs (setting); the results view
      gets a "Run" selectbox (latest by default, older runs read-only); thumbnail cleanup keeps
      what a kept run links, "Clean up storage" lists old runs. Affected: `framescout_core`
      (export/publish, cleanup, `read_results`), `framescout_engine.py`, `app.py`, user guide,
      `docs/ARCHITECTURE.md`. Risks: disk use; the move must be as safe as the E24 publish; marks
      are per photo and profile, not per run. **Question:** number of runs kept, default on/off;
      new `results/` folder. Size M.
- [ ] `decision` **F14 – Export and import a search profile as one file:** a profile (texts plus
      reference images) cannot be moved to another PC or shared except by copying parts of
      `profiles.json` and `references/` by hand. Sketch: "Export profile" writes a ZIP with a small
      JSON (fields, format version) and the reference images; "Import profile" validates like
      `load_profiles`, gives a taken name a free suffix, stores references through
      `reference_folder` (never overwriting, A1) and saves through the locked save (A13).
      Affected: `framescout_core` (bundle read/write, `zipfile`, tested incl. path traversal),
      `app.py` (profile tab), user guide. Risks: an imported ZIP is untrusted: reject absolute or
      `..` member names, cap sizes and file counts, accept only `EXT` suffixes; reference images
      may show people (say so in the guide). **Question:** the contents of the new bundle format
      (no `profiles.json` schema change). Size M.
- [ ] `decision` **F33 – HTML gallery parity with the app:** the gallery has a fixed dark theme,
      no marks, no paging and no way back to the navigation. **Options:** (a) light/dark by
      `prefers-color-scheme`, file name first, link to the top; (b) also show marks (baked in at
      export, stale afterwards); (c) leave it a plain export. Affected:
      `framescout_engine.py`, user guide. F24 review §5. Size S–M.
      Triage 2026-11-13: not decided; assess again after F30, because in the browser pass the
      gallery (seven equal columns over the full width) was easier to scan than the app.
- [ ] `parked` **F36 – A folder dialog for the photo source:** the photo folders are a text
      area; the path has to be typed or pasted. Streamlit has no folder dialog. Sketch: a
      "Choose folder" button that opens the system dialog on the PC the app runs on.
      **Question:** how, without a new dependency (e.g. `tkinter`, if the private Python of
      the installer ships it; check first) and whether a dialog opened by the server process
      is acceptable. Affected: `app.py`, user guide. Found in the browser pass of 2026-11-13.
      Size S. Triage 2026-11-17: parked, because `tkinter` in the private Python is unchecked and
      a dialog from the server process is unreliable on Linux/WSL.
- [ ] `decision` **F45 – The best crop outlined in the large preview:** this part of F19 is not
      done, because neither the results nor the feature cache store a crop's box (the engine
      computes it in `crops_for` and keeps only label and embedding). Sketch: store the person
      box (relative coordinates) in the cache rows and in the result cards (`result_card`, an
      optional key), then draw it in the review dialog. **Question:** a cache signature or a
      new column and a result format change (hold point). Affected: `framescout_engine.py`,
      `framescout_core`, `framescout_ui/review.py`, user guide. Found in F19. Size M.
- [ ] `hardware` **F48 – One full search in WSL2:** run the Linux scripts of F47 on the home PC
      (WSL2, Ubuntu): install, start, a full search with the CPU build, then with CUDA (needs the
      Windows NVIDIA driver; unverified); fix what shows up, record the result in
      `docs/ARCHITECTURE.md` → "Verified status". Needs F47 PR 2 first. Progress 2026-11-16:
      one full search with the CPU build ran in WSL2 (Ubuntu) through the app: 4997 photos,
      3 profiles, 0 errors, about 5 minutes (lock and log timestamps), three HTML galleries
      written, results shown in the app. Still open: CUDA, `Check-FrameScout.sh`,
      opening a gallery in the browser. For the CUDA run (F47 part
      3): that nvidia-smi in WSL2 reports the Windows driver's number (WSL is compared with
      the Windows minimums of `CUDA_BUILDS`), and whether the Linux CUDA wheels pull in packages that
      `requirements/constraints.txt` does not pin (e.g. `nvidia-*`, `triton`; the CPU
      environment in WSL2 has only pinned packages).
- [ ] `decision` **F49 – Choose which profiles a search runs:** a search always scores and exports
      every profile, so refining one profile replaces the other profiles' results too. Sketch: a
      checkbox "Include in the next search" per profile (default on), stored as a list of
      skipped profile names in `settings.json` (not `profiles.json`), a note in the summary before
      the start, the engine gets a filtered profile file or `--only-profile`; the results of
      skipped profiles stay, so `results.json` needs a merge rule. Affected:
      `framescout_ui/profiles.py`, `framescout_ui/run.py`, `framescout_core/settings.py`,
      `framescout_core/results.py`, maybe `framescout_engine.py`, user guide, ARCHITECTURE.
      Risks: results of different runs side by side must be visible per profile; interacts with
      F13; a renamed profile must not stay skipped. **Question:** merge semantics of `results.json`
      and a new CLI option. Size M. Idea of 2026-11-16.
- [ ] `ready` **F50 – Quick search with an example image:** "Find similar" works only from a result
      card, so a single outside example picture needs a profile and a full search. Sketch: an
      optional image upload next to the quick search text; the engine embeds only that image
      (model load, no analysis of the folders) and ranks the analyzed photos, alone or with the
      text through the reference weight; the upload lives in `results/quick/`, replaced by the next
      quick search, never copied into `references/`. Affected: `framescout_ui/run.py`,
      `framescout_core/quick.py`, `framescout_engine.py`, user guide, ARCHITECTURE. Risks: the quick
      search then needs a model load and the progress/stop handling of a run; HEIC/RAW uploads need
      the decoders; artwork-to-photo comparisons stay unreliable (caption). Size M. Idea of
      2026-11-16; not on the roadmap by user decision.
- [ ] `ready` **F51 – Recent quick search texts:** the quick search remembers only the last text.
      Sketch: keep the last 10 distinct texts in a small JSON file in `results/quick/` (atomic
      write; an unreadable file is ignored with a warning, never replaced), a selectbox above the
      text field, and "Save as profile" through the locked profile save (`ProfilesChangedError`,
      A13; a taken name gets a suffix). Affected: `framescout_core/quick.py`, `framescout_ui/run.py`,
      user guide, ARCHITECTURE (does cleanup keep the file). Size S. Idea of 2026-11-16; not on the
      roadmap by user decision.
- [ ] `decision` **F52 – Reuse analyses after the photo library moved:** cache rows are keyed by the
      resolved path, so a new drive, a renamed top folder or a changed drive letter makes every
      photo "not analyzed" (hours on a CPU-only PC). Sketch: for a photo without a valid row, copy
      the embeddings of a row of the same signature whose file is gone and whose name, size and
      `mtime_ns` are equal (old row stays until "Clean up storage"; marks are not moved, A21);
      the log says "N analyses reused from moved photos". Affected: `framescout_engine.py`, a
      helper tested on a temporary SQLite file, ARCHITECTURE ("Feature cache"). Risks: a wrong
      match silently gives a photo another photo's embedding; needs mtime-keeping copies; an index
      on size for 100,000 rows. **Question:** the match rule (a content hash would change the
      cache format). Size M. Idea of 2026-11-16.
- [ ] `decision` **F56 – Feature review: what FrameScout really needs (recurring):** after I44 most
      of the size is features (about 11,500 lines of code, 15,400 of tests). Sizes below are
      code plus tests, rounded. **List of 2026-11-17** – per feature: lines, who uses it, what
      goes or shrinks, what it costs to give up. The user decides each line (remove / shrink /
      keep); a decided line becomes its own backlog item or roadmap PR.
      *Candidates to remove (largest saving first):*
      (1) **Evaluation tool** (`framescout_eval.py`, `framescout_core/evaluation.py`,
      `assets/framescout_eval_page.html`, `--scores-file` of the engine; about 1,420 + 1,010
      tests = 2,400): used only to pick search models (E32/P4b, paused; the only model-choice
      evidence so far is one home-PC run). Keep it until P4b has run, or remove it and
      re-create it from git if model choice returns. Gives up: measuring models and labelling.
      (2) **Own uninstaller** (`framescout_uninstall.py`, `core/uninstall.py`,
      `Uninstall-FrameScout.bat/.sh`; about 550 + 706 tests = 1,250): a portable install with
      everything in one folder (`.python`, `.venv`, `.cache`, `results`) is removed by deleting
      the folder; the uninstaller adds a confirmation, a running-app check and a report.
      Gives up: a guided, safe delete (user data such as photos is never inside the folder).
      (3) **Linux scripts** (`*.sh`, `tests/test_linux_scripts.py`; about 270 + 395 = 670):
      never run end to end (F48), maintained in step with every `.bat` change. Keep only if
      Linux/WSL2 use is wanted.
      (4) **Legacy names** (I43: `Gesamtbild`, `vorschaubilder/`, `franchise`, `--character`,
      `LEGACY_PHOTO_FOLDER`; spread over about 15 files, 150-250 lines plus tests): removal
      needs one migration, a breaking change; decided per name in I43.
      (5) **Quick search / "Find similar"** (`core/quick.py`, engine `--quick-query`/`--like`,
      UI parts; about 270 + 120 + 635 tests = 1,000): a second result folder (`quick/`) and
      its own cleanup rules. Heavily useful for exploring, but not needed for the profile
      search. Gives up: instant search without a profile.
      *Candidates to shrink:*
      (6) **Storage cleanup** (`core/cleanup.py`, `ui/cleanup.py`, `core/cache_check.py`;
      about 1,415 + 1,476 tests = 2,900, the largest area): shrink to "delete old results" and
      "delete cache rows of other models" without per-photo classification; F57 (C) names
      leftovers inside it. Never touches `NEVER_DELETED`. Gives up: fine-grained reclaim.
      (7) **Install check** (`core/install_check.py`, `framescout_check.py`,
      `Check-FrameScout.*`, `core/disk_space.py`; about 710 + 760 tests = 1,470): after I44 it
      is lean; "reinstall" is the usual fix anyway, so the separate Check script and the
      version/constraints comparison could go, keeping only the disk-space check.
      (8) **Time estimate** (`core/estimate.py`, throughput records, "finishing" speeds; about
      335 + 414 tests = 750): shrink to a plain "N of M photos" progress (F57 D).
      (9) **Copy / export** (`core/copying.py`, `core/exporting.py`, `ui/copy_export.py`;
      about 540 + 500 tests = 1,040): CSV and file list are cheap; the saved target folders
      and the collision handling of copying could shrink to "copy to a folder".
      (10) **Marks** (`core/marks.py`, `ui/marks.py`, review dialog `core/review.py`,
      `ui/review.py`; about 800 + 960 tests = 1,760): marks (match / no match) feed copy,
      export and cleanup; the backup and restore of `marks.json` (F1) and the review dialog
      are the optional part.
      (11) **Process priority, offline hub loading, app instance lock** (`core/priority.py`,
      `core/hub.py`, `core/app_instance.py`, `framescout_start.py`; about 470 + 700 tests =
      1,170): small user-visible gains each ("Keep the PC responsive", no Hub request, one app
      per folder); the priority option is unmeasured (see its docstring).
      (12) **Model list** (`core/models.py`, 4 models; E32/E21): trimmed together with P4b.
      *Keep (core, not for removal):* search engine and cache, signature, scoring, photo scan
      with RAW pairing, profiles and references, HTML export, run lock/status, installer and
      PyTorch build selection, settings, results gallery.
      `/triage` got a fixed step in the same PR: name at least one removal candidate per
      round (extends the I47 rule; candidates come from this list). Affected: `docs/BACKLOG.md`,
      `.claude/skills/triage/SKILL.md`. Risks: removing features users rely on. Decided
      2026-11-17: the list goes on the roadmap (P54). Decided 2026-11-17: line (2) (own
      uninstaller) is removed (I57, roadmap P57; done 2026-12-08 in PR #167); all other lines
      stay open. Decided 2026-12-14: line (8) (time estimate) shrinks to "N of M photos" (F57 D,
      roadmap P61). **Question:**
      which of the other numbered lines go or shrink. Size S (list, done in P54), then M–L per decision. Idea of 2026-11-17.
- [ ] `ready` **F57 – Second simplification round after I44:** functions that grew through chains
      of review follow-ups (rough line counts, tests about twice as many): (A) RAW fallback for
      truncated JPEG partners (E46 → E53 → E57, about 200 lines: `jpeg_scans_missing`, the
      per-thread strict loading in `framescout_images.py`, the truncated/retry part of
      `RawFallback`; E30 stays; gives up: a truncated JPEG with a RAW partner is analyzed with
      its gray rest); (B) path identities in the photo scan (A28, A37, about 80–100 lines;
      simple rule: follow folder links, visit each folder once by `realpath`, loop protection
      stays; gives up: a hard-linked photo or one share listed by drive letter and UNC path is
      searched twice); (C) `cleanup.py` leftovers (about 120 lines: `_file_system_now`,
      `project_temp_cleanup`, the `_PROBES` reuse, the `marks_profiles` category, the legacy
      `vorschaubilder/` galleries); (D) time estimate "finishing" speeds and throughput records
      (F12/F16, about 80 lines; product decision); (E) quick search `quick_scope_text` and
      `like_scan_path` (E61, about 60 lines); (F) `run_status.started_in_time` (about 15
      lines). Kept on purpose: the marks backup (F1), the re-check under the run lock before a
      deletion, `NEVER_DELETED`, the root probe (I44), RAW+JPEG pairing, `broken_files` (A40).
      Affected: `framescout_core/photos.py`, `framescout_images.py`, `framescout_engine.py`,
      `cleanup.py`, `marks.py`, `estimate.py`, `quick.py`, `run_status.py`, their tests, docs.
      Risks: (A) and (B) change which photos are analyzed or counted. Decided 2026-11-17: (C), (E), (F) go in
      roadmap P56, (A) and (B) in P58 (both remove); (D) stays open as `decision` (product
      decision: keep or shrink the time estimate). Decided 2026-12-14: (D) shrinks the time
      estimate to a plain "N of M photos" progress (roadmap P61; A61 goes with it). (C), (E), (F) done 2026-12-08 in
      [PR #166](https://github.com/enqii/frame-scout/pull/166); (A), (B) done 2026-12-08 in
      [PR #170](https://github.com/enqii/frame-scout/pull/170) (the per-thread strict loading
      stays for E59's HEIF/AVIF). Size
      M (all letters: about 550 lines of code and 1,000–1,200 of tests less). Idea of
      2026-11-17.
- [ ] `ready` **F58 – Show the generated search texts in the profile form:** name and context
      become four generic English texts and the features two more (`generic_prompts`), but the
      form never shows them, so users repeat them in custom texts or do not see why a nickname
      ranks poorly. Sketch: a collapsed, read-only "What FrameScout searches for" under the
      profile fields lists the generated and custom texts exactly as the engine encodes them,
      built with the same `framescout_core.profiles` function (one function, so preview and
      engine cannot drift). Affected: `framescout_ui/profiles.py` (the engine only if the
      function is not shared yet), user guide "Search profiles". Risks: a longer profile tab
      (A50), so collapsed; it must not look editable. Hold point: none. Size S. Ideas of
      2026-11-23 (2) and 2026-12-14 (2).
- [ ] `ready` **F59 – Duplicate a profile:** trying a variant means re-entering every field and
      uploading the references again. Sketch: "Duplicate" creates "<name> (copy)" (next free
      name and slug) with the same fields; reference images are copied under new unique names
      into the new profile's folder, never shared; marks are not copied. Saved through the
      locked profile save (A13, A30). Affected: `framescout_ui/profiles.py`,
      `framescout_core/profiles.py`, `framescout_core/references.py` (tested with `tmp_path`),
      user guide. Risks: never overwrite an existing reference or profile; a failed copy must not
      leave a half-created profile. Hold point: none. Size S. Ideas of 2026-11-23 (3) and
      2026-12-07 (5).
- [ ] `decision` **F60 – "Must also show" texts per profile (AND search):** custom texts are
      combined by their best match (OR), so "dog on a beach" ranks dogs anywhere and empty
      beaches high. Sketch: an optional second text list per profile, scored in
      `framescout_scoring` as the minimum of the z-scored similarities (on the full image, since
      a person crop rarely shows the second motif), combined with the main text score; encoded
      like custom prompts, no cache change. Affected: `framescout_scoring`, `framescout_engine.py`,
      `framescout_core/profiles.py` (validation, `search_fingerprint`), `framescout_ui/profiles.py`,
      `assets/profiles.example.json`, ARCHITECTURE "Scoring", user guide, tests. Risks: the gain
      over one well-written sentence is unproven; the min may bury photos with one small motif.
      **Question:** design it together with F6 ("not this"), one mechanism for both; search
      quality (evaluation set first) and `profiles.json` schema are hold points. Size M. Ideas
      of 2026-11-23 (5), 2026-12-07 (6) and 2026-12-14 (5).
- [ ] `decision` **F61 – Matches per folder in the results:** in a library sorted by shoot or
      event the user wants to know which folders contain the motif; a flat grid of 150 cards
      over 40 folders hides it. Sketch: a collapsed "By folder" list (first path level below each
      photo folder, count of shown cards, best rank), sorted by count; a click filters the grid
      (display-time filter like "Hide photos marked as no match"); hidden when there is one
      folder only. No engine or format change. Affected: `framescout_ui/results.py`, a grouping
      helper in `framescout_core/results.py` (tested), user guide. Risks: counts only the top N
      (say so); a filtered grid reflows pages (A24). **Question:** placement in the results
      toolbar (UX). Size S–M. Ideas of 2026-12-07 (2) and 2026-12-14 (3).
- [ ] `ready` **F62 – Leave out system, recycle bin and thumbnail cache folders in the photo
      scan:** USB disks and NAS shares hold `$RECYCLE.BIN`, `System Volume Information`, `@eaDir`
      (Synology thumbnails) and `.Trash-<uid>`; the scan walks them, so deleted photos and
      low-resolution copies come back as results. Sketch: a short fixed list of folder names the
      scan never enters, unless the user chose that folder itself; the scan's log line names how
      many were left out. No setting (own exclusions stay F8). Affected:
      `framescout_core/photos.py`, `framescout_core/names.py`, a scan test, ARCHITECTURE (search
      pipeline), user guide. Risks: real photos in a folder of that name are no longer searched,
      so the list names only folders that tools write themselves; their cache rows stay until
      "Clean up storage". Hold point: none (list decided in triage 2026-12-14). Size S. Idea of
      2026-11-30 (1).
- [ ] `ready` **F63 – Report search texts that the search model cuts off:** CLIP reads at most 77
      tokens (SigLIP fewer) and open_clip silently cuts the rest, so a long custom text or
      features field searches for less than written. Sketch: the engine counts the tokens with
      the tokenizer it already loads and logs per profile which texts were cut and the last
      words kept; the app shows the line like other engine warnings. Affected:
      `framescout_engine.py`, user guide (writing search texts). Risks: open_clip and Hugging
      Face tokenizers report lengths differently (one small helper per kind; a pure helper on
      token lists is testable without torch). Hold point: none (message only). Size S. Idea of
      2026-11-30 (2).
- [ ] `ready` **F64 – Ask before searching a whole drive or the user profile folder:** choosing
      `C:\`, `D:\` or `%USERPROFILE%` by mistake analyzes program icons and browser caches, grows
      the cache by gigabytes and fills the results with screenshots. Sketch: when a photo folder
      is a drive root or the home folder itself, the start button asks once for a confirmation;
      subfolders are never asked about; the CLI is unchanged. Affected:
      `framescout_core/photos.py` or `paths.py` (a pure check, tested), `framescout_ui/run.py`,
      user guide. Risks: a dedicated photo disk sees one extra question. Hold point: none. Size
      S. Idea of 2026-11-30 (7).
- [ ] `ready` **F65 – Undo the last mark:** with "Hide photos marked as no match" on, a mis-click
      on "No" makes the photo vanish at once (A24 reflow), and finding it means paging through
      the results. Sketch: the last few mark changes of the session stay in `st.session_state`;
      "Undo last mark" in the results toolbar writes the old state back through the marks API
      under its lock, skipping with a notice if the mark changed in between (another tab).
      Nothing new on disk; lost on a browser reload (tooltip); not in the HTML gallery. Affected:
      `framescout_ui/results.py`, `framescout_ui/marks.py`, possibly a helper in
      `framescout_core/marks.py` (tested), user guide. Hold point: none. Size S. Idea of
      2026-12-07 (1).
- [ ] `ready` **F66 – Keep the log of the previous run:** `start_run` truncates `run.log`, so a
      quick second try erases the log of the failure. Sketch: rename `run.log` to
      `run.previous.log` before the start (replacing the older one); the run area offers both;
      "Clean up storage" treats it like `run.log`. If the rename fails (file held open on
      Windows), the run starts as today with a notice. Affected: `framescout_ui/run.py`,
      `framescout_core/cleanup.py`, `.gitignore`, ARCHITECTURE (run lock and status, user files),
      user guide; `CLAUDE.md` names the new user file. Hold point: none. Size S. Idea of
      2026-11-30 (6).
- [ ] `ready` **F67 – Copy a diagnostic summary for a bug report, with personal paths removed:**
      reporting a problem means collecting versions, device, model and the end of `run.log` by
      hand, and `run.log` holds absolute photo paths and the user name. Sketch: "Copy diagnostic
      summary" next to "Check installation" shows a code box with the version file,
      Python/torch/torchvision versions, CUDA and GPU name, model, person detection, photo count
      and the last ~50 log lines, with the home folder, photo folders and project folder replaced
      by `%USERPROFILE%`, `<photos-1>`, `<project>`; nothing is sent anywhere. Affected:
      `framescout_core/install_check.py` (redaction tested), the check area in `framescout_ui`,
      user guide. Risks: redaction cannot catch every personal string (file or profile names);
      the UI says "check the text before posting it". Hold point: none. Size S. Idea of
      2026-11-23 (1).
- [ ] `ready` **F68 – An install log for failed installs:** when `Install-FrameScout.bat` fails,
      the reason scrolls past in a console the user closes. Sketch: the installer writes its
      steps and the pip/download output to `install.log` (one previous run kept as
      `install.log.1`) and the final error names the file; same in `Install-FrameScout.sh`; the
      user guide's troubleshooting points to it and asks to remove the user name before sharing.
      Affected: `Install-FrameScout.bat`/`.sh`, `install_torch.py` (tee-like pass-through, so
      progress bars stay visible), `.gitignore`, user guide, ARCHITECTURE (project folder).
      Risks: batch redirection can hide progress; the log holds local paths. Not on the roadmap:
      the `.bat` change needs a Windows check. Size S. Idea of 2026-12-07 (7).
- [ ] `ready` **F69 – Free disk space check before copying matches:** copying hundreds of
      full-size or RAW photos to a nearly full drive fails photo by photo after part of the work.
      Sketch: before "Copy to folder", sum the sizes of the photos not already in the target (by
      name and size, "about") and call `framescout_core.disk_space.low_space` for the target; if
      too low, say how much is needed and free and let the user copy anyway. Affected:
      `framescout_core/copying.py` (tested with `tmp_path`), `framescout_ui/copy_export.py`, user
      guide. Risks: free space on network shares can be reported wrong (warn, never block). Hold
      point: none. Size S. Idea of 2026-12-14 (6).
- [ ] `hardware` **F70 – A smaller batch instead of a failed run when the GPU runs out of memory:**
      `--batch-size` is fixed, so a CUDA out-of-memory error on a small GPU stops the run after
      minutes. Sketch: the embedding loop catches `torch.cuda.OutOfMemoryError`, empties the CUDA
      cache, halves the batch size for the rest of the run and repeats the failed batch (at 1 the
      error stands); the log names the new size. Affected: `framescout_engine.py`, ARCHITECTURE
      (known quirks), user guide. Risks: a half-finished batch must not be cached twice or
      skipped. Hold point: verifiable only on an NVIDIA GPU (home PC). Size S–M. Idea of
      2026-11-30 (3).
- [ ] `hardware` **F71 – Keep the PC awake during a long search:** Windows' sleep timer suspends a
      PC during an hours-long CPU analysis, so an overnight search may not progress. Sketch:
      while analyzing, the engine calls `SetThreadExecutionState(ES_CONTINUOUS |
      ES_SYSTEM_REQUIRED)` through `ctypes` and clears it at the end or on a stop (the display
      may turn off); no effect on Linux/WSL; a setting "Keep the PC awake while analyzing"
      (default on) passes `--keep-awake`/`--no-keep-awake` (additive CLI option). Affected:
      `framescout_engine.py`, settings and command line in `framescout_core`,
      `framescout_ui/settings.py`, user guide, ARCHITECTURE. Risks: a laptop on battery drains.
      Hold point: runtime check on Windows (home PC). Size S. Idea of 2026-12-07 (4).
- [ ] `decision` **F72 – Try a profile on a sample before the full analysis:** on a first search
      over tens of thousands of photos the CPU analysis runs for hours before the user sees
      whether the profile finds anything. Sketch: `--sample N` (default off) picks N photos at
      random (fixed seed per folder list, so a retry reuses the cached ones), analyzes and ranks
      only them, labelled "sample of N of M photos"; the app offers "Try on 500 photos" next to
      Start; the rows are normal cache rows. Affected: `framescout_engine.py`, settings command
      line and run status in `framescout_core`, `framescout_ui`, CLI contract tests,
      `docs/DEVELOPMENT.md`, user guide. Risks: z-scores over a sample are noisier; a sample
      result replaces `results.json` and must not be mistaken for a full one. **Question:**
      worth a new CLI option and button (additive)? Size M. Idea of 2026-12-07 (3).
- [ ] `decision` **F73 – Reference weight per profile:** `reference_weight` is global, but one
      profile has sharp photos of the motif and another has artwork whose match to photos is
      weak. Sketch: an optional per-profile weight (shown only with references) overriding the
      global setting; `search_fingerprint` and `results.json` record the weight used. Affected:
      `framescout_core/profiles.py`, `framescout_ui/profiles.py`, `framescout_engine.py`,
      `framescout_scoring`, `assets/profiles.example.json`, ARCHITECTURE, user guide, tests.
      Risks: one more knob in a long form (A50, F56). **Question:** `profiles.json` schema
      (additive) and a ranking change are hold points. Size S–M. Idea of 2026-12-14 (4).
- [ ] `decision` **F74 – "No match" for the rest of a page, with undo:** marking 20+ wrong cards
      per page one by one makes users stop marking. Sketch: "Mark the open photos of this page
      as no match" in the results toolbar touches only open photos (never a match), in one
      atomic write, followed by an undo notice kept in `st.session_state`. Affected:
      `framescout_ui/results.py`, `framescout_ui/marks.py`, `framescout_core/marks.py`
      (several marks at once, tested), user guide. Risks: one mis-click changes many marks
      (marks are user data); the page reflows (A24). **Question:** another toolbar button (UX);
      builds on F65's undo. Size S–M. Idea of 2026-11-30 (5).
- [ ] `minor` **F75 – Which search texts actually find something:** a custom text that never wins
      still costs a query. Sketch: a collapsed line per search text above a profile's results
      ("best text for 37 of the top 150"), counted at display time from the cards'
      `best_query`; texts at 0 get "may not help this search" (never "remove"). Affected:
      `framescout_ui/results.py`, a counting helper in `framescout_core/results.py` (tested),
      user guide. Risks: 0 wins does not mean useless; quick search and older results show
      nothing. Hold point: none. Size S. Idea of 2026-12-14 (1).
