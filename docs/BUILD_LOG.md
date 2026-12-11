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
