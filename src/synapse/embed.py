"""TF-IDF and LSA (TruncatedSVD) embedding."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

if TYPE_CHECKING:
    from synapse.notes import Note

from synapse.text import tokenize

logger = logging.getLogger("synapse.embed")


def _make_document(note: Note) -> str:
    """Build the document text for a note (title counted twice)."""
    return f"{note.title} {note.title} {note.description} {note.text}"


def fit_lsa(
    notes: list[Note],
    stopwords: set[str],
    n_components: int = 48,
    max_features: int = 6000,
) -> tuple[TfidfVectorizer, TruncatedSVD, np.ndarray, list[str], np.ndarray]:
    """Fit TF-IDF + TruncatedSVD and return the model and node vectors.

    Returns: (tfidf, svd, node_vectors, vocab, idf)
    """
    n = len(notes)
    docs = [_make_document(note) for note in notes]

    # Adapt parameters for small corpora
    min_df = 1 if n < 50 else 2
    actual_components = min(n_components, n - 1)

    def analyzer(text: str) -> list[str]:
        return tokenize(text, stopwords)

    tfidf = TfidfVectorizer(
        analyzer=analyzer,
        sublinear_tf=True,
        min_df=min_df,
        max_df=0.5,
        max_features=max_features,
        norm="l2",
        smooth_idf=True,
        dtype=np.float32,
    )
    X = tfidf.fit_transform(docs)

    vocab_size = len(tfidf.vocabulary_)
    actual_components = min(actual_components, vocab_size - 1)

    logger.info("TF-IDF: %d docs, %d terms", n, vocab_size)

    svd = TruncatedSVD(
        n_components=actual_components,
        algorithm="randomized",
        n_iter=7,
        random_state=42,
    )
    node_vectors = svd.fit_transform(X).astype(np.float32)

    # L2-normalize
    norms = np.linalg.norm(node_vectors, axis=1, keepdims=True)
    norms = np.maximum(norms, 1e-10)
    node_vectors = node_vectors / norms

    vocab = tfidf.get_feature_names_out().tolist()
    idf = tfidf.idf_.astype(np.float32)

    logger.info(
        "LSA: %d components, explained_variance_ratio=%.3f",
        actual_components,
        float(svd.explained_variance_ratio_.sum()),
    )

    return tfidf, svd, node_vectors, vocab, idf


def fit_neural(
    notes: list[Note],
    model_name: str = "all-MiniLM-L6-v2",
) -> np.ndarray:
    """Compute sentence-transformer embeddings for layout.

    Returns L2-normalized vectors (n_notes × embed_dim).
    """
    from sentence_transformers import SentenceTransformer

    logger.info("loading model %s", model_name)
    model = SentenceTransformer(model_name)

    docs = [f"{note.title}. {note.description} {note.text[:500]}" for note in notes]
    logger.info("encoding %d documents with %s", len(docs), model_name)
    vectors = model.encode(docs, show_progress_bar=False, normalize_embeddings=True)
    vectors = np.asarray(vectors, dtype=np.float32)
    logger.info("neural embeddings: %d × %d", vectors.shape[0], vectors.shape[1])
    return vectors


def build_search_index(
    svd: TruncatedSVD,
    idf: np.ndarray,
    vocab: list[str],
    node_vectors: np.ndarray,
) -> dict[str, np.ndarray]:
    """Build the search index arrays for export."""
    components = svd.components_.astype(np.float32)
    return {
        "idf": idf,
        "components": components,
        "node_vectors": node_vectors,
    }
