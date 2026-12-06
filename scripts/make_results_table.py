#!/usr/bin/env python3
"""Build the headline results table from the exported per-image CSVs.

Reads results/{crown,bab}_{tag}_perimage.csv and prints a markdown table.
Clean and PGD-40 accuracy come from the IBP-only evaluation logs, since
verify.py's internal PGD uses a weaker step size (0.035 vs 0.1) and its
`pgd_ok` column is a cascade gate rather than an attack measurement.
"""
import csv
import os

RESULTS = "results"
ROWS = [
    ("ibp",     "Plain IBP baseline (mine)"),
    ("mtlibp",  "MTL-IBP (mine)"),
    ("authors", "MTL-IBP (authors' weights, my pipeline)"),
]
# clean / PGD-40 read off the eval_*_ibponly.txt meters (Err, Adv_Err)
EVAL = {"ibp": (98.93, 98.25), "mtlibp": (99.28, 98.36), "authors": (99.25, None)}


def load(stage, tag):
    path = os.path.join(RESULTS, f"{stage}_{tag}_perimage.csv")
    if not os.path.exists(path):
        return None
    tot, n = {}, 0
    with open(path) as fh:
        for rec in csv.DictReader(fh):
            n += 1
            for k, v in rec.items():
                if k != "idx":
                    tot[k] = tot.get(k, 0) + int(v)
    return tot, n


def pct(tot, n, key):
    return f"{100 * tot[key] / n:.2f}" if tot else "n/a"


print("| Model | Clean | PGD-40 | IBP only | CROWN | OVAL BaB | undetermined |")
print("|---|---|---|---|---|---|---|")
for tag, label in ROWS:
    crown = load("crown", tag)
    bab = load("bab", tag)
    clean, pgd = EVAL[tag]
    src = bab or crown
    if src is None:
        continue
    tot, n = src
    ibp_s = pct(*crown, "ibp_ok") if crown else pct(tot, n, "ibp_ok")
    cr_s = pct(*crown, "crown_ok") if crown else "n/a"
    bab_s = pct(*bab, "ver_ok") if bab else "n/a"
    und = f"{int(bab[0]['pgd_ok'] - bab[0]['ver_ok'])}" if bab else "n/a"
    print(f"| {label} | {clean:.2f} | {pgd if pgd is None else f'{pgd:.2f}'} "
          f"| {ibp_s} | {cr_s} | {bab_s} | {und} |")
