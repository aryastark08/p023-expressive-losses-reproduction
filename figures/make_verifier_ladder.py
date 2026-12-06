#!/usr/bin/env python3
"""Certified accuracy against verifier strength (Figure 1).

Numbers come from results/{crown,bab}_*_perimage.csv via make_results_table.py.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"

x, labels = [0, 1, 2], ["IBP only", "CROWN", "OVAL BaB"]
ibp = [97.89, 97.89, 98.18]      # plain IBP baseline
mtl = [96.59, 96.93, 98.25]      # MTL-IBP, alpha = 1e-2
PAPER, PX = 98.38, 2.30          # authors' weights through this pipeline == paper Table 4

fig, ax = plt.subplots(figsize=(10, 5.4), dpi=200)
fig.patch.set_facecolor("white"); ax.set_facecolor("white")
ax.yaxis.grid(True, color=GRID, lw=1, zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for s in ("left", "bottom"): ax.spines[s].set_color(GRID)

ax.plot(x, mtl, color=BLUE, lw=2, marker="o", ms=9, zorder=3,
        markeredgecolor="white", markeredgewidth=2, label="MTL-IBP (mine)")
ax.plot(x, ibp, color=ORANGE, lw=2, marker="o", ms=9, zorder=3,
        markeredgecolor="white", markeredgewidth=2, label="Plain IBP baseline (mine)")
ax.plot([PX], [PAPER], marker="*", ms=20, color=INK, zorder=4, linestyle="None",
        markeredgecolor="white", markeredgewidth=1.5,
        label="Authors' weights, my BaB (= paper)")

ax.annotate("MTL-IBP", (-0.12, mtl[0]), ha="right", va="center",
            fontsize=13, color=BLUE, fontweight="bold")
ax.annotate("plain IBP", (-0.12, ibp[0]), ha="right", va="center",
            fontsize=13, color=ORANGE, fontweight="bold")
for xi, yi, dy, va in [(0, mtl[0], -0.17, "top"), (0, ibp[0], 0.17, "bottom"),
                       (2, mtl[2], 0.17, "bottom"), (2, ibp[2], -0.17, "top")]:
    ax.annotate(f"{yi:.2f}", (xi, yi + dy), ha="center", va=va,
                fontsize=12.5, color=INK, fontweight="bold")
ax.annotate("98.38", (PX, PAPER + 0.19), ha="center", va="bottom",
            fontsize=12.5, color=INK, fontweight="bold")

ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=13, color=INK)
ax.set_xlim(-1.25, 2.62); ax.set_ylim(96.1, 98.95)
ax.set_yticks([96.5, 97.0, 97.5, 98.0, 98.5])
ax.tick_params(axis="y", labelsize=11, colors=INK2, length=0)
ax.tick_params(axis="x", length=0)
ax.set_ylabel("Certified accuracy (%)", fontsize=12, color=INK2, labelpad=10)
ax.set_xlabel("weaker  ←   verifier strength   →  stronger",
              fontsize=11.5, color=INK2, labelpad=12)
ax.set_title("Certified accuracy vs. verifier strength\n"
             "MNIST, $\\epsilon$ = 0.1, full 10,000-image test set",
             fontsize=14.5, color=INK, loc="left", pad=16, fontweight="bold")
ax.legend(frameon=False, fontsize=11, loc="lower right", labelcolor=INK, handletextpad=0.6)
plt.tight_layout()
plt.savefig("figures/verifier_ladder.png", facecolor="white", bbox_inches="tight")
print("figures/verifier_ladder.png")
