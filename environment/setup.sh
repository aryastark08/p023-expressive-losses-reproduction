#!/usr/bin/env bash
# Rebuild the environment used for this study, from scratch.
# Tested on WSL2 (Ubuntu) with an NVIDIA RTX 4060 Laptop GPU (8 GB) and CUDA 11.8.
set -euo pipefail

ROOT="${1:-$HOME/p023}"
mkdir -p "$ROOT" && cd "$ROOT"

# --- 1. Python environment -------------------------------------------------
# uv is used instead of conda; any Python 3.10 environment works.
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv --python 3.10 venv
# shellcheck disable=SC1091
source venv/bin/activate

# PyTorch 2.0.1 + CUDA 11.8.  The paper's README specifies 1.11 / CUDA 11.3;
# that combination has no build for the RTX 4060 (see README, Deviations).
uv pip install torch==2.0.1+cu118 torchvision==0.15.2+cu118 \
  --index-url https://download.pytorch.org/whl/cu118
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"

# --- 2. auto_LiRPA (pinned) ------------------------------------------------
git clone https://github.com/KaidiXu/auto_LiRPA.git
cd auto_LiRPA
git checkout 2553832
# the pinned setuptools lacks bdist_wheel unless `wheel` is installed first
uv pip install wheel
uv pip install .
cd "$ROOT"

# --- 3. expressive-losses (pinned) -----------------------------------------
git clone https://github.com/alessandrodepalma/expressive-losses.git
cd expressive-losses
git checkout 3df64fa
cd "$ROOT"

# --- 4. oval-bab -----------------------------------------------------------
# Needed for verify.py, which imports tools.bab_tools at module load even when
# branch-and-bound is not used.  Gurobi is NOT required.
git clone https://github.com/oval-group/oval-bab.git
cd oval-bab
uv pip install sh scipy pandas onnx onnxruntime
# --no-deps is load-bearing: a plain install resolves a newer torch and breaks
# the working 2.0.1+cu118 build.
uv pip install --no-deps .
cd "$ROOT"

# --- 5. verify -------------------------------------------------------------
python -c "import torch, tools.bab_tools.bab_runner; print(torch.__version__, torch.cuda.is_available())"
echo "Expected: 2.0.1+cu118 True"
