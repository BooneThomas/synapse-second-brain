"""Data package export: graph.json, search.bin, shell.bin, meta.json."""

from __future__ import annotations

import datetime as _dt
import json
import logging
import struct
from typing import Any

import numpy as np

logger = logging.getLogger("synapse.export")

SIZE_BUDGET_TOTAL = 4 * 1024 * 1024  # 4 MB
SIZE_BUDGET_FILE = 2.5 * 1024 * 1024  # 2.5 MB


def _now_utc() -> str:
    return _dt.datetime.now(tz=_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _make_summary(text: str, max_len: int = 300) -> str:
    """Cut text at a word boundary and add ellipsis if needed."""
    if len(text) <= max_len:
        return text
    cut = text[:max_len].rsplit(" ", 1)[0]
    return cut + "…"


def export_package(
    cfg: Any,
    notes: list[Any],
    positions: np.ndarray,
    brain_positions: np.ndarray,
    cluster_result: dict[str, Any],
    edge_result: dict[str, Any],
    svd: Any,
    idf: np.ndarray,
    vocab: list[str],
    node_vectors: np.ndarray,
    shell_points: np.ndarray,
    layout_quality: dict[str, Any],
) -> None:
    """Export the data package to the output directory."""
    out = cfg.output_path
    out.mkdir(parents=True, exist_ok=True)

    n = len(notes)
    labels = cluster_result["labels"]
    clusters = cluster_result["clusters"]
    degrees = edge_result["degrees"]

    # graph.json
    nodes = []
    for i, note in enumerate(notes):
        node: dict[str, Any] = {
            "t": note.title,
            "d": note.description,
            "s": _make_summary(note.text),
            "u": note.url,
            "c": int(labels[i]),
            "g": degrees[i],
            "p": positions[i].round(2).tolist(),
            "b": brain_positions[i].round(2).tolist(),
        }
        mtime = note.extra.get("mtime")
        if mtime is not None:
            node["m"] = round(mtime)
        nodes.append(node)

    # Cluster info with brain centroids
    cluster_export = []
    for ci, info in enumerate(clusters):
        mask = labels == ci
        brain_centroid = (
            brain_positions[mask].mean(axis=0).round(2).tolist() if mask.any() else [0, 0, 0]
        )
        cluster_export.append(
            {
                "label": info["label"],
                "anchor": info["anchor"],
                "color": info["color"],
                "size": info["size"],
                "centroid_p": info["centroid_p"],
                "centroid_b": brain_centroid,
            }
        )

    # Display edges flat
    display_flat = []
    for i, j in edge_result["display_pairs"]:
        display_flat.extend([i, j])

    # Full adjacency
    adjacency = edge_result["adjacency"]

    graph = {
        "nodes": nodes,
        "clusters": cluster_export,
        "edges": display_flat,
        "adjacency": adjacency,
    }

    graph_path = out / "graph.json"
    with open(graph_path, "w") as f:
        json.dump(graph, f, separators=(",", ":"), ensure_ascii=False, sort_keys=True)

    # search.bin — SYN2 format with int8 quantized vectors
    components = svd.components_.astype(np.float32)
    dims = components.shape[0]
    n_terms = components.shape[1]
    idf32 = idf.astype(np.float32)
    vectors32 = node_vectors.astype(np.float32)

    search_path = out / "search.bin"
    with open(search_path, "wb") as f:
        f.write(b"SYN2")
        f.write(struct.pack("<III", n, n_terms, dims))

        # Quantize nodeVectors: per-dimension min/max → int8
        vec_mins = vectors32.min(axis=0).astype(np.float32)
        vec_maxs = vectors32.max(axis=0).astype(np.float32)
        f.write(vec_mins.tobytes())
        f.write(vec_maxs.tobytes())
        vec_ranges = vec_maxs - vec_mins
        vec_ranges[vec_ranges < 1e-10] = 1.0
        vec_q = np.clip(
            ((vectors32 - vec_mins) / vec_ranges * 255 - 128).round(),
            -128,
            127,
        ).astype(np.int8)
        f.write(vec_q.tobytes())

        # Quantize components: per-row (per-dim) min/max → int8
        comp_mins = components.min(axis=1).astype(np.float32)
        comp_maxs = components.max(axis=1).astype(np.float32)
        f.write(comp_mins.tobytes())
        f.write(comp_maxs.tobytes())
        comp_ranges = comp_maxs - comp_mins
        comp_ranges[comp_ranges < 1e-10] = 1.0
        comp_q = np.clip(
            ((components - comp_mins[:, None]) / comp_ranges[:, None] * 255 - 128).round(),
            -128,
            127,
        ).astype(np.int8)
        f.write(comp_q.tobytes())

        # IDF and vocab stay as-is
        f.write(idf32.tobytes())
        for term in vocab:
            f.write(term.encode("utf-8"))
            f.write(b"\x00")

    # shell.bin
    shell32 = shell_points.astype(np.float32)
    shell_path = out / "shell.bin"
    with open(shell_path, "wb") as f:
        f.write(b"SHL1")
        f.write(struct.pack("<I", len(shell_points)))
        f.write(shell32.tobytes())

    # meta.json
    from synapse.text import load_stopwords

    stopwords = sorted(load_stopwords(cfg.stopwords_file))

    meta = {
        "name": cfg.name,
        "sources": [s.type for s in cfg.sources],
        "snapshot_date": _now_utc(),
        "counts": {
            "nodes": n,
            "edges": len(edge_result["display_pairs"]),
            "all_edges": len(edge_result["all_pairs"]),
        },
        "k": cluster_result["k"],
        "params": {
            "n_components": dims,
            "n_neighbors": cfg.n_neighbors,
            "min_dist": cfg.min_dist,
        },
        "layout_quality": layout_quality,
        "file_sizes": {},
        "attribution": (
            "Article text from Wikipedia, CC BY-SA 4.0. "
            "Only short excerpts are included, each with a link to the original article."
        ),
        "licence": "CC BY-SA 4.0 (Wikipedia text); MIT (code and three.js)",
        "flags": {
            "demo_data": any(s.type == "wikipedia" for s in cfg.sources),
            "fixture": any(
                s.type == "markdown" and "fixture" in str(s.folders) for s in cfg.sources
            ),
        },
        "stopwords": stopwords,
    }

    # File sizes
    sizes = {}
    total = 0
    for p in [graph_path, search_path, shell_path]:
        s = p.stat().st_size
        sizes[p.name] = s
        total += s
    meta["file_sizes"] = sizes
    meta["file_sizes"]["total"] = total

    meta_path = out / "meta.json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False, sort_keys=True)

    total += meta_path.stat().st_size

    logger.info("exported to %s: %d nodes, total=%.1f KB", out, n, total / 1024)

    # Size budget check
    if total > SIZE_BUDGET_TOTAL:
        logger.warning("package exceeds size budget: %d > %d bytes", total, SIZE_BUDGET_TOTAL)
    for p in [graph_path, search_path, shell_path, meta_path]:
        if p.stat().st_size > SIZE_BUDGET_FILE:
            logger.warning(
                "%s exceeds file budget: %d > %d bytes",
                p.name,
                p.stat().st_size,
                SIZE_BUDGET_FILE,
            )
