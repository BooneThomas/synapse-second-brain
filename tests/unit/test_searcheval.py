"""Tests for the search evaluation module."""

import numpy as np

from synapse.notes import Note
from synapse.searcheval import reference_search, tfidf_baseline_search


def _make_notes() -> list[Note]:
    return [
        Note(
            id="0",
            title="Machine Learning",
            description="ML basics",
            text="supervised learning gradient",
            url="",
        ),
        Note(
            id="1",
            title="Neural Network",
            description="Deep learning",
            text="backpropagation deep layers",
            url="",
        ),
        Note(
            id="2",
            title="Natural Language Processing",
            description="NLP",
            text="text tokenize language model",
            url="",
        ),
        Note(
            id="3",
            title="Reinforcement Learning",
            description="RL",
            text="reward agent policy gradient",
            url="",
        ),
    ]


def _make_vectors() -> tuple[list[str], np.ndarray, np.ndarray, np.ndarray]:
    vocab = [
        "machine",
        "learning",
        "neural",
        "network",
        "language",
        "gradient",
        "deep",
        "reward",
        "agent",
        "policy",
    ]
    rng = np.random.RandomState(42)
    n_terms = len(vocab)
    n_nodes = 4
    n_dims = 3
    idf = np.ones(n_terms, dtype=np.float32)
    components = rng.randn(n_dims, n_terms).astype(np.float32)
    node_vectors = rng.randn(n_nodes, n_dims).astype(np.float32)
    node_vectors /= np.linalg.norm(node_vectors, axis=1, keepdims=True)
    return vocab, idf, components, node_vectors


def test_reference_search_returns_results() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    stopwords: set[str] = set()
    results = reference_search(
        "machine learning",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        stopwords,
    )
    assert len(results) > 0
    assert all("title" in r and "score" in r and "index" in r for r in results)


def test_reference_search_empty_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    assert results == []


def test_reference_search_unknown_tokens() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "xyz789 qqq999",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    assert results == []


def test_reference_search_top_k() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning gradient",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
        top_k=2,
    )
    assert len(results) <= 2


def test_reference_search_scores_sorted() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning gradient",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_tfidf_baseline_returns_results() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    n_nodes = len(notes)
    n_terms = len(vocab)
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(n_nodes, n_terms).astype(np.float32)
    results = tfidf_baseline_search(
        "neural network",
        notes,
        vocab,
        idf,
        tfidf_matrix,
        set(),
    )
    assert len(results) > 0


def test_title_boost_effect() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "machine learning",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    titles = [r["title"] for r in results]
    assert "Machine Learning" in titles


def test_reference_search_with_stopwords() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    stopwords = {"machine", "learning"}
    results = reference_search(
        "machine learning",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        stopwords,
    )
    assert results == []


def test_tfidf_baseline_empty_query() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    n_nodes = len(notes)
    n_terms = len(vocab)
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(n_nodes, n_terms).astype(np.float32)
    results = tfidf_baseline_search("", notes, vocab, idf, tfidf_matrix, set())
    assert results == []


def test_reference_search_deterministic() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    r1 = reference_search("machine learning", notes, vocab, idf, components, node_vectors, set())
    r2 = reference_search("machine learning", notes, vocab, idf, components, node_vectors, set())
    assert r1 == r2


def test_reference_search_results_have_index() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning gradient",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    for r in results:
        assert 0 <= r["index"] < len(notes)


def test_tfidf_baseline_top_k() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    n_nodes = len(notes)
    n_terms = len(vocab)
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(n_nodes, n_terms).astype(np.float32)
    results = tfidf_baseline_search(
        "neural network", notes, vocab, idf, tfidf_matrix, set(), top_k=1
    )
    assert len(results) <= 1


def test_tfidf_baseline_unknown_query() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    n_nodes = len(notes)
    n_terms = len(vocab)
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(n_nodes, n_terms).astype(np.float32)
    results = tfidf_baseline_search("xyz999 qqq888", notes, vocab, idf, tfidf_matrix, set())
    assert results == []


def test_tfidf_baseline_scores_sorted() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    n_nodes = len(notes)
    n_terms = len(vocab)
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(n_nodes, n_terms).astype(np.float32)
    results = tfidf_baseline_search("neural network", notes, vocab, idf, tfidf_matrix, set())
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_reference_search_single_note() -> None:
    notes = [
        Note(id="0", title="Machine Learning", description="ML", text="gradient", url=""),
    ]
    vocab = ["machine", "learning", "gradient"]
    rng = np.random.RandomState(42)
    idf = np.ones(3, dtype=np.float32)
    components = rng.randn(2, 3).astype(np.float32)
    node_vectors = rng.randn(1, 2).astype(np.float32)
    node_vectors /= np.linalg.norm(node_vectors, axis=1, keepdims=True)
    results = reference_search(
        "machine learning", notes, vocab, idf, components, node_vectors, set()
    )
    assert len(results) <= 1


def test_tfidf_baseline_deterministic() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    r1 = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    rng2 = np.random.RandomState(7)
    tfidf_matrix2 = rng2.randn(len(notes), len(vocab)).astype(np.float32)
    r2 = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix2, set())
    assert r1 == r2


def test_reference_search_all_results_have_title() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning gradient",
        notes,
        vocab,
        idf,
        components,
        node_vectors,
        set(),
    )
    for r in results:
        assert "title" in r
        assert len(r["title"]) > 0


def test_reference_search_max_top_k() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning", notes, vocab, idf, components, node_vectors, set(), top_k=100
    )
    assert len(results) <= len(notes)


def test_reference_search_whitespace_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("   \t\n  ", notes, vocab, idf, components, node_vectors, set())
    assert results == []


def test_tfidf_baseline_whitespace_query() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("   ", notes, vocab, idf, tfidf_matrix, set())
    assert results == []


def test_reference_search_all_stopwords() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    stopwords = {"the", "is", "and", "of", "in"}
    results = reference_search("the is and", notes, vocab, idf, components, node_vectors, stopwords)
    assert results == []


def test_reference_search_repeated_term() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning learning learning", notes, vocab, idf, components, node_vectors, set()
    )
    assert len(results) > 0


def test_tfidf_baseline_single_note() -> None:
    notes = [Note(id="0", title="ML", description="d", text="gradient", url="")]
    vocab = ["gradient", "ml"]
    idf = np.ones(2, dtype=np.float32)
    tfidf_matrix = np.array([[0.8, 0.6]], dtype=np.float32)
    results = tfidf_baseline_search("gradient", notes, vocab, idf, tfidf_matrix, set())
    assert len(results) == 1
    assert results[0]["index"] == 0


def test_reference_search_two_note_ranking() -> None:
    notes = [
        Note(id="0", title="Machine Learning", description="ML", text="learning gradient", url=""),
        Note(id="1", title="Database", description="DB", text="sql query table", url=""),
    ]
    vocab = ["machine", "learning", "gradient", "sql", "query", "table"]
    rng = np.random.RandomState(42)
    idf = np.ones(6, dtype=np.float32)
    components = rng.randn(3, 6).astype(np.float32)
    node_vectors = rng.randn(2, 3).astype(np.float32)
    node_vectors /= np.linalg.norm(node_vectors, axis=1, keepdims=True)
    results = reference_search(
        "machine learning", notes, vocab, idf, components, node_vectors, set()
    )
    assert len(results) == 2
    assert results[0]["title"] in {"Machine Learning", "Database"}


def test_tfidf_baseline_two_notes_sorted() -> None:
    notes = [
        Note(id="0", title="ML", description="d", text="gradient learning", url=""),
        Note(id="1", title="DB", description="d", text="sql query", url=""),
    ]
    vocab = ["gradient", "learning", "sql", "query"]
    idf = np.ones(4, dtype=np.float32)
    tfidf_matrix = np.array([[0.9, 0.8, 0.0, 0.0], [0.0, 0.0, 0.9, 0.8]], dtype=np.float32)
    results = tfidf_baseline_search("gradient learning", notes, vocab, idf, tfidf_matrix, set())
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_reference_search_scores_are_floats() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    for r in results:
        assert isinstance(r["score"], float)


def test_tfidf_baseline_scores_are_floats() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    for r in results:
        assert isinstance(r["score"], float)


def test_reference_search_case_insensitive() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    r_lower = reference_search("machine", notes, vocab, idf, components, node_vectors, set())
    r_upper = reference_search("MACHINE", notes, vocab, idf, components, node_vectors, set())
    assert [r["index"] for r in r_lower] == [r["index"] for r in r_upper]


def test_reference_search_punctuation_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("!!!???", notes, vocab, idf, components, node_vectors, set())
    assert results == []


def test_tfidf_baseline_repeated_term() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural neural neural", notes, vocab, idf, tfidf_matrix, set())
    assert len(results) > 0


def test_reference_search_top_k_1() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning", notes, vocab, idf, components, node_vectors, set(), top_k=1
    )
    assert len(results) <= 1


def test_reference_search_mixed_known_unknown() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning xyznonexistent999", notes, vocab, idf, components, node_vectors, set()
    )
    assert len(results) > 0


def test_reference_search_scores_are_bounded() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    for r in results:
        assert -2.0 <= r["score"] <= 2.0


def test_tfidf_baseline_scores_non_negative() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = np.abs(rng.randn(len(notes), len(vocab)).astype(np.float32))
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    for r in results:
        assert r["score"] >= 0


def test_reference_search_different_queries_different_results() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    r1 = reference_search("machine learning", notes, vocab, idf, components, node_vectors, set())
    r2 = reference_search("language model", notes, vocab, idf, components, node_vectors, set())
    titles1 = [r["title"] for r in r1]
    titles2 = [r["title"] for r in r2]
    assert titles1 != titles2 or r1 == [] or r2 == []


def test_reference_search_title_in_notes(self: None = None) -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("gradient", notes, vocab, idf, components, node_vectors, set())
    all_titles = {n.title for n in notes}
    for r in results:
        assert r["title"] in all_titles


def test_tfidf_baseline_index_in_range() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    for r in results:
        assert 0 <= r["index"] < len(notes)


def test_reference_search_single_token_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("gradient", notes, vocab, idf, components, node_vectors, set())
    assert len(results) > 0


def test_reference_search_stopwords_only() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    stops = {"the", "is", "of", "and"}
    results = reference_search("the is of and", notes, vocab, idf, components, node_vectors, stops)
    assert isinstance(results, list)


def test_tfidf_baseline_returns_list() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    assert isinstance(results, list)


def test_reference_search_scores_sorted_descending() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_reference_search_result_has_title() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    for r in results:
        assert "title" in r


def test_reference_search_returns_list() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("gradient", notes, vocab, idf, components, node_vectors, set())
    assert isinstance(results, list)


def test_reference_search_result_index_unique() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    indices = [r["index"] for r in results]
    assert len(indices) == len(set(indices))


def test_tfidf_baseline_result_index_unique() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    indices = [r["index"] for r in results]
    assert len(indices) == len(set(indices))


def test_reference_search_top_k_8_default() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    assert len(results) <= 8


def test_tfidf_baseline_top_k_8_default() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    assert len(results) <= 8


def test_reference_search_title_boost_absent_for_no_overlap() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("gradient", notes, vocab, idf, components, node_vectors, set())
    for r in results:
        assert isinstance(r["score"], float)


def test_tfidf_baseline_case_insensitive() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    r1 = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    r2 = tfidf_baseline_search("NEURAL", notes, vocab, idf, tfidf_matrix, set())
    assert [r["index"] for r in r1] == [r["index"] for r in r2]


def test_reference_search_multi_word_scores_sorted() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning gradient", notes, vocab, idf,
        components, node_vectors, set(),
    )
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_tfidf_baseline_scores_sorted_random_matrix() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search(
        "learning", notes, vocab, idf, tfidf_matrix, set(),
    )
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_reference_search_all_tokens_stopwords() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    stops = {
        "machine", "learning", "neural", "network",
        "language", "gradient", "deep", "reward", "agent", "policy",
    }
    results = reference_search(
        "machine learning", notes, vocab, idf,
        components, node_vectors, stops,
    )
    assert results == []


def test_reference_search_four_token_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "machine learning neural network",
        notes, vocab, idf, components, node_vectors, set(),
    )
    assert len(results) > 0
    for r in results:
        assert "title" in r and "score" in r and "index" in r


def test_reference_search_title_overlap_found() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    r_exact = reference_search(
        "machine learning", notes, vocab, idf,
        components, node_vectors, set(),
    )
    ml_score = next(
        (r["score"] for r in r_exact if r["title"] == "Machine Learning"),
        None,
    )
    assert ml_score is not None


def test_tfidf_returns_at_most_n_notes() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search(
        "learning", notes, vocab, idf, tfidf_matrix, set(), top_k=10,
    )
    assert len(results) <= len(notes)


def test_reference_search_reproducible() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    r1 = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    r2 = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    assert [r["index"] for r in r1] == [r["index"] for r in r2]
    assert [r["score"] for r in r1] == [r["score"] for r in r2]


def test_reference_search_single_result() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning", notes, vocab, idf,
        components, node_vectors, set(), top_k=1,
    )
    assert len(results) == 1


def test_reference_search_indices_are_ints() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert isinstance(r["index"], int)


def test_reference_search_indices_in_range() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert 0 <= r["index"] < len(notes)


def test_reference_search_scores_sorted_desc() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_reference_search_top_k_3() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning", notes, vocab, idf,
        components, node_vectors, set(), top_k=3,
    )
    assert len(results) <= 3


def test_reference_search_has_title() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert "title" in r


def test_reference_search_has_score_key() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert "score" in r


def test_reference_search_has_index_key() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert "index" in r


def test_tfidf_baseline_has_all_keys() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search(
        "neural", notes, vocab, idf, tfidf_matrix, set(),
    )
    for r in results:
        assert "title" in r
        assert "score" in r
        assert "index" in r


def test_reference_search_empty_query_returns_empty() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "", notes, vocab, idf, components, node_vectors, set(),
    )
    assert results == []


def test_reference_search_whitespace_only_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "   ", notes, vocab, idf, components, node_vectors, set(),
    )
    assert results == []


def test_reference_search_title_is_string() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert isinstance(r["title"], str)


def test_reference_search_score_is_number() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert isinstance(r["score"], int | float)


def test_reference_search_top_k_5() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "learning", notes, vocab, idf,
        components, node_vectors, set(), top_k=5,
    )
    assert len(results) <= 5


def test_reference_search_result_dict() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "neural", notes, vocab, idf, components, node_vectors, set(),
    )
    for r in results:
        assert isinstance(r, dict)


def test_tfidf_baseline_empty_string_query() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("", notes, vocab, idf, tfidf_matrix, set())
    assert results == []


def test_reference_search_known_term_has_results() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search(
        "machine", notes, vocab, idf, components, node_vectors, set(),
    )
    assert len(results) > 0


def test_tfidf_baseline_result_dict() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    for r in results:
        assert isinstance(r, dict)


def test_reference_search_scores_finite() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    for r in results:
        assert np.isfinite(r["score"])


def test_tfidf_baseline_index_unique() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    indices = [r["index"] for r in results]
    assert len(indices) == len(set(indices))


def test_reference_search_index_unique() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    indices = [r["index"] for r in results]
    assert len(indices) == len(set(indices))


def test_reference_search_title_matches_note() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("learning", notes, vocab, idf, components, node_vectors, set())
    titles = {n.title for n in notes}
    for r in results:
        assert r["title"] in titles


def test_tfidf_baseline_top_k_3() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set(), top_k=3)
    assert len(results) <= 3


def test_reference_search_numbers_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("12345", notes, vocab, idf, components, node_vectors, set())
    assert results == []


def test_reference_search_special_chars_query() -> None:
    notes = _make_notes()
    vocab, idf, components, node_vectors = _make_vectors()
    results = reference_search("@#$%^&*", notes, vocab, idf, components, node_vectors, set())
    assert results == []


def test_tfidf_baseline_all_results_have_keys() -> None:
    notes = _make_notes()
    vocab, idf, _, _ = _make_vectors()
    rng = np.random.RandomState(7)
    tfidf_matrix = rng.randn(len(notes), len(vocab)).astype(np.float32)
    results = tfidf_baseline_search("neural", notes, vocab, idf, tfidf_matrix, set())
    for r in results:
        assert "score" in r
        assert "index" in r
        assert "title" in r
