"""Tests for the brain view module."""

import numpy as np

from synapse.brain import _inside_brain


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
