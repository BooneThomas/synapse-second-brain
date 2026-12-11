"""Tests for the LSA embedding module."""

import numpy as np

from synapse.embed import _make_document, build_search_index, fit_lsa
from synapse.notes import Note


def _make_notes(n: int = 20) -> list[Note]:
    """Create a small set of notes for testing."""
    topics = [
        ("Neural networks", "Deep learning", "Neural networks use layers of neurons to learn"),
        ("Machine learning", "AI technique", "Machine learning algorithms learn from data"),
        ("Database systems", "Data storage", "Database systems store and retrieve data"),
        ("SQL queries", "Query language", "SQL queries relational databases for records"),
        ("Graph theory", "Mathematics", "Graph theory studies nodes connected by edges"),
        ("Python programming", "Coding language", "Python is popular for data science tasks"),
        ("Statistics", "Mathematics", "Statistics analyzes and interprets numerical data"),
        ("Linear algebra", "Mathematics", "Linear algebra studies vectors and matrices"),
        ("Computer vision", "AI field", "Computer vision interprets visual information"),
        ("NLP", "AI field", "NLP processes human language computationally"),
        ("Reinforcement learning", "AI technique", "An agent learns by environment interaction"),
        ("Data visualization", "Presentation", "Data visualization communicates via charts"),
        ("Cloud computing", "Infrastructure", "Cloud computing provides on demand resources"),
        ("Cryptography", "Security", "Cryptography protects information with math"),
        ("Operating systems", "Software", "Operating systems manage hardware and software"),
        ("Algorithm design", "Computer science", "Algorithm design creates efficient procedures"),
        ("Information retrieval", "Search", "Information retrieval finds relevant documents"),
        ("Robotics", "Engineering", "Robotics combines engineering with computing"),
        ("Quantum computing", "Computing", "Quantum computers use qubits for computation"),
        ("Ethics of AI", "Philosophy", "AI ethics examines moral implications of AI"),
    ]

    notes = []
    for i in range(min(n, len(topics))):
        title, desc, text = topics[i]
        notes.append(
            Note(
                id=f"test:{i}",
                title=title,
                description=desc,
                text=text,
                url=f"https://example.com/{i}",
                source="test",
            )
        )
    return notes


class TestLSA:
    def test_shapes(self) -> None:
        notes = _make_notes(20)
        stopwords: set[str] = set()
        _, svd, vectors, vocab, idf = fit_lsa(notes, stopwords, n_components=8)

        assert vectors.shape == (20, 8)
        assert len(vocab) > 0
        assert len(idf) == len(vocab)
        assert svd.components_.shape[0] == 8

    def test_l2_normalized(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)

        norms = np.linalg.norm(vectors, axis=1)
        np.testing.assert_allclose(norms, 1.0, atol=1e-5)

    def test_deterministic(self) -> None:
        notes = _make_notes(20)
        _, _, v1, _, _ = fit_lsa(notes, set(), n_components=8)
        _, _, v2, _, _ = fit_lsa(notes, set(), n_components=8)

        np.testing.assert_array_equal(v1, v2)

    def test_small_corpus(self) -> None:
        notes = _make_notes(5)
        _, svd, vectors, _, _ = fit_lsa(notes, set(), n_components=48)

        # With 5 notes, components should be min(48, 4) = 4
        assert vectors.shape[1] <= 4
        assert svd.components_.shape[0] <= 4

    def test_make_document_doubles_title(self) -> None:
        note = Note(
            id="x",
            title="Graph Theory",
            description="Math topic",
            text="about graphs",
            url="",
        )
        doc = _make_document(note)
        assert doc.count("Graph Theory") == 2

    def test_stopwords_reduce_vocab(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab_no_sw, _ = fit_lsa(notes, set(), n_components=8)
        _, _, _, vocab_sw, _ = fit_lsa(notes, {"data", "learning"}, n_components=8)
        assert len(vocab_sw) < len(vocab_no_sw)

    def test_explained_variance_positive(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        total_var = float(svd.explained_variance_ratio_.sum())
        assert 0.0 < total_var <= 1.0

    def test_build_search_index(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["components"].shape == (8, len(vocab))
        assert index["idf"].shape == (len(vocab),)
        assert index["node_vectors"].shape == (20, 8)

    def test_make_document_includes_description(self) -> None:
        note = Note(
            id="x",
            title="Deep Learning",
            description="Neural network layers",
            text="training",
            url="",
        )
        doc = _make_document(note)
        assert "Neural network layers" in doc

    def test_idf_all_positive(self) -> None:
        notes = _make_notes(20)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=8)
        assert np.all(idf > 0)

    def test_similar_topics_closer(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        sim_nn_ml = float(vectors[0] @ vectors[1])
        sim_nn_db = float(vectors[0] @ vectors[2])
        assert sim_nn_ml > sim_nn_db, "neural networks should be closer to ML than databases"

    def test_search_index_components_dtype(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["components"].dtype == np.float32

    def test_vocab_contains_expected_terms(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        assert "neural" in vocab or "networks" in vocab
        assert "data" in vocab

    def test_different_stopwords_different_vectors(self) -> None:
        notes = _make_notes(20)
        _, _, v1, _, _ = fit_lsa(notes, set(), n_components=8)
        _, _, v2, _, _ = fit_lsa(notes, {"data", "learning", "computing"}, n_components=8)
        assert not np.array_equal(v1, v2)

    def test_n_components_clamped_to_min_dim(self) -> None:
        notes = _make_notes(5)
        _, svd, vectors, _, _ = fit_lsa(notes, set(), n_components=100)
        assert vectors.shape[1] <= 4
        assert svd.components_.shape[0] == vectors.shape[1]

    def test_idf_shape_matches_vocab(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, idf = fit_lsa(notes, set(), n_components=8)
        assert idf.shape == (len(vocab),)

    def test_vectors_unit_length(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        norms = np.linalg.norm(vectors, axis=1)
        for n in norms:
            assert abs(n - 1.0) < 1e-4

    def test_search_index_node_vectors_match(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        np.testing.assert_array_equal(index["node_vectors"], vectors)

    def test_make_document_empty_description(self) -> None:
        note = Note(id="x", title="Title", description="", text="body text", url="")
        doc = _make_document(note)
        assert "Title Title" in doc
        assert "body text" in doc

    def test_make_document_empty_text(self) -> None:
        note = Note(id="x", title="T", description="desc", text="", url="")
        doc = _make_document(note)
        assert doc.strip().endswith("desc")

    def test_vectors_dtype_float32(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert vectors.dtype == np.float32

    def test_vocab_all_unique(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        assert len(vocab) == len(set(vocab))

    def test_search_index_keys_complete(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert set(index.keys()) == {"idf", "components", "node_vectors"}

    def test_components_float32(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["components"].dtype == np.float32
        assert index["idf"].dtype == np.float32

    def test_idf_values_strictly_positive(self) -> None:
        notes = _make_notes(20)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=8)
        assert all(v > 0 for v in idf)

    def test_vectors_no_nan(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert not np.isnan(vectors).any()

    def test_vectors_no_inf(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert not np.isinf(vectors).any()

    def test_different_notes_different_vectors(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert not np.allclose(vectors[0], vectors[2])

    def test_search_index_components_shape(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["components"].shape[0] == 8

    def test_cosine_similarity_self_is_one(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        for i in range(len(vectors)):
            sim = float(vectors[i] @ vectors[i])
            assert abs(sim - 1.0) < 1e-4

    def test_vocab_sorted_or_consistent(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab1, _ = fit_lsa(notes, set(), n_components=8)
        _, _, _, vocab2, _ = fit_lsa(notes, set(), n_components=8)
        assert vocab1 == vocab2

    def test_idf_rare_term_higher(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, idf = fit_lsa(notes, set(), n_components=8)
        if "data" in vocab and "qubits" in vocab:
            idx_data = vocab.index("data")
            idx_qubits = vocab.index("qubits")
            assert idf[idx_qubits] > idf[idx_data]

    def test_make_document_no_none_parts(self) -> None:
        note = Note(id="x", title="T", description="D", text="B", url="")
        doc = _make_document(note)
        assert "None" not in doc

    def test_ten_notes_produces_vectors(self) -> None:
        notes = _make_notes(10)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert vectors.shape[0] == 10
        assert vectors.shape[1] <= 8

    def test_search_index_idf_matches_vocab_length(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["idf"].shape[0] == len(vocab)

    def test_all_vectors_finite(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert np.all(np.isfinite(vectors))

    def test_idf_no_nan(self) -> None:
        notes = _make_notes(20)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=8)
        assert not np.isnan(idf).any()

    def test_components_no_nan(self) -> None:
        notes = _make_notes(20)
        tfidf, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert not np.isnan(index["components"]).any()

    def test_make_document_returns_string(self) -> None:
        note = Note(id="x", title="T", description="D", text="B", url="")
        doc = _make_document(note)
        assert isinstance(doc, str)

    def test_vectors_different_for_different_topics(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        sim_nn_crypto = float(vectors[0] @ vectors[13])
        sim_nn_ml = float(vectors[0] @ vectors[1])
        assert sim_nn_ml > sim_nn_crypto

    def test_explained_variance_all_positive(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        ratios = svd.explained_variance_ratio_
        assert all(r > 0 for r in ratios)

    def test_vectors_l2_normalized(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        norms = np.linalg.norm(vectors, axis=1)
        np.testing.assert_allclose(norms, 1.0, atol=1e-5)

    def test_vocab_has_entries(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        assert len(vocab) > 0

    def test_idf_length_matches_vocab(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, idf = fit_lsa(notes, set(), n_components=8)
        assert len(idf) == len(vocab)

    def test_svd_components_shape(self) -> None:
        notes = _make_notes(20)
        _, svd, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        assert svd.components_.shape == (8, len(vocab))

    def test_vectors_dtype_float(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert vectors.dtype in (np.float32, np.float64)

    def test_search_index_has_components(self) -> None:
        notes = _make_notes(20)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert "components" in index
        assert "idf" in index

    def test_cosine_similarity_bounded(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        for i in range(len(vectors)):
            for j in range(i + 1, min(i + 5, len(vectors))):
                sim = float(vectors[i] @ vectors[j])
                assert -1.01 <= sim <= 1.01

    def test_variance_ratio_sums_to_at_most_one(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        assert svd.explained_variance_ratio_.sum() <= 1.0 + 1e-6

    def test_variance_ratio_all_non_negative(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        ratios = svd.explained_variance_ratio_
        assert all(r >= 0 for r in ratios)

    def test_make_document_title_appears_twice(self) -> None:
        note = Note(id="x", title="Neural Networks", description="", text="text", url="")
        doc = _make_document(note)
        assert doc.count("Neural Networks") >= 2

    def test_different_component_counts(self) -> None:
        notes = _make_notes(20)
        _, _, v4, _, _ = fit_lsa(notes, set(), n_components=4)
        _, _, v8, _, _ = fit_lsa(notes, set(), n_components=8)
        assert v4.shape[1] == 4
        assert v8.shape[1] == 8

    def test_vocab_all_lowercase(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        for word in vocab:
            assert word == word.lower()

    def test_idf_dtype_float(self) -> None:
        notes = _make_notes(20)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=8)
        assert idf.dtype in (np.float32, np.float64)

    def test_minimum_notes_works(self) -> None:
        notes = _make_notes(3)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=48)
        assert vectors.shape[0] == 3
        assert vectors.shape[1] <= 2

    def test_search_index_node_vectors_shape(self) -> None:
        notes = _make_notes(15)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["node_vectors"].shape[0] == 15

    def test_search_index_has_three_keys(self) -> None:
        notes = _make_notes(15)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert set(index.keys()) == {"idf", "components", "node_vectors"}

    def test_components_shape(self) -> None:
        notes = _make_notes(15)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert index["components"].shape[0] <= 8
        assert index["components"].shape[1] == len(vocab)

    def test_idf_matches_vocab_length(self) -> None:
        notes = _make_notes(15)
        _, _, _, vocab, idf = fit_lsa(notes, set(), n_components=8)
        assert len(idf) == len(vocab)

    def test_vectors_unit_normalized(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        norms = np.linalg.norm(vectors, axis=1)
        for n in norms:
            assert abs(n - 1.0) < 0.01

    def test_explained_variance_sum_positive(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        total = svd.explained_variance_ratio_.sum()
        assert total > 0
        assert total <= 1.0

    def test_distinct_notes_distinct_vectors(self) -> None:
        notes = _make_notes(10)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert not np.allclose(vectors[0], vectors[1])

    def test_document_has_title_duplicated(self) -> None:
        from synapse.embed import _make_document

        note = _make_notes(1)[0]
        doc = _make_document(note)
        title = note.title
        assert doc.count(title) >= 2

    def test_sublinear_tf_effect(self) -> None:
        notes = _make_notes(15)
        tfidf, _, _, _, _ = fit_lsa(notes, set(), n_components=8)
        assert tfidf.sublinear_tf is True

    def test_max_features_respected(self) -> None:
        notes = _make_notes(15)
        _, _, _, vocab, _ = fit_lsa(
            notes, set(), n_components=8, max_features=50,
        )
        assert len(vocab) <= 50

    def test_node_vectors_are_finite(self) -> None:
        notes = _make_notes(10)
        _, _, node_vectors, _, _ = fit_lsa(notes, set(), n_components=4)
        assert np.all(np.isfinite(node_vectors))

    def test_node_vectors_not_all_zero(self) -> None:
        notes = _make_notes(10)
        _, _, node_vectors, _, _ = fit_lsa(notes, set(), n_components=4)
        assert np.any(node_vectors != 0)

    def test_vocab_is_list_of_strings(self) -> None:
        notes = _make_notes(10)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=4)
        assert isinstance(vocab, list)
        for v in vocab:
            assert isinstance(v, str)

    def test_idf_values_are_positive(self) -> None:
        notes = _make_notes(10)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=4)
        assert np.all(idf > 0)

    def test_tfidf_has_max_df(self) -> None:
        notes = _make_notes(20)
        tfidf, _, _, _, _ = fit_lsa(notes, set(), n_components=8)
        assert hasattr(tfidf, "max_df")

    def test_tfidf_has_min_df(self) -> None:
        notes = _make_notes(20)
        tfidf, _, _, _, _ = fit_lsa(notes, set(), n_components=8)
        assert hasattr(tfidf, "min_df")

    def test_svd_n_components_matches(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        assert svd.n_components == 8

    def test_vectors_shape_matches_notes_count(self) -> None:
        notes = _make_notes(15)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert vectors.shape[0] == 15

    def test_vocab_no_empty_strings(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        for w in vocab:
            assert len(w) > 0

    def test_search_index_idf_no_nan(self) -> None:
        notes = _make_notes(20)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert not np.isnan(index["idf"]).any()

    def test_search_index_components_no_inf(self) -> None:
        notes = _make_notes(20)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert not np.isinf(index["components"]).any()

    def test_make_document_with_all_fields(self) -> None:
        note = Note(
            id="x", title="Graph Theory",
            description="Study of graphs",
            text="Graphs are mathematical structures",
            url="http://example.com",
        )
        doc = _make_document(note)
        assert "Graph Theory" in doc
        assert "Study of graphs" in doc
        assert "mathematical" in doc

    def test_vectors_between_neg1_and_1(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert np.all(vectors >= -1.01)
        assert np.all(vectors <= 1.01)

    def test_different_n_components_different_shapes(self) -> None:
        notes = _make_notes(20)
        _, _, v4, _, _ = fit_lsa(notes, set(), n_components=4)
        _, _, v6, _, _ = fit_lsa(notes, set(), n_components=6)
        assert v4.shape[1] != v6.shape[1]

    def test_vocab_all_ascii(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        for w in vocab:
            assert all(ord(c) < 128 for c in w)

    def test_idf_no_inf(self) -> None:
        notes = _make_notes(20)
        _, _, _, _, idf = fit_lsa(notes, set(), n_components=8)
        assert not np.isinf(idf).any()

    def test_make_document_returns_nonempty(self) -> None:
        note = Note(id="x", title="T", description="D", text="B", url="")
        doc = _make_document(note)
        assert len(doc.strip()) > 0

    def test_search_index_node_vectors_finite(self) -> None:
        notes = _make_notes(20)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert np.all(np.isfinite(index["node_vectors"]))

    def test_search_index_idf_positive(self) -> None:
        notes = _make_notes(20)
        _, svd, vectors, vocab, idf = fit_lsa(notes, set(), n_components=8)
        index = build_search_index(svd, idf, vocab, vectors)
        assert np.all(index["idf"] > 0)

    def test_svd_explained_variance_all_bounded(self) -> None:
        notes = _make_notes(20)
        _, svd, _, _, _ = fit_lsa(notes, set(), n_components=8)
        ratios = svd.explained_variance_ratio_
        for r in ratios:
            assert 0 <= r <= 1

    def test_vocab_sorted(self) -> None:
        notes = _make_notes(20)
        _, _, _, vocab, _ = fit_lsa(notes, set(), n_components=8)
        assert vocab == sorted(vocab)

    def test_fifteen_notes_produces_vectors(self) -> None:
        notes = _make_notes(15)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        assert vectors.shape[0] == 15

    def test_vectors_mean_near_zero(self) -> None:
        notes = _make_notes(20)
        _, _, vectors, _, _ = fit_lsa(notes, set(), n_components=8)
        mean = np.mean(vectors)
        assert abs(mean) < 0.5
