"""Build pipeline: corpus → data package."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from synapse.config import SynapseConfig

logger = logging.getLogger("synapse.pipeline")


def run_build(cfg: SynapseConfig) -> None:
    """Run the full build pipeline."""
    from synapse.brain import compute_brain
    from synapse.clusters import compute_clusters
    from synapse.edges import compute_edges
    from synapse.embed import fit_lsa
    from synapse.export import export_package
    from synapse.layout import compute_layout
    from synapse.notes import read_corpus
    from synapse.text import load_stopwords

    notes = read_corpus(cfg.corpus_path)
    if not notes:
        raise RuntimeError(f"No notes found in {cfg.corpus_path}")

    logger.info("building from %d notes", len(notes))
    stopwords = load_stopwords(cfg.stopwords_file)

    # LSA (always needed for in-browser search)
    tfidf, svd, node_vectors, vocab, idf = fit_lsa(
        notes,
        stopwords,
        n_components=cfg.n_components,
    )

    # Neural embeddings for layout (optional)
    layout_vectors = node_vectors
    if cfg.embed_model:
        from synapse.embed import fit_neural

        layout_vectors = fit_neural(notes, model_name=cfg.embed_model)
        logger.info("using neural embeddings for layout (%s)", cfg.embed_model)

    from pathlib import Path

    results_dir = Path(cfg.results_dir)

    # Layout
    positions, layout_quality = compute_layout(
        layout_vectors,
        n_neighbors=cfg.n_neighbors,
        min_dist=cfg.min_dist,
        results_dir=results_dir,
    )

    # Clusters
    cluster_result = compute_clusters(
        node_vectors,
        positions,
        notes,
        k_range=cfg.k_range,
        stopwords=stopwords,
        cluster_names=cfg.cluster_names,
        results_dir=results_dir,
    )

    # Edges
    edge_result = compute_edges(notes, node_vectors=node_vectors)

    # Brain
    brain_result = compute_brain(
        positions,
        cluster_result["labels"],
        cluster_result["k"],
    )

    # Export
    export_package(
        cfg=cfg,
        notes=notes,
        positions=positions,
        brain_positions=brain_result["brain_positions"],
        cluster_result=cluster_result,
        edge_result=edge_result,
        svd=svd,
        idf=idf,
        vocab=vocab,
        node_vectors=node_vectors,
        shell_points=brain_result["shell_points"],
        layout_quality=layout_quality,
    )
