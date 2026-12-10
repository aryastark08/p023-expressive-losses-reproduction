#!/usr/bin/env bash
# Full pipeline, in order. Long — CC-IBP branch-and-bound alone is ~5 h.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EL="$(cd "$HERE/../expressive-losses" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"

"$HERE/01_train_ibp_baseline.sh"
"$HERE/02_train_mtlibp.sh"
"$HERE/07_train_ccibp.sh"

IBP=$(ls -t "$EL"/model_mnist/ibp_eps0.1/*ckpt_last    | head -1)
MTL=$(ls -t "$EL"/model_mnist/mtlibp_eps0.1/*ckpt_last | head -1)
CC=$(ls -t "$EL"/model_mnist/ccibp_eps0.1/*ckpt_last   | head -1)
AUTH="$EL/mnist-0.1-mtlibp.pt"   # authors' weights: see README for the download

for pair in "$IBP:ibp" "$MTL:mtlibp" "$CC:ccibp" "$AUTH:authors"; do
  CKPT="${pair%%:*}"; TAG="${pair##*:}"
  "$HERE/03_eval_ibp_only.sh" "$CKPT" "$TAG"
  "$HERE/04_verify_crown.sh"  "$CKPT" "$TAG"
  "$HERE/05_verify_bab.sh"    "$CKPT" "$TAG"
done

cd "$REPO"
python scripts/export_perimage.py "$EL" results bab
python scripts/make_results_table.py
