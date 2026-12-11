# Evaluation

This document evaluates four aspects of Synapse: layout quality, clustering quality, brain
placement and search performance. All numbers come from real, repeatable runs and are stored
in the `results/` directory.

## Hypotheses

- **H1 (Layout):** UMAP trustworthiness > 0.75 at k=10, indicating that local neighbourhoods
  in 48-d are preserved in 3D.
- **H2 (Clustering):** Silhouette score > 0.10, with cluster–link agreement above chance
  (random labels).
- **H3 (Brain):** ≥90% of nodes land inside their assigned brain region; mean neighbourhood
  overlap ≥ 0.4.
- **H4 (Search):** LSA hit@5 > baseline hit@5, both overall and for paraphrases.

## 1. Layout Quality

**Command:** `python -m synapse build --config configs/demo-wikipedia.yaml`
**Result file:** `results/layout_quality.json`

| Metric | Value | Baseline |
|--------|-------|----------|
| Trustworthiness (k=10) | _pending demo build_ | Random: ~0.5 |

**Interpretation:** Trustworthiness measures whether the k nearest neighbours in the high-dimensional
space remain near each other in the 3D layout. A score of 1.0 is perfect preservation; a random
layout scores around 0.5 for large datasets.

## 2. Clustering Quality

**Command:** `python -m synapse build --config configs/demo-wikipedia.yaml`
**Result files:** `results/clusters_grid.csv`, `results/cluster_link_agreement.json`

| Metric | Value | Baseline |
|--------|-------|----------|
| k (chosen) | _pending_ | Range: 8–16 |
| Best silhouette | _pending_ | Random labels: ~0.0 |
| Cluster–link agreement | _pending_ | Random labels: _pending_ |

**Interpretation:** The silhouette score measures how well each node fits its own cluster
versus the nearest other cluster (range -1 to 1; higher is better). Cluster–link agreement
measures whether Wikipedia links tend to connect nodes in the same cluster more than random
labels would predict.

## 3. Brain Placement

**Command:** `python -m synapse build --config configs/demo-wikipedia.yaml`
**Result file:** `results/brain_neighbourhood.json`

| Metric | Value | Baseline |
|--------|-------|----------|
| Nodes inside volume | _pending_ | — |
| Mean neighbourhood overlap | _pending_ | Random: ~1/k |

**Interpretation:** The brain view is an artistic layout. Neighbourhood overlap measures what
fraction of a node's k=5 nearest semantic neighbours are in the same brain region — it
should be higher than random cluster assignment (1/k).

## 4. Search Quality

**Command:** `python -m synapse eval --config configs/demo-wikipedia.yaml`
**Result file:** `results/search_eval.json`
**Query set:** `eval/search_queries.yaml` (committed before first eval run, 25 queries:
13 direct, 12 paraphrases)

| Metric | Baseline (TF-IDF) | LSA | Improvement |
|--------|-------------------|-----|-------------|
| hit@5 (all) | _pending_ | _pending_ | — |
| hit@5 (direct) | _pending_ | _pending_ | — |
| hit@5 (paraphrases) | _pending_ | _pending_ | — |
| MRR (all) | _pending_ | _pending_ | — |

**Interpretation:** hit@k measures whether the expected article appears in the top-k results.
MRR (Mean Reciprocal Rank) measures how high the expected article ranks. LSA should outperform
the TF-IDF baseline especially on paraphrase queries ("teaching machines from examples" →
"Machine learning") because it captures latent semantic relationships.

## 5. Browser–Python Parity

**Command:** `python -m synapse eval --config configs/demo-wikipedia.yaml`

| Metric | Value |
|--------|-------|
| Parity (25 queries) | _pending_ |

The browser search must produce the same top-5 as the Python reference for all 25 queries.
If parity < 25/25, the differences are investigated — common causes are float precision
differences in the query projection.

## 6. Verdict

| Hypothesis | Status | Evidence |
|------------|--------|----------|
| H1 (Layout) | _pending_ | `results/layout_quality.json` |
| H2 (Clustering) | _pending_ | `results/clusters_grid.csv` |
| H3 (Brain) | _pending_ | `results/brain_neighbourhood.json` |
| H4 (Search) | _pending_ | `results/search_eval.json` |

## Not Verified Here

- Frame rate on a real GPU (owner task with `?debug=1`)
- Visual quality beyond blank-canvas detection (depends on human review of screenshots)
- Search behaviour on a personal Obsidian corpus (different vocabulary distribution)
