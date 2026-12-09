"""Estado da simulação: sala, lâmpadas, obstáculos e parâmetros."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field

import numpy as np

from .geometry import make_axes, clamp_point
from .light_source import (LightSource, DEFAULT_INTENSITY, MIN_INTENSITY,
                           MAX_INTENSITY)
from .lighting import total_map, K_DEFAULT, I_MAX_DEFAULT

# (nome, colunas, linhas) para uma sala de 8 x 5 m
GRID_PRESETS = [("baixa", 80, 50), ("média", 160, 100), ("alta", 320, 200)]


@dataclass
class Scene:
    width_m: float = 8.0
    height_m: float = 5.0
    cols: int = 160
    rows: int = 100
    k: float = K_DEFAULT
    i_max: float = I_MAX_DEFAULT
    lamps: list = field(default_factory=list)
    obstacles: list = field(default_factory=list)   # (x, y, w, h)
    _next_id: int = 1

    def add_lamp(self, x: float, y: float,
                 intensity: float = DEFAULT_INTENSITY) -> LightSource:
        x, y = clamp_point(x, y, self.width_m, self.height_m)
        lamp = LightSource(self._next_id, x, y, intensity)
        self._next_id += 1
        self.lamps.append(lamp)
        return lamp

    def remove_lamp(self, lamp_id: int) -> bool:
        before = len(self.lamps)
        self.lamps = [l for l in self.lamps if l.id != lamp_id]
        return len(self.lamps) != before

    def move_lamp(self, lamp_id: int, x: float, y: float) -> None:
        lamp = self.get(lamp_id)
        if lamp is not None:
            lamp.x, lamp.y = clamp_point(x, y, self.width_m, self.height_m)

    def set_intensity(self, lamp_id: int, value: float) -> None:
        lamp = self.get(lamp_id)
        if lamp is not None:
            lamp.intensity = min(max(value, MIN_INTENSITY), MAX_INTENSITY)

    def get(self, lamp_id):
        for l in self.lamps:
            if l.id == lamp_id:
                return l
        return None

    def lamp_at(self, x: float, y: float, radius_m: float):
        """Lâmpada mais próxima de (x, y) dentro do raio, ou None."""
        best, best_d2 = None, radius_m ** 2
        for l in self.lamps:
            d2 = (l.x - x) ** 2 + (l.y - y) ** 2
            if d2 <= best_d2:
                best, best_d2 = l, d2
        return best

    def add_obstacle(self, x0, y0, x1, y1) -> tuple:
        x, y = min(x0, x1), min(y0, y1)
        w, h = abs(x1 - x0), abs(y1 - y0)
        rect = (x, y, w, h)
        if w > 0.05 and h > 0.05:
            self.obstacles.append(rect)
        return rect

    def obstacle_at(self, x, y):
        for i in range(len(self.obstacles) - 1, -1, -1):
            rx, ry, rw, rh = self.obstacles[i]
            if rx <= x <= rx + rw and ry <= y <= ry + rh:
                return i
        return None

    def set_grid(self, cols: int, rows: int) -> None:
        self.cols, self.rows = int(cols), int(rows)

    @property
    def points(self) -> int:
        return self.cols * self.rows

    def axes(self):
        return make_axes(self.width_m, self.height_m, self.cols, self.rows)

    def compute(self) -> np.ndarray:
        xs, ys = self.axes()
        return total_map(xs, ys, self.lamps, self.k, self.i_max, self.obstacles)

    def clear(self) -> None:
        self.lamps.clear()
        self.obstacles.clear()

    def to_dict(self) -> dict:
        return {
            "width_m": self.width_m, "height_m": self.height_m,
            "cols": self.cols, "rows": self.rows, "k": self.k,
            "i_max": self.i_max,
            "lamps": [l.to_dict() for l in self.lamps],
            "obstacles": [list(o) for o in self.obstacles],
        }

    @staticmethod
    def from_dict(d: dict) -> "Scene":
        s = Scene(d["width_m"], d["height_m"], d["cols"], d["rows"],
                  d["k"], d["i_max"])
        s.lamps = [LightSource.from_dict(x) for x in d.get("lamps", [])]
        s.obstacles = [tuple(o) for o in d.get("obstacles", [])]
        s._next_id = max([l.id for l in s.lamps], default=0) + 1
        return s

    def save_json(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_json(path: str) -> "Scene":
        with open(path, encoding="utf-8") as f:
            return Scene.from_dict(json.load(f))

    def export_csv(self, path: str, values: np.ndarray | None = None) -> None:
        if values is None:
            values = self.compute()
        xs, ys = self.axes()
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["x_m", "y_m", "intensidade_relativa"])
            for j, y in enumerate(ys):
                for i, x in enumerate(xs):
                    w.writerow([f"{x:.4f}", f"{y:.4f}", f"{values[j, i]:.4f}"])


def default_scene() -> Scene:
    """Cenário inicial: sala 8 x 5 m com duas lâmpadas."""
    s = Scene()
    s.add_lamp(2.5, 2.5)
    s.add_lamp(5.5, 2.5)
    return s
