# Open Decisions

Decisions not settled by the plan, made during the build. Each links to its ADR.

| # | Decision | Chosen | Main alternative | ADR | Effort to reverse |
|---|---|---|---|---|---|
| 1 | Technology stack | Raw three.js vendored, vanilla JS, Python pipeline | React Three Fiber + bundler | [ADR-001](decisions/ADR-001-stack.md) | Medium (rewrite JS, add build step) |
| 2 | Test strategy | pytest + Playwright + Node.js runner | Jest + no browser | [ADR-002](decisions/ADR-002-test-visual-check.md) | Low (swap test runner) |
| 3 | Demo corpus selection | 1,500 Wikipedia AI/CS articles via seed expansion | Manual curated list | [ADR-003](decisions/ADR-003-demo-corpus.md) | Medium (re-ingest) |
| 4 | Text representation | TF-IDF + TruncatedSVD (LSA, 48-d) | Word2Vec / sentence-transformers | [ADR-004](decisions/ADR-004-text-representation.md) | High (retrain all) |
| 5 | 3D layout | UMAP with t-SNE fallback | t-SNE only | [ADR-005](decisions/ADR-005-3d-layout.md) | Low (swap reducer) |
| 6 | Clustering | k-means with silhouette grid search | HDBSCAN | [ADR-006](decisions/ADR-006-clustering.md) | Medium (re-cluster) |
| 7 | Display edges | 8 per node, mutual preferred | All edges | [ADR-007](decisions/ADR-007-display-edges.md) | Low (change cap) |
| 8 | Brain view | Parametric ellipsoid shape | Predefined 3D brain mesh | [ADR-008](decisions/ADR-008-brain-view.md) | Medium (replace shape code) |
| 9 | Rendering | ShaderMaterial Points + LineSegments + bloom | InstancedMesh + standard material | [ADR-009](decisions/ADR-009-rendering.md) | High (rewrite shaders) |
| 10 | Search + binary format | Custom SYN1 binary with in-browser cosine | JSON index / server search | [ADR-010](decisions/ADR-010-search-binary.md) | Medium (change format + loader) |
| 11 | Personal mode | Output to gitignored `local/` | Separate repo / encrypted data | [ADR-011](decisions/ADR-011-personal-mode.md) | Low (change output path) |
| 12 | Search index size | Int8 quantization (SYN2) | Keep float32 (SYN1) | [ADR-012](decisions/ADR-012-int8-quantization.md) | Low (change magic back to SYN1) |
| 13 | Repository preset | Dedicated source with AST docstring extraction | Reuse Markdown source | [ADR-013](decisions/ADR-013-repository-preset.md) | Low (swap source type) |
| 14 | Recency display | Brightness modulation from mtime | Color gradient or size | [ADR-014](decisions/ADR-014-time-recency.md) | Low (remove shader attribute) |
| 15 | Neural embeddings | Layout-only with sentence-transformers | Neural for everything | [ADR-015](decisions/ADR-015-neural-embeddings.md) | Low (remove embed_model config) |
