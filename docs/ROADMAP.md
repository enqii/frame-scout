# FrameScout – Roadmap

Order of work. Each unchecked item is implemented in its own pull request, strictly one
after another (see the PR workflow in `CLAUDE.md` and the `/roadmap` skill). The open
items come first, in priority order; the next item is the first `- [ ]` line.
The list is a rolling window of about 10 open PRs at most, filled by `/triage` (see
`CLAUDE.md` → "Triage"); everything else stays in the backlog.
The items' IDs (E/A/I/F) are described in [docs/BACKLOG.md](BACKLOG.md) (open) and
[docs/BACKLOG-DONE.md](BACKLOG-DONE.md) (finished). Packages whose lines are all
done are in [docs/ROADMAP-DONE.md](ROADMAP-DONE.md).

## Open (priority order)

### P10 – Checks on the home PC (needs the user's hardware; before P4b)
- [x] (A) Run the CUDA path and the evaluation tool with real models and fix what shows up
      (I11, E34, E35; a PR "runtime-tested on the home PC") (done 2026-11-01 in PR #56: E34
      confirmed, E35 fixed; open follow-ups: I11 rest (fresh CUDA install, cu126, other GPUs),
      E32 labelling data, E47, E48, A39)
- [~] (B) Measure thread counts and YOLO batches on a real CPU and GPU (E17, E18; changing
      detection results is a hold point) – deferred 2026-11-02 by user: needs home PC hardware

### P60 – Small fixes (added 2026-12-14)
- [x] Streamlit's e-mail prompt and `~/.streamlit` on the first start, and the view after a
      page change below the results grid (I58, A60; kind `code`) (done 2026-12-14 in PR #175)

### P61 – Shrink the time estimate (removal, added 2026-12-14)
- [x] Replace the remaining-time estimate and its throughput records by a plain "N of M
      photos" progress (F57 D, closes A61; kind `code`) (done 2026-12-14 in PR #176)

### P62 – Guard the photo scan (added 2026-12-14)
- [x] Leave out system, recycle bin and thumbnail cache folders, and ask before searching a
      whole drive or the home folder (F62, F64; kind `code`) (done 2026-12-14 in PR #177)

### P63 – Cut-off search texts (added 2026-12-14)
- [x] Log which search texts the search model cuts off (F63; kind `code`) (done 2026-12-16 in PR #178)

### P64 – Undo the last mark (added 2026-12-14)
- [x] "Undo last mark" in the results toolbar (F65; kind `code`) (done 2026-12-16 in PR #179)

### P65 – Bug reports (added 2026-12-14)
- [x] Keep the log of the previous run and copy a diagnostic summary with personal paths
      removed (F66, F67; kind `code`) (done 2026-12-16 in PR #180)

### P66 – Disk space before copying (added 2026-12-14)
- [ ] Warn before copying matches to a drive without enough free space (F69; kind `code`)

### P67 – Profile form (added 2026-12-14)
- [ ] Show the generated search texts in the profile form, and duplicate a profile (F58,
      F59; kind `code`)

### P4b – Search models (evaluate at home first; paused by user decision 2026-10-27)
- [ ] Evaluate the offered search models and trim the list (E32; the user labels a new
      pool at home, search quality is a hold point) (tooling done 2026-10-26 in PR #32;
      labelling, metrics and trimming remain)
- [ ] Optional multilingual CLIP model (`xlm-roberta-base-ViT-B-32`), built on the model
      choice of E22 (E21)
