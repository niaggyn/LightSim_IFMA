import unittest

import numpy as np

from src.geometry import make_axes, clamp_point, segments_hit_rect
from src.light_source import LightSource
from src.lighting import (attenuation, single_source_map, total_map,
                          total_map_python, BLOCK_FACTOR)


class TestAttenuation(unittest.TestCase):
    def test_no_distance_gives_full_intensity(self):
        self.assertAlmostEqual(float(attenuation(0.0, 100.0, 1.0)), 100.0)

    def test_decreases_with_distance(self):
        near = attenuation(1.0, 100.0, 1.0)
        far = attenuation(9.0, 100.0, 1.0)
        self.assertGreater(near, far)

    def test_known_value(self):
        # P=100, k=1, d=2 -> d2=4 -> 100/5 = 20
        self.assertAlmostEqual(float(attenuation(4.0, 100.0, 1.0)), 20.0)

    def test_negative_k_rejected(self):
        with self.assertRaises(ValueError):
            attenuation(1.0, 100.0, -1.0)


class TestTotalMap(unittest.TestCase):
    def setUp(self):
        self.xs, self.ys = make_axes(8.0, 5.0, 80, 50)

    def test_zero_lamps(self):
        m = total_map(self.xs, self.ys, [])
        self.assertEqual(m.shape, (50, 80))
        self.assertEqual(float(m.max()), 0.0)

    def test_one_lamp_peak_near_source(self):
        lamp = LightSource(1, 4.0, 2.5, 100.0)
        m = total_map(self.xs, self.ys, [lamp], i_max=None)
        j, i = np.unravel_index(np.argmax(m), m.shape)
        self.assertLess(abs(self.xs[i] - 4.0), 0.1)
        self.assertLess(abs(self.ys[j] - 2.5), 0.1)
        self.assertGreater(m[j, i], m[0, 0])

    def test_two_lamps_add_up(self):
        a = LightSource(1, 2.0, 2.0, 80.0)
        b = LightSource(2, 6.0, 3.0, 60.0)
        both = total_map(self.xs, self.ys, [a, b], i_max=None)
        sep = (total_map(self.xs, self.ys, [a], i_max=None)
               + total_map(self.xs, self.ys, [b], i_max=None))
        np.testing.assert_allclose(both, sep)

    def test_intensity_scales_linearly(self):
        a = LightSource(1, 3.0, 2.0, 50.0)
        b = LightSource(1, 3.0, 2.0, 100.0)
        ma = total_map(self.xs, self.ys, [a], i_max=None)
        mb = total_map(self.xs, self.ys, [b], i_max=None)
        np.testing.assert_allclose(mb, 2 * ma)

    def test_moving_lamp_moves_peak(self):
        lamp = LightSource(1, 1.0, 1.0, 100.0)
        m1 = total_map(self.xs, self.ys, [lamp], i_max=None)
        lamp.x, lamp.y = 7.0, 4.0
        m2 = total_map(self.xs, self.ys, [lamp], i_max=None)
        self.assertGreater(m1[5, 10], m1[45, 70])
        self.assertGreater(m2[45, 70], m2[5, 10])

    def test_clipping(self):
        lamps = [LightSource(i, 4.0, 2.5, 200.0) for i in range(5)]
        m = total_map(self.xs, self.ys, lamps, i_max=150.0)
        self.assertLessEqual(float(m.max()), 150.0)
        self.assertGreaterEqual(float(m.min()), 0.0)

    def test_lamp_on_border_and_corner(self):
        for x, y in [(0, 0), (8.0, 5.0), (0, 5.0), (4.0, 0)]:
            lamp = LightSource(1, x, y, 100.0)
            m = total_map(self.xs, self.ys, [lamp])
            self.assertTrue(np.isfinite(m).all())

    def test_matches_python_reference(self):
        xs, ys = make_axes(8.0, 5.0, 20, 12)
        lamps = [LightSource(1, 1.5, 1.0, 90.0), LightSource(2, 6.0, 4.0, 120.0)]
        a = total_map(xs, ys, lamps)
        b = np.array(total_map_python(xs, ys, lamps))
        np.testing.assert_allclose(a, b, rtol=1e-9)


class TestObstacles(unittest.TestCase):
    def test_wall_reduces_light_behind(self):
        xs, ys = make_axes(8.0, 5.0, 80, 50)
        lamp = LightSource(1, 1.0, 2.5, 100.0)
        wall = (3.0, 0.0, 0.2, 5.0)
        free = total_map(xs, ys, [lamp], i_max=None)
        blocked = total_map(xs, ys, [lamp], i_max=None, obstacles=[wall])
        i_front = np.argmin(abs(xs - 2.0))
        i_back = np.argmin(abs(xs - 5.0))
        self.assertAlmostEqual(blocked[25, i_front], free[25, i_front])
        self.assertAlmostEqual(blocked[25, i_back], free[25, i_back] * BLOCK_FACTOR)

    def test_lamp_inside_obstacle_not_blocked(self):
        xs, ys = make_axes(8.0, 5.0, 40, 25)
        lamp = LightSource(1, 4.0, 2.5, 100.0)
        box = (3.5, 2.0, 1.0, 1.0)
        a = total_map(xs, ys, [lamp], i_max=None)
        b = total_map(xs, ys, [lamp], i_max=None, obstacles=[box])
        np.testing.assert_allclose(a, b)

    def test_segment_rect_simple(self):
        px = np.array([[5.0, 2.0]])
        py = np.array([[1.0, 1.0]])
        hit = segments_hit_rect(0.0, 1.0, px, py, (3.0, 0.0, 1.0, 2.0))
        self.assertTrue(bool(hit[0, 0]))
        self.assertFalse(bool(hit[0, 1]))


class TestGeometry(unittest.TestCase):
    def test_axes_inside_room(self):
        xs, ys = make_axes(8.0, 5.0, 10, 5)
        self.assertTrue((xs > 0).all() and (xs < 8.0).all())
        self.assertEqual(len(xs), 10)
        self.assertEqual(len(ys), 5)

    def test_bad_grid(self):
        with self.assertRaises(ValueError):
            make_axes(8.0, 5.0, 0, 5)

    def test_clamp(self):
        self.assertEqual(clamp_point(-1, 9, 8.0, 5.0), (0.0, 5.0))


if __name__ == "__main__":
    unittest.main()
