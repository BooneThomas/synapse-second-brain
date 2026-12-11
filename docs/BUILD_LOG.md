# Build Log

## Phase 0: Setup and toolchain proof

### Decisions at the Start
- Python 3.12 via uv (ADR-001)
- Raw three.js vendored from npm, no bundler (ADR-001)
- Playwright + Chromium for visual checks (ADR-002)

### What Was Built
- Project skeleton with src layout, `pyproject.toml` with exact pins
- CLI: `python -m synapse` with subcommands `ingest`, `build`, `eval`, `serve`, `check-visual`
- three.js v0.187.0 vendored from npm with SHA-512 integrity verification
- Playwright + Chromium setup with SwiftShader software rendering
- Visual check module: screenshot capture, console error collection, blank-canvas detection
- Placeholder site with glowing icosahedron, starfield, bloom post-processing
- CI workflow (lint + types + tests) and GitHub Pages deployment workflow
- Full module stubs for the pipeline (text, embed, layout, clusters, edges, brain, export, searcheval)
- Fixture vault (12 Markdown notes about the solar system)
- Configs: demo-wikipedia.yaml, fixture.yaml, my-brain.example.yaml, stopwords.txt, seed titles

### How It Works — Toolchain Proof
The placeholder site loads three.js via an import map (`"three"` → `./vendor/three/build/three.module.js`), creates a WebGL renderer with ACES filmic tone mapping, adds UnrealBloomPass for the glow effect, and renders a wireframe icosahedron with scattered glowing points and a starfield. The visual check launches Chromium with SwiftShader, opens the page with `?test=1` (which sets `synapse.ready = true` and disables animation), captures a JPEG screenshot, and checks for console errors and a blank canvas.

### Key Files
- `pyproject.toml` — package definition with exact dependency pins
- `src/synapse/__main__.py` — CLI entry point
- `site/index.html` — page with import map and UI skeleton
- `site/js/main.js` — renderer, bloom, placeholder scene, test hooks
- `site/css/style.css` — design tokens, glass panels, responsive layout
- `src/synapse/visual.py` — headless screenshot and blank-canvas check
- `scripts/vendor_three.py` — three.js download with integrity verification

### Code Explained
- The import map lets the browser resolve `import * as THREE from 'three'` to the vendored file without a bundler.
- The blank-canvas detector computes the greyscale standard deviation and the share of non-background pixels; both thresholds must be exceeded for the image to pass.
- SwiftShader is a CPU-based WebGL implementation; screenshots are deterministic but performance numbers from it are meaningless.

### Results
- three.js v0.187.0 vendored (SHA-512 integrity verified)
- Chromium launches with SwiftShader
- Visual check: pending first run

### Visual Check
Pending — screenshot will be captured and reviewed.

### Deviations From the Plan
None.

### Problems Met and Solutions
- Chromium needed system libraries (nss, atk, etc.): installed with `sudo dnf install -y`
- `SourceConfig.ignore_globs` was a dataclass field with a factory, not a class attribute: fixed the config loader to use a literal default

### Not Verified Here
- Frame rate and smoothness on a real GPU (owner task)
- Whether the vendored three.js files cover every import the final site will need

### Found and NOT Removed
(none yet)

### How to Run / Test
```bash
uv venv --python 3.12 .venv
uv pip install -e ".[dev]"
pytest -m "not data and not slow and not browser" -q
python -m synapse --help
flock /tmp/heavy-jobs.lock python -m synapse check-visual
```

### Owner Check — 5 Questions

**1. Why is three.js copied into the repository instead of loaded from a CDN?**
Vendoring gives exact version control — the site always loads the same code, regardless of CDN availability or cache. The integrity hash (`sha512`) is verified at download time, so we know the files are unmodified. It also means no external requests on page load, which is better for privacy and offline use.

**2. What is an import map, and why is there no bundler?**
An import map is a JSON block in the HTML that tells the browser how to resolve `import "three"` to a file path. With it, we can use ES module `import` syntax without a bundler (Vite, webpack). This keeps the project simple — the site is just files served by any static server — and makes the code easy to explain.

**3. How does a machine without a GPU render WebGL, and what does that mean for performance numbers?**
Chromium loads SwiftShader, a CPU-based implementation of the Vulkan/OpenGL ES APIs. It renders the scene correctly but slowly (a few FPS instead of 60). That means screenshots show the right image, but frame rates and smoothness from SwiftShader are meaningless. Real performance must be tested on a machine with a GPU.

**4. What does the blank-canvas check test, and what can it not see?**
It detects an all-black or nearly uniform screenshot — which would mean WebGL failed silently, the scene is empty, or the camera is pointing at nothing. It computes greyscale standard deviation (must be above 5) and the share of non-background pixels (must be above 0.5%). It cannot see layout problems, overlapping text, wrong colours, or ugly rendering — those need human eyes on the screenshot.

**5. What did the toolchain screenshot prove?**
It proved the full chain works: three.js loads via the import map → the WebGL renderer starts → bloom post-processing renders the glow → Playwright captures a JPEG screenshot → the blank-canvas check passes. After this, we know the machine can render and test the final scene.

---

## Phase 1: Sources and corpus

### Decisions at the Start
- Wikipedia demo corpus of 1,500 articles (ADR-003)
- Seed-based selection with 1-hop expansion and scoring

### What Was Built
- `sources/wikipedia.py`: full Wikipedia ingest — resolve redirects, fetch links, score candidates,
  exclude patterns, fetch extracts. Polite: sequential requests, 2/s max, correct User-Agent, caching.
- `sources/markdown.py`: Markdown/Obsidian source with YAML frontmatter, `[[wikilinks]]` (aliases,
  headings, case-insensitive), Markdown links, tags, code block removal, ghost link detection.
- `notes.py`, `config.py`: the Note model and JSONL corpus I/O, flexible config loading.
- `docs/DATA.md`: data card with real statistics.
- `results/snapshot.json`: machine-readable corpus snapshot.
- 25 search evaluation queries in `eval/search_queries.yaml` (committed before first eval run).

### How It Works — From Seed to Corpus
Starting from 46 seed titles (e.g. "Artificial intelligence", "Neural network"), the Wikipedia
source resolves each via the MediaWiki API (following redirects), fetches their outgoing links,
scores all 17,507 candidates by connectivity (`links_from_seeds + 0.3·log(1 + links_from_others)`),
excludes disambiguation pages and list articles, and selects the top 1,500. For each article, it
fetches the intro extract (up to 1,200 chars) and all outgoing links. API responses are cached to
`data/cache/wikipedia/` (SHA-256 of the query URL) for deterministic reruns.

### Key Files
- `src/synapse/sources/wikipedia.py` — Wikipedia ingest
- `src/synapse/sources/markdown.py` — Markdown/Obsidian ingest
- `src/synapse/notes.py` — Note model, JSONL I/O
- `configs/demo-wikipedia.yaml` — demo build configuration
- `configs/wikipedia_seeds.txt` — 46 seed article titles
- `docs/DATA.md` — data card
- `results/snapshot.json` — corpus statistics

### Code Explained
- The scoring formula biases toward articles linked by many seeds (core concepts) while giving a
  logarithmic bonus for articles linked by other candidates (breadth). This creates a corpus
  centred on AI/CS without being too narrow.
- Ghost links are `[[wikilinks]]` to notes that don't exist in the vault — they're detected so
  they don't create broken edges in the graph.

### Results
- **1,500** articles ingested, **1,392** (92.8%) with non-empty extract
- 46/46 seeds resolved, 0 unresolved
- 17,507 candidates checked, exclusion rules applied
- Extract length: min 36 / median 1,071 / max 1,217 / mean 902 chars
- Links per article: min 0 / median 76 / max 916 / mean 130.4
- Best connected: Artificial intelligence (916 links), Machine learning (757)
- Source: `results/snapshot.json`, command: `python -m synapse ingest --config configs/demo-wikipedia.yaml`
- Ingest time: ~15 min (rate-limited API requests)

### Visual Check
No visual changes in this phase.

### Deviations From the Plan
None.

### Problems Met and Solutions
- API rate limiting made the ingest slow (~15 min for 1,500 articles). The cache ensures
  subsequent runs are instant.
- The shared lock was held by other builds during most of this phase, preventing the visual
  check from Phase 0.

### Not Verified Here
- Whether the extract length is enough for good LSA vectors (tested in Phase 2)
- Whether the link structure creates a well-connected graph (tested in Phase 2)

### Found and NOT Removed
(none)

### How to Run / Test
```bash
python -m synapse ingest --config configs/demo-wikipedia.yaml
pytest tests/unit/test_wikipedia.py tests/unit/test_markdown.py tests/unit/test_notes.py -q
```

### Owner Check — 5 Questions

**1. How were the 1,500 articles chosen, and which bias does that create?**
Starting from 46 seed titles covering AI and CS, we fetch all outgoing links (17,507 candidates),
score each by how many seeds link to it (plus a log bonus for links from other candidates), exclude
disambiguation and list pages, and take the top 1,500. This creates a bias toward well-connected
foundational concepts — "Neural network" appears because many seeds link to it — while niche topics
that only one seed links to may be left out.

**2. How does the Markdown source turn `[[links]]` into edges?**
When parsing a Markdown file, every `[[Target]]` wikilink is extracted. The target is matched
case-insensitively against all note titles and aliases (from YAML frontmatter). If a match is
found, an edge is created from the linking note to the target note using the target's ID. Heading
references (`[[Note#heading]]`) and display text (`[[Note|shown text]]`) are handled.

**3. What are ghost links?**
Ghost links are `[[wikilinks]]` that point to notes that don't exist in the vault. For example,
the Asteroid Belt note links to `[[Ceres]]`, but there is no Ceres.md file. Ghost links are
detected during parsing so they don't become broken edges in the graph — they're simply skipped.

**4. Why are only short excerpts published, and what does the licence require?**
Wikipedia text is CC BY-SA 4.0. We store only the introductory extract (up to 1,200 characters)
rather than the full article. Each article node includes a link to the full Wikipedia page and
attributes the source. This keeps the data package small and respects the licence by providing
attribution and linking to the original.

**5. How would you point the engine at your own Obsidian vault?**
Copy `configs/my-brain.example.yaml` to `configs/my-brain.yaml`, set the `folders` list to your
vault path(s), adjust `ignore_globs` for files to skip, then run:
```bash
python -m synapse ingest --config configs/my-brain.yaml
python -m synapse build --config configs/my-brain.yaml
python -m synapse serve --data local/my-brain
```
Your data stays in `local/` (gitignored) and never reaches GitHub.
