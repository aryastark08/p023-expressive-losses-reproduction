#!/usr/bin/env python3
"""Certified accuracy vs verifier strength, MNIST eps = 0.1, full test set.

Values are the per-model totals from results/bab_*_perimage.csv.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ORANGE, BLUE, GREEN, GREY = "#f47230", "#257de0", "#1e8e5a", "#8a8a8a"
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"

x, labels = [0, 1, 2], ["IBP only", "CROWN", "OVAL BaB"]
ibp = [97.89, 97.89, 98.18]   # plain IBP baseline
mtl = [96.59, 96.93, 98.25]   # MTL-IBP, alpha = 0.01
cc  = [94.45, 96.47, 98.38]   # CC-IBP, alpha = 0.1
aut = [96.67, 97.17, 98.38]   # authors' weights = paper Tables 4, 6

fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
ax.yaxis.grid(True, color=GRID, lw=1); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for s in ("left", "bottom"): ax.spines[s].set_color(GRID)

ax.plot(x, aut, color=GREY, lw=1.6, ls="--", marker="s", ms=7, zorder=2,
        markeredgecolor="white", label="Authors' weights, my pipeline (= paper)")
ax.plot(x, ibp, color=ORANGE, lw=2.2, marker="o", ms=9, zorder=3,
        markeredgecolor="white", markeredgewidth=2, label="Plain IBP baseline (mine)")
ax.plot(x, mtl, color=BLUE, lw=2.2, marker="o", ms=9, zorder=3,
        markeredgecolor="white", markeredgewidth=2, label="MTL-IBP, \u03b1 = 0.01 (mine)")
ax.plot(x, cc, color=GREEN, lw=2.2, marker="o", ms=9, zorder=3,
        markeredgecolor="white", markeredgewidth=2, label="CC-IBP, \u03b1 = 0.1 (mine)")

for yi, ylab, col in [(aut[2], 98.47, GREY), (cc[2], 98.30, GREEN),
                      (mtl[2], 98.19, BLUE), (ibp[2], 98.08, ORANGE)]:
    ax.annotate(f"{yi:.2f}", (2.10, ylab), ha="left", va="center",
                fontsize=11, color=col, fontweight="bold")
for yi, col in [(ibp[0], ORANGE), (mtl[0], BLUE), (cc[0], GREEN)]:
    ax.annotate(f"{yi:.2f}", (-0.10, yi), ha="right", va="center",
                fontsize=11, color=col, fontweight="bold")

ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=13, color=INK)
ax.set_xlim(-0.6, 2.5); ax.set_ylim(93.8, 98.9)
ax.set_yticks([94, 95, 96, 97, 98])
ax.tick_params(axis="y", labelsize=11, colors=INK2, length=0)
ax.tick_params(axis="x", length=0)
ax.set_ylabel("Certified accuracy (%)", fontsize=12, color=INK2, labelpad=10)
ax.set_xlabel("weaker  \u2190   verifier strength   \u2192  stronger", fontsize=11.5, color=INK2, labelpad=12)
ax.set_title("Certified accuracy vs. verifier strength\nMNIST, \u03b5 = 0.1, full 10,000-image test set",
             fontsize=14, color=INK, loc="left", pad=14)
ax.legend(frameon=False, fontsize=10, loc="lower right", labelcolor=INK)
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verifier_ladder.png")
plt.savefig(out, facecolor="white", bbox_inches="tight")
print(out)
