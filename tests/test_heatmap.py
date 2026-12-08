import unittest

import numpy as np

from src.heatmap import normalize, to_rgb, legend_strip, COLORS


class TestHeatmap(unittest.TestCase):
    def test_normalize_clips(self):
        v = normalize(np.array([-5.0, 0.0, 75.0, 150.0, 400.0]), 150.0)
        np.testing.assert_allclose(v, [0, 0, 0.5, 1, 1])

    def test_bad_range(self):
        with self.assertRaises(ValueError):
            normalize(np.array([1.0]), 0.0)

    def test_extremes_are_blue_and_red(self):
        rgb = to_rgb(np.array([[0.0, 150.0]]), 150.0)
        self.assertEqual(rgb.shape, (1, 2, 3))
        self.assertEqual(rgb.dtype, np.uint8)
        np.testing.assert_array_equal(rgb[0, 0], COLORS[0].astype(np.uint8))
        np.testing.assert_array_equal(rgb[0, 1], COLORS[-1].astype(np.uint8))

    def test_out_of_range_still_valid_colors(self):
        rgb = to_rgb(np.array([[-1e6, 1e6]]), 150.0)
        self.assertTrue(((rgb >= 0) & (rgb <= 255)).all())

    def test_legend_shape_and_order(self):
        s = legend_strip(50, 4)
        self.assertEqual(s.shape, (50, 4, 3))
        np.testing.assert_array_equal(s[0, 0], COLORS[-1].astype(np.uint8))
        np.testing.assert_array_equal(s[-1, 0], COLORS[0].astype(np.uint8))


if __name__ == "__main__":
    unittest.main()