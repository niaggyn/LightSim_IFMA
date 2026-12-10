"""Malha de amostragem, distância e interseção segmento-retângulo."""
from __future__ import annotations

import numpy as np


def make_axes(width_m: float, height_m: float, cols: int, rows: int):
    """Centros das células da malha, em metros: (xs, ys)."""
    if cols < 1 or rows < 1:
        raise ValueError("a malha precisa de pelo menos 1 coluna e 1 linha")
    # centro da célula, para nenhum ponto cair em cima da parede
    xs = (np.arange(cols) + 0.5) * (width_m / cols)
    ys = (np.arange(rows) + 0.5) * (height_m / rows)
    return xs, ys


def dist_sq(x: float, y: float, xl: float, yl: float) -> float:
    dx = x - xl
    dy = y - yl
    return dx * dx + dy * dy


def clamp_point(x: float, y: float, width_m: float, height_m: float):
    return min(max(x, 0.0), width_m), min(max(y, 0.0), height_m)


def point_in_rect(x: float, y: float, rect) -> bool:
    """rect = (x, y, w, h), com (x, y) no canto superior esquerdo."""
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def segments_hit_rect(xl: float, yl: float, px: np.ndarray, py: np.ndarray, rect):
    """True onde o segmento lâmpada->ponto cruza o retângulo (slabs,
    Liang-Barsky vetorizado). px e py precisam ter o mesmo shape."""
    rx, ry, rw, rh = rect
    dx = px - xl
    dy = py - yl
    eps = 1e-12
    dx = np.where(np.abs(dx) < eps, eps, dx)
    dy = np.where(np.abs(dy) < eps, eps, dy)
    t1x = (rx - xl) / dx
    t2x = (rx + rw - xl) / dx
    t1y = (ry - yl) / dy
    t2y = (ry + rh - yl) / dy
    tmin = np.maximum(np.minimum(t1x, t2x), np.minimum(t1y, t2y))
    tmax = np.minimum(np.maximum(t1x, t2x), np.maximum(t1y, t2y))
    return (tmax >= np.maximum(tmin, 0.0)) & (tmin <= 1.0)
