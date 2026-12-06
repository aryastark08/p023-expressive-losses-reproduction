#!/usr/bin/env bash
# Rung 3: branch-and-bound, the paper's headline metric.
# Settings are the paper's: cnn7_naive_noearly.json (early termination disabled
# on MNIST) and a 1800 s per-image timeout.
#
# --ib_batch_size 512 instead of the README's 2000 is a memory setting, not a
# method parameter; it does not change verdicts and is required on an 8 GB card.
#
# Wall clock: 2h46m - 3h06m per checkpoint.  Note verify.py is NOT resumable
# (verify.py:107-112 loads the cache but recomputes unconditionally), so use
# --start_idx / --end_idx to chunk if interruption is a risk.
set -euo pipefail
CKPT="$1"; TAG="$2"
cd "$(dirname "$0")/../expressive-losses"
mkdir -p ../results

time python verify.py --config=config/mnist_0.1.json --model=cnn \
  --oval_bab_config ./bab_configs/cnn7_naive_noearly.json \
  --oval_bab_timeout 1800 --ib_batch_size 512 \
  --load "$CKPT" --test_att_n_steps 40 --test_att_step_size 0.035 \
  2>&1 | tee "../results/bab_${TAG}_full.txt"
