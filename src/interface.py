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
        self.mode = None  # None | "add" | "obstacle"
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
        self.buttons = self._make_buttons()

    # ---- botões ---------------------------------------------------------
    def _make_buttons(self):
        x, w, h = 850, 230, 30
        specs = [
            ("Adicionar lâmpada (A)", self.start_add),
            ("Remover selecionada (Del)", self.remove_selected),
            ("Intensidade  −", lambda: self.change_intensity(-10)),
            ("Intensidade  +", lambda: self.change_intensity(+10)),
            ("Obstáculo (O)", self.start_obstacle),
            ("Malha: trocar (G)", self.cycle_grid),
            ("Pausar / retomar (Espaço)", self.toggle_pause),
            ("Limpar (C)", self.clear),
            ("Reiniciar (R)", self.reset),
            ("Exportar PNG + CSV (E)", self.export),
        ]
        out = []
        for i, (label, fn) in enumerate(specs):
            out.append(drawing.Button((x, 20 + i * (h + 6), w, h), label, fn))
        return out

    # ---- ações ----------------------------------------------------------
    def say(self, text, secs=2.5):
        self.message, self.message_until = text, time.time() + secs

    def start_add(self):
        self.mode = "add"
        self.say("Clique na sala para posicionar a lâmpada")

    def start_obstacle(self):
        self.mode = "obstacle"
        self.say("Arraste na sala para desenhar o obstáculo")

    def remove_selected(self):
        if self.selected is not None and self.scene.remove_lamp(self.selected):
            self.selected = None
            self.dirty = True

    def change_intensity(self, delta):
        lamp = self.scene.get(self.selected)
        if lamp is not None:
            self.scene.set_intensity(lamp.id, lamp.intensity + delta)
            self.dirty = True

    def cycle_grid(self):
        self.grid_idx = (self.grid_idx + 1) % len(GRID_PRESETS)
        _, c, r = GRID_PRESETS[self.grid_idx]
        self.scene.set_grid(c, r)
        self.dirty = True

    def toggle_pause(self):
        self.paused = not self.paused
        if not self.paused:
            self.dirty = True

    def clear(self):
        self.scene.clear()
        self.selected = None
        self.dirty = True

    def reset(self):
        grid = self.scene.cols, self.scene.rows
        self.scene = default_scene()
        self.scene.set_grid(*grid)
        self.selected = None
        self.dirty = True

    def save_slot(self, n):
        self.slots[n] = self.scene.to_dict()
        os.makedirs("exports", exist_ok=True)
        self.scene.save_json(os.path.join("exports", f"cenario_{n}.json"))
        self.say(f"Cenário {n} salvo")

    def load_slot(self, n):
        if n in self.slots:
            self.scene = Scene.from_dict(self.slots[n])
            self.selected = None
            self.dirty = True
            self.say(f"Cenário {n} carregado")
        else:
            self.say(f"Cenário {n} está vazio")

    def export(self):
        os.makedirs("exports", exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        base = os.path.join("exports", f"lightsim_{stamp}")
        if self.heat is not None:
            pygame.image.save(self.heat, base + ".png")
        self.scene.export_csv(base + ".csv")
        self.say("Exportado em exports/")

    # ---- conversão de coordenadas ---------------------------------------
    def to_m(self, pos):
        return (pos[0] - ROOM.x) / self.ppm, (pos[1] - ROOM.y) / self.ppm

    # ---- eventos --------------------------------------------------------
    def handle(self, ev):
        if ev.type == pygame.QUIT:
            return False
        if ev.type == pygame.KEYDOWN:
            self.on_key(ev)
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            self.on_down(ev)
        elif ev.type == pygame.MOUSEMOTION:
            self.on_motion(ev)
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            self.on_up(ev)
        elif ev.type == pygame.MOUSEWHEEL:
            self.change_intensity(5 * ev.y)
        return True

    def on_key(self, ev):
        k = ev.key
        if k in (pygame.K_DELETE, pygame.K_BACKSPACE):
            self.remove_selected()
        elif k == pygame.K_a:
            self.start_add()
        elif k == pygame.K_o:
            self.start_obstacle()
        elif k == pygame.K_SPACE:
            self.toggle_pause()
        elif k == pygame.K_c:
            self.clear()
        elif k == pygame.K_r:
            self.reset()
        elif k == pygame.K_g:
            self.cycle_grid()
        elif k == pygame.K_e:
            self.export()
        elif k == pygame.K_ESCAPE:
            self.mode = None
            self.obs_start = None
        elif k in (pygame.K_F1, pygame.K_F2, pygame.K_F3):
            self.save_slot(k - pygame.K_F1 + 1)
        elif k in (pygame.K_1, pygame.K_2, pygame.K_3):
            self.load_slot(k - pygame.K_1 + 1)

    def on_down(self, ev):
        if ev.button == 1:
            for b in self.buttons:
                if b.hit(ev.pos):
                    b.action()
                    return
        if not ROOM.collidepoint(ev.pos):
            return
        mx, my = self.to_m(ev.pos)
        if ev.button == 1:
            if self.mode == "add":
                self.selected = self.scene.add_lamp(mx, my).id
                self.mode = None
                self.dirty = True
            elif self.mode == "obstacle":
                self.obs_start = (mx, my)
                self.obs_now = (mx, my)
            else:
                lamp = self.scene.lamp_at(mx, my, PICK_RADIUS_M)
                self.selected = lamp.id if lamp else None
                self.dragging = lamp is not None
        elif ev.button == 3:
            lamp = self.scene.lamp_at(mx, my, PICK_RADIUS_M)
            if lamp:
                self.scene.remove_lamp(lamp.id)
                if self.selected == lamp.id:
                    self.selected = None
                self.dirty = True
            else:
                i = self.scene.obstacle_at(mx, my)
                if i is not None:
                    self.scene.obstacles.pop(i)
                    self.dirty = True

    def on_motion(self, ev):
        mx, my = self.to_m(ev.pos)
        if self.dragging and self.selected is not None:
            self.scene.move_lamp(self.selected, mx, my)
            self.dirty = True
        elif self.obs_start is not None:
            self.obs_now = (mx, my)

    def on_up(self, ev):
        self.dragging = False
        if self.obs_start is not None:
            mx, my = self.to_m(ev.pos)
            sx, sy = self.obs_start
            self.scene.add_obstacle(sx, sy, mx, my)
            self.obs_start = self.obs_now = None
            self.mode = None
            self.dirty = True

    # ---- atualização e desenho -----------------------------------------
    def update(self):
        if not (self.dirty and not self.paused):
            return
        t0 = time.perf_counter()
        values = self.scene.compute()
        t1 = time.perf_counter()
        self.heat = drawing.heat_surface(values, self.scene.i_max, ROOM.size)
        t2 = time.perf_counter()
        self.t_calc = (t1 - t0) * 1000
        self.t_color = (t2 - t1) * 1000
        self.dirty = False

    def draw(self):
        t0 = time.perf_counter()
        self.screen.fill(drawing.BG)
        if self.heat is None:
            self.heat = pygame.Surface(ROOM.size)
        preview = None
        if self.obs_start is not None and self.obs_now is not None:
            a = (
                ROOM.x + self.obs_start[0] * self.ppm,
                ROOM.y + self.obs_start[1] * self.ppm,
            )
            b = (
                ROOM.x + self.obs_now[0] * self.ppm,
                ROOM.y + self.obs_now[1] * self.ppm,
            )
            preview = pygame.Rect(
                min(a[0], b[0]), min(a[1], b[1]), abs(a[0] - b[0]), abs(a[1] - b[1])
            )
        drawing.draw_room(
            self.screen, ROOM, self.heat, self.scene, self.selected, self.ppm, preview
        )
        for b in self.buttons:
            b.active = (
                (b.label.startswith("Adicionar") and self.mode == "add")
                or (b.label.startswith("Obstáculo") and self.mode == "obstacle")
                or (b.label.startswith("Pausar") and self.paused)
            )
            b.draw(self.screen, self.font)
        # legenda sob a sala
        drawing.draw_legend(self.screen, 870, 400, 150, self.scene.i_max, self.small)
        # painel de status
        name = GRID_PRESETS[self.grid_idx][0]
        sel = self.scene.get(self.selected)
        lines = [
            f"Lâmpadas: {len(self.scene.lamps)}",
            f"Malha {name}: {self.scene.cols}x{self.scene.rows} = {self.scene.points} pontos",
            f"Cálculo: {self.t_calc:.2f} ms   Cor: {self.t_color:.2f} ms",
            f"Desenho: {self.t_draw:.2f} ms   FPS: {self.clock.get_fps():.0f}",
            (
                "Selecionada: "
                + (f"#{sel.id}  I = {sel.intensity:.0f}" if sel else "nenhuma")
            ),
            ("ATUALIZAÇÃO PAUSADA" if self.paused else "Atualização ativa"),
        ]
        drawing.draw_text_lines(self.screen, lines, 20, 535, self.small)
        if time.time() < self.message_until:
            drawing.draw_text_lines(
                self.screen, [self.message], 500, 535, self.font, drawing.GREEN
            )
        pygame.display.flip()
        self.t_draw = (time.perf_counter() - t0) * 1000

    def run(self):
        running = True
        while running:
            for ev in pygame.event.get():
                running = self.handle(ev) and running
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.quit()
