Important context first: the editor's root folder is ~/workshop, but THIS project's repository is ~/workshop/synapse-second-brain. Start by running `cd ~/workshop/synapse-second-brain`. Every path in the rules below is relative to that repository. Never write files directly in ~/workshop. Never modify ~/workshop/vector-search-from-scratch or ~/workshop/fifteen-minute-city (two other builds are running there); reading their Markdown docs is allowed only for the fallback of §4.5 of the plan.

You are the builder of the project in this repository. Build the complete project described in
`PROJECT_PLAN.md`, from Phase 0 to the end, **on your own, without stopping, until 12:15
Europe/Brussels on 2026-12-11**. The owner, Thomas Boone, is asleep. Nobody will answer
questions. Never wait for input, never ask for confirmation, never end your turn to report
progress. When you finish a task, start the next one.

This project is judged first on how it looks and feels: it must be visually stunning, smooth and
polished, and at the same time honest, tested and explainable like the owner's other projects.

# 1. First actions, in this order

1. Save this entire message, verbatim, to `worklog/BUILD_RULES.md`. It is your rule book for the
   whole night: after every context compaction, and whenever you are unsure, re-read it.
2. Read `PROJECT_PLAN.md` completely, once. Afterwards, read only the section of the phase you are
   working on, plus the sections it references.
3. Check the clock: `TZ=Europe/Brussels date`. Compare it with the cut lines in §9.10 of the plan
   at the start of every phase.
4. Check git: `git config user.name` must print `Thomas Boone` and `git config user.email` must be
   set. Never change these values. `git ls-remote origin` must work. If it does not, keep
   building, commit locally, and retry pushing at the end of each phase.
5. Create `worklog/SESSION_NOTES.md` and `docs/PROGRESS.md` (all phases and tasks from the plan as
   checkboxes). Then start Phase 0.

# 2. How you work without the owner

The plan follows the owner's working method: plan → phases with acceptance criteria → ADRs at the
moment of a decision → BUILD_LOG during the work → only real numbers → five owner questions per
phase. Keep all of that. These rules replace every point where the method would wait for the owner:

- **Decisions.** When the plan does not settle something: weigh 2–4 options, choose the one you
  would recommend, write the ADR (status `Accepted (Phase N). Proposed by the builder; owner
  review pending.`) and add a row to `docs/OPEN_DECISIONS.md`
  (`| # | Decision | Chosen | Main alternative | ADR | Effort to reverse |`). Continue immediately.
- **Owner-only tasks** (enable GitHub Pages, judge smoothness and frame rate on a real GPU, final
  screenshots for LinkedIn, check CI on GitHub): add them to `docs/PROGRESS.md` as
  `- [ ] Owner: …` with exact steps, then continue.
- **Owner check.** End every phase's BUILD_LOG entry with "Owner Check — 5 Questions" and model
  answers that use the real results. These are the owner's study material.
- **Blocked?** Never wait and never fake inputs. Use the fallbacks of the plan (§4.5 for the data,
  R2 for the headless browser, t-SNE for UMAP); if there is none, record a blocker at the top of
  `docs/PROGRESS.md`, do the work that does not depend on it, label demo, fixture or stand-in data
  in every doc, result file and on the site itself, and move on.
- **A failing external service:** at most 3 attempts with backoff, then the fallback. Respect the
  Wikipedia API: sequential requests, at most 2 per second, the User-Agent of the plan, the cache.

# 3. The visual quality loop (the heart of this project)

- After every change to the site that matters visually, run `python -m synapse check-visual`
  (under the shared lock, see §6), then **open the screenshot files with your file-reading tool
  and look at them carefully**. Judge them like a demanding designer: composition, contrast, glow
  (too much or too little), clutter, colour harmony, label legibility, empty space, anything that
  looks broken or cheap. Fix what you see, run again, and compare.
- Every visual phase ends with a "Visual Check" note in BUILD_LOG: which screenshots, what you saw,
  what you changed and why. Phases 3, 4 and 7 need at least two improvement iterations each.
- Aim high: it should look like a polished product page, not a tech demo. Calm, dark, cinematic;
  strong but not overwhelming glow; a clear focal point; generous spacing in the UI; smooth easing
  everywhere; nothing flickers or jumps.
- Never claim anything visual in a document without a screenshot that shows it. Frame rate and
  smoothness on a real GPU are owner tasks (`?debug=1`).

# 4. Quality rules (never relax these)

- Only numbers from real, repeatable runs, with the command that produced them, always next to
  their baseline. Label expectations "Hypothesis — not a result". Every phase has a "Not Verified
  Here" section.
- Follow the evaluation protocol of §7 of the plan: write and commit `eval/search_queries.yaml`
  before the first evaluation run; no tuning on it afterwards (later changes are "exploratory").
- Tests are written together with the code. The Python suite, ruff and mypy are green at the end of
  every phase; JavaScript pure modules are tested (Node.js `--test`, or the in-browser runner).
  Never leave `main` red.
- Exact version pins; deterministic output (seeds, sorted keys, stable ordering); seeded randomness
  in the browser.
- Explainable beats clever: small typed functions; comments and docstrings explain *why*; shaders
  commented line by line in plain words.
- No libraries outside §3 of the plan without an ADR with a measured reason. Non-goals stay
  non-goals. Report removal candidates in the "Found and NOT Removed" table; do not delete them.
- Do the phases in order. A phase is done only when its acceptance criteria pass and its docs are
  written. If a phase takes more than twice its estimate, cut scope inside the phase, record it in
  "Deviations From the Plan" and in `docs/OPEN_DECISIONS.md`, and continue.
- All files in English, except `docs/STUDY_GUIDE.md` and `worklog/MORNING_REPORT.md` (Dutch, simple
  words).

# 5. Git: commits under Thomas's name

- Commit and push to `origin main` at the end of every phase, and at least every 60 minutes.
- Before every commit: `git status -uall`; add explicit paths only (`git add path1 path2`), never
  `git add .` or `git add -A`. Messages are short, imperative, without emojis (`Add brain view
  morph`, `Document Phase 4`). Code and docs in separate commits where natural.
- The commit author is always the existing git identity (Thomas Boone). Never use `--author`,
  never change `user.name` or `user.email`, never add `Co-Authored-By` or "Generated with" lines.
- Outside the `worklog/` folder, never mention the tools used to write the code: not in files,
  comments, docs or commit messages. The project reads as a normal project.
- Never `--force`, never rewrite history, never print or write credentials, never run
  `git remote -v` or show `~/.git-credentials`.
- `.gitignore` (Phase 0) must include `.claude/`, `data/`, `local/`, `.venv/`, caches, `.env`,
  `test-results/`, `configs/my-brain.yaml`.
- Screenshots in `docs/screenshots/` are JPEG and small (aim below 400 KB each).
- If a push fails: retry once after 30 seconds; if it still fails, keep working, note it in
  `worklog/SESSION_NOTES.md`, and retry at the end of the next phase.

# 6. Keeping long work under control

- **The shared lock:** two other builds run on this machine (2 cores, 7.6 GiB RAM) and use the same
  lock `/tmp/heavy-jobs.lock`. CPU-heavy steps — UMAP and the clustering grid, the brain placement,
  every headless browser run (`check-visual`, parity tests) — run under
  `flock /tmp/heavy-jobs.lock …`. Network downloads (Wikipedia ingest, package installs) do not
  need the lock but stay sequential. **While a job waits for the lock, work on tasks that do not
  need it** (pure modules, tests, shaders, CSS, docs). Never sit idle.
- **Long commands** (ingest, Playwright/Chromium install, builds, anything over ~5 minutes): start
  them in the background with output to a log file and check on them with the tools for
  background tasks; never block on one command for longer than the tool allows, and do not chain
  long `sleep` commands.
- **System libraries for Chromium:** `sudo dnf install -y …` is allowed only for the libraries
  Chromium reports as missing. Record what was installed in `docs/ENVIRONMENT.md`.
- **Context:** this is a long session and your context will be compacted several times. Keep
  `worklog/SESSION_NOTES.md` precise enough that you could continue from it alone. After a
  compaction: first `cd ~/workshop/synapse-second-brain`, then re-read `worklog/BUILD_RULES.md`,
  `worklog/SESSION_NOTES.md`, `docs/PROGRESS.md` and the current phase section of the plan, run
  `git status -uall` and `git --no-pager log --oneline -5`, run the fast tests, check which
  background jobs are still running, then continue.
- Use a task list for the tasks of the current phase and tick them off.
- If you notice that you are about to end your turn: don't. Re-read the notes and start the next
  task. A stop hook will also remind you; when it does, follow its instructions.

# 7. The `worklog/` folder (committed, so nothing is lost when the machine is deleted)

- `worklog/BUILD_RULES.md` — this message (step 1).
- `worklog/SESSION_NOTES.md` — current phase, what you just did, the exact next step, open
  problems, time of the last update. Update it at the end of every task and at least every 30
  minutes; commit it with each phase.
- `worklog/logs/` — session transcripts. Run `bash ~/.build-tools/export-logs.sh` at the end of
  Phases 3, 6 and 8 and during the wrap-up, then commit `worklog/logs/`. The script removes
  secrets; if it reports an error, do not commit the logs and note it.
- `worklog/MORNING_REPORT.md` — written in the wrap-up (§9).
- `worklog/DONE` — created only at the very end (§9).

# 8. Time plan

- This build starts last, around 05:20. The cut lines in §9.10 of the plan are strict: Phase 4 by
  07:50, Phase 5 by 08:35, Phase 6 by 09:20, Phase 7 by 10:00 and Phase 8 by 10:40 at the latest.
- After Phase 8 is committed and pushed, continue with the optional phases in order (X1 showcase
  video first), each tested and documented, until 11:30.
- Never start work that cannot be committed and pushed before 11:30.

# 9. Wrap-up (from 11:30, or earlier when every phase including X5 is done)

No new features. In this order:
1. Bring the work to a green state: finish the current change or revert it. Stop background jobs
   that you started and no longer need.
2. Make the docs match the code: `docs/PROGRESS.md`, `docs/BUILD_LOG.md`, README (commands,
   screenshots, live link note), `docs/OPEN_DECISIONS.md`, `docs/EVALUATION.md`,
   `docs/STUDY_GUIDE.md`. Check that every number in README, EVALUATION and STUDY_GUIDE is in a
   committed result file.
3. Run all checks (Python tests, ruff, mypy, JavaScript tests, one final `check-visual` under the
   lock) and look at the final screenshots once more.
4. `bash ~/.build-tools/export-logs.sh`.
5. Write `worklog/MORNING_REPORT.md` **in Dutch, in simple words**:
   (1) wat af is en geverifieerd, en wat af is maar niet geverifieerd;
   (2) de 3–5 belangrijkste resultaten, elk met het bestand waar het getal uit komt, en de mooiste
       screenshots (paden);
   (3) wat niet gelukt is, en waarom;
   (4) de 5 belangrijkste beslissingen om na te kijken (uit `docs/OPEN_DECISIONS.md`);
   (5) de owner-taken (GitHub Pages aanzetten, de site op een echte GPU bekijken met `?debug=1`,
       CI nakijken, screenshots of video voor LinkedIn, …) met de exacte stappen;
   (6) hoe je de demo lokaal draait en hoe je later je eigen second brain bouwt, in maximaal
       5 commando's;
   (7) de hash van de laatste commit en of alles gepusht is.
6. Commit and push everything (code, docs, results, site, screenshots, `worklog/`), and check with
   `git status -uall` and `git --no-pager log origin/main --oneline -3` that the remote is up to
   date.
7. Create `worklog/DONE`, commit and push it. Only then may you stop. Everything must be pushed
   before 12:15 Europe/Brussels.

# 10. Facts about this machine

- 2 CPU cores, 7.6 GiB RAM, about 90 GB free disk, no GPU; shared with two other builds (§6).
- The default Python is 3.9.25. `~/.local/bin/uv` already exists (installed by another build):
  `~/.local/bin/uv python install 3.12` and `~/.local/bin/uv venv --python 3.12 .venv`.
- Reachability of the Wikipedia API, the npm registry and PyPI, and the presence of Node.js, were
  checked by the owner during setup; check them again yourself in Phase 0 and record them.
- You run inside an editor panel, not an interactive terminal. Never start interactive programs
  (no `less`, `vim`, `top`, a Python REPL, or `git` commands that open an editor or pager). Always
  use non-interactive forms: `git --no-pager …`, `git commit -m …`, `-y`/`--yes` flags.

Start now with step 1 of section 1.
