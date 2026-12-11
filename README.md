# Synapse — A Living 3D Map of Knowledge

[![CI](https://github.com/BooneThomas/synapse-second-brain/actions/workflows/ci.yml/badge.svg)](https://github.com/BooneThomas/synapse-second-brain/actions/workflows/ci.yml)

![Synapse brain view](docs/screenshots/01-brain.jpg)

> **[Live demo](https://boonethomas.github.io/synapse-second-brain/)** *(after GitHub Pages is enabled)*

Synapse turns a collection of texts into a glowing 3D network of concepts — positioned by
meaning, connected by real links, grouped into clusters that are shown as brain regions — with
in-browser semantic search that sends a visible "thought" through the network.

The public demo uses ~1,500 Wikipedia articles about AI and computer science. The same engine
builds a **private** brain from your own Markdown notes, Obsidian vault or repositories.

## Features

- **Brain view** — clusters mapped to brain-like regions with a glowing shell
- **Galaxy view** — true semantic positions from UMAP dimensionality reduction
- **Smooth morph** — animated transition between both views
- **Search** — in-browser semantic search using LSA vectors (no server needed)
- **Thought pulse** — visual animation along shortest paths between search results
- **Exploration** — hover, click, fly-to, side panel with connected thoughts
- **Cluster legend** — click to solo a cluster
- **Personal mode** — build from your own notes (data stays local)
- **Repository mode** — visualize a code repo: READMEs as hubs, Python docstrings as nodes
- **Recency glow** — recent notes glow brighter (personal mode)
- **Cinematic intro** — boot sequence with cluster-by-cluster ignition

## How It Works

```mermaid
graph LR
    A[Ingest] --> B[Tokenize]
    B --> C[TF-IDF + SVD = LSA]
    C --> D[UMAP → 3D positions]
    D --> E[k-means clusters]
    E --> F[Brain placement]
    F --> G[three.js + bloom]
```

1. **Ingest** — articles collected from Wikipedia (or Markdown files) and cached
2. **Tokenize** — NFKD normalize, lowercase, `[a-z0-9]+` runs, remove stop words
3. **Embed** — TF-IDF → TruncatedSVD → 48-dimensional LSA vectors, L2-normalized
4. **Layout** — UMAP maps 48-d vectors to 3D (Galaxy view)
5. **Cluster** — k-means with silhouette-based k selection (k=8–16)
6. **Brain** — clusters assigned to ellipsoid regions via Hungarian algorithm
7. **Render** — three.js with custom shaders and UnrealBloomPass for the glow

## Quick Start

```bash
# Clone and set up
git clone https://github.com/BooneThomas/synapse-second-brain.git
cd synapse-second-brain
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
# Optional: install neural embeddings support
# uv pip install -e ".[neural]"

# Build the demo (requires cached corpus from ingest)
python -m synapse ingest --config configs/demo-wikipedia.yaml
python -m synapse build --config configs/demo-wikipedia.yaml

# Serve locally
python -m synapse serve
# Open http://localhost:8000/site/
```

## Build Your Own Second Brain

Your data stays on your machine — it is never uploaded, committed or sent anywhere.

```bash
# 1. Create your config
cp configs/my-brain.example.yaml configs/my-brain.yaml
# Edit configs/my-brain.yaml: set folders to your vault path

# 2. Build
python -m synapse ingest --config configs/my-brain.yaml
python -m synapse build --config configs/my-brain.yaml

# 3. View
python -m synapse serve --data local/my-brain
```

The output goes to `local/` (gitignored). The site loads your data via `?data=` parameter.

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `/` | Focus search |
| `B` | Toggle Brain / Galaxy view |
| `F` | Toggle firing animation |
| `R` | Reset view |
| `Esc` | Close panel or modal |

## Evaluation

| Metric | LSA | TF-IDF Baseline |
|---|---|---|
| Hit@5 (24 queries) | 0.167 | **0.500** |
| MRR | 0.159 | **0.286** |
| Hit@5 (paraphrases) | 0.083 | **0.250** |

| Quality metric | Value | Baseline |
|---|---|---|
| Layout trustworthiness (k=10) | 0.9855 | Random: 0.4956 |
| Silhouette score (k=16) | 0.2031 | Random labels: −0.0325 |
| Cluster–link agreement | 0.2498 | Random labels: 0.0704 |
| Brain neighbourhood overlap | 0.5281 | Random: 0.1053 |

All numbers come from `results/` files, produced by `python -m synapse eval`.

## Limitations

- **Search uses LSA, not neural** — in-browser search uses LSA (a bag-of-words method) so
  paraphrase search is weaker than with sentence-transformers. Layout can optionally use neural
  embeddings (`embed_model` in config) but search remains LSA for browser compatibility.
- **Brain view is artistic** — the brain shape is parametric, not anatomical. Cluster-to-region
  mapping does not claim neuroscientific accuracy.
- **Small corpus** — 1,500 articles cover AI/CS but miss many related fields.
- **No GPU on build machine** — screenshots use SwiftShader (CPU). Real frame rate must be
  tested on a machine with a GPU (`?debug=1`).

## Project Structure

```
src/synapse/          Python pipeline (ingest, build, eval)
site/                 Static web app
  js/                 ES modules (main, scene/, search, graph, text, tween, pulse)
  css/                Design tokens and layout
  vendor/three/       Vendored three.js v0.187.0
  data/               Built data package (graph.json, search.bin, shell.bin)
configs/              Build configurations and seed lists
tests/                Unit and integration tests
docs/                 BUILD_LOG, decisions (ADRs), DATA card, evaluation, glossary
eval/                 Search evaluation queries
results/              Quality results (JSON, CSV)
scripts/              Vendor and reproduce scripts
```

## Credits and Licences

- **Data:** Wikipedia articles, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Only short excerpts are included, each with attribution and a link to the original.
- **three.js:** [MIT License](https://github.com/mrdoob/three.js/blob/dev/LICENSE)
- **Python libraries:** scikit-learn (BSD), umap-learn (BSD), NumPy (BSD), SciPy (BSD)
