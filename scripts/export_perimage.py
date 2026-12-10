#!/usr/bin/env python3
"""Export verify.py's per-image verdicts to CSV.

verify.py writes one pickle per test image into a directory derived from the checkpoint path (verify.py:70: ver_logdir = args.load.split(".")[0] + '_ver').
It records, per image:

    ok        clean prediction correct
    pgd_ok    survived the attack at the stage that ran
    ibp_ok    certified by IBP bounds alone
    crown_ok  certified by max(CROWN, IBP)
    ver_ok    certified by the cascade actually run
              (= crown_ok on a --crown_ver run; = the BaB verdict on a BaB run)

The console only ever prints the aggregate for `ver_ok`, so the IBP and CROWN counts have to be read back from these files.  A BaB run overwrites `ver_ok` in
place, so this must be run after each stage whose results are to be preserved.

Note ok/ibp_ok/crown_ok are ints while pgd_ok/ver_ok are floats upstream; they are cast on output.
"""
import csv
import os
import pickle
import sys

N_TEST = 10000
KEYS = ["ok", "pgd_ok", "ibp_ok", "crown_ok", "ver_ok"]

# tag -> per-image pickle directory, relative to the expressive-losses checkout
RUNS = {
    "ibp":     "model_mnist/ibp_eps0_ver",
    "mtlibp":  "model_mnist/mtlibp_eps0_ver",
    "authors": "mnist-0_ver",
    "ccibp":   "model_mnist/ccibp_eps0_ver",
}


def main(base: str, outdir: str, stage: str) -> None:
    os.makedirs(outdir, exist_ok=True)
    for tag, rel in RUNS.items():
        d = os.path.join(base, rel)
        if not os.path.isdir(d):
            print(f"--- {tag}: {d} not found, skipping")
            continue

        totals = {k: 0 for k in KEYS}
        n = 0
        out = os.path.join(outdir, f"{stage}_{tag}_perimage.csv")
        with open(out, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["idx"] + KEYS)
            for i in range(N_TEST):
                p = os.path.join(d, f"{i}.p")
                if not os.path.exists(p):
                    continue
                with open(p, "rb") as f:
                    rec = pickle.load(f)
                n += 1
                w.writerow([i] + [int(rec.get(k, 0)) for k in KEYS])
                for k in KEYS:
                    totals[k] += rec.get(k, 0)

        if n == 0:
            print(f"--- {tag}: no pickles in {d}")
            continue
        print(f"--- {tag}  (n={n})  -> {out}")
        for k in KEYS:
            print(f"    {k:9s} {int(totals[k]):5d}   {100 * totals[k] / n:.2f}%")
        print(f"    CROWN over IBP : +{int(totals['crown_ok'] - totals['ibp_ok'])}")
        print(f"    stage over CROWN: +{int(totals['ver_ok'] - totals['crown_ok'])}")
        print(f"    undetermined    : {int(totals['pgd_ok'] - totals['ver_ok'])}")


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "expressive-losses"
    outdir = sys.argv[2] if len(sys.argv) > 2 else "results"
    stage = sys.argv[3] if len(sys.argv) > 3 else "bab"
    main(base, outdir, stage)
