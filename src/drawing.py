"""Desenho da sala, do mapa de calor, da legenda e do painel (Pygame)."""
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


def draw_room(screen, rect, heat, scene, selected_id, ppm, preview=None):
    screen.blit(heat, rect.topleft)
    for (ox, oy, ow, oh) in scene.obstacles:
        r = pygame.Rect(rect.x + ox * ppm, rect.y + oy * ppm, ow * ppm, oh * ppm)
        pygame.draw.rect(screen, (70, 70, 70), r)
        pygame.draw.rect(screen, (20, 20, 20), r, 2)
    if preview is not None:
        pygame.draw.rect(screen, (255, 255, 255), preview, 2)
    for lamp in scene.lamps:
        c = (int(rect.x + lamp.x * ppm), int(rect.y + lamp.y * ppm))
        pygame.draw.circle(screen, (255, 255, 255), c, 9)
        pygame.draw.circle(screen, INK, c, 9, 2)
        if lamp.id == selected_id:
            pygame.draw.circle(screen, (255, 255, 255), c, 15, 2)
    pygame.draw.rect(screen, LINE, rect, 2)


def draw_legend(screen, x, y, h, i_max, font):
    strip = pygame.surfarray.make_surface(
        legend_strip(h, 18).swapaxes(0, 1))
    screen.blit(strip, (x, y))
    pygame.draw.rect(screen, LINE, (x, y, 18, h), 1)
    for frac, label in ((0.0, f"{i_max:.0f}"), (0.5, f"{i_max / 2:.0f}"),
                        (1.0, "0")):
        ty = y + frac * (h - 1)
        screen.blit(font.render(label, True, INK), (x + 24, ty - 8))
    screen.blit(font.render("intensidade relativa", True, MUTED), (x - 2, y - 22))


def draw_text_lines(screen, lines, x, y, font, color=INK, gap=4):
    for line in lines:
        surf = font.render(line, True, color)
        screen.blit(surf, (x, y))
        y += surf.get_height() + gap
    return y


class Button:
    def __init__(self, rect, label, action):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.active = False

    def draw(self, screen, font):
        fill = (210, 232, 218) if self.active else (255, 255, 255)
        pygame.draw.rect(screen, fill, self.rect, border_radius=5)
        pygame.draw.rect(screen, GREEN if self.active else LINE, self.rect, 2,
                         border_radius=5)
        t = font.render(self.label, True, INK)
        screen.blit(t, t.get_rect(center=self.rect.center))

    def hit(self, pos):
        return self.rect.collidepoint(pos)
