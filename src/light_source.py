"""Dados de uma lâmpada."""
from __future__ import annotations

from dataclasses import dataclass, asdict

DEFAULT_INTENSITY = 100.0
MIN_INTENSITY = 10.0
MAX_INTENSITY = 200.0


@dataclass
class LightSource:
    id: int
    x: float          # metros
    y: float          # metros
    intensity: float = DEFAULT_INTENSITY

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "LightSource":
        return LightSource(int(d["id"]), float(d["x"]), float(d["y"]),
                           float(d.get("intensity", DEFAULT_INTENSITY)))
