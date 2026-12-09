"""Gera as figuras do artigo e dos slides em docs/images, usando
src.lighting e src.heatmap (sem captura de tela do Pygame)."""
import csv
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.geometry import make_axes
from src.heatmap import to_rgb, legend_strip
from src.light_source import LightSource
from src.lighting import total_map, I_MAX_DEFAULT

OUT = os.path.join(ROOT, "docs", "images")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
                     "font.size": 7, "axes.linewidth": 0.6})
W, H = 8.0, 5.0
GREEN = "#2f9a4f"


def render(ax, lamps, cols, rows, obstacles=(), title=None, interp="nearest"):
    xs, ys = make_axes(W, H, cols, rows)
    vals = total_map(xs, ys, lamps, obstacles=list(obstacles))
    ax.imshow(to_rgb(vals, I_MAX_DEFAULT), extent=(0, W, H, 0), interpolation=interp, aspect="equal")
    for (x, y, w, h) in obstacles:
        ax.add_patch(Rectangle((x, y), w, h, fc="#444", ec="k", lw=0.6))
    for l in lamps:
        ax.plot(l.x, l.y, "o", ms=4, mfc="white", mec="black", mew=0.7)
    ax.set_xticks([0, 2, 4, 6, 8]); ax.set_yticks([0, 2.5, 5])
    ax.tick_params(length=2, pad=1)
    if title:
        ax.set_title(title, fontsize=7, pad=2)


def colorbar(fig, ax):
    strip = legend_strip(256, 1)[:, 0, :] / 255.0
    cmap = ListedColormap(strip[::-1])
    sm = matplotlib.cm.ScalarMappable(cmap=cmap, norm=matplotlib.colors.Normalize(0, I_MAX_DEFAULT))
    cb = fig.colorbar(sm, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("intensidade relativa", fontsize=6.5)
    cb.ax.tick_params(labelsize=6, length=2)
    return cb


def fig_scenarios():
    L1 = [LightSource(1, 4.0, 2.5, 100)]
    L2 = [LightSource(1, 2.5, 2.5, 100), LightSource(2, 5.5, 2.5, 100)]
    L4 = [LightSource(i, x, y, 100) for i, (x, y) in enumerate([(2, 1.3), (6, 1.3), (2, 3.7), (6, 3.7)], 1)]
    wall = [(3.9, 0.0, 0.2, 3.4)]
    fig, axes = plt.subplots(2, 2, figsize=(3.45, 2.7))
    render(axes[0, 0], L1, 160, 100, title="(a) 1 lâmpada")
    render(axes[0, 1], L2, 160, 100, title="(b) 2 lâmpadas")
    render(axes[1, 0], L4, 160, 100, title="(c) 4 lâmpadas")
    render(axes[1, 1], L2, 160, 100, obstacles=wall, title="(d) 2 lâmpadas e parede")
    for a in axes[:, 1]:
        a.set_yticklabels([])
    for a in axes[0, :]:
        a.set_xticklabels([])
    for a in axes[:, 0]:
        a.set_ylabel("y (m)")
    for a in axes[1, :]:
        a.set_xlabel("x (m)")
    fig.subplots_adjust(hspace=0.28, wspace=0.08)
    colorbar(fig, axes)
    fig.savefig(os.path.join(OUT, "fig_cenarios.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_obstacle():
    L = [LightSource(1, 2.0, 2.5, 100)]
    wall = [(3.8, 0.0, 0.25, 3.4)]
    fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.6))
    render(axes[0], L, 160, 100, title="sem obstáculo")
    render(axes[1], L, 160, 100, obstacles=wall, title="com parede")
    axes[1].set_yticklabels([])
    axes[0].set_ylabel("y (m)"); [a.set_xlabel("x (m)") for a in axes]
    fig.savefig(os.path.join(OUT, "fig_obstaculo.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_resolution():
    L = [LightSource(1, 2.5, 2.5, 100), LightSource(2, 5.5, 2.5, 100)]
    fig, axes = plt.subplots(1, 3, figsize=(3.45, 1.35))
    for ax, (c, r, t) in zip(axes, [(16, 10, "16×10"), (80, 50, "80×50"), (320, 200, "320×200")]):
        render(ax, L, c, r, title=t)
        ax.set_xticks([]); ax.set_yticks([])
    fig.subplots_adjust(wspace=0.05)
    fig.savefig(os.path.join(OUT, "fig_resolucao.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_pipeline():
    fig, ax = plt.subplots(figsize=(3.45, 1.15))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.3); ax.axis("off")
    labels = ["Entrada\ndo usuário", "Cena\n(lâmpadas)", "Cálculo\nI(x,y)", "Soma e\nlimite", "Mapa\nde calor"]
    n = len(labels); bw = 1.62; gap = (10 - n * bw) / (n - 1)
    for i, t in enumerate(labels):
        x = i * (bw + gap)
        ax.add_patch(FancyBboxPatch((x, 0.9), bw, 1.5, boxstyle="round,pad=0.02,rounding_size=0.15",
                                    fc="#e8f4ec", ec=GREEN, lw=0.9))
        ax.text(x + bw / 2, 1.65, t, ha="center", va="center", fontsize=6.3)
        if i < n - 1:
            ax.add_patch(FancyArrowPatch((x + bw + 0.02, 1.65), (x + bw + gap - 0.02, 1.65),
                                         arrowstyle="-|>", mutation_scale=7, lw=0.8, color=GREEN))
    ax.text(5, 0.25, "tipo de módulo:  interface.py → scene.py → lighting.py → heatmap.py → drawing.py",
            ha="center", fontsize=5.4, color="#555")
    fig.savefig(os.path.join(OUT, "fig_pipeline.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig_bench():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "docs", "results.csv"), encoding="utf-8")))
    rows = [r for r in rows if r["metodo"] == "numpy" and r["obstaculos"] == "0"]
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    for n, mk in zip([1, 2, 4, 8, 16], "osv^D"):
        sub = sorted([r for r in rows if int(r["lampadas"]) == n], key=lambda r: int(r["pontos"]))
        ax.plot([int(r["pontos"]) for r in sub], [float(r["calculo_mediana_ms"]) for r in sub],
                marker=mk, ms=3, lw=0.8, label=f"{n} lâmp.")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("pontos da malha"); ax.set_ylabel("tempo de cálculo (ms, mediana)")
    ax.grid(True, which="both", lw=0.3, alpha=0.5)
    ax.legend(fontsize=6, frameon=False, ncol=2)
    fig.savefig(os.path.join(OUT, "fig_desempenho.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_scenarios(); fig_resolution(); fig_pipeline(); fig_bench()
    print(sorted(os.listdir(OUT)))
