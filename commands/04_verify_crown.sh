#!/usr/bin/env bash
# Rung 2: CROWN certification, reported as max(CROWN, IBP) per image.
# --crown_ver makes verify.py return before any branch-and-bound call.
# ~39 min per checkpoint over the full 10,000-image test set.
set -euo pipefail
CKPT="$1"; TAG="$2"
cd "$(dirname "$0")/../expressive-losses"
mkdir -p ../results

python verify.py --config=config/mnist_0.1.json --model=cnn --crown_ver \
  --load "$CKPT" --test_att_n_steps 40 --test_att_step_size 0.035 \
  2>&1 | tee "../results/crown_${TAG}_full.txt"
