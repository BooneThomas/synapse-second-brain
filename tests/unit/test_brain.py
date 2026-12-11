"""Tests for the brain view module."""

import numpy as np

from synapse.brain import (
    _inside_brain,
    _inside_ellipsoid,
    _sample_brain_points,
    _sample_shell_points,
)


class TestEllipsoid:
    def test_center_is_inside(self) -> None:
        center = np.array([0.0, 0.0, 0.0])
        radii = np.array([10.0, 20.0, 15.0])
        assert _inside_ellipsoid(center, center, radii) is True

    def test_outside_point(self) -> None:
        center = np.array([0.0, 0.0, 0.0])
        radii = np.array([10.0, 10.0, 10.0])
        assert _inside_ellipsoid(np.array([20.0, 0.0, 0.0]), center, radii) is False

    def test_on_surface(self) -> None:
        center = np.array([0.0, 0.0, 0.0])
        radii = np.array([10.0, 10.0, 10.0])
        assert _inside_ellipsoid(np.array([10.0, 0.0, 0.0]), center, radii) is True


class TestBrainVolume:
    def test_hemisphere_center_inside(self) -> None:
        """The center of the right hemisphere should be inside."""
        point = np.array([30.0, 8.0, 0.0])
        inside, region = _inside_brain(point)
        assert inside
        assert "hemisphere" in region

    def test_left_hemisphere_center_inside(self) -> None:
        point = np.array([-30.0, 8.0, 0.0])
        inside, region = _inside_brain(point)
        assert inside
        assert "hemisphere" in region

    def test_far_point_outside(self) -> None:
        point = np.array([200.0, 200.0, 200.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_gap_between_hemispheres(self) -> None:
        """Points with |x| < 4 in the hemisphere zone should be rejected."""
        point = np.array([0.0, 20.0, 0.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_cerebellum_center_inside(self) -> None:
        point = np.array([0.0, -40.0, -58.0])
        inside, region = _inside_brain(point)
        assert inside
        assert region == "cerebellum"

    def test_below_base_outside(self) -> None:
        """Points below y = -36 in the hemispheres should be rejected."""
        point = np.array([30.0, -50.0, 0.0])
        inside, _ = _inside_brain(point)
        assert not inside


class TestShellPoints:
    def test_shape(self) -> None:
        pts = _sample_shell_points(100)
        assert pts.ndim == 2
        assert pts.shape[1] == 3
        assert pts.shape[0] > 0

    def test_deterministic(self) -> None:
        a = _sample_shell_points(50, seed=7)
        b = _sample_shell_points(50, seed=7)
        np.testing.assert_array_equal(a, b)

    def test_points_near_brain_surface(self) -> None:
        """Shell points should mostly be inside the brain volume."""
        pts = _sample_shell_points(200)
        inside_count = sum(1 for p in pts if _inside_brain(p)[0])
        assert inside_count > 100

    def test_different_seeds_differ(self) -> None:
        a = _sample_shell_points(50, seed=1)
        b = _sample_shell_points(50, seed=2)
        assert not np.array_equal(a, b)

    def test_all_points_3d(self) -> None:
        pts = _sample_shell_points(30)
        assert all(pts[i].shape == (3,) for i in range(len(pts)))


class TestBrainPoints:
    def test_shape(self) -> None:
        pts = _sample_brain_points(50)
        assert pts.shape == (50, 3)

    def test_all_inside_brain(self) -> None:
        pts = _sample_brain_points(30)
        for pt in pts:
            inside, _ = _inside_brain(pt)
            assert inside

    def test_deterministic(self) -> None:
        a = _sample_brain_points(20, seed=5)
        b = _sample_brain_points(20, seed=5)
        np.testing.assert_array_equal(a, b)

    def test_different_seeds(self) -> None:
        a = _sample_brain_points(20, seed=1)
        b = _sample_brain_points(20, seed=2)
        assert not np.array_equal(a, b)

    def test_single_point(self) -> None:
        pts = _sample_brain_points(1)
        assert pts.shape == (1, 3)
        inside, _ = _inside_brain(pts[0])
        assert inside

    def test_many_points_bounded(self) -> None:
        pts = _sample_brain_points(100)
        radii = np.linalg.norm(pts, axis=1)
        assert radii.max() < 200

    def test_shell_points_positive_radius(self) -> None:
        pts = _sample_shell_points(50)
        for p in pts:
            assert np.linalg.norm(p) > 0

    def test_equal_radii_ellipsoid_is_sphere(self) -> None:
        center = np.array([0.0, 0.0, 0.0])
        radii = np.array([10.0, 10.0, 10.0])
        inside_corner = _inside_ellipsoid(np.array([5.77, 5.77, 5.77]), center, radii)
        assert inside_corner is True
        outside_corner = _inside_ellipsoid(np.array([6.0, 6.0, 6.0]), center, radii)
        assert outside_corner is False


class TestEllipsoidHypothesis:
    @staticmethod
    def test_center_always_inside() -> None:
        from hypothesis import given, settings
        from hypothesis import strategies as st

        @given(
            st.floats(min_value=1.0, max_value=100.0),
            st.floats(min_value=1.0, max_value=100.0),
            st.floats(min_value=1.0, max_value=100.0),
        )
        @settings(max_examples=50)
        def _check(rx: float, ry: float, rz: float) -> None:
            center = np.array([0.0, 0.0, 0.0])
            radii = np.array([rx, ry, rz])
            assert _inside_ellipsoid(center, center, radii) is True

        _check()


class TestBrainPointsProperties:
    def test_all_brain_points_distinct(self) -> None:
        pts = _sample_brain_points(50, seed=42)
        unique = {tuple(p) for p in pts}
        assert len(unique) == 50

    def test_shell_covers_multiple_regions(self) -> None:
        pts = _sample_shell_points(200, seed=42)
        regions = set()
        for p in pts:
            inside, region = _inside_brain(p)
            if inside:
                regions.add(region)
        assert len(regions) >= 2

    def test_cerebellum_boundary_outside(self) -> None:
        point = np.array([0.0, -40.0, -90.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_right_hemisphere_boundary(self) -> None:
        point = np.array([70.0, 8.0, 0.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_brain_points_no_duplicates(self) -> None:
        pts = _sample_brain_points(50, seed=42)
        unique = {tuple(p) for p in pts}
        assert len(unique) == 50

    def test_brainstem_region(self) -> None:
        point = np.array([0.0, -20.0, -40.0])
        inside, region = _inside_brain(point)
        if inside:
            assert isinstance(region, str)
            assert len(region) > 0

    def test_negative_y_hemisphere(self) -> None:
        point = np.array([30.0, -40.0, 0.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_100_brain_points_all_bounded(self) -> None:
        pts = _sample_brain_points(100, seed=99)
        for p in pts:
            assert np.linalg.norm(p) < 200
            inside, _ = _inside_brain(p)
            assert inside

    def test_ellipsoid_offset_center(self) -> None:
        center = np.array([10.0, 20.0, 30.0])
        radii = np.array([5.0, 5.0, 5.0])
        assert _inside_ellipsoid(center, center, radii) is True
        assert _inside_ellipsoid(np.array([16.0, 20.0, 30.0]), center, radii) is False

    def test_shell_points_spread_across_axes(self) -> None:
        pts = _sample_shell_points(200, seed=42)
        x_range = pts[:, 0].max() - pts[:, 0].min()
        y_range = pts[:, 1].max() - pts[:, 1].min()
        z_range = pts[:, 2].max() - pts[:, 2].min()
        assert x_range > 10
        assert y_range > 10
        assert z_range > 10

    def test_brain_points_dtype(self) -> None:
        pts = _sample_brain_points(10)
        assert pts.dtype == np.float64 or pts.dtype == np.float32

    def test_ellipsoid_axis_aligned(self) -> None:
        center = np.zeros(3)
        radii = np.array([10.0, 5.0, 3.0])
        assert _inside_ellipsoid(np.array([9.0, 0.0, 0.0]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 4.0, 0.0]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 0.0, 2.0]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 6.0, 0.0]), center, radii) is False

    def test_brain_regions_are_strings(self) -> None:
        pts = _sample_brain_points(20, seed=10)
        for p in pts:
            inside, region = _inside_brain(p)
            assert inside
            assert isinstance(region, str)

    def test_shell_deterministic_length(self) -> None:
        a = _sample_shell_points(100, seed=5)
        b = _sample_shell_points(100, seed=5)
        assert len(a) == len(b)

    def test_ellipsoid_tiny_radii(self) -> None:
        center = np.zeros(3)
        radii = np.array([0.001, 0.001, 0.001])
        assert _inside_ellipsoid(center, center, radii) is True
        assert _inside_ellipsoid(np.array([0.01, 0.0, 0.0]), center, radii) is False

    def test_shell_points_all_finite(self) -> None:
        pts = _sample_shell_points(100, seed=42)
        assert np.all(np.isfinite(pts))

    def test_brain_points_all_finite(self) -> None:
        pts = _sample_brain_points(50, seed=42)
        assert np.all(np.isfinite(pts))

    def test_origin_not_inside_brain(self) -> None:
        point = np.array([0.0, 0.0, 0.0])
        inside, _ = _inside_brain(point)
        assert not inside

    def test_brain_points_x_range_nonzero(self) -> None:
        pts = _sample_brain_points(100, seed=42)
        x_range = pts[:, 0].max() - pts[:, 0].min()
        assert x_range > 10

    def test_shell_points_shape(self) -> None:
        pts = _sample_shell_points(50, seed=1)
        assert pts.shape[1] == 3

    def test_brain_points_shape(self) -> None:
        pts = _sample_brain_points(50, seed=1)
        assert pts.shape[1] == 3

    def test_shell_points_different_seeds(self) -> None:
        a = _sample_shell_points(20, seed=1)
        b = _sample_shell_points(20, seed=2)
        assert not np.array_equal(a, b)

    def test_brain_points_different_seeds(self) -> None:
        a = _sample_brain_points(20, seed=1)
        b = _sample_brain_points(20, seed=2)
        assert not np.array_equal(a, b)

    def test_shell_points_spread_y(self) -> None:
        pts = _sample_shell_points(100, seed=42)
        y_range = pts[:, 1].max() - pts[:, 1].min()
        assert y_range > 10

    def test_brain_points_z_range(self) -> None:
        pts = _sample_brain_points(100, seed=42)
        z_range = pts[:, 2].max() - pts[:, 2].min()
        assert z_range > 5

    def test_brain_points_y_range(self) -> None:
        pts = _sample_brain_points(100, seed=42)
        y_range = pts[:, 1].max() - pts[:, 1].min()
        assert y_range > 10

    def test_ellipsoid_large_radii(self) -> None:
        center = np.zeros(3)
        radii = np.array([1000.0, 1000.0, 1000.0])
        assert _inside_ellipsoid(np.array([999.0, 0.0, 0.0]), center, radii) is True

    def test_shell_points_no_nan(self) -> None:
        pts = _sample_shell_points(50, seed=42)
        assert not np.isnan(pts).any()

    def test_brain_points_no_nan(self) -> None:
        pts = _sample_brain_points(50, seed=42)
        assert not np.isnan(pts).any()

    def test_ellipsoid_with_fold(self) -> None:
        center = np.array([0.0, 0.0, 0.0])
        radii = np.array([50.0, 50.0, 50.0])
        assert _inside_ellipsoid(center, center, radii, fold=True) is True

    def test_brain_right_hemisphere_inside(self) -> None:
        point = np.array([20.0, 20.0, 10.0])
        inside, region = _inside_brain(point)
        assert inside
        assert "hemisphere" in region

    def test_brain_left_hemisphere_inside(self) -> None:
        point = np.array([-20.0, 20.0, 10.0])
        inside, region = _inside_brain(point)
        assert inside
        assert "hemisphere" in region

    def test_brain_points_cover_both_hemispheres(self) -> None:
        pts = _sample_brain_points(200, seed=42)
        has_right = any(p[0] > 10 for p in pts)
        has_left = any(p[0] < -10 for p in pts)
        assert has_right and has_left

    def test_shell_points_dtype(self) -> None:
        pts = _sample_shell_points(50, seed=1)
        assert pts.dtype in (np.float32, np.float64)

    def test_brain_points_float_type(self) -> None:
        pts = _sample_brain_points(50, seed=1)
        assert pts.dtype in (np.float32, np.float64)

    def test_shell_returns_points(self) -> None:
        pts = _sample_shell_points(75, seed=1)
        assert len(pts) > 0

    def test_brain_returns_points(self) -> None:
        pts = _sample_brain_points(60, seed=1)
        assert len(pts) > 0

    def test_ellipsoid_asymmetric_radii(self) -> None:
        center = np.zeros(3)
        radii = np.array([10.0, 5.0, 3.0])
        assert _inside_ellipsoid(np.array([9.0, 0.0, 0.0]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 4.0, 0.0]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 0.0, 2.5]), center, radii) is True
        assert _inside_ellipsoid(np.array([0.0, 6.0, 0.0]), center, radii) is False

    def test_shell_points_no_inf(self) -> None:
        pts = _sample_shell_points(50, seed=42)
        assert not np.isinf(pts).any()

    def test_brain_points_no_inf(self) -> None:
        pts = _sample_brain_points(50, seed=42)
        assert not np.isinf(pts).any()

    def test_shell_different_seeds_differ(self) -> None:
        pts1 = _sample_shell_points(50, seed=1)
        pts2 = _sample_shell_points(50, seed=99)
        assert len(pts1) != len(pts2) or not np.allclose(pts1, pts2)

    def test_brain_different_seeds_differ(self) -> None:
        pts1 = _sample_brain_points(50, seed=1)
        pts2 = _sample_brain_points(50, seed=99)
        assert len(pts1) != len(pts2) or not np.allclose(pts1, pts2)

    def test_shell_deterministic(self) -> None:
        pts1 = _sample_shell_points(50, seed=42)
        pts2 = _sample_shell_points(50, seed=42)
        np.testing.assert_array_equal(pts1, pts2)

    def test_brain_deterministic(self) -> None:
        pts1 = _sample_brain_points(50, seed=42)
        pts2 = _sample_brain_points(50, seed=42)
        np.testing.assert_array_equal(pts1, pts2)

    def test_ellipsoid_center_is_inside(self) -> None:
        center = np.array([5.0, 5.0, 5.0])
        radii = np.array([1.0, 1.0, 1.0])
        assert _inside_ellipsoid(center, center, radii) is True

    def test_ellipsoid_on_boundary(self) -> None:
        center = np.zeros(3)
        radii = np.array([10.0, 10.0, 10.0])
        assert _inside_ellipsoid(np.array([10.0, 0.0, 0.0]), center, radii) is True

    def test_ellipsoid_just_outside(self) -> None:
        center = np.zeros(3)
        radii = np.array([10.0, 10.0, 10.0])
        assert _inside_ellipsoid(np.array([10.1, 0.0, 0.0]), center, radii) is False
