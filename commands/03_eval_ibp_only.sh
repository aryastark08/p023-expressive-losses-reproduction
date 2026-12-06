#!/usr/bin/env bash
# Rung 1 of the verifier ladder: IBP-only certification, plus clean and PGD-40 accuracy.
# train.py's verification path forces IBP regardless of --bounding_algorithm
# (train.py:65-66), so this cannot report anything tighter.
# ~45 s per checkpoint.  Pass the checkpoint path as $1 and a tag as $2.
set -euo pipefail
CKPT="$1"; TAG="$2"
cd "$(dirname "$0")/../expressive-losses"
mkdir -p ../results

python train.py --verify --method=fast --config=config/mnist_0.1.json --model=cnn \
  --test_att_n_steps 40 --test_att_step_size 0.1 --load "$CKPT" \
  2>&1 | tee "../results/eval_${TAG}_ibponly.txt"
