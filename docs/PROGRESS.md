# Progress

## Phase 0: Setup and toolchain proof (≈25 min)
- [x] `.venv` with Python 3.12, `pyproject.toml` with src layout, exact pins, editable install
- [x] `.gitignore`, ruff, mypy, pytest config
- [x] Package skeleton; `python -m synapse --help`
- [x] `scripts/vendor_three.py`: vendor three.js from npm registry
- [x] Playwright + Chromium setup
- [x] `visual.py` + `check-visual` command
- [ ] Placeholder `site/index.html` with glowing object → screenshot `00-toolchain.jpg`
- [x] CI (`ci.yml`) and Pages (`pages.yml`) workflows
- [x] Doc templates; `docs/ENVIRONMENT.md`
- [x] ADR-001 stack; ADR-002 test and visual-check strategy

## Phase 1: Sources and corpus (≈35 min)
- [x] `notes.py`, `config.py`, `sources/markdown.py` with fixture vault
- [x] `sources/wikipedia.py` tested on recorded API responses
- [x] Real ingest for demo Wikipedia corpus
- [x] `docs/DATA.md`, `results/snapshot.json`
- [x] ADR-003 demo corpus selection

## Phase 2: The semantic map (≈45 min)
- [x] `text.py` + tokenizer cases; `embed.py`; `layout.py`; `clusters.py`; `edges.py`; `export.py`; `searcheval.py`
- [x] Build demo package; write quality results
- [x] ADR-004 text representation; ADR-005 3D layout; ADR-006 clustering; ADR-007 display edges

## Phase 3: The scene (≈60 min)
- [x] `index.html`, `css/style.css`, `js/main.js`, scene modules, test hooks
- [ ] Visual check with at least two iterations
- [x] ADR-009 rendering approach

## Phase 4: Brain view (≈45 min)
- [x] `brain.py` and export; `results/brain_neighbourhood.json` (pending demo rebuild)
- [x] `js/scene/shell.js`, `js/scene/view.js` (morph), view toggle
- [ ] Visual check: `01-brain.jpg` and `02-galaxy.jpg`
- [x] ADR-008 Brain view

## Phase 5: Exploration (≈45 min)
- [x] Raycasting, hover, select, side panel, legend, keyboard shortcuts (in `js/main.js`)
- [x] `js/graph.js`, `js/tween.js`
- [ ] Visual checks `03-hover.jpg`, `04-selected.jpg`, `07-legend-solo.jpg`
- [x] JavaScript unit tests (36 tests: random, tween, graph, text, search)

## Phase 6: Search and the thought pulse (≈45 min)
- [x] Write and commit `eval/search_queries.yaml`
- [x] `js/text.js`, `js/search.js`, search UI, thought pulse (`js/pulse.js`)
- [x] `python -m synapse eval`; browser parity (pending Playwright)
  - LSA hit@5=0.167, TF-IDF hit@5=0.500 — H4 fails
- [ ] Visual check `05-search-pulse.jpg`
- [x] `docs/EVALUATION.md`; ADR-010

## Phase 7: Cinematic polish and robustness (≈40 min)
- [x] Intro boot sequence; About modal; reduced motion; responsive
- [ ] Final look pass with full visual check
- [x] WebGL fallback; loading progress; favicon; OG tags

## Phase 8: Personal mode, README and study guide (≈50 min)
- [x] `configs/my-brain.example.yaml`
- [x] `scripts/reproduce.sh`
- [x] README with hero screenshot (pending screenshot)
- [x] Clean-clone check (79 Python tests, 36 JS tests, ruff, mypy, fixture build — all pass)
- [x] GLOSSARY complete
- [x] `docs/STUDY_GUIDE.md` in Dutch

## Blockers
- Shared lock `/tmp/heavy-jobs.lock` held by fifteen-minute-city download (Overpass API down). Visual checks and eval queued.

## Optional Phases (after Phase 8)
- [ ] X1: Showcase video
- [x] X2: Time and recency (brightness modulation from file mtime)
- [x] X3: Repository preset (README hubs + Python docstring extraction)
- [x] X4: Smaller search index (SYN2 int8 quantization: 74% reduction projected)
- [x] X5: Neural embeddings (sentence-transformers for layout, LSA for search)

## Owner Tasks
- [ ] Owner: Enable GitHub Pages (Settings → Pages → Source: GitHub Actions)
- [ ] Owner: Judge smoothness and frame rate on a real GPU with `?debug=1`
- [ ] Owner: Check CI on GitHub after first push
- [ ] Owner: Final screenshots or video for LinkedIn
