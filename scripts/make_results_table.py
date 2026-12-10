#!/usr/bin/env python3
"""Build the headline results table from the per-image BaB CSVs.

results/bab_{tag}_perimage.csv carries ok, pgd_ok, ibp_ok, crown_ok and ver_ok
(the BaB verdict) for all 10,000 images. Clean and PGD-40 come from the
IBP-only evaluation, since verify.py's internal PGD uses a weaker step (0.035).
"""
import csv
import os

RESULTS = "results"
ROWS = [
    ("ibp",     "Plain IBP baseline (mine)"),
    ("mtlibp",  "MTL-IBP (mine)"),
    ("ccibp",   "CC-IBP (mine)"),
    ("authors", "MTL-IBP (authors' weights, my pipeline)"),
]
EVAL = {"ibp": (98.93, 98.25), "mtlibp": (99.28, 98.36),
        "ccibp": (99.30, 98.57), "authors": (99.25, 98.48)}


def load(tag):
    path = os.path.join(RESULTS, f"bab_{tag}_perimage.csv")
    if not os.path.exists(path):
        return None
    tot, n = {}, 0
    with open(path) as fh:
        for rec in csv.DictReader(fh):
            n += 1
            for k, v in rec.items():
                if k != "idx":
                    tot[k] = tot.get(k, 0) + int(v)
    if n != 10000:
        raise SystemExit(f"{path}: expected 10000 rows, found {n}")
    return tot


print("| Model | Clean | PGD-40 | IBP only | CROWN | OVAL BaB | undetermined |")
print("|---|---|---|---|---|---|---|")
for tag, label in ROWS:
    tot = load(tag)
    if tot is None:
        continue
    clean, pgd = EVAL[tag]
    und = int(tot["pgd_ok"] - tot["ver_ok"])
    cells = [f"{tot[k] / 100:.2f}" for k in ("ibp_ok", "crown_ok", "ver_ok")]
    print(f"| {label} | {clean:.2f} | {pgd:.2f} | {cells[0]} | {cells[1]} "
          f"| {cells[2]} | {und} |")
