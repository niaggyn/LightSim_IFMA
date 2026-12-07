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
BLOCK_FACTOR = 0.15    # fração da luz que atravessa um obstáculo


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


def total_map(xs: np.ndarray, ys: np.ndarray, lamps: Iterable[LightSource],
              k: float = K_DEFAULT, i_max: float | None = I_MAX_DEFAULT,
              obstacles: Sequence[tuple] = ()) -> np.ndarray:
    """Soma das lâmpadas. Sem lâmpadas devolve zeros; i_max=None não limita."""
    rows, cols = len(ys), len(xs)
    total = np.zeros((rows, cols), dtype=float)
    px = py = None
    for lamp in lamps:
        contrib = single_source_map(xs, ys, lamp, k)
        for rect in obstacles:
            if point_in_rect(lamp.x, lamp.y, rect):
                continue  # lâmpada dentro do móvel: não se bloqueia sozinha
            if px is None:
                px, py = np.broadcast_arrays(xs[None, :], ys[:, None])
            blocked = segments_hit_rect(lamp.x, lamp.y, px, py, rect)
            contrib = np.where(blocked, contrib * BLOCK_FACTOR, contrib)
        total += contrib
    if i_max is not None:
        np.clip(total, 0.0, i_max, out=total)
    return total


def total_map_python(xs, ys, lamps, k: float = K_DEFAULT,
                     i_max: float | None = I_MAX_DEFAULT):
    """Versão com laços puros, só para testes e benchmark. Devolve lista de listas."""
    lamps = list(lamps)
    out = []
    for y in ys:
        row = []
        for x in xs:
            s = 0.0
            for lamp in lamps:
                dx = x - lamp.x
                dy = y - lamp.y
                s += lamp.intensity / (1.0 + k * (dx * dx + dy * dy))
            if i_max is not None:
                s = min(max(s, 0.0), i_max)
            row.append(s)
        out.append(row)
    return out
