import os
import tempfile
import unittest

import numpy as np

from src.heatmap import normalize, to_rgb, legend_strip, COLORS
from src.scene import Scene, default_scene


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


class TestScene(unittest.TestCase):
    def test_add_remove_move(self):
        s = Scene()
        a = s.add_lamp(1, 1)
        b = s.add_lamp(2, 2)
        self.assertEqual(len(s.lamps), 2)
        s.move_lamp(a.id, 100, -5)           # fora da sala: vai para a borda
        self.assertEqual((a.x, a.y), (8.0, 0.0))
        self.assertTrue(s.remove_lamp(b.id))
        self.assertFalse(s.remove_lamp(b.id))
        self.assertEqual(len(s.lamps), 1)

    def test_intensity_limits(self):
        s = Scene()
        a = s.add_lamp(1, 1)
        s.set_intensity(a.id, 9999)
        self.assertEqual(a.intensity, 200.0)
        s.set_intensity(a.id, -3)
        self.assertEqual(a.intensity, 10.0)

    def test_lamp_at(self):
        s = Scene()
        a = s.add_lamp(2, 2)
        self.assertIs(s.lamp_at(2.1, 2.1, 0.25), a)
        self.assertIsNone(s.lamp_at(5, 5, 0.25))

    def test_json_roundtrip(self):
        s = default_scene()
        s.add_obstacle(1, 1, 2, 2)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            s.save_json(p)
            t = Scene.load_json(p)
        self.assertEqual(s.to_dict(), t.to_dict())
        np.testing.assert_allclose(s.compute(), t.compute())

    def test_csv_export_size(self):
        s = default_scene()
        s.set_grid(10, 6)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "o.csv")
            s.export_csv(p)
            with open(p, encoding="utf-8") as f:
                n = sum(1 for _ in f)
        self.assertEqual(n, 1 + 60)

    def test_empty_scene_computes(self):
        s = Scene()
        self.assertEqual(float(s.compute().max()), 0.0)


if __name__ == "__main__":
    unittest.main()
