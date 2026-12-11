# Project Plan — Synapse: a living 3D map of knowledge

**Status:** PLANNING — no code has been written yet.
**Owner:** Thomas Boone · **Repository:** `BooneThomas/synapse-second-brain` · **Branch:** `main`

---

## 0. Required fields

| Field | Value |
|---|---|
| **Goal** | A visually striking, interactive 3D "second brain": a static web app that turns a collection of texts into a glowing network of concepts — positioned by meaning, connected by real links, grouped into clusters that are shown as brain regions — with in-browser semantic search that sends a visible "thought" through the network. The public demo uses ~1,500 Wikipedia articles about AI and computer science and runs on GitHub Pages. The same engine builds a **private** brain from the owner's own Markdown notes, Obsidian vault or repositories, locally. |
| **Done when** | Phases 0–8 are complete; tests, lint and type checks pass; the visual check passes (non-blank canvas, zero console errors, all screenshots captured) or its absence is recorded; `scripts/reproduce.sh` rebuilds every data file and result from the cached corpus; personal mode works end to end on the fixture vault; every README command has been run from a clean clone. |
| **Deadline** | 2026-12-11, 12:15 Europe/Brussels: everything committed and pushed. The build environment is temporary and disappears after that. |
| **Audience** | Portfolio and LinkedIn showcase; job interviews (AI, data, frontend-curious roles); the MSc Applied IT at Fontys; and the owner himself, who will reuse the engine for his own notes. |
| **Project type** | Mixed: data/ML pipeline (text representation, dimensionality reduction, clustering) + interactive WebGL visualisation + small evaluations (layout quality, clusters, search). |
| **Hardware** | One shared cloud VM: 2 CPU cores, 7.6 GiB RAM, no GPU, shared with two other builds. Heavy steps are serialised with a shared lock. WebGL is rendered headless with a software renderer (SwiftShader) for screenshots; frame rates measured there are meaningless. |
| **Data** | English Wikipedia through the MediaWiki Action API: titles, short descriptions, intro extracts and internal links of ~1,500 articles reachable from ~46 seed articles. Text licence CC BY-SA 4.0: only short excerpts are published, each with attribution and a link. No personal data in the repository; personal builds go to `local/` (gitignored). |
| **Owner's experience** | Strong: Python, ML basics, NLP coursework, React (earlier project), graph databases, benchmarking, testing. **New:** WebGL and three.js, shaders, post-processing (bloom), UMAP, latent semantic analysis (LSA), choosing k with silhouette scores, in-browser search, headless visual testing. BUILD_LOG and STUDY_GUIDE explain these step by step with small examples. |
| **Git host and branch** | GitHub, `main`. |
| **Language** | All files, code and commit messages in English, except `docs/STUDY_GUIDE.md` (Dutch, simple words). |
| **Presentation part** | On (compact study guide). |

---

## 1. Summary

Knowledge tools such as Obsidian show notes as a flat graph of dots and lines. Synapse makes that
idea cinematic and meaningful at the same time:

- **Meaning decides the position.** Every text becomes a vector (LSA); UMAP places the vectors in
  3D so that related concepts sit together. Clusters of related concepts get a colour and an
  automatic name.
- **Links are real.** Lines between concepts are the actual links between Wikipedia articles (or
  `[[wikilinks]]` between notes).
- **Two views.** *Galaxy view* is the true semantic map. *Brain view* is an artistic arrangement:
  each cluster is placed in a region of a glowing, brain-shaped volume, and the scene morphs
  smoothly between the two.
- **Ask the brain.** A search box runs semantic search in the browser; a pulse of light travels
  along the synapses from the best match to the next matches, and the camera follows.
- **Reusable.** The pipeline reads pluggable sources and writes one portable data package, so the
  owner can later build a private brain from his own notes with one config file.

### Goals
- G1. A data pipeline with pluggable sources (Wikipedia, Markdown/Obsidian/repositories) that
  produces one portable "brain" data package.
- G2. A semantic 3D map: LSA vectors → UMAP 3D, clusters with automatic labels, real links as
  edges; layout quality and cluster/link agreement measured against baselines.
- G3. A cinematic WebGL experience: glowing neurons, firing synapses, bloom, starfield, Brain ↔
  Galaxy morph, hover and click exploration, side panel, legend.
- G4. In-browser semantic search with a visible thought pulse; search quality measured against a
  plain TF-IDF baseline; browser results identical to the Python reference.
- G5. Personal mode: build a private brain from local folders with one config, served locally,
  never published by default.
- G6. Static site on GitHub Pages; ADRs, documentation and a Dutch study guide.

### Non-Goals
- A note-taking or editing app: Synapse only reads and visualises.
- A backend, database, user accounts, or server-side search.
- Neural embedding models or language-model calls in the core (optional later, ADR-004).
- Live sync with Obsidian or Git (rebuild instead).
- Anatomical accuracy: the brain is an artistic container, not a model of a real brain.
- A mobile-first design (it works on phones, but it is designed for desktop).
- Shipping full article texts, or crawling Wikipedia outside the API.

---

## 2. Architecture and approach

```
configs/*.yaml
     │
     ▼
sources/  wikipedia.py | markdown.py ──▶ corpus (JSONL, in data/ or local/, gitignored)
     │                                   Note{id, title, description, text, url, links, tags, source}
     ▼
text.py (tokenizer, mirrored in site/js/text.js)
     │
     ▼
embed.py ── TF-IDF → TruncatedSVD = LSA (48-d, L2-normalised) ──┬──▶ clusters.py: k-means, k by silhouette,
     │                                                         │    labels (c-TF-IDF), colours
     ▼                                                         │
layout.py ── UMAP → 3D "galaxy" positions (+ trustworthiness)  │
     │                                                         │
     ▼                                                         ▼
brain.py ── brain-shaped volume → regions → clusters placed in regions ("brain" positions) + shell particles
     │
     ▼
edges.py ── link adjacency (all) + display edges (≤ 8 per node)
     │
     ▼
export.py ──▶ data package: graph.json · search.bin · shell.bin · meta.json
              (site/data/ for the public demo, local/<name>/ for private builds)
                                   │
                                   ▼
site/ (three.js, static) ── neurons · synapses · starfield · brain shell · bloom
                           → hover / select / fly-to → search → thought pulse
```

**Flow of one search (traced in BUILD_LOG and STUDY_GUIDE):**
1. The user types "how do machines learn from rewards".
2. `text.js` tokenizes exactly like `text.py`: normalise accents, lowercase, split, drop stop words.
3. Every token in the vocabulary gets the weight (1 + ln count) × idf; the vector is L2-normalised.
4. LSA projection: the weighted sum of the matching columns of the SVD components gives a 48-d
   query vector, which is normalised.
5. Cosine similarity with all node vectors (one pass over a `Float32Array`) plus a small boost for
   query words in the title → the top 8 results.
6. Breadth-first search on the link graph finds the shortest paths from the best match to the
   second and third; a pulse of light travels along those synapses, every node flashes when the
   pulse arrives, and the camera frames the results.

**Key design decision:** everything heavy is precomputed in Python; the browser renders and does
one small matrix–vector product per query. That is why the whole thing works as a static site and
why personal builds stay on the owner's machine (ADR-010, ADR-011).

**Responsibilities:**

| Component | Responsibility |
|---|---|
| `config.py` | Load and validate a build config (sources, parameters, output folder). |
| `notes.py` | The `Note` model; reading and writing the JSONL corpus. |
| `sources/wikipedia.py` | Seed resolution, candidate selection, extracts, descriptions, links; polite API use; cache. |
| `sources/markdown.py` | Folders of Markdown (Obsidian vault, repositories) → notes, `[[wikilinks]]`, Markdown links, tags, front matter, folder hubs. |
| `text.py` | The tokenizer (the single source of truth, mirrored in JavaScript). |
| `embed.py` | TF-IDF and TruncatedSVD (LSA). |
| `layout.py` | UMAP 3D (t-SNE fallback), orientation, scaling, trustworthiness. |
| `clusters.py` | k selection, k-means, labels, colours, cluster/link agreement. |
| `edges.py` | Undirected link pairs, mutual flags, degrees, display edges. |
| `brain.py` | Brain-shaped volume, regions, cluster-to-region assignment, placement, shell. |
| `export.py` | The data package and its size budget. |
| `searcheval.py` | Python reference search (same formula as the browser) and evaluation. |
| `visual.py` | Headless browser checks: screenshots, console errors, blank-canvas test, browser-side tests. |
| `__main__.py` | CLI. |
| `site/` | The static experience (HTML, CSS, JavaScript modules, vendored three.js). |

---

## 3. Stack

| Choice | What | Why | Alternatives | Why not |
|---|---|---|---|---|
| Python 3.12 (via `uv`, already installed on the machine) | Pipeline language | Owner's strongest language; scientific stack | Node.js pipeline | Weaker ML tooling |
| requests | Wikipedia API | Simple, well known | httpx | No async needed |
| scikit-learn | TF-IDF, TruncatedSVD, k-means, silhouette, trustworthiness, t-SNE fallback | One library for most steps; explainable | gensim | Extra dependency for the same LSA |
| umap-learn | 3D layout | Keeps local neighbourhoods well, reasonable global structure | t-SNE; force-directed layout | t-SNE loses global structure and is slower; force layout shows links, not meaning |
| numpy, scipy | Arrays; Hungarian assignment for the brain placement | Standard | — | — |
| pyyaml | Configs | Readable | JSON | Less readable for lists of paths |
| playwright (Chromium) + pillow | Headless screenshots, console-error capture, blank-canvas check, browser-side tests | The only way to *see* a WebGL scene on a machine without a screen | Selenium | Heavier setup |
| pytest, pytest-cov, hypothesis, ruff, mypy (+ type stubs) | Tests and quality | Same tooling as the owner's other projects | — | — |
| three.js, **vendored**, pinned exactly, ES modules + import map | WebGL scene, bloom, controls, 2D labels | Full control over the look; no build step; works on GitHub Pages as is | 3d-force-graph; deck.gl; React Three Fiber | Less control over the look, force layout; heavier and less cinematic; needs React and a bundler |
| Plain JavaScript modules and CSS | UI | No framework needed for one page; easy to explain | React | Build pipeline for little gain |
| GitHub Actions | CI and Pages deployment | Repository host | — | — |

**Pinning:** exact versions (`==`) in `pyproject.toml` (extra `dev`), chosen in Phase 0 as the
newest versions that install together on Python 3.12, recorded in ADR-001; a lock file is
committed if the tooling creates one. three.js: the newest stable version on the npm registry at
Phase 0, downloaded as the official package tarball, checked against the registry's integrity
hash, and copied into `site/vendor/three/` with its `LICENSE` and a `VERSION` file.

**Honest weaknesses:**
- LSA learns meaning only from word co-occurrence in this corpus: better than keyword search, far
  from neural embeddings. No stemming, so "network" and "networks" are different words.
- UMAP distorts global distances; only local neighbourhoods are reliable (measured).
- Cluster names are automatic (top terms) and sometimes awkward; the config can override them.
- The Brain view is artistic: distances between regions mean nothing.
- The 1-hop selection from seeds favours well-linked, general articles.
- The look and the frame rate can only really be judged on a real GPU; screenshots here come from a
  software renderer.
- The first visit downloads about 2–3 MB (three.js plus data); fine on desktop, slower on mobile.

---

## 4. Data and sources

### 4.1 The `Note` model
`id` (stable string), `title`, `description` (short, may be empty), `text` (plain text used for the
vectors), `url` (web link or relative file path), `links` (ids of linked notes, resolved),
`tags` (list), `source` (`wikipedia` | `markdown`), `extra` (free dict, e.g. aliases, path).

### 4.2 Wikipedia source (public demo)
- Endpoint `https://en.wikipedia.org/w/api.php`, `format=json`, `formatversion=2`, `maxlag=5`,
  User-Agent `SynapseSecondBrain/0.1 (+https://github.com/BooneThomas/synapse-second-brain)`.
  Requests are sequential, at most 2 per second, gzip, at most 3 retries with backoff. Not under
  the shared lock (network-bound, not CPU-heavy).
- **Seeds** (`configs/wikipedia_seeds.txt`, redirects resolved, unresolved seeds recorded):
  Artificial intelligence · Machine learning · Deep learning · Neural network (machine learning) ·
  Transformer (deep learning architecture) · Large language model · Natural language processing ·
  Computer vision · Reinforcement learning · Generative artificial intelligence · Statistics ·
  Probability theory · Linear algebra · Mathematical optimization · Algorithm · Data structure ·
  Computational complexity theory · Theory of computation · Database · SQL · Graph theory ·
  Graph database · Data engineering · Data warehouse · Big data · Apache Spark · Cloud computing ·
  Distributed computing · Computer security · Cryptography · Operating system · Computer network ·
  Software engineering · Programming language · Python (programming language) ·
  Information retrieval · Recommender system · Data visualization · Human–computer interaction ·
  Robotics · Quantum computing · Neuroscience · Human brain · Cognitive science ·
  Philosophy of artificial intelligence · Ethics of artificial intelligence.
- **Selection** (ADR-003):
  1. Collect the outgoing article links (namespace 0) of all seeds → candidates.
  2. Score = number of seeds that link to the candidate; ties broken by title.
  3. Exclude disambiguation pages (`pageprops`), titles starting with "List of", "Index of",
     "Outline of", "Timeline of", "Glossary of", and titles that are only a number or a year.
  4. Keep all seeds plus the best candidates up to **N = 1,500** articles.
  5. For the selected set: short description and intro extract (`prop=extracts`, `exintro`,
     `explaintext`, at most 1,200 characters; batches of at most 20 titles, the API limit), and all
     outgoing links (`pllimit=max`, with continuation), kept only when the target is in the set.
- Raw responses are cached in `data/cache/wikipedia/` (gitignored); the corpus goes to
  `data/corpus/wikipedia.jsonl`; `results/snapshot.json` records time, counts, resolved and
  unresolved seeds, exclusions per rule and N.
- **Licence:** article text is CC BY-SA 4.0. The site ships only title, description, a summary of
  at most 300 characters and a link to the article; About, README and `meta.json` carry the
  attribution.

### 4.3 Markdown source (personal mode and fallback)
- Input: one or more folders. Every `.md` file is a note. Default ignore globs: `.git/**`,
  `.obsidian/**`, `node_modules/**`, `.venv/**`, `**/.pytest_cache/**`; configurable.
- Title: front-matter `title`, else the first `# H1`, else the file name. Tags: front-matter `tags`
  and inline `#tags`. Aliases: front-matter `aliases`.
- Links: Obsidian `[[Note]]`, `[[Note|alias]]`, `[[Note#Heading]]`, `[[Note^block]]`, and Markdown
  links to relative `.md` files. Targets resolve by title, file stem or alias, case-insensitive;
  an ambiguous target takes the first match in path order and logs a warning. Unresolved links are
  counted ("ghost links"; optional ghost nodes, off by default).
- Fenced code blocks are dropped from the text by default (configurable).
- Optional folder hubs (`folder_nodes: true`): each folder becomes a node linked to its notes and
  its parent folder — useful for repositories.

### 4.4 Fixture vault
`tests/fixture/vault/`: 12 short notes about the solar system, with aliases, headings, a block
reference, a ghost link, tags, a subfolder and one fenced code block. Every expected note, link
and tag is written down by hand in the tests.

### 4.5 Fallback when Wikipedia cannot be reached
Use the Markdown source on the documentation of the owner's other repositories on this machine,
read-only: `~/workshop/vector-search-from-scratch` and `~/workshop/fifteen-minute-city` (ignore
`worklog/`, `.venv/`, `data/`). Record a blocker; label the result **DEMO DATA: project
documentation** in every document and as a visible banner on the site.

### 4.6 Hypotheses (Hypothesis — not a result)
- H1. LSA search beats plain TF-IDF on hit@5, mainly on paraphrased queries that share no word with
  the target title.
- H2. The 3D UMAP layout keeps most local neighbourhoods: trustworthiness@10 clearly above the
  random baseline.
- H3. The automatic clusters correspond to recognisable fields (judged from their top terms and
  anchor articles; qualitative, by the owner).
- H4. Links fall inside clusters much more often than expected by chance (share of intra-cluster
  links vs a label-permutation baseline).

---

## 5. Methods and algorithms

### 5.1 Tokenizer (`text.py`, mirrored exactly in `site/js/text.js`)
1. Unicode NFKD; remove combining marks.
2. Lowercase.
3. Tokens = maximal runs of `[a-z0-9]`.
4. Drop tokens shorter than 2 characters, tokens that are only digits, and the stop words in
   `configs/stopwords.txt` (an English list; also shipped in `meta.json`).
5. No stemming (ADR-004).

Parity: `tests/fixture/tokenizer_cases.json` holds at least 30 strings with their expected tokens
(accents such as "Erdős" and "naïve", "k-means", "C++", "GPT-4", apostrophes, numbers). Python and
JavaScript tests both use this file.

### 5.2 LSA (`embed.py`)
- Document text = title + " " + title + " " + description + " " + text (the title counts twice;
  ADR-004).
- `TfidfVectorizer(analyzer=tokenize, sublinear_tf=True, min_df=2, max_df=0.5,
  max_features=6000, norm="l2", smooth_idf=True, dtype=float32)`.
- `TruncatedSVD(n_components=48, algorithm="randomized", n_iter=7, random_state=42)`; node vectors
  = `svd.transform(X)`, L2-normalised.
- **Search formula (identical in Python and JavaScript):** query weight
  `w_t = (1 + ln count_t) · idf_t` for every query token `t` in the vocabulary → L2-normalise →
  `z = Σ_t w_t · C[:, t]` (`C` = `svd.components_`) → normalise `z` → `score_i = z · v_i + 0.05 ·
  (share of query tokens that occur in title_i)`; ties broken by node index.
- Small corpora (fewer than 50 notes): `min_df=1`, `n_components = min(48, n_docs − 1,
  vocabulary − 1)`.

### 5.3 Galaxy layout (`layout.py`)
- `UMAP(n_components=3, n_neighbors=15, min_dist=0.15, metric="cosine", random_state=42)` on the
  node vectors (small corpora: `n_neighbors = min(15, n − 1)`).
- Centre at the origin, rotate to the principal axes (stable orientation), scale so that the
  98th-percentile radius is 100 units, round to 0.01.
- Quality: `trustworthiness(node_vectors, positions, n_neighbors=10, metric="cosine")` next to
  the same score for seeded random positions → `results/layout_quality.json`.
- Fallback if umap-learn cannot be installed or run: `TSNE(n_components=3, metric="cosine",
  init="pca", perplexity=30, random_state=42)`, with an ADR.

### 5.4 Clusters (`clusters.py`)
- k-means (`n_init=10`, `random_state=42`) on the node vectors for every k from 8 to 16; cosine
  silhouette per k → `results/clusters_grid.csv`; choose the highest silhouette (ties → smaller
  k); record the silhouette of a random labelling as the baseline. Small corpora: k from 2 to
  `min(16, n − 1)`.
- Labels: class-based TF-IDF (mean TF-IDF of the cluster minus the mean of all notes) → the top 3
  terms joined with " · "; the *anchor* is the note closest to the cluster centroid. The config
  key `cluster_names` overrides a label by anchor title.
- Colours: hue from the azimuth of the cluster centroid in the galaxy (`atan2(z, x)`), saturation
  0.85, lightness 0.62, converted from HSL to sRGB in Python, so neighbouring clusters get
  neighbouring hues.
- H4: share of link edges with both ends in the same cluster, next to the mean share over 100
  seeded random permutations of the labels → `results/cluster_link_agreement.json`.

### 5.5 Edges (`edges.py`)
- Undirected unique pairs from links inside the corpus; `mutual` when both directions exist;
  degree = number of neighbours.
- Display edges: for each node, rank its neighbours by (mutual first, cosine similarity
  descending, index ascending) and keep the first 8; the union of all kept pairs is drawn. The full
  adjacency is exported for highlighting and path search.

### 5.6 Brain view (`brain.py`) — an artistic layout
**Volume** (frame: x = left–right, y = up, z = back → front; units comparable to the galaxy radius
of 100):
- Hemispheres: two ellipsoids with centres (±30, 8, 0) and radii (38, 52, 80); points with
  |x| < 4 are rejected (the gap between the hemispheres).
- Base: points of the hemispheres below y = −36 are rejected.
- Cerebellum: ellipsoid with centre (0, −40, −58) and radii (46, 20, 26).
- Brainstem: ellipsoid with centre (0, −60, −22) and radii (10, 26, 10); shell only, no nodes.
- Folds: a point is inside when its normalised ellipsoid radius is ≤ `1 + 0.035·sin(9θ)·sin(11φ)
  + 0.025·sin(17θ + 5φ)`, where θ and φ are its spherical angles around the ellipsoid centre.

**Regions:** 40,000 seeded points inside the hemispheres and cerebellum; k-means with the same k
as the clusters → region centroids.

**Clusters → regions:** align the galaxy to the brain frame by PCA (largest-variance axis → z,
second → y, third → x); Hungarian assignment (`scipy.optimize.linear_sum_assignment`) on the
distances between cluster centroids and region centroids.

**Placement inside a region:** draw as many seeded points inside the region as the cluster has
nodes; standardise both point sets; Hungarian assignment between the cluster's aligned galaxy
coordinates and the drawn points. Neighbours in the galaxy therefore stay near each other inside
their region. Measure it: the share of each node's 5 nearest same-cluster galaxy neighbours that
are among its 10 nearest brain neighbours, next to random placement inside the same regions →
`results/brain_neighbourhood.json`.

**Shell:** 7,000 particles sampled on the folded surfaces of the hemispheres, cerebellum and
brainstem.

**Honesty (About and README):** "Brain view is an artistic arrangement. Each cluster is placed in a
region of a brain-shaped volume, and inside a region neighbours from the semantic map stay close.
Distances between regions carry no meaning. Galaxy view is the true semantic map."

### 5.7 The data package (`export.py`)
- `meta.json`: name, sources, snapshot date, counts, chosen k, method parameters, file sizes,
  attribution and licence text, flags (`demo_data`, `fixture`), stop words, vocabulary (terms in
  index order).
- `graph.json`: `nodes` in index order, each `{t: title, d: description, s: summary (≤ 300
  characters, cut at a word boundary + "…"), u: url or relative path, c: cluster, g: degree,
  p: [x, y, z] galaxy, b: [x, y, z] brain}`; `clusters`: `[{label, anchor, color: "#rrggbb", size,
  centroid_p, centroid_b}]`; `edges`: flat display pairs `[i0, j0, i1, j1, …]`; `adjacency`: one
  array of neighbour indices per node.
- `search.bin` (little-endian): magic `SYN1`, `uint32` n_nodes, n_terms, dims; then `float32`
  idf[n_terms], components[dims × n_terms] (row-major), node_vectors[n_nodes × dims].
- `shell.bin`: magic `SHL1`, `uint32` count, `float32` xyz[count × 3].
- Size budget (tested): the package is at most 4 MB in total and no file is above 2.5 MB.
- Determinism (tested): two builds from the same corpus are byte-identical.

---

## 6. The experience (`site/`)

### 6.1 Screen layout
- **Top left:** wordmark "Synapse", subtitle ("A living map of AI & computer science" for the demo;
  the config `name` for personal builds), node and link counts.
- **Top centre:** search box "Ask the brain…" with a results list.
- **Top right:** view toggle **Brain | Galaxy**, buttons *Firing on/off*, *Reset view*, *About*.
- **Right:** side panel (glass style) for the selected node: title, description, summary, cluster
  chip, "Connected thoughts" (neighbours by similarity, clickable), link "Open on Wikipedia" (or
  the file path in personal mode).
- **Bottom left:** cluster legend with colour dots; click = solo, click again = all.
- **Overlays:** loading screen with progress; About modal; a visible banner when the data is demo
  or fixture data.

**Visual direction:** deep-space background (radial gradient from near-black to dark indigo),
neon palette (cyan, violet, magenta, amber, lime …) from the cluster colours, glass panels
(dark translucent fill, background blur, thin light border), system font stack, subtle vignette
and grain in CSS. No external fonts or scripts.

### 6.2 Rendering
- `WebGLRenderer` (antialias, high-performance), pixel ratio `min(devicePixelRatio, 2)` (1.5 on
  small screens), ACES filmic tone mapping, sRGB output; `PerspectiveCamera` (fov 55);
  `OrbitControls` with damping and slow auto-rotation; `EffectComposer` → `RenderPass` →
  `UnrealBloomPass` (start: strength 1.1, radius 0.55, threshold 0.08) → `OutputPass`. The final
  values are tuned from screenshots and recorded.
- **Neurons:** one `THREE.Points` with a `ShaderMaterial`; attributes position, colour, size
  (`2.2 + 1.6·ln(1 + degree)`), highlight (dim / normal / focus) and fire (a flash that decays);
  size attenuation by distance; soft core plus a gaussian halo; additive blending; no depth write.
- **Synapses:** one `LineSegments` with a `ShaderMaterial`; attributes position, colour (blend of
  both ends), `t` (0 at one end, 1 at the other), seed and highlight; uniforms time, opacity
  (≈ 0.10) and firing on/off. The fragment shader adds a travelling pulse at
  `fract(time·speed + seed)` along `t`; only about 4% of the edges fire in each 6-second window
  (a hash of the seed and the window number). Additive blending.
- **Starfield:** 4,000 faint points on a far sphere, slowly rotating.
- **Brain shell:** the `shell.bin` particles, faint violet with a slight shimmer, visible in Brain
  view and faded out in Galaxy view.
- **Morph:** switching views interpolates the CPU position arrays over 1.6 s (ease-in-out cubic)
  and updates the node and edge attributes during the morph only; the camera re-frames. The
  default view on load is Brain.
- **Intro ("boot sequence"):** black → the shell fades in → the clusters ignite one after another
  (120 ms apart) → the camera moves in from distance 520 to 260 over 3 s. Any click skips it; it is
  off with `?test=1` and with reduced motion.
- **Labels:** `CSS2DRenderer` chips for cluster names (fading with distance and when zoomed in),
  the hovered node and the selected node.
- All randomness in the site uses a seeded generator (mulberry32), so screenshots are reproducible.

### 6.3 Interaction
- **Hover:** raycasting against the points (threshold scaled with camera distance) highlights the
  node and its neighbours, dims the rest and shows a label.
- **Click:** opens the side panel and flies the camera to the node (1.2 s, ease-in-out cubic).
- **Legend:** solo a cluster or show all; hovering a legend item highlights its cluster.
- **Keyboard:** `/` search, `Esc` clear selection, `B` toggle view, `F` toggle firing, `R` reset.
- **Search:** debounce 120 ms; top 8 with cluster colour dots; `Enter` selects the first result.
- **Thought pulse:** shortest paths (breadth-first, unweighted) from result 1 to results 2 and 3
  (skipped when unreachable or longer than 6 hops); a bright sprite with a fading trail travels
  along the path (90 units/s), each node flashes on arrival, the path's edges light up, and the
  camera frames the three results.

### 6.4 Test hooks and URL parameters
- `window.synapse = { ready, view, setView(name, {instant}), select(title), hover(title),
  search(query) → [{title, score}], pulse(query), setClock(seconds), stats() }`. `setClock` stops
  the animation clock at a given time and renders one frame.
- `?test=1`: no intro, no auto-rotation, fixed clock, seeded randomness.
- `?data=<path>`: load another data package (personal mode).
- `?debug=1`: frame rate and counts on screen.

### 6.5 Accessibility and robustness
WebGL check with a friendly fallback message; `prefers-reduced-motion` → no auto-rotation, no
firing, no intro, instant camera moves; keyboard access to search and panel; panel text contrast
of at least 4.5:1; below 720 px width the side panel becomes a bottom sheet; loading progress
based on bytes received.

### 6.6 CLI (`python -m synapse`)
```
python -m synapse ingest       --config configs/demo-wikipedia.yaml   # sources → corpus (cached)
python -m synapse build        --config configs/demo-wikipedia.yaml   # corpus → data package
python -m synapse eval         --config configs/demo-wikipedia.yaml   # layout, clusters, search evaluation
python -m synapse serve        [--data local/<name>] [--port 8000]    # static server at the repository root; prints the URL
python -m synapse check-visual [--data <path>]                        # headless screenshots, console errors, browser tests
```
Exit codes: 0 success, 1 user error (message on stderr), 2 internal error. Logging: one key=value
line per step with timings.

### 6.7 Personal mode ("your own second brain")
1. Copy `configs/my-brain.example.yaml` to `configs/my-brain.yaml` (gitignored) and set the
   folders (an Obsidian vault, a notes folder, repositories).
2. `python -m synapse ingest --config configs/my-brain.yaml` and `… build …` write the package to
   `local/my-brain/` (gitignored).
3. `python -m synapse serve --data local/my-brain` prints a URL such as
   `http://localhost:8000/site/?data=../local/my-brain/`.

Nothing leaves the machine: GitHub Pages only deploys `site/`, which contains the public demo
data.

---

## 7. Evaluation protocol (fixed before results are looked at)

1. **Layout:** trustworthiness@10 (cosine) of the galaxy layout, next to random positions.
2. **Clusters:** the silhouette grid for k = 8–16, next to a random labelling; the cluster/link
   agreement (H4), next to the permutation baseline; the brain-placement neighbourhood score, next
   to random placement.
3. **Search:** 25 queries in `eval/search_queries.yaml`, written in Phase 6 **before** the first
   evaluation run, each with 1–3 acceptable target titles that exist in the corpus; at least 10
   are paraphrases that share no word with their targets' titles. Metrics: hit@1, hit@5 and mean
   reciprocal rank (MRR) for plain TF-IDF cosine (the baseline) and for LSA (the shipped method),
   overall and for the paraphrase subset. No tuning on these queries after the first run; later
   changes are labelled "exploratory".
4. **Parity:** the browser's top 5 (`window.synapse.search` in the headless browser) equals the
   Python reference for all 25 queries.
5. **Visual:** the check of §11 passes. Frame rate on a real GPU is an owner task (`?debug=1`).
6. Results go to `results/*.json` and `docs/EVALUATION.md`, with a verdict for H1–H4.

---

## 8. Repository structure

```
synapse-second-brain/
├── README.md                       Hero screenshot, live link, features, how it works, quick start, your own brain, evaluation, limitations, credits
├── PROJECT_PLAN.md                 This plan
├── pyproject.toml                  Package, exact pins, extras, tool config
├── .gitignore                      data/, local/, .venv/, caches, .env, test-results/, configs/my-brain.yaml
├── .github/workflows/ci.yml        Lint, format check, types, tests (no network, no browser)
├── .github/workflows/pages.yml     Deploys site/ to GitHub Pages
├── configs/
│   ├── demo-wikipedia.yaml         Public demo build
│   ├── fixture.yaml                Fixture vault build (tests, personal-mode check)
│   ├── my-brain.example.yaml       Template for a private build
│   ├── wikipedia_seeds.txt         Seed titles
│   └── stopwords.txt               Stop words (shared with the browser)
├── src/synapse/
│   ├── __init__.py, __main__.py    Version, CLI
│   ├── config.py, notes.py         Config validation, Note model, corpus I/O
│   ├── sources/                    __init__.py (registry), wikipedia.py, markdown.py
│   ├── text.py, embed.py           Tokenizer, LSA
│   ├── layout.py, clusters.py      UMAP 3D, clusters, labels, colours
│   ├── edges.py, brain.py          Links, display edges, brain view
│   ├── export.py, searcheval.py    Data package, reference search and evaluation
│   └── visual.py                   Headless browser checks
├── site/
│   ├── index.html                  Page, import map, overlays
│   ├── css/style.css               Design tokens, layout, glass panels
│   ├── js/main.js                  Boot, renderer, loop, hooks
│   ├── js/data.js                  Loads graph.json, search.bin, shell.bin
│   ├── js/scene/                   nodes.js, edges.js, starfield.js, shell.js, labels.js, view.js (morph)
│   ├── js/interaction.js           Hover, select, fly-to
│   ├── js/ui.js                    Search box, panel, legend, About, keyboard
│   ├── js/search.js, js/text.js    Pure: LSA search, tokenizer
│   ├── js/graph.js, js/tween.js    Pure: adjacency, BFS, easing, tweens
│   ├── js/random.js                Pure: seeded generator
│   ├── data/                       The public demo data package (generated, committed)
│   └── vendor/three/               Pinned three.js files, LICENSE, VERSION
├── scripts/
│   ├── vendor_three.py             Download, integrity check, copy of three.js
│   └── reproduce.sh                One command: build from cache → eval → visual check
├── eval/search_queries.yaml        The 25 evaluation queries
├── results/                        snapshot.json, layout_quality.json, clusters_grid.csv, cluster_link_agreement.json, brain_neighbourhood.json, search_eval.json
├── tests/
│   ├── unit/, interface/           Python unit and CLI tests
│   ├── fixture/                    vault/, wikipedia_api/ (recorded responses), tokenizer_cases.json
│   ├── data/                       Real-corpus checks (skipped when the data is missing)
│   └── js/                         JavaScript tests (Node.js, or the in-browser runner)
├── docs/
│   ├── PROGRESS.md, BUILD_LOG.md, OPEN_DECISIONS.md, ENVIRONMENT.md, DATA.md
│   ├── EVALUATION.md, GLOSSARY.md, STUDY_GUIDE.md
│   ├── screenshots/                Visual-check images (JPEG, small)
│   └── decisions/                  ADR-000-template.md … ADR-NNN-*.md
├── data/                           (gitignored) cache and corpus
└── local/                          (gitignored) private builds
```

---

## 9. Phases

Time estimates are for time-boxing; the order is the priority order. The **cut lines (§9.10)**
say what to drop when time runs short. Every phase that changes the site ends with a visual
check (§11).

### Phase 0: Setup and toolchain proof (≈25 min)
**Goal:** a working, tested, empty project — and proof that the machine can render and screenshot
a WebGL scene.
**Tasks:**
- [ ] `.venv` with Python 3.12 through the existing `uv`; `pyproject.toml` with src layout, exact
      pins, extra `dev`; editable install.
- [ ] `.gitignore` (§8); ruff, mypy (strict on `src/`), pytest with markers `data`, `slow`,
      `browser`; coverage threshold 80% on `src/synapse`.
- [ ] Package skeleton; `python -m synapse --help`.
- [ ] `scripts/vendor_three.py`: newest stable three.js from the npm registry, integrity check,
      copy of `build/` and the needed `examples/jsm/` files (OrbitControls, postprocessing,
      shaders, CSS2DRenderer), `LICENSE`, `VERSION`; a test checks that every import in the
      vendored files resolves.
- [ ] Playwright + Chromium. If Chromium cannot start because of missing system libraries,
      install the ones named in the error with `sudo dnf install -y` (typically nss, atk,
      at-spi2-atk, cups-libs, libdrm, libxkbcommon, libXcomposite, libXdamage, libXrandr,
      mesa-libgbm, pango, alsa-lib). Launch flags: `--use-angle=swiftshader`,
      `--enable-unsafe-swiftshader`, `--ignore-gpu-blocklist`.
- [ ] `visual.py` + `check-visual`: serve the repository root, open the page, wait for
      `window.synapse.ready`, capture JPEG screenshots, collect console errors and page errors,
      fail on a blank canvas (greyscale standard deviation and share of non-background pixels
      checked with pillow).
- [ ] A placeholder `site/index.html` with a glowing rotating object through the vendored three.js
      and bloom → screenshot `docs/screenshots/00-toolchain.jpg`.
- [ ] CI (`ci.yml`: lint, format check, types, tests without network and browser) and `pages.yml`
      (official `configure-pages`, `upload-pages-artifact`, `deploy-pages`; on push to `main` and
      manual dispatch; separate from CI).
- [ ] Doc templates; `docs/ENVIRONMENT.md` (CPU, RAM, disk, Python, Node.js presence, reachability
      of the Wikipedia API, the npm registry and PyPI; Chromium and WebGL status).
- [ ] ADR-001 stack; ADR-002 test and visual-check strategy.
**Deliverables:** installable package, vendored three.js, working visual check, CI and Pages files.
**Acceptance criteria:** `pytest` green; ruff and mypy clean; `python -m synapse --help` works;
the three.js integrity check passes; `check-visual` produces a non-blank `00-toolchain.jpg` with
zero console errors — or the fallback of §12 (R2) is recorded.
**Tests:** config, CLI help, vendor import resolution, the blank-canvas detector on a black and on
a non-black test image.
**Docs to write:** BUILD_LOG, PROGRESS, ENVIRONMENT, ADR-001, ADR-002.
**Questions the owner must be able to answer after this phase:**
1. Why is three.js copied into the repository instead of loaded from a CDN?
2. What is an import map, and why is there no bundler?
3. How does a machine without a GPU render WebGL, and what does that mean for performance numbers?
4. What does the blank-canvas check test, and what can it not see?
5. What did the toolchain screenshot prove?

### Phase 1: Sources and corpus (≈35 min)
**Goal:** both sources working and tested; the demo corpus downloaded and described.
**Tasks:**
- [ ] `notes.py`, `config.py`, `sources/markdown.py` with the fixture vault (§4.3, §4.4).
- [ ] `sources/wikipedia.py` (§4.2) tested on recorded API responses (no network in tests).
- [ ] Real ingest for `configs/demo-wikipedia.yaml` (network; sequential; not under the lock).
- [ ] `docs/DATA.md`: counts, resolved and unresolved seeds, exclusions per rule, extract-length
      distribution, links per article, the 15 best-connected articles, licence and attribution;
      `results/snapshot.json`.
- [ ] ADR-003 demo corpus selection.
**Deliverables:** both sources, the cached demo corpus, the data card.
**Acceptance criteria:** the fixture build yields exactly the hand-written notes, links, tags and
ghost links; the demo corpus has 1,500 articles (or the cut-line number) and the share with a
non-empty extract is recorded; every number in DATA.md comes from the ingest statistics.
**Tests:** wikilink parsing table (alias, heading, block reference, ghost, case), Markdown-link
resolution, front matter, ignore globs, code-block removal, API parsing, continuation, selection
scoring and exclusion rules.
**Docs to write:** DATA.md, BUILD_LOG, PROGRESS, ADR-003, GLOSSARY (corpus, wikilink, API
continuation, CC BY-SA).
**Questions the owner must be able to answer after this phase:**
1. How were the 1,500 articles chosen, and which bias does that create?
2. How does the Markdown source turn `[[links]]` into edges?
3. What are ghost links?
4. Why are only short excerpts published, and what does the licence require?
5. How would you point the engine at your own Obsidian vault?

### Phase 2: The semantic map (≈45 min)
**Goal:** vectors, 3D layout, clusters, edges and the data package, with measured quality.
**Tasks:**
- [ ] `text.py` + `tests/fixture/tokenizer_cases.json`; `embed.py`; `layout.py`; `clusters.py`;
      `edges.py`; `export.py` (brain positions temporarily equal to the galaxy positions until
      Phase 4); the reference search in `searcheval.py`.
- [ ] Build the demo package under the shared lock; write `results/layout_quality.json`,
      `results/clusters_grid.csv`, `results/cluster_link_agreement.json`.
- [ ] ADR-004 text representation; ADR-005 3D layout; ADR-006 clustering and labels; ADR-007
      display edges.
**Deliverables:** the demo data package in `site/data/` and its quality numbers.
**Acceptance criteria:** schema and size-budget tests pass; two builds are byte-identical;
`search.bin` read back equals the arrays; every quality number is stored next to its baseline.
**Tests:** tokenizer cases; LSA shapes and norms; the query formula applied to a training document
equals `svd.transform` up to float tolerance; k selection finds 3 on a seeded three-blob dataset;
colour function stable; display-edge cap; export schema.
**Docs to write:** BUILD_LOG (one note traced from text to vector to position), PROGRESS, ADR-004
…007, GLOSSARY (TF-IDF, LSA, SVD, UMAP, trustworthiness, k-means, silhouette, c-TF-IDF).
**Questions the owner must be able to answer after this phase:**
1. What does LSA do, in plain words, and why 48 dimensions?
2. What does trustworthiness measure, and what did you get compared with the baseline?
3. How was k chosen, and what was the silhouette compared with random labels?
4. How are cluster names made, and when are they wrong?
5. Why are only 8 edges per node drawn?

### Phase 3: The scene (≈60 min)
**Goal:** the glowing galaxy on screen.
**Tasks:**
- [ ] `index.html` (import map, overlays, loading screen), `css/style.css` (design tokens),
      `js/main.js` (renderer, camera, controls, bloom, resize, loop with a clock), `js/data.js`,
      `js/random.js`, `js/scene/nodes.js`, `edges.js` (firing shader), `starfield.js`,
      `labels.js`; test hooks `ready`, `setClock`, `stats`.
- [ ] Visual check and **at least two iterations** on the look (bloom, sizes, edge opacity,
      colours), each with screenshots and a "Visual check" note.
- [ ] ADR-009 rendering approach.
**Deliverables:** the Galaxy scene with firing synapses.
**Acceptance criteria:** `check-visual` is non-blank with zero console errors; the screenshot
shows the clusters in distinct colours with glow and visible synapses (described in the note);
a test scans `site/` and finds no external URLs except the Wikipedia article links.
**Tests:** `random.js` determinism; data-loader parsing of a small package (browser runner).
**Docs to write:** BUILD_LOG with the Visual-check notes, PROGRESS, ADR-009, GLOSSARY (shader,
vertex/fragment, additive blending, bloom, post-processing).
**Questions the owner must be able to answer after this phase:**
1. What is a shader, and what do the neuron and synapse shaders compute?
2. How does bloom create the glow?
3. Why one `Points` object instead of 1,500 separate meshes?
4. How do the travelling pulses on the synapses work?
5. Why is randomness in the browser seeded?

### Phase 4: Brain view (≈45 min)
**Goal:** the brain-shaped arrangement and the morph between both views.
**Tasks:**
- [ ] `brain.py` (§5.6) and its export (brain positions in `graph.json`, `shell.bin`);
      `results/brain_neighbourhood.json`; rebuild under the lock.
- [ ] `js/scene/shell.js`, `js/scene/view.js` (morph), the view toggle and `B` key; Brain is the
      default view.
- [ ] Visual check: `01-brain.jpg` and `02-galaxy.jpg`; iterate on the shell and the region colours.
- [ ] ADR-008 Brain view as an artistic layout.
**Deliverables:** Brain view, shell, morph.
**Acceptance criteria:** brain tests pass (inside the volume, every cluster inside its own region,
deterministic, no duplicate positions); both views captured; the morph works both ways through
`setView`; the neighbourhood score is stored next to random placement.
**Tests:** membership of known points (a hemisphere centre is inside, a far point and a point in
the gap are outside); the region assignment is a permutation; placement determinism.
**Docs to write:** BUILD_LOG, PROGRESS, ADR-008, GLOSSARY (ellipsoid, Hungarian algorithm, PCA).
**Questions the owner must be able to answer after this phase:**
1. How is the brain shape built from a few ellipsoids?
2. How are clusters assigned to regions?
3. What does the Brain view keep from the semantic map, and what does it not?
4. How does the morph animation work?
5. Why is the Galaxy view the "true" map?

### Phase 5: Exploration (≈45 min)
**Goal:** hover, select, fly, read, filter.
**Tasks:**
- [ ] `js/interaction.js` (raycasting, neighbour highlight, labels, selection, fly-to with
      `js/tween.js`), `js/ui.js` (side panel, legend solo, reset, keyboard), `js/graph.js`.
- [ ] Hooks `select` and `hover`; visual check `03-hover.jpg`, `04-selected.jpg`,
      `07-legend-solo.jpg`.
**Deliverables:** the exploration experience.
**Acceptance criteria:** after `select(title)` the panel shows the right title, cluster and
neighbours (DOM checks in the headless browser); screenshots captured and described; JavaScript
unit tests pass (Node.js `--test` when available, otherwise the in-browser runner).
**Tests:** `tween.js` easing end points and durations; `graph.js` neighbours and BFS on a tiny
hand-made graph.
**Docs to write:** BUILD_LOG, PROGRESS, GLOSSARY (raycasting, easing).
**Questions the owner must be able to answer after this phase:**
1. How does the mouse find a point in 3D?
2. How are neighbours highlighted without rebuilding the geometry?
3. How does the camera fly smoothly to a node?
4. Where do the "Connected thoughts" come from, and how are they ordered?
5. What changes on a small screen?

### Phase 6: Search and the thought pulse (≈45 min)
**Goal:** ask the brain, see the thought travel, and know how good the search is.
**Tasks:**
- [ ] **First** write `eval/search_queries.yaml` (§7.3) and commit it.
- [ ] `js/text.js` and `js/search.js` (pure); search UI; thought pulse (BFS paths, sprite with
      trail, node flashes, path highlight, framing); hooks `search` and `pulse`.
- [ ] `python -m synapse eval`: baseline vs LSA → `results/search_eval.json`; browser parity run.
- [ ] Visual check `05-search-pulse.jpg` (clock set to the middle of the pulse).
- [ ] `docs/EVALUATION.md` (layout, clusters, brain placement, search, parity, H1–H4 verdicts);
      ADR-010 in-browser search and binary format.
**Deliverables:** search, pulse, evaluation.
**Acceptance criteria:** parity 25/25; the tokenizer cases pass in JavaScript; the evaluation file
holds baseline and LSA metrics, overall and for paraphrases; the pulse screenshot shows the path.
**Tests:** `search.js` on a tiny package with a hand-computed order; parity test; pulse path on a
hand-made graph.
**Docs to write:** EVALUATION.md, BUILD_LOG, PROGRESS, ADR-010, GLOSSARY (hit@k, MRR,
paraphrase, parity, BFS).
**Questions the owner must be able to answer after this phase:**
1. Walk through everything between typing a query and the pulse.
2. Why does LSA find articles that do not contain the query words?
3. What were hit@5 for the baseline and for LSA, overall and for paraphrases?
4. How do you know the browser search equals the Python search?
5. What would change with neural embeddings or an HNSW index (your vector-search project)?

### Phase 7: Cinematic polish and robustness (≈40 min)
**Goal:** the first ten seconds feel magical, and nothing breaks.
**Tasks:**
- [ ] Intro boot sequence; About modal (method in six steps, the honesty note of §5.6,
      attribution, licences, repository link); reduced motion; bottom sheet on small screens;
      WebGL fallback; loading progress; inline SVG favicon; Open Graph and Twitter meta tags with
      a preview image (`site/og.jpg`, at most 300 KB, from a screenshot).
- [ ] Final look pass with the full visual check (all screenshots, including `06-mobile.jpg` at
      390 × 844 and a reduced-motion run) and at least one improvement iteration.
**Deliverables:** the polished site.
**Acceptance criteria:** all screenshots captured; zero console errors in every run; the
reduced-motion run shows no auto-rotation and no intro; the package and site download size is
recorded.
**Tests:** the visual check runs; a DOM check for the About content and the attribution.
**Docs to write:** BUILD_LOG ("which visual choices changed after looking at screenshots, and
why"), PROGRESS, README section "Showcase".
**Questions the owner must be able to answer after this phase:**
1. What does the intro do, and how is it skipped?
2. How does the site respect reduced motion?
3. What does the About text say about the Brain view?
4. How large is the full download, and what dominates it?
5. Which visual choices did you change after looking at screenshots, and why?

### Phase 8: Personal mode, README and study guide (≈50 min)
**Goal:** the owner can show it, explain it and use it for his own notes.
**Tasks:**
- [ ] `configs/my-brain.example.yaml`; `serve`; personal mode end to end on the fixture vault
      (ingest → build into `local/fixture-brain/` → serve → visual check with
      `?data=../local/fixture-brain/` → `08-personal-mode.jpg`); ADR-011 personal mode and privacy.
- [ ] `scripts/reproduce.sh` (build from cache → eval → visual check); run it.
- [ ] README: hero screenshot at the top; live link (`https://boonethomas.github.io/synapse-second-brain/`,
      marked "after Pages is enabled"); features; how it works (Mermaid); quick start; "Build your
      own second brain" with the privacy note; evaluation summary with real numbers; limitations;
      credits and licences (three.js MIT, Wikipedia CC BY-SA 4.0).
- [ ] Clean-clone check in `/tmp` (fixture build, tests, visual check).
- [ ] GLOSSARY complete; "Found and NOT Removed" table.
- [ ] `docs/STUDY_GUIDE.md` in Dutch: pitch of 30 s and 2 min; one search traced end to end; the
      ADR table (problem / chosen / rejected / choose differently if); 15 likely interview
      questions with first-person model answers and real numbers; weak points and how to say them;
      numbers to know; demo script (action / expected result / what to say); WebGL, shaders, LSA
      and UMAP in simple words; one-page cheat sheet.
**Deliverables:** personal mode, reproduce script, README, study guide.
**Acceptance criteria:** the clean clone passes; personal mode works on the fixture; every number
in README, EVALUATION and STUDY_GUIDE is traceable to `results/` or BUILD_LOG.
**Docs to write:** README, STUDY_GUIDE, BUILD_LOG, PROGRESS, ADR-011.
**Questions the owner must be able to answer after this phase:**
1. How do you build a private brain from your own notes, step by step?
2. Why does your private data never reach GitHub?
3. Give the 30-second pitch.
4. What is the weakest part, and how would you improve it?
5. What would you build next?

### Phase X: Optional extensions (only after Phase 8 is committed and pushed), in this order
- **X1 Showcase video:** a 10–15 s recording of the intro, the morph and a search pulse with
  Playwright's video recording (WebM; MP4 or GIF only if `ffmpeg` is available) in `docs/media/`,
  for LinkedIn and the README.
- **X2 Time and recency (personal mode):** node glow by last-modified date (file time or Git
  history) and a "growth" animation that builds the brain in creation order.
- **X3 Repository preset:** folder hubs, README hubs and Python docstrings as notes; ignore build
  folders.
- **X4 Smaller search index:** int8 quantisation of the components and node vectors; download
  size, parity and hit@5 measured.
- **X5 Neural embeddings for private builds:** sentence-transformers vectors for the layout (ADR;
  LSA stays for in-browser search), compared on the evaluation set.

### 9.10 Cut lines (Europe/Brussels time)
- **06:00** — Phase 1 not finished: limit the demo corpus to 800 articles.
- **07:00** — Phase 2 not finished: fixed k = 12 without the grid; keep trustworthiness.
- **07:50** — Phase 4 starts at the latest; if late, place nodes at random points inside their
  region (no Hungarian assignment inside regions).
- **08:35** — Phase 5 starts at the latest.
- **09:20** — Phase 6 starts at the latest; if late, search and fly-to without the pulse animation.
- **10:00** — Phase 7 starts at the latest; if late, only About, reduced motion and the final
  visual check.
- **10:40** — Phase 8 starts at the latest, whatever is unfinished.
- **12:15** — everything committed and pushed.

---

## 10. Documentation system

| File | Purpose | When updated |
|---|---|---|
| `PROJECT_PLAN.md` | Intentions | Now; later only "Update" notes |
| `README.md` | Showcase, run, own brain, evaluation, limitations, credits | When features or numbers change; verified in Phase 8 |
| `docs/PROGRESS.md` | Checklist of all phases and tasks | After each task |
| `docs/BUILD_LOG.md` | What was built, how it works, real results, Visual-check notes, owner checks | During each phase |
| `docs/OPEN_DECISIONS.md` | Every decision not settled by this plan: decision, chosen, main alternative, ADR, effort to reverse | At the moment of the decision |
| `docs/decisions/ADR-NNN-*.md` | One per non-trivial decision | At the moment of the decision |
| `docs/ENVIRONMENT.md` | Machine, Python, browser and WebGL status, reachability | Phase 0, and when it changes |
| `docs/DATA.md` | Data card and snapshot | Phase 1 |
| `docs/EVALUATION.md` | Protocol, results next to baselines, H1–H4, limitations | Phases 2, 4 and 6 |
| `docs/GLOSSARY.md` | Terms in 2–4 sentences with an example from this project | When a term is first used |
| `docs/STUDY_GUIDE.md` | Interview preparation (Dutch) | Phase 8 |
| `docs/screenshots/` | Visual-check images | Every visual phase |

**ADR format:** Status · Context (with real numbers) · Options Considered (pros/cons) · Decision ·
Consequences (measured / negative / risks) · When I Would Choose Differently. Status line for
decisions taken during the build: `Accepted (Phase N). Proposed by the builder; owner review pending.`

**BUILD_LOG headings per phase:** Decisions at the Start · What Was Built · How It Works (one
concrete flow) · Key Files · Code Explained (why, not what) · Results (real, with the command) ·
Visual Check (screenshots, what was seen, what changed) · Deviations From the Plan · Problems Met
and Solutions · Not Verified Here · Found and NOT Removed · How to Run / Test · Owner Check —
5 Questions (with model answers using the real results).

**Planned ADRs:** 001 stack (raw three.js, static, vendored) · 002 test and visual-check strategy ·
003 demo corpus selection · 004 text representation · 005 3D layout · 006 clustering and labels ·
007 display edges · 008 Brain view as an artistic layout · 009 rendering approach · 010 in-browser
search and binary format · 011 personal mode and privacy.

---

## 11. Working rules

- One phase at a time, in order; the phase's acceptance criteria must pass before the next starts.
- Decisions this plan does not settle: weigh 2–4 options, choose the recommended one, write the
  ADR and add a row to `docs/OPEN_DECISIONS.md`.
- Only real numbers from repeatable runs, always next to their baseline; hypotheses labelled;
  "Not Verified Here" in every phase; demo or fixture data labelled everywhere, including the site.
- **Visual check:** every phase that changes the site ends with `python -m synapse check-visual`.
  The builder opens the screenshots, looks at them, and writes a "Visual Check" note: what is
  visible, what is wrong or ugly, what was changed. No visual claim in any document without a
  screenshot that shows it. Things only a real GPU or a human can judge (smoothness, frame rate,
  overall beauty) go to the owner tasks.
- Tests are written with the code; the suite is green at the end of every phase.
- No libraries outside §3 without an ADR with a measured reason. Non-goals stay non-goals.
- Report before removing: candidates go into the "Found and NOT Removed" table.
- Explainable beats clever: small functions, type hints, comments for the *why*, shaders commented
  line by line.
- The machine is shared with two other builds and has 2 cores: CPU-heavy steps (UMAP, clustering
  grid, brain placement, headless browser runs) run under `flock /tmp/heavy-jobs.lock`; network
  downloads do not, but stay sequential and polite. While waiting for the lock, work on tasks that
  do not need it.
- **Git:** commit at the end of every phase and at least every hour; `git status -uall` first;
  explicit paths (never `git add .` or `git add -A`); short imperative messages without emojis;
  code and docs in separate commits where natural; push to `origin main`; never `--force`, never
  rewrite history.
- Never in git: `data/`, `local/`, `configs/my-brain.yaml`, `.venv`, caches, `.env`, secrets,
  files above 5 MB without a written reason (the vendored three.js files are the expected
  exception, recorded in ADR-001).

---

## 12. Risks and mitigations

| # | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| R1 | Wikipedia API unreachable or rate-limited | High | Low | Polite pacing, retries, cache; fallback of §4.5, labelled |
| R2 | Headless Chromium or WebGL does not run on the machine | High | Medium | Install the missing libraries; if it still fails, browser checks are recorded as not verified, JavaScript unit tests run in Node.js, and the visual check becomes an owner task |
| R3 | The scene looks cluttered (a "hairball") | High | Medium | Display-edge cap, low opacity, bloom tuned from screenshots, cluster solo |
| R4 | umap-learn or its compiler does not work | Medium | Low | t-SNE fallback with an ADR |
| R5 | CPU contention with the other two builds | Medium | High | Shared lock for heavy steps; small screenshot sizes; non-heavy work while waiting |
| R6 | Large download for visitors | Medium | Low | Size-budget test; three.js files limited to what is imported |
| R7 | Browser and Python search drift apart | Medium | Medium | Shared tokenizer cases; parity test on all 25 queries |
| R8 | Licence of the Wikipedia text | Medium | Low | Short excerpts only, attribution and links |
| R9 | Running out of time | High | Medium | Priority order and cut lines (§9.10); commits every phase |
| R10 | GitHub Pages not available while the repository is private on a free account | Low | High | Site works locally; Pages workflow separate from CI; enabling Pages is an owner task |
| R11 | Differences between three.js versions | Medium | Low | One pinned, vendored version; addons from the same version |

---

## 13. Open questions for the owner — answered in planning

| Question | Answer |
|---|---|
| Public demo data? | ~1,500 English Wikipedia articles around 46 AI and computer-science seeds |
| Personal data? | Never in the repository; personal builds in `local/`, served locally |
| Look and feel? | Dark, cinematic, neon, glowing; Brain view by default, Galaxy view as the true map |
| Search? | LSA in the browser, evaluated against plain TF-IDF |
| Frontend technology? | Plain JavaScript and vendored three.js; no framework, no bundler |
| Hosting? | GitHub Pages (owner enables it); works locally too |
| Time budget? | Until 2026-12-11 12:15 Europe/Brussels, with the cut lines of §9.10 |
| Operating system / tools? | Linux cloud VM, 2 cores, 7.6 GiB RAM, no GPU; Python 3.12 via `uv`; headless Chromium |
| Language of the files? | English; study guide in Dutch |
| Branching? | `main` only, commit per phase |
| Audience? | Portfolio, LinkedIn, interviews, Fontys, and the owner's own future use |
