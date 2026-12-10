"""Normalização e paleta de cores (azul -> vermelho)."""
from __future__ import annotations

import numpy as np

STOPS = np.array([0.00, 0.25, 0.50, 0.75, 1.00])
COLORS = np.array([
    [ 33,  64, 154],
    [ 30, 150, 190],
    [ 70, 175,  80],
    [245, 215,  50],
    [205,  40,  35],
], dtype=float)


def normalize(values: np.ndarray, i_max: float) -> np.ndarray:
    if i_max <= 0:
        raise ValueError("i_max deve ser positivo")
    return np.clip(np.asarray(values, dtype=float) / i_max, 0.0, 1.0)


def to_rgb(values: np.ndarray, i_max: float) -> np.ndarray:
    t = normalize(values, i_max)
    chans = [np.interp(t, STOPS, COLORS[:, c]) for c in range(3)]
    return np.stack(chans, axis=-1).astype(np.uint8)


def legend_strip(height: int, width: int = 1) -> np.ndarray:
    """Faixa vertical da legenda, com o máximo no topo."""
    t = np.linspace(1.0, 0.0, height)
    col = to_rgb(t, 1.0)
    return np.repeat(col[:, None, :], width, axis=1)
