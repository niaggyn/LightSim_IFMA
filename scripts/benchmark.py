"""Mede tempo de cálculo e de conversão em cor: python scripts/benchmark.py

Grava docs/results.csv e docs/ambiente.txt. As posições das lâmpadas usam
semente fixa (42). O tempo de desenho do Pygame não entra aqui.
"""
import csv
import os
import platform
import statistics
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.geometry import make_axes
from src.heatmap import to_rgb
from src.light_source import LightSource
from src.lighting import total_map, total_map_python, I_MAX_DEFAULT

W, H = 8.0, 5.0
GRIDS = [(80, 50), (160, 100), (320, 200), (640, 400)]
LAMPS = [1, 2, 4, 8, 16]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")


def make_lamps(n):
    rng = np.random.default_rng(42)
    pts = rng.uniform([0.3, 0.3], [W - 0.3, H - 0.3], size=(16, 2))
    return [LightSource(i + 1, float(x), float(y), 100.0) for i, (x, y) in enumerate(pts[:n])]


def time_ms(fn, reps):
    fn()  # aquecimento
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t0) * 1000)
    return statistics.median(ts), min(ts), max(ts)


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for cols, rws in GRIDS:
        xs, ys = make_axes(W, H, cols, rws)
        reps = 40 if cols <= 160 else 20
        for n in LAMPS:
            lamps = make_lamps(n)
            calc = time_ms(lambda: total_map(xs, ys, lamps), reps)
            vals = total_map(xs, ys, lamps)
            col = time_ms(lambda: to_rgb(vals, I_MAX_DEFAULT), reps)
            rows.append(["numpy", cols, rws, cols * rws, n, 0, reps,
                         round(calc[0], 3), round(calc[1], 3), round(calc[2], 3),
                         round(col[0], 3)])
            print(f"numpy {cols}x{rws} L={n:2d}  calc {calc[0]:8.3f} ms  cor {col[0]:8.3f} ms")
    # referência com laços puros (só malhas pequenas)
    for cols, rws in GRIDS[:2]:
        xs, ys = make_axes(W, H, cols, rws)
        for n in (1, 4):
            lamps = make_lamps(n)
            calc = time_ms(lambda: total_map_python(xs, ys, lamps), 5)
            rows.append(["python", cols, rws, cols * rws, n, 0, 5,
                         round(calc[0], 3), round(calc[1], 3), round(calc[2], 3), ""])
            print(f"python {cols}x{rws} L={n}  calc {calc[0]:9.3f} ms")
    # custo dos obstáculos (malha média, 4 lâmpadas)
    xs, ys = make_axes(W, H, 160, 100)
    lamps = make_lamps(4)
    boxes = [(3.0, 1.0, 0.6, 3.0), (5.5, 0.5, 1.5, 0.8), (1.0, 3.5, 1.2, 1.0)]
    for nb in (0, 1, 2, 3):
        calc = time_ms(lambda: total_map(xs, ys, lamps, obstacles=boxes[:nb]), 40)
        rows.append(["numpy", 160, 100, 16000, 4, nb, 40,
                     round(calc[0], 3), round(calc[1], 3), round(calc[2], 3), ""])
        print(f"obstáculos={nb}  calc {calc[0]:8.3f} ms")

    with open(os.path.join(OUT, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metodo", "colunas", "linhas", "pontos", "lampadas", "obstaculos",
                    "repeticoes", "calculo_mediana_ms", "calculo_min_ms",
                    "calculo_max_ms", "conversao_cor_mediana_ms"])
        w.writerows(rows)
    with open(os.path.join(OUT, "ambiente.txt"), "w", encoding="utf-8") as f:
        f.write(f"Sistema: {platform.platform()}\n")
        f.write(f"Processador: {platform.processor() or platform.machine()}\n")
        f.write(f"Núcleos visíveis: {os.cpu_count()}\n")
        f.write(f"Python: {platform.python_version()}\n")
        f.write(f"NumPy: {np.__version__}\n")
    print(open(os.path.join(OUT, "ambiente.txt"), encoding="utf-8").read())


if __name__ == "__main__":
    main()