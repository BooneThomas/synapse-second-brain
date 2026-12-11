# Progress

## Phase 0: Setup and toolchain proof (≈25 min)
- [ ] `.venv` with Python 3.12, `pyproject.toml` with src layout, exact pins, editable install
- [ ] `.gitignore`, ruff, mypy, pytest config
- [ ] Package skeleton; `python -m synapse --help`
- [ ] `scripts/vendor_three.py`: vendor three.js from npm registry
- [ ] Playwright + Chromium setup
- [ ] `visual.py` + `check-visual` command
- [ ] Placeholder `site/index.html` with glowing object → screenshot `00-toolchain.jpg`
- [ ] CI (`ci.yml`) and Pages (`pages.yml`) workflows
- [ ] Doc templates; `docs/ENVIRONMENT.md`
- [ ] ADR-001 stack; ADR-002 test and visual-check strategy

## Phase 1: Sources and corpus (≈35 min)
- [ ] `notes.py`, `config.py`, `sources/markdown.py` with fixture vault
- [ ] `sources/wikipedia.py` tested on recorded API responses
- [ ] Real ingest for demo Wikipedia corpus
- [ ] `docs/DATA.md`, `results/snapshot.json`
- [ ] ADR-003 demo corpus selection

## Phase 2: The semantic map (≈45 min)
- [ ] `text.py` + tokenizer cases; `embed.py`; `layout.py`; `clusters.py`; `edges.py`; `export.py`; `searcheval.py`
- [ ] Build demo package; write quality results
- [ ] ADR-004 text representation; ADR-005 3D layout; ADR-006 clustering; ADR-007 display edges

## Phase 3: The scene (≈60 min)
- [ ] `index.html`, `css/style.css`, `js/main.js`, scene modules, test hooks
- [ ] Visual check with at least two iterations
- [ ] ADR-009 rendering approach

## Phase 4: Brain view (≈45 min)
- [ ] `brain.py` and export; `results/brain_neighbourhood.json`
- [ ] `js/scene/shell.js`, `js/scene/view.js` (morph), view toggle
- [ ] Visual check: `01-brain.jpg` and `02-galaxy.jpg`
- [ ] ADR-008 Brain view

## Phase 5: Exploration (≈45 min)
- [ ] `js/interaction.js`, `js/ui.js`, `js/graph.js`, `js/tween.js`
- [ ] Hooks `select` and `hover`; visual checks
- [ ] JavaScript unit tests

## Phase 6: Search and the thought pulse (≈45 min)
- [ ] Write and commit `eval/search_queries.yaml`
- [ ] `js/text.js`, `js/search.js`, search UI, thought pulse
- [ ] `python -m synapse eval`; browser parity
- [ ] Visual check `05-search-pulse.jpg`
- [ ] `docs/EVALUATION.md`; ADR-010

## Phase 7: Cinematic polish and robustness (≈40 min)
- [ ] Intro boot sequence; About modal; reduced motion; responsive
- [ ] Final look pass with full visual check
- [ ] WebGL fallback; loading progress; favicon; OG tags

## Phase 8: Personal mode, README and study guide (≈50 min)
- [ ] `configs/my-brain.example.yaml`; personal mode end to end on fixture
- [ ] `scripts/reproduce.sh`
- [ ] README with hero screenshot
- [ ] Clean-clone check
- [ ] GLOSSARY complete; "Found and NOT Removed" table
- [ ] `docs/STUDY_GUIDE.md` in Dutch

## Optional Phases (after Phase 8)
- [ ] X1: Showcase video
- [ ] X2: Time and recency
- [ ] X3: Repository preset
- [ ] X4: Smaller search index
- [ ] X5: Neural embeddings

## Owner Tasks
- [ ] Owner: Enable GitHub Pages (Settings → Pages → Source: GitHub Actions)
- [ ] Owner: Judge smoothness and frame rate on a real GPU with `?debug=1`
- [ ] Owner: Check CI on GitHub after first push
- [ ] Owner: Final screenshots or video for LinkedIn
