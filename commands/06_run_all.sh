#!/usr/bin/env bash
# Full pipeline, in order.  Total ~12 h on an RTX 4060 Laptop.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
EL="$HERE/../expressive-losses"

"$HERE/01_train_ibp_baseline.sh"
"$HERE/02_train_mtlibp.sh"

IBP=$(ls -t "$EL"/model_mnist/ibp_eps0.1/*ckpt_last    | head -1)
MTL=$(ls -t "$EL"/model_mnist/mtlibp_eps0.1/*ckpt_last | head -1)
AUTH="$EL/mnist-0.1-mtlibp.pt"   # see README: download from the upstream README's model table

for pair in "$IBP:ibp" "$MTL:mtlibp" "$AUTH:authors"; do
  CKPT="${pair%%:*}"; TAG="${pair##*:}"
  "$HERE/03_eval_ibp_only.sh" "$CKPT" "$TAG"
  "$HERE/04_verify_crown.sh"  "$CKPT" "$TAG"
  "$HERE/05_verify_bab.sh"    "$CKPT" "$TAG"
done

python "$HERE/../scripts/export_perimage.py"
python "$HERE/../scripts/make_results_table.py"
