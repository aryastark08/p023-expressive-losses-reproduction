# Setup log

A record of how the environment was built, including the problems encountered and how each was
resolved. `environment/setup.sh` automates the result; this document explains it and is the more
useful reference if that script fails on a different machine.

---

## Target

| | |
|---|---|
| OS | Windows 11 + WSL2 (Ubuntu) |
| GPU | NVIDIA GeForce RTX 4060 Laptop, 8 GB VRAM |
| CUDA | 11.8 |
| Python | 3.10.21 |
| Package manager | `uv` 0.12.16 |
| Working root | `~/p023` |

The upstream README specifies Python 3.7, PyTorch 1.11.0 and cudatoolkit 11.3. That combination has
no build supporting the RTX 4060, which is why this study runs on PyTorch 2.0.1 + CUDA 11.8. The
substitution turned out to be behaviourally neutral — see the cross-validation note at the end.

---

## 1. Python environment

```bash
mkdir -p ~/p023 && cd ~/p023
uv venv --python 3.10 venv
source venv/bin/activate

uv pip install torch==2.0.1+cu118 torchvision==0.15.2+cu118 \
  --index-url https://download.pytorch.org/whl/cu118
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Expected, and what this machine returned:

```
2.0.1+cu118 True NVIDIA GeForce RTX 4060 Laptop GPU
```

If `torch.cuda.is_available()` returns `False` under WSL2, the problem is normally the Windows-side
NVIDIA driver rather than anything in the virtual environment; `nvidia-smi` inside WSL should list
the GPU.

---

## 2. auto_LiRPA

The expressive-losses README names `https://github.com/KaidiXu/auto_LiRPA` and does **not** pin a
commit, so the upstream build is not reproducible as published. This study pins `2553832`.

```bash
cd ~/p023
git clone https://github.com/KaidiXu/auto_LiRPA.git
cd auto_LiRPA
git checkout 2553832
uv pip install wheel      # see problem 1
uv pip install .
```

---

## 3. expressive-losses

```bash
cd ~/p023
git clone https://github.com/alessandrodepalma/expressive-losses.git
cd expressive-losses
git checkout 3df64fa
```

`3df64fa` was also the repository HEAD when this study was run; pinning it guards against future
changes. MNIST downloads automatically into `data/` on the first training run — no manual
preparation is needed.

A smoke test confirmed the pipeline before committing to full runs: two epochs, six minutes,
`--num-epochs 2 --scheduler_opts=start=1,length=1 --test-interval 1 --dir=model_mnist/test`.

---

## 4. oval-bab

Required for `verify.py`, which imports `tools.bab_tools.*` at module load even when
branch-and-bound is not used (`--crown_ver` returns before any search, but the import still happens).

```bash
cd ~/p023
git clone https://github.com/oval-group/oval-bab.git
cd oval-bab
uv pip install sh scipy pandas onnx onnxruntime
uv pip install --no-deps .       # see problem 6
```

Two things worth knowing before starting this install. **Gurobi is not required**: the repository
marks it optional, and the configuration used here (`bab_configs/cnn7_naive_noearly.json`) specifies
β-CROWN bounding, α-CROWN intermediate bounds and MI-FGSM upper bounding — all GPU propagation
methods, no commercial solver. And **there are no git submodules**, despite the upstream README
suggesting `--recursive`; the flag is harmless but does nothing.

Verify the install without disturbing the existing stack:

```bash
python -c "import torch, tools.bab_tools.bab_runner; print(torch.__version__, torch.cuda.is_available())"
# 2.0.1+cu118 True
```

---

## Problems encountered

### 1. `error: invalid command 'bdist_wheel'` when installing auto_LiRPA

The pinned `setuptools<70` does not provide `bdist_wheel` unless the separate `wheel` package is
present. Install it first:

```bash
uv pip install wheel
```

### 2. `auto_LiRPA does not appear to be a Python project`

Caused by running the install from `~/p023/auto_LiRPA/auto_LiRPA` — the inner Python package — rather
than the repository root. `setup.py` lives one level up. Confirm with `ls setup.py` before
installing.

The repository nests a directory with the same name as the project, which makes this easy to do.

### 3. `python: can't open file 'train.py'`

Same class of error: `train.py` lives at the root of the expressive-losses checkout, and it is easy
to end up inside `model_mnist/<run>/` after inspecting outputs. The working rule adopted here was to
always invoke training and evaluation from `~/p023/expressive-losses`, with checkpoint paths given
relative to it.

### 4. `-bash: its_ckpt_last: No such file or directory`

Caused by pasting a documentation placeholder (`<its_ckpt_last>`) literally. Checkpoint filenames
embed a Unix timestamp, so they must be looked up:

```bash
ls -t model_mnist/mtlibp_eps0.1/*ckpt_last | head -1
```

or substituted inline:

```bash
--load "$(ls -t model_mnist/mtlibp_eps0.1/*ckpt_last | head -1)"
```

### 5. `TypeError: can only concatenate str (not "NoneType") to str` on `train.py --verify`

`argparser.py:145` gives `--method` a default of `None`, and `train.py:265` builds
`args.model + "_" + args.method` — which executes in verify mode as well as training mode. Passing
`--method=fast` resolves it. At evaluation time the flag is otherwise inert: it sets
`args.reg = args.manual_init = True`, and both are irrelevant when weights are loaded and no
training loop runs.

### 6. `ModuleNotFoundError: No module named 'torch'`

The virtual environment was not active. `source ~/p023/venv/bin/activate` per shell session, or
prefix commands with `uv run`. The prompt shows `(venv)` when active.

### 7. Protecting the CUDA build when installing oval-bab

A plain `pip install .` for oval-bab resolves its `torch` requirement afresh and can replace the
working 2.0.1+cu118 build with a newer CPU or differently-compiled wheel. Installing the
dependencies explicitly and then the package with `--no-deps` avoids this. If torch is replaced
anyway:

```bash
uv pip install torch==2.0.1+cu118 --index-url https://download.pytorch.org/whl/cu118
```

### 8. Memory on an 8 GB card

`--ib_batch_size 512` is used for branch-and-bound rather than the README's 2000. This is a
precautionary setting on 8 GB of VRAM rather than a response to an observed failure; it controls an
intermediate-bounds batch size and does not affect verdicts. `bab_configs/cnn7_naive_lessmem.json`
is available upstream if the default configuration does exhaust memory.

Training required no memory adjustment: all runs used `--grad-acc-steps 1`. Note that gradient
accumulation would not be free here — the model is `cnn_7layer_bn2`, and splitting a batch changes
the statistics BatchNorm sees even though the accumulated gradient is equivalent.

---

## Cross-validation of the stack

Two independent code paths compute IBP bounds: `train.py --verify` in batches of 256, and
`verify.py` one image at a time. They agree exactly on all three checkpoints:

| | `verify.py` | `train.py` |
|---|---|---|
| Plain IBP baseline | 97.89% | 97.89% |
| MTL-IBP | 96.59% | 96.59% |
| MTL-IBP (authors' weights) | 96.67% | 96.67% |

Clean accuracies match as well (98.93 / 99.28 / 99.25), and the authors' checkpoint reproduces the
paper's published standard accuracy of 99.25% exactly. Taken together these indicate the PyTorch
2.0.1 substitution introduced no behavioural deviation.

One caution worth repeating from the findings document: `utils.py:185` loads state dicts with
`strict=False`, so a key-name mismatch loads nothing and raises no error. Any checkpoint load should
be validated by checking clean accuracy before its other numbers are trusted.
