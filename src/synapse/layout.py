"""Galaxy layout: UMAP 3D with t-SNE fallback."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.manifold import trustworthiness as _trustworthiness

logger = logging.getLogger("synapse.layout")

RESULTS_DIR = Path("results")


def compute_layout(
    node_vectors: np.ndarray,
    n_neighbors: int = 15,
    min_dist: float = 0.15,
    results_dir: Path | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Compute 3D positions from node vectors using UMAP (t-SNE fallback).

    Returns: (positions [n, 3], quality dict)
    """
    n = len(node_vectors)
    actual_neighbors = min(n_neighbors, n - 1)

    try:
        import umap

        logger.info("using UMAP (n_neighbors=%d, min_dist=%.2f)", actual_neighbors, min_dist)
        reducer = umap.UMAP(
            n_components=3,
            n_neighbors=actual_neighbors,
            min_dist=min_dist,
            metric="cosine",
            random_state=42,
        )
        positions = reducer.fit_transform(node_vectors).astype(np.float64)
        method = "umap"
    except Exception as e:
        logger.warning("UMAP failed (%s), falling back to t-SNE", e)
        from sklearn.manifold import TSNE

        perplexity = min(30, n - 1)
        tsne = TSNE(
            n_components=3,
            metric="cosine",
            init="pca" if n > 50 else "random",
            perplexity=perplexity,
            random_state=42,
        )
        positions = tsne.fit_transform(node_vectors).astype(np.float64)
        method = "tsne"

    # Centre, orient by PCA, scale
    positions = positions - positions.mean(axis=0)
    if n > 3:
        from sklearn.decomposition import PCA

        pca = PCA(n_components=3, random_state=42)
        positions = pca.fit_transform(positions)

    # Scale so 98th percentile radius is 100
    radii = np.linalg.norm(positions, axis=1)
    p98 = float(np.percentile(radii, 98))
    if p98 > 0:
        positions = positions * (100.0 / p98)

    # Round
    positions = np.round(positions, 2)

    # Quality: trustworthiness (n_neighbors must be < n_samples / 2)
    trust_k = min(10, n // 2 - 1)
    if trust_k < 1:
        trust_k = 1
    trust = float(_trustworthiness(node_vectors, positions, n_neighbors=trust_k, metric="cosine"))

    # Random baseline
    rng = np.random.RandomState(42)
    random_pos = rng.randn(n, 3)
    random_trust = float(
        _trustworthiness(node_vectors, random_pos, n_neighbors=trust_k, metric="cosine")
    )

    quality = {
        "method": method,
        "trustworthiness_10": round(trust, 4),
        "random_baseline": round(random_trust, 4),
        "n_nodes": n,
    }

    # Save results
    out = results_dir if results_dir is not None else RESULTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "layout_quality.json", "w") as f:
        json.dump(quality, f, indent=2, sort_keys=True)

    logger.info("layout: method=%s trust=%.4f random=%.4f", method, trust, random_trust)
    return positions, quality
