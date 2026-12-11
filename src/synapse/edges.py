"""Edge computation: link pairs, display edges, degrees."""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger("synapse.edges")

MAX_DISPLAY_EDGES_PER_NODE = 8


def compute_edges(
    notes: list[Any],
    node_vectors: np.ndarray | None = None,
) -> dict[str, Any]:
    """Compute edges from note links.

    Returns dict with all_pairs, display_pairs, degrees, adjacency.
    """
    id_to_idx = {note.id: i for i, note in enumerate(notes)}
    n = len(notes)

    # All undirected pairs
    all_pairs: set[tuple[int, int]] = set()
    mutual_pairs: set[tuple[int, int]] = set()
    directed: set[tuple[int, int]] = set()

    for i, note in enumerate(notes):
        for target_id in note.links:
            j = id_to_idx.get(target_id)
            if j is not None and j != i:
                directed.add((i, j))
                pair = (min(i, j), max(i, j))
                all_pairs.add(pair)

    for pair in all_pairs:
        if (pair[0], pair[1]) in directed and (pair[1], pair[0]) in directed:
            mutual_pairs.add(pair)

    # Build adjacency
    adjacency: list[list[int]] = [[] for _ in range(n)]
    for i, j in all_pairs:
        adjacency[i].append(j)
        adjacency[j].append(i)

    # Degrees
    degrees = [len(adj) for adj in adjacency]

    # Display edges: for each node, rank neighbours and keep top 8
    display_pairs: set[tuple[int, int]] = set()

    if node_vectors is not None and len(all_pairs) > 0:
        for i in range(n):
            if not adjacency[i]:
                continue
            neighbors = adjacency[i]
            # Score: mutual first, then cosine similarity desc, then index asc
            scores = []
            for j in neighbors:
                pair = (min(i, j), max(i, j))
                is_mutual = pair in mutual_pairs
                sim = (
                    float(cosine_similarity(node_vectors[i : i + 1], node_vectors[j : j + 1])[0, 0])
                    if node_vectors is not None
                    else 0.0
                )
                scores.append((-int(is_mutual), -sim, j))
            scores.sort()
            for _, _, j in scores[:MAX_DISPLAY_EDGES_PER_NODE]:
                display_pairs.add((min(i, j), max(i, j)))
    else:
        # Without vectors, just take all pairs up to cap
        for i in range(n):
            for j in adjacency[i][:MAX_DISPLAY_EDGES_PER_NODE]:
                display_pairs.add((min(i, j), max(i, j)))

    logger.info(
        "edges: all=%d display=%d mutual=%d", len(all_pairs), len(display_pairs), len(mutual_pairs)
    )

    return {
        "all_pairs": sorted(all_pairs),
        "display_pairs": sorted(display_pairs),
        "mutual_pairs": sorted(mutual_pairs),
        "adjacency": adjacency,
        "degrees": degrees,
    }
