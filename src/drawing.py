from __future__ import annotations

import numpy as np
import pygame

from .heatmap import to_rgb, legend_strip

BG = (245, 246, 244)
INK = (30, 36, 33)
MUTED = (110, 118, 114)
GREEN = (36, 120, 70)
LINE = (60, 66, 63)


def heat_surface(values: np.ndarray, i_max: float, size: tuple) -> pygame.Surface:
    """Converte a matriz de intensidades em uma Surface do tamanho da sala."""
    rgb = to_rgb(values, i_max)
    surf = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))
    return pygame.transform.scale(surf, size)