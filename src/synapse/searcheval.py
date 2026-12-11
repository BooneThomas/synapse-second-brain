"""Reference search implementation and evaluation."""

from __future__ import annotations

import json
import logging
import math
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from synapse.embed import fit_lsa
from synapse.notes import read_corpus
from synapse.text import load_stopwords, tokenize

logger = logging.getLogger("synapse.searcheval")

RESULTS_DIR = Path("results")


def reference_search(
    query: str,
    notes: list[Any],
    vocab: list[str],
    idf: np.ndarray,
    components: np.ndarray,
    node_vectors: np.ndarray,
    stopwords: set[str],
    top_k: int = 8,
) -> list[dict[str, Any]]:
    """Python reference search, identical formula to the browser.

    Returns list of {index, title, score} dicts.
    """
    tokens = tokenize(query, stopwords)
    if not tokens:
        return []

    vocab_map = {t: i for i, t in enumerate(vocab)}

    # Count query tokens
    counts: dict[str, int] = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1

    # Build query vector in term space
    n_terms = len(vocab)
    query_weights = np.zeros(n_terms, dtype=np.float32)
    for t, count in counts.items():
        idx = vocab_map.get(t)
        if idx is not None:
            query_weights[idx] = (1.0 + math.log(count)) * idf[idx]

    # L2-normalize
    norm = float(np.linalg.norm(query_weights))
    if norm < 1e-10:
        return []
    query_weights /= norm

    # Project to LSA space
    z = components @ query_weights  # [dims]
    z_norm = float(np.linalg.norm(z))
    if z_norm < 1e-10:
        return []
    z /= z_norm

    # Scores
    scores = node_vectors @ z  # [n_nodes]

    # Title boost
    query_token_set = set(tokens)
    for i, note in enumerate(notes):
        title_tokens = set(tokenize(note.title, stopwords))
        if title_tokens and query_token_set:
            overlap = len(query_token_set & title_tokens) / len(query_token_set)
            scores[i] += 0.05 * overlap

    # Rank
    ranked = sorted(range(len(notes)), key=lambda i: (-scores[i], i))[:top_k]
    return [{"index": i, "title": notes[i].title, "score": float(scores[i])} for i in ranked]


def tfidf_baseline_search(
    query: str,
    notes: list[Any],
    vocab: list[str],
    idf: np.ndarray,
    tfidf_matrix: Any,
    stopwords: set[str],
    top_k: int = 8,
) -> list[dict[str, Any]]:
    """Plain TF-IDF cosine search (baseline)."""
    tokens = tokenize(query, stopwords)
    if not tokens:
        return []

    vocab_map = {t: i for i, t in enumerate(vocab)}
    n_terms = len(vocab)
    query_vec = np.zeros(n_terms, dtype=np.float32)

    counts: dict[str, int] = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1

    for t, count in counts.items():
        idx = vocab_map.get(t)
        if idx is not None:
            query_vec[idx] = (1.0 + math.log(count)) * idf[idx]

    norm = float(np.linalg.norm(query_vec))
    if norm < 1e-10:
        return []
    query_vec /= norm

    dense = tfidf_matrix.toarray() if hasattr(tfidf_matrix, "toarray") else np.array(tfidf_matrix)

    scores = dense @ query_vec
    ranked = sorted(range(len(notes)), key=lambda i: (-scores[i], i))[:top_k]
    return [{"index": i, "title": notes[i].title, "score": float(scores[i])} for i in ranked]


def run_eval(cfg: Any) -> None:
    """Run the full evaluation."""

    notes = read_corpus(cfg.corpus_path)
    if not notes:
        raise RuntimeError("No notes for evaluation")

    stopwords = load_stopwords(cfg.stopwords_file)

    # Fit LSA (should be identical to build)
    tfidf_model, svd, node_vectors, vocab, idf = fit_lsa(
        notes, stopwords, n_components=cfg.n_components
    )
    docs = [f"{note.title} {note.title} {note.description} {note.text}" for note in notes]
    tfidf_matrix = tfidf_model.transform(docs)

    components = svd.components_.astype(np.float32)

    # Load queries
    queries_path = Path("eval/search_queries.yaml")
    if not queries_path.exists():
        logger.warning("eval/search_queries.yaml not found, skipping search eval")
        return

    with open(queries_path) as f:
        queries = yaml.safe_load(f)

    title_set = {note.title for note in notes}

    _base = {
        "hit1": 0,
        "hit5": 0,
        "mrr": 0.0,
        "count": 0,
        "paraphrase_hit1": 0,
        "paraphrase_hit5": 0,
        "paraphrase_mrr": 0.0,
        "paraphrase_count": 0,
    }
    results: dict[str, Any] = {
        "lsa": {**_base},
        "tfidf": {**_base},
        "queries": [],
    }

    for q in queries:
        query_text = q["query"]
        targets = q["targets"]
        is_paraphrase = q.get("paraphrase", False)

        # Check targets exist
        valid_targets = [t for t in targets if t in title_set]
        if not valid_targets:
            logger.warning("no valid targets for query: %s", query_text)
            continue

        # LSA search
        lsa_results = reference_search(
            query_text, notes, vocab, idf, components, node_vectors, stopwords
        )
        lsa_titles = [r["title"] for r in lsa_results]

        # TF-IDF baseline
        tfidf_results = tfidf_baseline_search(
            query_text, notes, vocab, idf, tfidf_matrix, stopwords
        )
        tfidf_titles = [r["title"] for r in tfidf_results]

        for _method, method_titles, key in [
            ("lsa", lsa_titles, "lsa"),
            ("tfidf", tfidf_titles, "tfidf"),
        ]:
            hit1 = any(t in method_titles[:1] for t in valid_targets)
            hit5 = any(t in method_titles[:5] for t in valid_targets)
            rr = 0.0
            for rank, title in enumerate(method_titles, 1):
                if title in valid_targets:
                    rr = 1.0 / rank
                    break

            results[key]["hit1"] += int(hit1)
            results[key]["hit5"] += int(hit5)
            results[key]["mrr"] += rr
            results[key]["count"] += 1

            if is_paraphrase:
                results[key]["paraphrase_hit1"] += int(hit1)
                results[key]["paraphrase_hit5"] += int(hit5)
                results[key]["paraphrase_mrr"] += rr
                results[key]["paraphrase_count"] += 1

        results["queries"].append(
            {
                "query": query_text,
                "targets": valid_targets,
                "paraphrase": is_paraphrase,
                "lsa_top5": lsa_titles[:5],
                "tfidf_top5": tfidf_titles[:5],
            }
        )

    # Compute averages
    for key in ["lsa", "tfidf"]:
        c = results[key]["count"]
        if c > 0:
            results[key]["hit1_rate"] = round(results[key]["hit1"] / c, 4)
            results[key]["hit5_rate"] = round(results[key]["hit5"] / c, 4)
            results[key]["mrr"] = round(results[key]["mrr"] / c, 4)
        pc = results[key]["paraphrase_count"]
        if pc > 0:
            results[key]["paraphrase_hit1_rate"] = round(results[key]["paraphrase_hit1"] / pc, 4)
            results[key]["paraphrase_hit5_rate"] = round(results[key]["paraphrase_hit5"] / pc, 4)
            results[key]["paraphrase_mrr"] = round(results[key]["paraphrase_mrr"] / pc, 4)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_DIR / "search_eval.json", "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)

    logger.info(
        "search eval: LSA hit@5=%.2f MRR=%.2f | TF-IDF hit@5=%.2f MRR=%.2f | %d queries",
        results["lsa"].get("hit5_rate", 0),
        results["lsa"].get("mrr", 0),
        results["tfidf"].get("hit5_rate", 0),
        results["tfidf"].get("mrr", 0),
        results["lsa"]["count"],
    )
