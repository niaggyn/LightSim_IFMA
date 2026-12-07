"""Iluminação estimada (modelo didático, valores relativos).

    I(x, y) = P / (1 + k * d^2)

d é a distância (m) ao ponto, P a intensidade da lâmpada e k a queda com a
distância. As lâmpadas são somadas e o total é limitado a [0, i_max].
"""
from __future__ import annotations

from typing import Iterable, Sequence

import numpy as np

from .geometry import segments_hit_rect, point_in_rect
from .light_source import LightSource

K_DEFAULT = 1.0        # 1/m^2
I_MAX_DEFAULT = 150.0  # teto da escala de cores (unidades relativas)


def attenuation(d2, intensity: float, k: float = K_DEFAULT):
    """Contribuição de uma lâmpada a uma distância ao quadrado d2 (escalar ou array)."""
    if k < 0:
        raise ValueError("k deve ser >= 0")
    return intensity / (1.0 + k * np.asarray(d2, dtype=float))


def single_source_map(xs: np.ndarray, ys: np.ndarray, lamp: LightSource,
                      k: float = K_DEFAULT) -> np.ndarray:
    """Mapa (rows x cols) de uma lâmpada."""
    # dx2 só nas colunas e dy2 só nas linhas; o broadcasting monta a matriz
    dx2 = (xs - lamp.x) ** 2
    dy2 = (ys - lamp.y) ** 2
    d2 = dy2[:, None] + dx2[None, :]
    return attenuation(d2, lamp.intensity, k)
