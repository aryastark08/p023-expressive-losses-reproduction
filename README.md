# Reproducing *Expressive Losses for Verified Robustness via Convex Combinations*

A reproduction study of **MTL-IBP** on **MNIST at ε = 0.1**, with a matched plain-IBP control and
three verifiers of increasing strength.

> De Palma, Bunel, Dvijotham, Kumar, Stanforth, Lomuscio.
> *Expressive Losses for Verified Robustness via Convex Combinations.* ICLR 2024.
> [arXiv:2305.13991](https://arxiv.org/abs/2305.13991) ·
> [code](https://github.com/alessandrodepalma/expressive-losses)

Course project, AI & Cybersecurity, University of Luxembourg.

---

## Summary

The paper's MNIST ε = 0.1 result reproduces. Standard accuracy lands within **0.03 pp** and verified
robust accuracy within **0.13 pp** of the published figures — both inside the paper's own reported
run-to-run σ of 0.29 pp.

Getting there required establishing something the paper never has to confront: **certified accuracy
is a property of a *(model, verifier)* pair, not of a model.** An initial 1.79 pp shortfall against
the paper turned out to be **93% attributable to the verifier and 7% to training**. Measured two
independent ways — by running the authors' released weights through a weaker verifier, and by
running my own weights through the paper's.

The practical consequence: with a cheap verifier, plain IBP training appears to beat MTL-IBP by
1.30 pp. With the paper's branch-and-bound verifier, MTL-IBP wins. **Same two frozen networks,
opposite conclusions.**

![Certified accuracy vs. verifier strength](figures/verifier_ladder.png)

---

## Results

MNIST, ε = 0.1 (ℓ∞), CNN7, full 10,000-image test set.

| Model | Clean | PGD-40 | IBP only | CROWN | **OVAL BaB** | undetermined |
|---|---|---|---|---|---|---|
| Plain IBP baseline (mine) | 98.93 | 98.25 | 97.89 | 97.89 | **98.18** | 4 |
| MTL-IBP (mine) | 99.28 | 98.36 | 96.59 | 96.93 | **98.25** | 2 |
| MTL-IBP (authors' weights, my pipeline) | 99.25 | — | 96.67 | 97.17 | **98.38** | 4 |
| MTL-IBP (paper, Table 4) | 99.25 | — | — | — | **98.38** | — |

All BaB runs use the paper's settings: `bab_configs/cnn7_naive_noearly.json`, 1800 s per-image
timeout, early termination disabled. "Undetermined" counts images BaB could neither verify nor
falsify within that budget — so the BaB column gives *true* robust accuracy to within 2–4 images,
not merely a lower bound.

**Gain from upgrading the verifier** (IBP-only → BaB): plain IBP **+29 images**, MTL-IBP **+166**.
A 5.7× asymmetry.

**Pipeline validation.** The authors' released checkpoint, through this pipeline, certifies at
**9838/10000 = 98.38%** — the paper's published figure, exact to four digits.

### Findings

1. **CROWN rescues zero images for an IBP-trained network.** Across all 10,000 images, upgrading
   from IBP to CROWN — a strictly tighter relaxation — verified not one additional image for the
   plain IBP baseline, while rescuing 34 for MTL-IBP and 50 for the authors' model. IBP training
   makes the IBP bound tight enough that a better relaxation finds nothing left.
2. **The gap needs *search*, not tighter bounds.** CROWN closed only a fifth of MTL-IBP's shortfall;
   branch-and-bound closed the rest. At α = 0.01 — where the objective is 99% adversarial loss and
   1% IBP loss — nothing in training tightens the relaxation, so case-splitting is required.
3. **The ranking of the two training methods reverses with verifier strength**, and the reversal is
   certain rather than a point estimate: MTL-IBP's *proven* 9,825 exceeds the baseline's *maximum
   possible* 9,822. The margin is 7 images at n = 1 seed, so this orders these two networks rather
   than the methods in general.
4. **α and the verification budget are coupled design choices** — a point the paper does not make,
   because it only ever reports branch-and-bound numbers.

Full analysis, with the evidence for each claim: **[`docs/FINDINGS.md`](docs/FINDINGS.md)**.

---

## Repository layout

```
.
├── README.md                     you are here
├── LICENSE                       MIT, covering this repository's own contents
├── THIRD_PARTY.md                upstream projects, pinned commits, licences
├── environment/
│   ├── setup.sh                  rebuild the environment from scratch
│   └── versions.txt              uv pip freeze from the machine that produced these results
├── commands/                     every run, as executed
│   ├── 01_train_ibp_baseline.sh
│   ├── 02_train_mtlibp.sh
│   ├── 03_eval_ibp_only.sh       rung 1
│   ├── 04_verify_crown.sh        rung 2
│   ├── 05_verify_bab.sh          rung 3
│   └── 06_run_all.sh
├── scripts/
│   ├── export_perimage.py        pickle verdicts -> CSV (the console never prints these)
│   ├── make_results_table.py     CSVs -> the table above
│   └── clean_logs.sh             strip tqdm carriage returns from tee'd logs
├── logs/                         training logs, verbatim
│   ├── ibp_eps0.1/train.log
│   └── mtlibp_eps0.1/train.log
├── results/                      evaluation output and per-image verdicts
│   ├── eval_*_ibponly.clean.txt
│   ├── crown_*_full.clean.txt
│   ├── bab_*_full.clean.txt
│   └── {crown,bab}_*_perimage.csv
├── figures/
│   ├── verifier_ladder.png
│   └── make_verifier_ladder.py
└── docs/
    ├── FINDINGS.md               the analysis
    └── SETUP.md                  chronological setup log, errors hit and fixes
```

**This repository contains no copied upstream source code.** The upstream projects are cloned at
pinned commits by `environment/setup.sh`; what is version-controlled here is the experimental
protocol, the commands as executed, the raw logs, the per-image results and the analysis. No
upstream file was modified — every result comes from stock code invoked with the arguments in
`commands/`.

---

## Trained models

Checkpoints are too large for git and are published separately:

| Model | Link |
|---|---|
| Plain IBP baseline, MNIST ε = 0.1 | *[Google Drive link]* |
| MTL-IBP (α = 1e-2), MNIST ε = 0.1 | *[Google Drive link]* |

The authors' released MTL-IBP checkpoint is **not** redistributed here; download it from the
upstream README's model table:
`https://sail.doc.ic.ac.uk/data/expressive-losses-models-iclr24/mnist-0.1-mtlibp.pt`

Both of my checkpoints load with `--load <path>` and were saved by the upstream `save()`, so they
carry `epoch` and `state_dict` keys. Note `utils.py:185` loads with `strict=False`: a key-name
mismatch loads nothing and raises no error, so **validate any load by checking clean accuracy
first** (98.93% / 99.28% / 99.25% respectively).

---

## Reproducing

```bash
git clone <this-repo> && cd <this-repo>
./environment/setup.sh            # ~10 min; clones upstream at pinned commits
source ~/p023/venv/bin/activate
./commands/06_run_all.sh          # ~12 h end to end
```

Or step by step — training first (MNIST downloads automatically on first run):

```bash
./commands/01_train_ibp_baseline.sh       # 71 min
./commands/02_train_mtlibp.sh             # 83 min
```

then the three verifier rungs, per checkpoint:

```bash
CKPT=expressive-losses/model_mnist/mtlibp_eps0.1/cnn_fast_<timestamp>_ckpt_last
./commands/03_eval_ibp_only.sh "$CKPT" mtlibp     # ~45 s
./commands/04_verify_crown.sh  "$CKPT" mtlibp     # ~39 min
./commands/05_verify_bab.sh    "$CKPT" mtlibp     # ~2h45m
```

and finally the aggregation:

```bash
python scripts/export_perimage.py expressive-losses results crown
python scripts/export_perimage.py expressive-losses results bab
python scripts/make_results_table.py
python figures/make_verifier_ladder.py
```

Hardware used: NVIDIA RTX 4060 Laptop (8 GB) under WSL2, CUDA 11.8. Total compute ≈ 12 h.

---

## Deviations from the paper

| Deviation | Reason | Impact |
|---|---|---|
| PyTorch 2.0.1 + CUDA 11.8 (paper: 1.11 / 11.3) | no 1.11 build supports the RTX 4060 | none observed; all metrics reproduce across two independent code paths |
| Learning rate **5e-4**, the code default (paper Appendix F.2 states **5e-5**) | followed the released command, which passes no `--lr` | none measurable — see below |
| auto_LiRPA pinned to `2553832` | the upstream README pins no commit, so the original build is not reproducible | makes this study reproducible; a deviation only in the sense that the paper specifies nothing |
| Single seed (100) | matches the paper's MNIST methodology — Appendix G.8 repeats only CIFAR-10 ε=8/255 | differences below ~0.3 pp are not meaningful |
| `--ib_batch_size 512` (README: 2000) | memory, on an 8 GB card | not a method parameter; does not change verdicts |

### On the learning rate

The paper's Appendix F.2 states 5×10⁻⁵ for all experiments. The upstream README's MNIST command
passes no `--lr`, and `argparser.py:50` defaults to **5×10⁻⁴** — so the released command trains at
ten times the stated rate. I followed the released command.

Evidence that this did not affect the result: my model and the authors' released checkpoint are
near-identical on every measurement.

| | mine (5e-4) | authors' | difference |
|---|---|---|---|
| clean accuracy | 99.28% | 99.25% | 0.03 pp |
| BaB-certified | 98.25% | 98.38% | 0.13 pp |
| weight norm | 36.87 | 36.72 | 0.4% |
| IBP `Rob_Loss` | 0.1318 | 0.1287 | 2.4% |
| unstable ReLUs | 2.44% | 2.38% | 0.06 pp |

A genuine 10× learning-rate difference producing networks this similar would be surprising. The
economical reading is that the released checkpoints were produced by the released commands — also
at 5e-4 — making the Appendix F.2 figure a typo. This is inference, not proof.

---

## Notes for anyone re-running this

Five things cost real time and are not obvious from the upstream README.

- **`--method=fast` is mandatory even for evaluation.** `argparser.py:145` defaults `--method` to
  `None` and `train.py:265` builds `args.model + "_" + args.method`, which runs in verify mode too.
  Omitting it gives `TypeError: can only concatenate str (not "NoneType")`.
- **`train.py --verify` always uses IBP**, regardless of `--bounding_algorithm` — `train.py:66`:
  `bounding_algorithm = "IBP"  # at eval time always use IBP`. Tighter certification requires
  `verify.py`.
- **`--verify` writes no log file.** `train.py:19-20` only attaches the file handler when *not*
  verifying, so evaluation output goes to the console only. Always pipe through `tee`. The upside:
  the existence of a `train.log` proves the run was training, which makes it an authoritative
  provenance record.
- **`verify.py` runs are not resumable.** `verify.py:107-112` loads the cached per-image pickle but
  recomputes unconditionally. Chunk long runs with `--start_idx` / `--end_idx`.
- **`verify.py` needs oval-bab importable even with `--crown_ver`**, because `ver_utils` imports
  `tools.bab_tools.*` at module load. Install it with `--no-deps` or pip will pull a newer torch and
  break the working build.

Also worth knowing: `trained_models_info.txt` accumulates junk entries, because `train.py:336-340`
appends unconditionally — including on `--verify` runs, naming checkpoints that were never saved. A
line is real only if the file it names exists on disk.

---

## Licence and attribution

This repository's own contents are MIT-licensed (see `LICENSE`). It redistributes no upstream code;
see **[`THIRD_PARTY.md`](THIRD_PARTY.md)** for the upstream projects, their pinned commits and their
licences — `expressive-losses` (MIT, © 2024 Alessandro De Palma), `auto_LiRPA`, and `oval-bab`
(MIT, © 2021 oval-group).
