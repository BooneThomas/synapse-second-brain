# ADR-001: Technology stack

**Status:** Accepted (Phase 0). Proposed by the builder; owner review pending.

## Context

This project needs a data/ML pipeline for text processing, dimensionality reduction and clustering, plus an interactive 3D WebGL visualisation that runs as a static site. The build machine has 2 CPU cores, 7.6 GiB RAM, no GPU, Python 3.12 via uv, and Node.js v22.

## Options Considered

### A. Raw three.js, vendored, with vanilla JavaScript (chosen)
- **Pros:** full control over rendering; no build step; works on GitHub Pages as-is; easy to explain; pinned version committed to the repo
- **Cons:** more code for UI; no component model

### B. React Three Fiber + bundler
- **Pros:** declarative scene; familiar React patterns
- **Cons:** needs a bundler (Vite/webpack), which complicates the build, adds dependencies, and makes the site harder to explain; heavier download

### C. 3d-force-graph
- **Pros:** quick graph visualisation
- **Cons:** force-directed layout (positions from physics, not meaning); less control over the look; no brain view

### D. deck.gl
- **Pros:** large-scale data rendering
- **Cons:** heavyweight; designed for maps, not 3D scenes; less cinematic

## Decision

Option A: raw three.js (v0.187.0), vendored from the npm registry with an integrity check, with vanilla JavaScript ES modules and an import map. No bundler, no framework. The Python pipeline uses scikit-learn, umap-learn, numpy, scipy, pyyaml and requests — all standard, explainable libraries.

## Consequences

- **Positive:** the site is a static folder; `git clone` and open `site/index.html` in a browser with a local server. The vendored three.js files are the only large committed files (~1.5 MB total).
- **Negative:** UI code is more verbose than React; the owner writes raw DOM manipulation.
- **Risks:** three.js API changes between versions — mitigated by pinning one version.

## When I Would Choose Differently

If the project had a larger UI with forms, state, routing, or if the owner wanted hot-reload during development, a React + Vite setup would be worth the added complexity.
