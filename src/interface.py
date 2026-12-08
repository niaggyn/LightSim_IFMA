"""Eventos, botões e painel de métricas."""
from __future__ import annotations

import os
import time

import numpy as np
import pygame

from . import drawing
from .scene import Scene, default_scene, GRID_PRESETS
from .light_source import DEFAULT_INTENSITY

WIN_W, WIN_H = 1100, 640
ROOM = pygame.Rect(20, 20, 800, 500)
PICK_RADIUS_M = 0.25


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("LightSim - distribuição de iluminação 2D")
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        self.clock = pygame.time.Clock()
        names = "dejavusans,arial,freesans"
        self.font = pygame.font.SysFont(names, 15)
        self.small = pygame.font.SysFont(names, 13)
        self.scene = default_scene()
        self.ppm = ROOM.w / self.scene.width_m
        self.selected = None
        self.dragging = False
        self.mode = None              # None | "add" | "obstacle"
        self.obs_start = None
        self.obs_now = None
        self.paused = False
        self.dirty = True
        self.heat = None
        self.grid_idx = 1
        self.scene.set_grid(*GRID_PRESETS[self.grid_idx][1:])
        self.slots = {}
        self.t_calc = self.t_color = self.t_draw = 0.0
        self.message = ""
        self.message_until = 0.0

    def say(self, text, secs=2.5):
        self.message, self.message_until = text, time.time() + secs

    def to_m(self, pos):
        return (pos[0] - ROOM.x) / self.ppm, (pos[1] - ROOM.y) / self.ppm

    def handle(self, ev):
        if ev.type == pygame.QUIT:
            return False
        return True

    def draw(self):
        t0 = time.perf_counter()
        self.screen.fill(drawing.BG)
        if self.heat is None:
            self.heat = pygame.Surface(ROOM.size)
        preview = None
        drawing.draw_room(self.screen, ROOM, self.heat, self.scene,
                          self.selected, self.ppm, preview)
        pygame.display.flip()
        self.t_draw = (time.perf_counter() - t0) * 1000

    def run(self):
        running = True
        while running:
            for ev in pygame.event.get():
                running = self.handle(ev) and running
            self.draw()
            self.clock.tick(60)
        pygame.quit()