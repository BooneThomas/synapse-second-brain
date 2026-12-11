"""Brain view: artistic layout with brain-shaped volume."""

from __future__ import annotations

import json
import logging
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

logger = logging.getLogger("synapse.brain")

RESULTS_DIR = Path("results")


def _inside_ellipsoid(
    point: np.ndarray, center: np.ndarray, radii: np.ndarray, fold: bool = False
) -> bool:
    """Check if a point is inside an ellipsoid, optionally with folds."""
    d = point - center
    nr = d / radii
    r2 = float(np.sum(nr**2))

    if not fold:
        return r2 <= 1.0

    # Folds: use spherical angles for surface modulation
    theta = math.atan2(math.sqrt(d[0] ** 2 + d[2] ** 2), d[1])
    phi = math.atan2(d[2], d[0])
    threshold = (
        1
        + 0.035 * math.sin(9 * theta) * math.sin(11 * phi)
        + 0.025 * math.sin(17 * theta + 5 * phi)
    )
    return r2 <= threshold**2


def _inside_brain(point: np.ndarray) -> tuple[bool, str]:
    """Check if point is inside the brain volume. Returns (inside, region_name)."""
    x, y, z = point

    # Hemispheres
    for sign, name in [(1, "right"), (-1, "left")]:
        center = np.array([sign * 30, 8, 0], dtype=np.float64)
        radii = np.array([38, 52, 80], dtype=np.float64)
        if abs(x) >= 4 and _inside_ellipsoid(point, center, radii, fold=True) and y >= -36:
            return True, f"hemisphere_{name}"

    # Cerebellum
    center = np.array([0, -40, -58], dtype=np.float64)
    radii = np.array([46, 20, 26], dtype=np.float64)
    if _inside_ellipsoid(point, center, radii, fold=True):
        return True, "cerebellum"

    return False, ""


def _sample_brain_points(
    n: int, seed: int = 42, include_brainstem_shell: bool = False
) -> np.ndarray:
    """Sample n points uniformly inside the brain volume."""
    rng = np.random.RandomState(seed)
    points: list[np.ndarray] = []
    attempts = 0
    max_attempts = n * 100

    while len(points) < n and attempts < max_attempts:
        batch_size = min(1000, (n - len(points)) * 5)
        candidates = rng.uniform(
            [-70, -66, -84],
            [70, 60, 80],
            size=(batch_size, 3),
        )
        for pt in candidates:
            inside, _ = _inside_brain(pt)
            if inside:
                points.append(pt)
                if len(points) >= n:
                    break
        attempts += batch_size

    return np.array(points[:n], dtype=np.float64)


def _sample_shell_points(n: int, seed: int = 42) -> np.ndarray:
    """Sample points on the brain surface (shell)."""
    rng = np.random.RandomState(seed)
    points = []

    ellipsoids = [
        (np.array([30, 8, 0]), np.array([38, 52, 80]), True, "right_hemi"),
        (np.array([-30, 8, 0]), np.array([38, 52, 80]), True, "left_hemi"),
        (np.array([0, -40, -58]), np.array([46, 20, 26]), True, "cerebellum"),
        (np.array([0, -60, -22]), np.array([10, 26, 10]), False, "brainstem"),
    ]

    p1, p2, p3 = int(n * 0.35), int(n * 0.35), int(n * 0.2)
    per_part = [p1, p2, p3, n - p1 - p2 - p3]
    # Adjust to sum to n
    per_part[-1] = n - sum(per_part[:-1])

    for (center, radii, fold, name), count in zip(ellipsoids, per_part, strict=False):
        for _ in range(count):
            # Random direction on unit sphere
            theta = rng.uniform(0, 2 * math.pi)
            phi = math.acos(2 * rng.uniform() - 1)

            direction = np.array(
                [
                    math.sin(phi) * math.cos(theta),
                    math.cos(phi),
                    math.sin(phi) * math.sin(theta),
                ]
            )

            # Scale by radii to get surface point
            surface = center + direction * radii

            # Fold modulation
            if fold:
                d = surface - center
                theta_f = math.atan2(math.sqrt(d[0] ** 2 + d[2] ** 2), d[1])
                phi_f = math.atan2(d[2], d[0])
                mod = (
                    1
                    + 0.035 * math.sin(9 * theta_f) * math.sin(11 * phi_f)
                    + 0.025 * math.sin(17 * theta_f + 5 * phi_f)
                )
                surface = center + direction * radii * mod

            # Skip hemisphere base
            if name in ("right_hemi", "left_hemi") and surface[1] < -36:
                surface[1] = -36 + rng.uniform(0, 2)

            # Skip hemisphere gap
            if name in ("right_hemi", "left_hemi") and abs(surface[0]) < 4:
                continue

            points.append(surface)

    return np.array(points[:n], dtype=np.float64)


def compute_brain(
    galaxy_positions: np.ndarray,
    labels: np.ndarray,
    k: int,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute brain positions for all nodes.

    Returns dict with brain_positions [n, 3] and shell_points [m, 3].
    """
    n = len(galaxy_positions)

    # Region centroids: sample 40000 points, k-means to get k regions
    region_points = _sample_brain_points(40000, seed=seed)
    km = KMeans(n_clusters=k, n_init=5, random_state=seed)
    km.fit(region_points)
    region_centroids = km.cluster_centers_

    # Align galaxy to brain frame via PCA
    galaxy_centered = galaxy_positions - galaxy_positions.mean(axis=0)
    if n > 3:
        pca = PCA(n_components=3, random_state=seed)
        galaxy_aligned = pca.fit_transform(galaxy_centered)
    else:
        galaxy_aligned = galaxy_centered.copy()

    # Cluster centroids in aligned galaxy space
    cluster_centroids_galaxy = np.zeros((k, 3))
    for ci in range(k):
        mask = labels == ci
        if mask.any():
            cluster_centroids_galaxy[ci] = galaxy_aligned[mask].mean(axis=0)

    # Hungarian assignment: clusters → regions
    from scipy.spatial.distance import cdist

    cost = cdist(cluster_centroids_galaxy, region_centroids)
    row_ind, col_ind = linear_sum_assignment(cost)
    cluster_to_region = dict(zip(row_ind.tolist(), col_ind.tolist(), strict=False))

    # Place nodes inside their regions
    brain_positions = np.zeros((n, 3), dtype=np.float64)

    for ci in range(k):
        mask = labels == ci
        cluster_size = int(mask.sum())
        if cluster_size == 0:
            continue

        region_idx = cluster_to_region.get(ci, 0)
        region_center = region_centroids[region_idx]

        # Sample points inside the region
        region_members = region_points[km.labels_ == region_idx]
        if len(region_members) < cluster_size:
            # Fall back to sampling near the region center
            rng = np.random.RandomState(seed + ci)
            region_members = region_center + rng.randn(cluster_size, 3) * 10
        else:
            rng = np.random.RandomState(seed + ci)
            choice_idx = rng.choice(
                len(region_members),
                size=cluster_size,
                replace=len(region_members) < cluster_size,
            )
            region_members = region_members[choice_idx]

        # Hungarian assignment between galaxy coords and region points
        galaxy_cluster = galaxy_aligned[mask]
        # Standardize both for matching
        g_std = galaxy_cluster - galaxy_cluster.mean(axis=0)
        g_scale = max(np.std(g_std), 1e-10)
        g_std = g_std / g_scale

        r_std = region_members[:cluster_size] - region_members[:cluster_size].mean(axis=0)
        r_scale = max(np.std(r_std), 1e-10)
        r_std = r_std / r_scale

        cost_inner = cdist(g_std, r_std)
        row_i, col_i = linear_sum_assignment(cost_inner)

        node_indices = np.where(mask)[0]
        for ri, ci_inner in zip(row_i, col_i, strict=False):
            brain_positions[node_indices[ri]] = region_members[ci_inner]

    # Round
    brain_positions = np.round(brain_positions, 2)

    # Shell
    shell_points = _sample_shell_points(7000, seed=seed)
    shell_points = np.round(shell_points, 2)

    # Neighbourhood quality
    _compute_neighbourhood_quality(galaxy_positions, brain_positions, labels, seed)

    logger.info("brain: %d nodes, %d shell points, %d regions", n, len(shell_points), k)

    return {
        "brain_positions": brain_positions,
        "shell_points": shell_points,
        "region_centroids": region_centroids,
        "cluster_to_region": cluster_to_region,
    }


def _compute_neighbourhood_quality(
    galaxy: np.ndarray, brain: np.ndarray, labels: np.ndarray, seed: int
) -> None:
    """Measure how well the brain preserves galaxy neighbourhoods within clusters."""
    from scipy.spatial.distance import cdist

    n = len(galaxy)
    if n < 10:
        return

    scores = []
    for ci in range(int(labels.max()) + 1):
        mask = labels == ci
        cluster_size = int(mask.sum())
        if cluster_size < 6:
            continue

        g_cluster = galaxy[mask]
        b_cluster = brain[mask]

        g_dists = cdist(g_cluster, g_cluster)
        b_dists = cdist(b_cluster, b_cluster)

        for local_i in range(cluster_size):
            g_neighbors = np.argsort(g_dists[local_i])[1:6]  # 5 nearest in galaxy
            b_neighbors = set(np.argsort(b_dists[local_i])[1:11])  # 10 nearest in brain
            overlap = sum(1 for gi in g_neighbors if gi in b_neighbors)
            scores.append(overlap / 5.0)

    if not scores:
        return

    actual_score = float(np.mean(scores))

    # Random baseline
    rng = np.random.RandomState(seed)
    random_scores = []
    for ci in range(int(labels.max()) + 1):
        mask = labels == ci
        cluster_size = int(mask.sum())
        if cluster_size < 6:
            continue
        perm = rng.permutation(cluster_size)
        b_cluster_rand = brain[mask][perm]
        b_dists_rand = cdist(b_cluster_rand, b_cluster_rand)
        g_dists_cluster = cdist(galaxy[mask], galaxy[mask])
        for local_i in range(cluster_size):
            g_neighbors = np.argsort(g_dists_cluster[local_i])[1:6]
            b_neighbors_rand = set(np.argsort(b_dists_rand[local_i])[1:11])
            overlap = sum(1 for gi in g_neighbors if gi in b_neighbors_rand)
            random_scores.append(overlap / 5.0)

    random_score = float(np.mean(random_scores)) if random_scores else 0.0

    result = {
        "neighbourhood_score": round(actual_score, 4),
        "random_baseline": round(random_score, 4),
        "n_nodes_measured": len(scores),
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_DIR / "brain_neighbourhood.json", "w") as f:
        json.dump(result, f, indent=2, sort_keys=True)

    logger.info("brain neighbourhood: score=%.4f random=%.4f", actual_score, random_score)
