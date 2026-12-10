#!/usr/bin/env bash
# CC-IBP at alpha = 0.1, the paper's MNIST eps=0.1 configuration (Table 3).
set -euo pipefail
cd "$(dirname "$0")/../expressive-losses"

python train.py --method=fast --dir=model_mnist/ccibp_eps0.1 \
  --scheduler_opts=start=1,length=20 --lr-decay-milestones=50,60 --num-epochs=70 \
  --config=config/mnist_0.1.json --model=cnn \
  --train_att_n_steps 1 --train_att_step_size 10.0 \
  --test_att_n_steps 40 --test_att_step_size 0.1 \
  --ccibp --l1_coeff 2e-6 --ccibp_coeff 0.1 \
  --test-interval 10 --train-eps-mul 2.0 --disable_train_tf32
