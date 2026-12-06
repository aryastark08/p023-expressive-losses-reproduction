#!/usr/bin/env bash
# MTL-IBP at alpha = 1e-2 — the paper's MNIST eps=0.1 configuration
# (Table 3), and the verbatim command from the upstream README.
# Wall clock: 83 min on an RTX 4060 Laptop.
set -euo pipefail
cd "$(dirname "$0")/../expressive-losses"

python train.py --method=fast --dir=model_mnist/mtlibp_eps0.1 \
  --scheduler_opts=start=1,length=20 --lr-decay-milestones=50,60 --num-epochs=70 \
  --config=config/mnist_0.1.json --model=cnn \
  --train_att_n_steps 1 --train_att_step_size 10.0 \
  --test_att_n_steps 40 --test_att_step_size 0.1 \
  --mtlibp --l1_coeff 1e-5 --mtlibp_coeff 1e-2 \
  --test-interval 10 --train-eps-mul 2.0 --disable_train_tf32
