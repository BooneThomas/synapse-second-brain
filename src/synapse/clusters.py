"""Clustering: k-means with silhouette-based k selection."""

from __future__ import annotations

import csv
import json
import logging
import math
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity

from synapse.text import tokenize

logger = logging.getLogger("synapse.clusters")

RESULTS_DIR = Path("results")


def _hsl_to_rgb(h: float, s: float, lightness: float) -> str:
    """Convert HSL to sRGB hex string."""
    c = (1 - abs(2 * lightness - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = lightness - c / 2
    if h < 60:
        r, g, b = c, x, 0.0
    elif h < 120:
        r, g, b = x, c, 0.0
    elif h < 180:
        r, g, b = 0.0, c, x
    elif h < 240:
        r, g, b = 0.0, x, c
    elif h < 300:
        r, g, b = x, 0.0, c
    else:
        r, g, b = c, 0.0, x
    ri = int((r + m) * 255 + 0.5)
    gi = int((g + m) * 255 + 0.5)
    bi = int((b + m) * 255 + 0.5)
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def compute_clusters(
    node_vectors: np.ndarray,
    positions: np.ndarray,
    notes: list[Any],
    k_range: tuple[int, int] = (8, 16),
    stopwords: set[str] | None = None,
    cluster_names: dict[str, str] | None = None,
    results_dir: Path | None = None,
) -> dict[str, Any]:
    """Compute clusters with silhouette-based k selection.

    Returns dict with labels, k, silhouette, clusters info, etc.
    """
    if stopwords is None:
        stopwords = set()
    if cluster_names is None:
        cluster_names = {}

    n = len(node_vectors)
    k_min, k_max = k_range
    k_max = min(k_max, n - 1)
    k_min = max(k_min, 2)

    # Grid search
    grid: list[dict[str, Any]] = []
    best_k = k_min
    best_sil = -1.0
    best_labels: np.ndarray | None = None

    for k in range(k_min, k_max + 1):
        km = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = km.fit_predict(node_vectors)
        sil = float(silhouette_score(node_vectors, labels, metric="cosine"))
        grid.append({"k": k, "silhouette": round(sil, 4)})
        if sil > best_sil:
            best_sil = sil
            best_k = k
            best_labels = labels

    assert best_labels is not None

    # Random baseline
    rng = np.random.RandomState(42)
    random_labels = rng.randint(0, best_k, size=n)
    random_sil = float(silhouette_score(node_vectors, random_labels, metric="cosine"))

    logger.info("clusters: best_k=%d silhouette=%.4f random=%.4f", best_k, best_sil, random_sil)

    # Save grid
    out = results_dir if results_dir is not None else RESULTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "clusters_grid.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["k", "silhouette"])
        writer.writeheader()
        writer.writerows(grid)

    # Cluster labels (c-TF-IDF)
    from sklearn.feature_extraction.text import TfidfVectorizer

    def analyzer(text: str) -> list[str]:
        return tokenize(text, stopwords)

    cluster_docs = []
    for ci in range(best_k):
        mask = best_labels == ci
        texts = [f"{notes[i].title} {notes[i].text}" for i in range(n) if mask[i]]
        cluster_docs.append(" ".join(texts))

    all_docs = [f"{note.title} {note.text}" for note in notes]
    all_text = " ".join(all_docs)

    tfidf_cluster = TfidfVectorizer(
        analyzer=analyzer, max_features=3000, norm="l2", dtype=np.float32
    )
    X_cluster = tfidf_cluster.fit_transform(cluster_docs + [all_text])
    terms = tfidf_cluster.get_feature_names_out()

    clusters_info = []
    for ci in range(best_k):
        mask = best_labels == ci
        cluster_vecs = node_vectors[mask]
        centroid = cluster_vecs.mean(axis=0)
        centroid_norm = centroid / (np.linalg.norm(centroid) + 1e-10)

        # c-TF-IDF: cluster vector minus mean
        diff = X_cluster[ci].toarray().flatten() - X_cluster[-1].toarray().flatten()
        top_idx = diff.argsort()[::-1][:3]
        label = " · ".join(terms[i] for i in top_idx)

        # Anchor: closest to centroid
        sims = cosine_similarity(cluster_vecs, centroid_norm.reshape(1, -1)).flatten()
        anchor_local = int(sims.argmax())
        anchor_idx = int(np.where(mask)[0][anchor_local])
        anchor_title = notes[anchor_idx].title

        # Override label if config has one for this anchor
        if anchor_title in cluster_names:
            label = cluster_names[anchor_title]

        # Colour from galaxy position azimuth
        galaxy_centroid = positions[mask].mean(axis=0)
        hue = (math.degrees(math.atan2(galaxy_centroid[2], galaxy_centroid[0])) + 360) % 360
        color = _hsl_to_rgb(hue, 0.85, 0.62)

        clusters_info.append(
            {
                "label": label,
                "anchor": anchor_title,
                "color": color,
                "size": int(mask.sum()),
                "centroid_p": galaxy_centroid.round(2).tolist(),
            }
        )

    # Cluster/link agreement (H4)
    link_set = set()
    id_to_idx = {note.id: i for i, note in enumerate(notes)}
    for i, note in enumerate(notes):
        for target_id in note.links:
            j = id_to_idx.get(target_id)
            if j is not None:
                pair = (min(i, j), max(i, j))
                link_set.add(pair)

    if link_set:
        intra = sum(1 for i, j in link_set if best_labels[i] == best_labels[j])
        total = len(link_set)
        intra_share = intra / total

        # Permutation baseline
        perm_shares = []
        for seed in range(100):
            perm_rng = np.random.RandomState(seed)
            perm_labels = perm_rng.permutation(best_labels)
            perm_intra = sum(1 for i, j in link_set if perm_labels[i] == perm_labels[j])
            perm_shares.append(perm_intra / total)
        perm_mean = float(np.mean(perm_shares))
    else:
        intra_share = 0.0
        perm_mean = 0.0

    agreement = {
        "intra_cluster_share": round(intra_share, 4),
        "permutation_baseline": round(perm_mean, 4),
        "total_edges": len(link_set),
    }
    with open(out / "cluster_link_agreement.json", "w") as f:
        json.dump(agreement, f, indent=2, sort_keys=True)

    logger.info("link agreement: intra=%.4f baseline=%.4f", intra_share, perm_mean)

    return {
        "labels": best_labels,
        "k": best_k,
        "silhouette": best_sil,
        "random_silhouette": random_sil,
        "clusters": clusters_info,
        "grid": grid,
        "agreement": agreement,
    }
