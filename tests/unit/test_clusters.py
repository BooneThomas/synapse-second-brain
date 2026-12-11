"""Tests for the clustering module."""

from pathlib import Path

import numpy as np
from sklearn.datasets import make_blobs

from synapse.clusters import _hsl_to_rgb, compute_clusters
from synapse.notes import Note


class TestHslToRgb:
    def test_red(self) -> None:
        assert _hsl_to_rgb(0, 1.0, 0.5) == "#ff0000"

    def test_green(self) -> None:
        assert _hsl_to_rgb(120, 1.0, 0.5) == "#00ff00"

    def test_blue(self) -> None:
        assert _hsl_to_rgb(240, 1.0, 0.5) == "#0000ff"

    def test_yellow(self) -> None:
        assert _hsl_to_rgb(60, 1.0, 0.5) == "#ffff00"

    def test_cyan(self) -> None:
        assert _hsl_to_rgb(180, 1.0, 0.5) == "#00ffff"

    def test_magenta(self) -> None:
        assert _hsl_to_rgb(300, 1.0, 0.5) == "#ff00ff"

    def test_white(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 1.0) == "#ffffff"

    def test_black(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 0.0) == "#000000"

    def test_grey(self) -> None:
        result = _hsl_to_rgb(0, 0.0, 0.5)
        assert result == "#808080"

    def test_stable(self) -> None:
        """Same input always gives same output."""
        assert _hsl_to_rgb(180, 0.85, 0.62) == _hsl_to_rgb(180, 0.85, 0.62)

    def test_hsl_full_circle(self) -> None:
        colors = [_hsl_to_rgb(h, 1.0, 0.5) for h in range(0, 360, 30)]
        assert len(set(colors)) == 12

    def test_hsl_mid_lightness(self) -> None:
        result = _hsl_to_rgb(180, 0.5, 0.5)
        assert result.startswith("#")
        assert len(result) == 7

    def test_hsl_orange(self) -> None:
        result = _hsl_to_rgb(30, 1.0, 0.5)
        assert result.startswith("#")
        r = int(result[1:3], 16)
        assert r > 200

    def test_hsl_saturation_zero_is_grey(self) -> None:
        for h in [0, 60, 120, 180, 240, 300]:
            result = _hsl_to_rgb(h, 0.0, 0.5)
            assert result == "#808080"

    def test_hsl_full_saturation_full_lightness_is_white(self) -> None:
        result = _hsl_to_rgb(0, 1.0, 1.0)
        assert result == "#ffffff"

    def test_hsl_rgb_range_valid(self) -> None:
        for h in range(0, 361, 30):
            result = _hsl_to_rgb(h, 0.7, 0.5)
            r = int(result[1:3], 16)
            g = int(result[3:5], 16)
            b = int(result[5:7], 16)
            assert 0 <= r <= 255
            assert 0 <= g <= 255
            assert 0 <= b <= 255


class TestHslToRgbHypothesis:
    @staticmethod
    def test_output_is_valid_hex() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(
            st.integers(min_value=0, max_value=360),
            st.floats(min_value=0.0, max_value=1.0),
            st.floats(min_value=0.0, max_value=1.0),
        )
        @settings(max_examples=50)
        def _check(h: int, s: float, lightness: float) -> None:
            result = _hsl_to_rgb(h, s, lightness)
            assert result.startswith("#")
            assert len(result) == 7
            int(result[1:], 16)

        _check()


class TestKSelection:
    def test_three_blobs(self, tmp_path: Path) -> None:
        """k-means should find k=3 on a seeded three-blob dataset."""
        X, _ = make_blobs(n_samples=150, centers=3, n_features=10, random_state=42)
        X = X.astype(np.float32)
        norms = np.linalg.norm(X, axis=1, keepdims=True)
        X = X / np.maximum(norms, 1e-10)

        positions = np.random.RandomState(42).randn(150, 3).astype(np.float64)

        notes = [
            Note(
                id=f"test:{i}",
                title=f"Note {i}",
                description="",
                text=f"text {i}",
                url=f"https://example.com/{i}",
                source="test",
            )
            for i in range(150)
        ]

        result = compute_clusters(X, positions, notes, k_range=(2, 5), results_dir=tmp_path)
        assert result["k"] == 3
        assert result["silhouette"] > result["random_silhouette"]

    def test_saves_grid_csv(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        assert (tmp_path / "clusters_grid.csv").exists()
        assert (tmp_path / "cluster_link_agreement.json").exists()

    def test_cluster_colors_unique(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        clusters = result["clusters"]
        colors = [c["color"] for c in clusters]
        assert len(colors) == len(set(colors))

    def test_all_nodes_assigned(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        total_size = sum(c["size"] for c in result["clusters"])
        assert total_size == 60

    def test_cluster_labels_are_strings(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        for c in result["clusters"]:
            assert isinstance(c["label"], str)
            assert len(c["label"]) > 0

    def test_deterministic_clustering(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        r1 = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        r2 = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        assert r1["k"] == r2["k"]
        assert list(r1["labels"]) == list(r2["labels"])

    def test_cluster_anchors_are_valid_ids(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        all_titles = {n.title for n in notes}
        for c in result["clusters"]:
            assert c["anchor"] in all_titles

    def test_two_blobs_find_k2(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=100, centers=2, n_features=10, random_state=42)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(42).randn(100, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(100)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 5), results_dir=tmp_path)
        assert result["k"] == 2

    def test_all_clusters_have_color(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=60, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(60, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(60)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        for c in result["clusters"]:
            assert c["color"].startswith("#")
            assert len(c["color"]) == 7


class TestHslToRgbMore:
    def test_hsl_30_deg_increments_all_distinct(self) -> None:
        colors = [_hsl_to_rgb(h, 0.8, 0.5) for h in range(0, 360, 30)]
        assert len(set(colors)) == 12

    def test_low_saturation_near_grey(self) -> None:
        result = _hsl_to_rgb(200, 0.05, 0.5)
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        b = int(result[5:7], 16)
        assert abs(r - g) < 15
        assert abs(g - b) < 15

    def test_high_lightness_near_white(self) -> None:
        result = _hsl_to_rgb(100, 0.5, 0.95)
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        b = int(result[5:7], 16)
        assert r > 220 and g > 220 and b > 220

    def test_low_lightness_near_black(self) -> None:
        result = _hsl_to_rgb(100, 0.5, 0.05)
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        b = int(result[5:7], 16)
        assert r < 30 and g < 30 and b < 30

    def test_hsl_360_equals_0(self) -> None:
        assert _hsl_to_rgb(0, 1.0, 0.5) == _hsl_to_rgb(360, 1.0, 0.5)

    def test_hsl_returns_string(self) -> None:
        result = _hsl_to_rgb(42, 0.6, 0.4)
        assert isinstance(result, str)

    def test_cluster_labels_are_integers(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=40, centers=2, n_features=5, random_state=7)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(7).randn(40, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(40)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        for label in result["labels"]:
            assert isinstance(label, int | np.integer)

    def test_every_node_assigned_cluster(self, tmp_path: Path) -> None:
        n = 50
        X, _ = make_blobs(n_samples=n, centers=3, n_features=5, random_state=11)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(11).randn(n, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(n)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        assert len(result["labels"]) == n

    def test_cluster_positions_are_3d(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=40, centers=2, n_features=5, random_state=13)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(13).randn(40, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(40)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        for c in result["clusters"]:
            assert len(c["centroid_p"]) == 3


class TestHslEdgeCases:
    def test_white(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 1.0) == "#ffffff"

    def test_black(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 0.0) == "#000000"

    def test_mid_grey(self) -> None:
        result = _hsl_to_rgb(0, 0.0, 0.5)
        assert result.startswith("#")
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        b = int(result[5:7], 16)
        assert r == g == b

    def test_returns_7_char_string(self) -> None:
        assert len(_hsl_to_rgb(42, 0.8, 0.5)) == 7

    def test_hue_wrap_360(self) -> None:
        assert _hsl_to_rgb(360, 1.0, 0.5) == _hsl_to_rgb(0, 1.0, 0.5)

    def test_half_saturation(self) -> None:
        result = _hsl_to_rgb(120, 0.5, 0.5)
        assert result.startswith("#")
        g = int(result[3:5], 16)
        assert g > int(result[1:3], 16)


class TestHslToRgbAdditional:
    def test_hsl_15_deg_steps_all_valid(self) -> None:
        for h in range(0, 360, 15):
            result = _hsl_to_rgb(h, 0.7, 0.5)
            assert result.startswith("#")
            assert len(result) == 7

    def test_hsl_rgb_deterministic(self) -> None:
        for _ in range(10):
            assert _hsl_to_rgb(42, 0.8, 0.5) == _hsl_to_rgb(42, 0.8, 0.5)

    def test_hsl_full_saturation_zero_lightness(self) -> None:
        result = _hsl_to_rgb(180, 1.0, 0.0)
        assert result == "#000000"

    def test_hsl_primary_colors_distinct(self) -> None:
        red = _hsl_to_rgb(0, 1.0, 0.5)
        green = _hsl_to_rgb(120, 1.0, 0.5)
        blue = _hsl_to_rgb(240, 1.0, 0.5)
        assert len({red, green, blue}) == 3

    def test_hsl_complementary_colors_differ(self) -> None:
        c1 = _hsl_to_rgb(0, 1.0, 0.5)
        c2 = _hsl_to_rgb(180, 1.0, 0.5)
        assert c1 != c2

    def test_hsl_all_saturation_levels(self) -> None:
        for s_int in range(0, 11):
            s = s_int / 10.0
            result = _hsl_to_rgb(200, s, 0.5)
            assert result.startswith("#")
            assert len(result) == 7

    def test_hsl_all_lightness_levels(self) -> None:
        for l_int in range(0, 11):
            lightness = l_int / 10.0
            result = _hsl_to_rgb(200, 0.5, lightness)
            assert result.startswith("#")
            assert len(result) == 7

    def test_cluster_grid_has_entries(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=40, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(40, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"t{i}", url="", source="test")
            for i in range(40)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 4), results_dir=tmp_path)
        assert len(result["grid"]) >= 1
        for entry in result["grid"]:
            assert "k" in entry
            assert "silhouette" in entry

    def test_hsl_orange(self) -> None:
        result = _hsl_to_rgb(30, 1.0, 0.5)
        assert result.startswith("#")
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        assert r > g

    def test_hsl_purple(self) -> None:
        result = _hsl_to_rgb(270, 1.0, 0.5)
        assert result.startswith("#")
        r = int(result[1:3], 16)
        b = int(result[5:7], 16)
        assert b > r

    def test_hsl_full_circle_distinct_hues(self) -> None:
        colors = set()
        for h in range(0, 360, 30):
            colors.add(_hsl_to_rgb(h, 0.8, 0.5))
        assert len(colors) == 12

    def test_hsl_saturation_zero_is_grey(self) -> None:
        result = _hsl_to_rgb(0, 0.0, 0.5)
        r = int(result[1:3], 16)
        g = int(result[3:5], 16)
        b = int(result[5:7], 16)
        assert abs(r - g) <= 1 and abs(g - b) <= 1

    def test_cluster_labels_are_strings(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=30, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(30, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"word{i}", url="", source="test")
            for i in range(30)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 3), results_dir=tmp_path)
        for c in result["clusters"]:
            assert isinstance(c["label"], str)
            assert isinstance(c["color"], str)
            assert c["color"].startswith("#")

    def test_cluster_sizes_sum_to_total(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=30, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(30, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"word{i}", url="", source="test")
            for i in range(30)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 3), results_dir=tmp_path)
        total = sum(c["size"] for c in result["clusters"])
        assert total == 30

    def test_cluster_silhouette_above_random(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=40, centers=3, n_features=5, random_state=42)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(42).randn(40, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"word{i}", url="", source="test")
            for i in range(40)
        ]
        result = compute_clusters(X, positions, notes, k_range=(2, 5), results_dir=tmp_path)
        assert result["silhouette"] > result["random_silhouette"]

    def test_cluster_grid_csv_exists(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=30, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(30, 3).astype(np.float64)
        notes = [
            Note(id=f"t:{i}", title=f"N{i}", description="", text=f"word{i}", url="", source="test")
            for i in range(30)
        ]
        compute_clusters(X, positions, notes, k_range=(2, 3), results_dir=tmp_path)
        assert (tmp_path / "clusters_grid.csv").exists()

    def test_hsl_white(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 1.0) == "#ffffff"

    def test_hsl_black(self) -> None:
        assert _hsl_to_rgb(0, 0.0, 0.0) == "#000000"

    def test_hsl_mid_grey(self) -> None:
        result = _hsl_to_rgb(0, 0.0, 0.5)
        r = int(result[1:3], 16)
        assert 126 <= r <= 128

    def test_hsl_returns_hex_string(self) -> None:
        result = _hsl_to_rgb(42, 0.8, 0.6)
        assert result.startswith("#")
        assert len(result) == 7

    def test_hsl_hue_wraparound(self) -> None:
        assert _hsl_to_rgb(0, 1.0, 0.5) == _hsl_to_rgb(360, 1.0, 0.5)

    def test_hsl_30_degree_steps_all_valid(self) -> None:
        for h in range(0, 360, 30):
            result = _hsl_to_rgb(h, 0.7, 0.5)
            assert result.startswith("#")
            assert len(result) == 7

    def test_hsl_full_saturation_max_channel(self) -> None:
        for h in [0, 60, 120, 180, 240, 300]:
            result = _hsl_to_rgb(h, 1.0, 0.5)
            r = int(result[1:3], 16)
            g = int(result[3:5], 16)
            b = int(result[5:7], 16)
            assert max(r, g, b) == 255

    def test_cluster_assignments_valid(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=30, centers=3, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(30, 3).astype(np.float64)
        notes = [
            Note(
                id=f"t:{i}", title=f"N{i}", description="",
                text=f"word{i}", url="", source="test",
            )
            for i in range(30)
        ]
        result = compute_clusters(
            X, positions, notes, k_range=(2, 4), results_dir=tmp_path,
        )
        for label in result["labels"]:
            assert isinstance(label, int | np.integer)

    def test_cluster_info_has_colors(self, tmp_path: Path) -> None:
        X, _ = make_blobs(n_samples=30, centers=2, n_features=5, random_state=0)
        X = X.astype(np.float32)
        X /= np.linalg.norm(X, axis=1, keepdims=True).clip(1e-10)
        positions = np.random.RandomState(0).randn(30, 3).astype(np.float64)
        notes = [
            Note(
                id=f"t:{i}", title=f"N{i}", description="",
                text=f"word{i}", url="", source="test",
            )
            for i in range(30)
        ]
        result = compute_clusters(
            X, positions, notes, k_range=(2, 3), results_dir=tmp_path,
        )
        for cluster in result["clusters"]:
            assert cluster["color"].startswith("#")
            assert len(cluster["color"]) == 7
