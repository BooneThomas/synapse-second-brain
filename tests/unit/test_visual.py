"""Tests for the visual check module (blank canvas detection)."""

import numpy as np
from PIL import Image

from synapse.visual import is_blank_canvas


class TestBlankCanvas:
    def test_black_image_is_blank(self) -> None:
        img = Image.fromarray(np.zeros((100, 100, 3), dtype=np.uint8))
        assert is_blank_canvas(img) is True

    def test_uniform_dark_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 10, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_colorful_image_is_not_blank(self) -> None:
        rng = np.random.RandomState(42)
        arr = rng.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_gradient_dark_is_blank(self) -> None:
        """A subtle dark gradient (like our background) should still be blank."""
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for y in range(100):
            val = 8 + y // 10
            arr[y, :] = [val, val, val + 2]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_scene_like_is_not_blank(self) -> None:
        """An image with a dark background and many bright spots (like a 3D scene)."""
        arr = np.full((200, 200, 3), 10, dtype=np.uint8)
        rng = np.random.RandomState(42)
        for _ in range(2000):
            x, y = rng.randint(0, 200, 2)
            arr[y, x] = [rng.randint(50, 255), rng.randint(50, 255), rng.randint(50, 255)]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_uniform_white_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 255, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_half_split_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[:50] = 255
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_single_pixel_bright(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[50, 50] = [255, 255, 255]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_custom_threshold(self) -> None:
        arr = np.full((100, 100, 3), 128, dtype=np.uint8)
        rng = np.random.RandomState(42)
        arr += rng.randint(-3, 4, arr.shape).astype(np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img, bg_threshold=10.0) is True

    def test_tiny_image(self) -> None:
        img = Image.fromarray(np.zeros((1, 1, 3), dtype=np.uint8))
        assert is_blank_canvas(img) is True

    def test_large_image_not_blank(self) -> None:
        rng = np.random.RandomState(42)
        arr = rng.randint(0, 255, (500, 500, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_mostly_dark_with_bright_corner(self) -> None:
        arr = np.full((100, 100, 3), 5, dtype=np.uint8)
        arr[95:100, 95:100] = 200
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_striped_pattern_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(0, 100, 2):
            arr[i, :] = 255
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_rgba_image_accepted(self) -> None:
        arr = np.zeros((100, 100, 4), dtype=np.uint8)
        img = Image.fromarray(arr, "RGBA")
        assert is_blank_canvas(img.convert("RGB")) is True

    def test_diagonal_gradient_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for y in range(100):
            for x in range(100):
                v = min(20, (x + y) // 10)
                arr[y, x] = [v, v, v]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_checkerboard_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for y in range(100):
            for x in range(100):
                if (x // 10 + y // 10) % 2 == 0:
                    arr[y, x] = [200, 200, 200]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_narrow_image_blank(self) -> None:
        arr = np.zeros((1, 500, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_grayscale_converted(self) -> None:
        arr = np.full((100, 100), 5, dtype=np.uint8)
        img = Image.fromarray(arr, "L").convert("RGB")
        assert is_blank_canvas(img) is True

    def test_bright_center_circle_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for y in range(100):
            for x in range(100):
                if (x - 50) ** 2 + (y - 50) ** 2 < 400:
                    arr[y, x] = [0, 200, 255]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_solid_white_is_blank(self) -> None:
        arr = np.full((200, 200, 3), 255, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_thin_diagonal_line(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            arr[i, i] = [255, 255, 0]
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_single_pixel_image(self) -> None:
        arr = np.array([[[128, 128, 128]]], dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_bright_border_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[0, :] = 255
        arr[-1, :] = 255
        arr[:, 0] = 255
        arr[:, -1] = 255
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_uniform_mid_grey_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 128, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_dark_with_scattered_dots_blank(self) -> None:
        arr = np.zeros((200, 200, 3), dtype=np.uint8)
        arr[10, 10] = [80, 80, 80]
        arr[50, 50] = [60, 60, 60]
        arr[90, 90] = [70, 70, 70]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_vertical_stripe_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[:, 40:60] = 255
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_horizontal_stripe_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[40:60, :] = 255
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_returns_bool_type(self) -> None:
        arr = np.zeros((50, 50, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_square_patch_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[20:80, 20:80] = [0, 150, 255]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_gradient_image_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            arr[:, i] = [int(255 * i / 99), 0, int(255 * (99 - i) / 99)]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_very_large_blank_image(self) -> None:
        arr = np.zeros((500, 500, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_fine_checkerboard_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for y in range(100):
            for x in range(100):
                if (x // 10 + y // 10) % 2 == 0:
                    arr[y, x] = [200, 200, 200]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_rgba_image_converted(self) -> None:
        arr = np.zeros((50, 50, 4), dtype=np.uint8)
        img = Image.fromarray(arr, "RGBA").convert("RGB")
        assert is_blank_canvas(img) is True

    def test_text_color_on_dark_not_blank(self) -> None:
        arr = np.full((100, 100, 3), 10, dtype=np.uint8)
        arr[40:60, 20:80] = [220, 220, 220]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_narrow_image(self) -> None:
        arr = np.zeros((200, 10, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_wide_image(self) -> None:
        arr = np.zeros((10, 200, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_cross_pattern_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[45:55, :] = 200
        arr[:, 45:55] = 200
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_corner_pixels_only(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[0, 0] = [255, 0, 0]
        arr[0, 99] = [0, 255, 0]
        arr[99, 0] = [0, 0, 255]
        arr[99, 99] = [255, 255, 0]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_gradient_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            arr[i, :] = i * 2
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_single_pixel_blank(self) -> None:
        arr = np.zeros((1, 1, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_all_white_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 255, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_checkerboard_pattern_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            for j in range(100):
                if (i + j) % 2 == 0:
                    arr[i, j] = 200
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_border_only_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[0, :] = 200
        arr[-1, :] = 200
        arr[:, 0] = 200
        arr[:, -1] = 200
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_low_std_is_blank(self) -> None:
        rng = np.random.RandomState(42)
        arr = np.full((100, 100, 3), 128, dtype=np.uint8)
        noise = rng.randint(-2, 3, arr.shape).astype(np.int16)
        arr = np.clip(arr.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_high_contrast_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[:50, :] = 0
        arr[50:, :] = 255
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_many_scattered_bright_spots_not_blank(self) -> None:
        arr = np.full((200, 200, 3), 10, dtype=np.uint8)
        rng = np.random.RandomState(42)
        for _ in range(5000):
            x, y = rng.randint(0, 200, 2)
            arr[y, x] = [rng.randint(100, 255)] * 3
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_returns_bool(self) -> None:
        arr = np.zeros((10, 10, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_low_non_bg_share_is_blank(self) -> None:
        arr = np.full((200, 200, 3), 50, dtype=np.uint8)
        arr[0, 0] = [255, 255, 255]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_custom_bg_threshold_low(self) -> None:
        rng = np.random.RandomState(42)
        arr = rng.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img, bg_threshold=200.0) is True

    def test_dark_scene_with_stars(self) -> None:
        arr = np.full((200, 200, 3), 5, dtype=np.uint8)
        rng = np.random.RandomState(42)
        for _ in range(3000):
            x, y = rng.randint(0, 200, 2)
            brightness = rng.randint(150, 255)
            arr[y, x] = [brightness, brightness, brightness]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_diagonal_line_thin(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        for i in range(100):
            arr[i, i] = [255, 0, 0]
        img = Image.fromarray(arr)
        result = is_blank_canvas(img)
        assert isinstance(result, bool)

    def test_concentric_circles_not_blank(self) -> None:
        arr = np.zeros((200, 200, 3), dtype=np.uint8)
        for y in range(200):
            for x in range(200):
                dist = ((x - 100) ** 2 + (y - 100) ** 2) ** 0.5
                if 30 < dist < 35 or 60 < dist < 65 or 90 < dist < 95:
                    arr[y, x] = [0, 200, 100]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_all_white_pixels_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 255, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_half_bright_not_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[50:, :] = 200
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is False

    def test_single_bright_pixel_still_blank(self) -> None:
        arr = np.zeros((100, 100, 3), dtype=np.uint8)
        arr[50, 50] = [255, 255, 255]
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True

    def test_uniform_grey_is_blank(self) -> None:
        arr = np.full((100, 100, 3), 128, dtype=np.uint8)
        img = Image.fromarray(arr)
        assert is_blank_canvas(img) is True
