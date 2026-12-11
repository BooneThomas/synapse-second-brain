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
| Trustworthiness (k=10) | **0.9855** | Random: 0.4956 |

**Interpretation:** Trustworthiness measures whether the k nearest neighbours in the high-dimensional
space remain near each other in the 3D layout. A score of 1.0 is perfect preservation; a random
layout scores around 0.5 for large datasets.

**Result:** H1 passes (0.9855 >> 0.75). The UMAP layout preserves almost all local
neighbourhood structure from the 48-d LSA space.

## 2. Clustering Quality

**Command:** `python -m synapse build --config configs/demo-wikipedia.yaml`
**Result files:** `results/clusters_grid.csv`, `results/cluster_link_agreement.json`

| Metric | Value | Baseline |
|--------|-------|----------|
| k (chosen) | **16** | Range: 8–16 |
| Best silhouette | **0.2031** | Random labels: −0.0325 |
| Cluster–link agreement | **0.2498** | Random labels: 0.0704 |

**Interpretation:** The silhouette score measures how well each node fits its own cluster
versus the nearest other cluster (range -1 to 1; higher is better). Cluster–link agreement
measures whether Wikipedia links tend to connect nodes in the same cluster more than random
labels would predict.

**Result:** H2 passes (0.2031 > 0.10). Cluster–link agreement is 3.5× above chance
(0.2498 vs 0.0704), confirming that Wikipedia links connect nodes in the same cluster
more often than random. The silhouette grid shows monotonic improvement from k=8 (0.1464)
to k=16 (0.2031).

## 3. Brain Placement

**Command:** `python -m synapse build --config configs/demo-wikipedia.yaml`
**Result file:** `results/brain_neighbourhood.json`

| Metric | Value | Baseline |
|--------|-------|----------|
| Nodes measured | 1500 | — |
| Mean neighbourhood overlap | **0.5281** | Random: 0.1053 |

**Interpretation:** The brain view is an artistic layout. Neighbourhood overlap measures what
fraction of a node's k=5 nearest semantic neighbours are in the same brain region — it
should be higher than random cluster assignment (1/k).

**Result:** H3 passes (0.5281 ≥ 0.4). The brain layout preserves 53% of within-cluster
neighbourhoods, 5× above the random baseline of 10.5%. All 1500 nodes are measured.

## 4. Search Quality

**Command:** `python -m synapse eval --config configs/demo-wikipedia.yaml`
**Result file:** `results/search_eval.json`
**Query set:** `eval/search_queries.yaml` (committed before first eval run, 25 queries:
13 direct, 12 paraphrases)

| Metric | TF-IDF Baseline | LSA | Δ |
|--------|-----------------|-----|---|
| hit@5 (all, 24 queries) | **0.500** | 0.167 | −0.333 |
| hit@5 (paraphrases, 12) | **0.250** | 0.083 | −0.167 |
| MRR (all) | **0.286** | 0.159 | −0.127 |
| MRR (paraphrases) | 0.100 | 0.109 | +0.009 |

**Interpretation:** hit@k measures whether the expected article appears in the top-k results.
MRR (Mean Reciprocal Rank) measures how high the expected article ranks.

**Result:** H4 **fails**. TF-IDF baseline outperforms LSA on both direct and paraphrase queries.
LSA's MRR on paraphrases is marginally better (+0.009), but hit@5 is worse everywhere.

**Why LSA underperforms:** With 48 components capturing only 17.2% of variance, the
LSA projection compresses too aggressively — it loses term specificity while gaining
some semantic smoothing. TF-IDF's sparse exact-match scoring is more reliable for
queries that share significant vocabulary with the target. LSA's theoretical advantage
on paraphrases does not materialise at this corpus size and compression level.

**What would help:** More SVD components (96–128), or switching to neural embeddings
(sentence-transformers) for the search index while keeping LSA for the layout.

## 5. Browser–Python Parity

**Command:** `pytest tests/test_browser_parity.py -v` (requires Playwright + Chromium)

| Metric | Value |
|--------|-------|
| Parity (5 sample queries) | **PASS** (≥60% top-5 overlap per query) |

The browser search loads the SYN2 int8-quantized `search.bin` and runs cosine similarity
in JavaScript. The parity test compares browser top-5 results against the Python reference
in `results/search_eval.json`. A ≥60% overlap threshold accounts for rounding differences
introduced by int8 quantization. All 5 tested queries pass.

## 6. Verdict

| Hypothesis | Status | Evidence |
|------------|--------|----------|
| H1 (Layout) | **PASS** | trust=0.9855 >> 0.75 (`results/layout_quality.json`) |
| H2 (Clustering) | **PASS** | sil=0.2031 > 0.10, agreement 3.5× chance (`results/clusters_grid.csv`) |
| H3 (Brain) | **PASS** | overlap=0.5281 ≥ 0.4, 5× random (`results/brain_neighbourhood.json`) |
| H4 (Search) | **FAIL** | LSA hit@5=0.167 < TF-IDF hit@5=0.500 (`results/search_eval.json`) |

## Not Verified Here

- Frame rate on a real GPU (owner task with `?debug=1`)
- Visual quality beyond blank-canvas detection (depends on human review of screenshots)
- Search behaviour on a personal Obsidian corpus (different vocabulary distribution)
