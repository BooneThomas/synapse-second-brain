"""Tests for the layout module."""

from pathlib import Path

import numpy as np

from synapse.layout import compute_layout


def test_layout_shape(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, quality = compute_layout(vectors, results_dir=tmp_path)
    assert positions.shape == (50, 3)
    assert quality["n_nodes"] == 50


def test_layout_quality_above_random(tmp_path: Path) -> None:
    rng = np.random.RandomState(7)
    vectors = rng.randn(80, 20).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert quality["trustworthiness_10"] > quality["random_baseline"]


def test_layout_centered(tmp_path: Path) -> None:
    rng = np.random.RandomState(99)
    vectors = rng.randn(40, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    centroid = positions.mean(axis=0)
    assert np.allclose(centroid, 0, atol=1.0)


def test_layout_saves_quality_file(tmp_path: Path) -> None:
    rng = np.random.RandomState(0)
    vectors = rng.randn(30, 6).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    compute_layout(vectors, results_dir=tmp_path)
    assert (tmp_path / "layout_quality.json").exists()


def test_layout_deterministic(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    pos1, _ = compute_layout(vectors, results_dir=tmp_path)
    pos2, _ = compute_layout(vectors, results_dir=tmp_path)
    np.testing.assert_array_equal(pos1, pos2)


def test_layout_scaled_to_100(tmp_path: Path) -> None:
    """98th percentile radius should be close to 100."""
    rng = np.random.RandomState(42)
    vectors = rng.randn(100, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    radii = np.linalg.norm(positions, axis=1)
    p98 = float(np.percentile(radii, 98))
    assert 95.0 < p98 < 105.0


def test_layout_all_finite(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert np.all(np.isfinite(positions))


def test_layout_quality_keys(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert "n_nodes" in quality
    assert "trustworthiness_10" in quality
    assert "random_baseline" in quality


def test_layout_3d_output(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert positions.shape[1] == 3
    assert positions.dtype == np.float64 or positions.dtype == np.float32


def test_layout_trustworthiness_positive(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert quality["trustworthiness_10"] > 0


def test_layout_different_seeds_differ(tmp_path: Path) -> None:
    rng1 = np.random.RandomState(42)
    v1 = rng1.randn(30, 8).astype(np.float32)
    v1 /= np.linalg.norm(v1, axis=1, keepdims=True)
    rng2 = np.random.RandomState(99)
    v2 = rng2.randn(30, 8).astype(np.float32)
    v2 /= np.linalg.norm(v2, axis=1, keepdims=True)
    pos1, _ = compute_layout(v1, results_dir=tmp_path)
    pos2, _ = compute_layout(v2, results_dir=tmp_path)
    assert not np.allclose(pos1, pos2)


def test_layout_no_nan(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert not np.isnan(positions).any()


def test_layout_no_inf(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert not np.isinf(positions).any()


def test_layout_quality_n_nodes_matches(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(40, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert quality["n_nodes"] == 40


def test_layout_positions_not_all_zero(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert np.any(positions != 0)


def test_layout_spread_across_axes(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    for axis in range(3):
        spread = positions[:, axis].max() - positions[:, axis].min()
        assert spread > 1.0


def test_layout_small_input(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(5, 4).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, quality = compute_layout(vectors, results_dir=tmp_path)
    assert positions.shape == (5, 3)
    assert quality["n_nodes"] == 5


def test_layout_quality_json_valid(tmp_path: Path) -> None:
    import json

    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    compute_layout(vectors, results_dir=tmp_path)
    with open(tmp_path / "layout_quality.json") as f:
        data = json.load(f)
    assert isinstance(data, dict)
    assert "method" in data
    assert "trustworthiness_10" in data


def test_layout_method_valid(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert quality["method"] in ("umap", "tsne")


def test_layout_positions_dtype(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert positions.dtype == np.float64


def test_layout_custom_n_neighbors(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(40, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, quality = compute_layout(vectors, n_neighbors=5, results_dir=tmp_path)
    assert positions.shape == (40, 3)
    assert quality["n_nodes"] == 40


def test_layout_custom_min_dist(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, min_dist=0.5, results_dir=tmp_path)
    assert positions.shape == (30, 3)


def test_layout_centroid_near_zero(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(60, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    centroid = positions.mean(axis=0)
    for c in centroid:
        assert abs(c) < 2.0


def test_layout_trustworthiness_between_0_and_1(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert 0.0 <= quality["trustworthiness_10"] <= 1.0


def test_layout_random_baseline_between_0_and_1(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert 0.0 <= quality["random_baseline"] <= 1.0


def test_layout_positions_rounded(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    for row in positions:
        for v in row:
            assert round(v, 2) == v


def test_layout_max_radius_bounded(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(50, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    radii = np.linalg.norm(positions, axis=1)
    assert radii.max() < 300.0


def test_layout_min_radius_non_negative(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    radii = np.linalg.norm(positions, axis=1)
    assert all(r >= 0 for r in radii)


def test_layout_quality_file_contains_method(tmp_path: Path) -> None:
    import json

    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    compute_layout(vectors, results_dir=tmp_path)
    with open(tmp_path / "layout_quality.json") as f:
        data = json.load(f)
    assert data["method"] in ("umap", "tsne")


def test_layout_variance_per_axis(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(60, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    for axis in range(3):
        var = np.var(positions[:, axis])
        assert var > 0, f"zero variance on axis {axis}"


def test_layout_quality_trust_is_float(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert isinstance(quality["trustworthiness_10"], float)
    assert isinstance(quality["random_baseline"], float)


def test_layout_10_nodes(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(10, 6).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, quality = compute_layout(vectors, results_dir=tmp_path)
    assert positions.shape == (10, 3)
    assert quality["n_nodes"] == 10


def test_layout_high_dimensional_input(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(40, 48).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    assert positions.shape == (40, 3)
    assert np.all(np.isfinite(positions))


def test_layout_different_n_neighbors_both_work(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(40, 10).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    pos_5, _ = compute_layout(vectors, n_neighbors=5, results_dir=tmp_path)
    pos_10, _ = compute_layout(vectors, n_neighbors=10, results_dir=tmp_path)
    assert pos_5.shape == pos_10.shape


def test_layout_all_positions_unique(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    positions, _ = compute_layout(vectors, results_dir=tmp_path)
    unique_rows = {tuple(row) for row in positions}
    assert len(unique_rows) == 30


def test_layout_quality_method_key_exists(tmp_path: Path) -> None:
    rng = np.random.RandomState(42)
    vectors = rng.randn(30, 8).astype(np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    _, quality = compute_layout(vectors, results_dir=tmp_path)
    assert "method" in quality
