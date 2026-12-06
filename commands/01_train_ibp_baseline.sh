#!/usr/bin/env bash
# Plain-IBP baseline.  NOT from the paper: the paper reports no own-pipeline IBP
# baseline on MNIST (its Table 4 "IBP*" row is Mao et al. 2024 on a 4x wider network).
# This is the matched control for the MTL-IBP run, identical in every argument
# except the loss. Wall clock: 71 min on an RTX 4060 Laptop.
set -euo pipefail
cd "$(dirname "$0")/../expressive-losses"

python train.py --method=fast --dir=model_mnist/ibp_eps0.1 \
  --scheduler_opts=start=1,length=20 --lr-decay-milestones=50,60 --num-epochs=70 \
  --config=config/mnist_0.1.json --model=cnn \
  --test_att_n_steps 40 --test_att_step_size 0.1 \
  --l1_coeff 1e-5 --test-interval 10 --train-eps-mul 2.0 --disable_train_tf32
