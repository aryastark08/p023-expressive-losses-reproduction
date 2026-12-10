# Reproducing *Expressive Losses for Verified Robustness via Convex Combinations*

A reproduction study of **MTL-IBP** and **CC-IBP** on **MNIST at ε = 0.1**, with a matched plain-IBP control and
three verifiers of increasing strength.

> De Palma, Bunel, Dvijotham, Kumar, Stanforth, Lomuscio.
> *Expressive Losses for Verified Robustness via Convex Combinations.* ICLR 2024.
> [arXiv:2305.13991](https://arxiv.org/abs/2305.13991) ·
> [code](https://github.com/alessandrodepalma/expressive-losses)

Course project, AI & Cybersecurity, University of Luxembourg.

---

## Summary

The paper's MNIST ε = 0.1 results reproduce for both expressive losses tested. For MTL-IBP, standard accuracy lands within **0.03 pp** and branch-and-bound-verified accuracy within **0.13 pp** of the published figures. And, for CC-IBP, every verifier rung lands within **0.15 pp** of Tables 4 and 6.
The paper reports no run-to-run variance for MNIST. Its only variability study (Table 10, Appendix G.8) is CIFAR-10 at ε = 8/255, so these are direct comparisons, not significance tests.

Getting there required establishing something the published numbers conflate: **certified accuracy
is a property of a *(model, verifier)* pair, not of a model.** An initial 1.79 pp shortfall against
the paper turned out to be **93% attributable to the verifier and 7% to training**, measured two
independent ways.

CC-IBP makes the same point more sharply. Its IBP-on1y accuracy is 94.45%, 2.14 pp
below MTL-IBP's, yet branch-and-bound lifts it to 98.38%, recovering about 2.4 times
as many images as it does for MTL-IBP (+393 vs +166). Where a model lands depends on
the verifier at least as much as on the loss it was trained with.

The consequence: under a weak verifier, plain IBP training appears to beat MTL-IBP by 1.30 pp. Under
the paper's branch-and-bound verifier, MTL-IBP wins. **The same two frozen networks support opposite
conclusions depending on how they are certified.**

![Certified accuracy vs. verifier strength](figures/verifier_ladder.png)

---

## Results

MNIST, ε = 0.1 (ℓ∞), CNN7 with BatchNorm, full 10,000-image test set.

```
| Model | Clean | PGD-40 (0.1ε) | IBP only | CROWN | **OVAL BaB** | undetermined |
|---|---|---|---|---|---|---|
| Plain IBP baseline (this study) | 98.93 | 98.25 | 97.89 | 97.89 | **98.18** | 4 |
| MTL-IBP (this study) | 99.28 | 98.36 | 96.59 | 96.93 | **98.25** | 2 |
| CC-IBP (this study) | 99.30 | 98.57 | 94.45 | 96.47 | **98.38** | 9 |
| MTL-IBP (authors' weights, this pipeline) | 99.25 | 98.48 | 96.67 | 97.17 | **98.38** | 4 |
| MTL-IBP (paper, Tables 4 & 6) | 99.25 | — | 96.67 | 97.17 | **98.38** | — |
| CC-IBP (paper, Tables 4 & 6) | 99.30 | — | 94.30 | 96.37 | **98.43** | — |
```

Note on the PGD column: these are the step-0.1ε attack (`03_eval_ibp_only.sh`,`train.py`), not `verify.py`'s internal step-0.035ε.

All branch-and-bound runs use the paper's settings: `bab_configs/cnn7_naive_noearly.json`, 1800 s
per-image timeout, early termination disabled. "Undetermined" counts images branch-and-bound could
neither verify nor falsify within that budget, so the BaB column reports *true* robust accuracy to
within 2 to 9 images rather than a lower bound.

**Pipe1ine validation. ** The authors' released MTL-IBP checkpoint, through this
pipeline, reproduces the paper's figures under all three verifiers —> 96.67 / 97.17 /
**98.38%** (9838/10000), exact to the published digits (Tables 4, 6). The authors'
released CC-IBP checkpoint reproduces clean accuracy and IBP certification exactly,
99.30% / 94.30%.

### Decomposition of the 1.79 pp gap

| Component | Computation | Size | Share |
|---|---|---|---|
| Verifier (IBP-only → OVAL BaB) | 98.25 − 96.59 | 1.66 pp | **93%** |
| Training (this study vs. authors', same verifier) | 98.38 − 98.25 | 0.13 pp | 7% |

The residual is 13 images out of 10,000. An independent measurement in the opposite direction; the authors' weights under the IBP-on1y verifier, 96.67% against this
study's 96.59% puts the split at 95.5% / 4.5%. The two agree. 

The same decomposition for CC-IBP is even more verifier-dominated. Its IBP-only accuracy of 94.45% against the paper's branch-and-bound figure of 98.43% is a 3.98 pp shortfall, of which branch-and-bound recovers 3.93 pp (98.7%, +393 images).
This leaves 0.05 pp i.e. five images out of 10,000, attributable to training.

### Upgrading the verifier helps the two methods very differently

```
| Model | IBP-only → BaB | images |
|---|---|---|
| Plain IBP baseline | +0.29 pp | +29 |
| MTL-IBP (this study) | +1.66 pp | +166 |
| CC-IBP (this study) | +3.93 pp | +393 |
| MTL-IBP (authors') | +1.71 pp | +171 |
```

The spread runs from +29 images for the IBP-trained baseline to +393 for CC-IBP.This is a 13.6x range in how much branch-and-bound recovers, tracking how far each loss sits from the IBP objective.


| Verifier | Plain IBP | MTL-IBP | leader |
|---|---|---|---|
| IBP only | 97.89 | 96.59 | plain IBP, by 1.30 pp |
| CROWN | 97.89 | 96.93 | plain IBP, by 0.96 pp |
| **OVAL BaB** | 98.18 | **98.25** | **MTL-IBP, by 0.07 pp** |

The reversal is certain for these two networks rather than a point estimate: MTL-IBP's *proven*
9,825 exceeds the baseline's *maximum possible* 9,822 (9,818 verified plus 4 undetermined). The
final margin is 7 images at n = 1 seed, so this orders these two particular networks rather than the
two training methods in general — but the trend across the three rungs, and the 5.7× gain
asymmetry, are far outside the noise floor.

Taken with standard accuracy, MTL-IBP carries **+0.35 pp clean accuracy** *and* equal-or-better
certified robustness, which is the paper's own claim about the accuracy–robustness trade-off —
visible only under a complete verifier.

---

## How the experiments follow from each other

**The observation.** Standard accuracy reproduced to 0.03 pp; certified accuracy did not —> 96.59% against the paper's 98.38%.

**The framing.** A certified-accuracy gap has exactly two possible sources: the model is genuinely
less robust (**H1**, training), or the verifier is weaker and fails to prove robustness that is
present (**H2**, measurement). A verifier returning "cannot prove" has not shown the model is
fragile.

**Experiment 1 — the authors' released checkpoint.** Separating the hypotheses requires varying one
factor while holding the other fixed. The only configuration in which the model is *known* to be the
paper's is the authors' released checkpoint, reported at 98.38% under their verifier. Running those
weights through this study's IBP-only verifier discriminates: ≈98.4% indicates H1, ≈96.6% indicates
H2. **Result: 96.67% → H2.** Its clean accuracy returned 99.25%, matching Table 4 exactly. This confirms that the state dict loaded completely, which is relevant because `utils.py:185` loads with
`strict=False` and a key mismatch would load nothing silently.

**Experiment 2 — CROWN.** "The verifier is weaker" is a relabelling, not an explanation. Verifiers
form a hierarchy: IBP ⊂ CROWN ⊂ branch-and-bound. IBP and CROWN are *incomplete* due to being one bound computation that concedes when inconclusive. Branch-and-bound is *complete* because it splits on unstable
ReLUs and recurses. CROWN therefore answers a specific question: is the gap about **relaxation tightness** or about **search**?
**Result: CROWN rescued 0 images for the plain IBP baseline and 34 for MTL-IBP**, across all 10,000. The gap narrowed but did not close. The answer is search.

The zero is the sharper half. CROWN can never verify *fewer* images than IBP, since `verify.py`
takes `max(CROWN, IBP)` per image. That it verified no *additional* image for an IBP-trained network
means IBP training leaves the IBP bound tight enough that a better relaxation finds nothing left.

**Experiment 3 — branch-and-bound.** It adds the capability CROWN lacks, and in fact *contains*
CROWN: the configuration used specifies β-CROWN as the bounding algorithm inside the search, with
α-CROWN for intermediate bounds. Prediction: it recovers most of the remaining gap and helps MTL-IBP
disproportionately. **Result: confirmed** — +166 images against +29, with the authors' checkpoint
landing exactly on the published 98.38%.

---

## The mechanism

At MNIST ε = 0.1 the paper sets the over-approximation coefficient to **α = 1×10⁻²** (Table 3). With
`loss = α·L_IBP + (1−α)·L_adv`, the objective is **99% adversarial loss and 1% IBP loss**, and the
adversarial term uses a single-step attack at η = 10ε.

The paper's framing is that α sweeps a loss family from the adversarial loss (a *lower* bound on the
worst-case loss, α→0) to the IBP loss (an *upper* bound, α→1), and that spanning this range —
"expressivity" — is what delivers verified robustness.

That predicts the asymmetry observed here. Plain IBP training sits at the α = 1 end and minimizes
the IBP bound directly, so that bound is nearly tight for it and a cheap verifier recovers almost
all its provable robustness. MTL-IBP at α = 0.01 sits near the adversarial end, where nothing in the
objective tightens the IBP relaxation.

Within the MTL / plain-IBP family this gives a clear ordering: plain IBP (α = 1) needs
almost no verifier help, and MTL-IBP (α = 0.01) needs more, which is consistent with the paper's
 §3, "larger α corresponding to less precise verifiers." But α does not transfer across
 loss constructions as a predictor of verification effort: CC-IBP, at ten times
 MTL-IBP's α, required the largest IBP→BaB recovery of the three (). 
Additionally, it also leaves the most amount of images undetermined (9 vs 2 for MTL-IBP).
The coupling between the loss and the verification budget is real; a single (1 − α) formula
 is not. The paper reports IBP and CROWN/IBP for its own models (Table 6, Figure 1), so
 the direction is visible there; this study measures it with an IBP-trained control the
 paper does not include.

### An explanation ruled out

The intuitive answer — that MTL-IBP has more unstable ReLUs — is wrong. `utils.py:243-248` defines
`active` as the fraction of ReLU pre-activations with lower bound > 0 and `inactive` as upper bound
< 0; the remainder are unstable and force relaxation.

| | active | inactive | unstable | IBP `Rob_Loss` |
|---|---|---|---|---|
| Plain IBP | 0.2540 | 0.7203 | 2.57% | 0.0868 |
| MTL-IBP | 0.2021 | 0.7735 | **2.44%** | **0.1318** |

MTL-IBP has *fewer* unstable ReLUs and a 52% higher IBP robust loss. The looseness lies in the
magnitude of the propagated intervals relative to the logit margins, not in the count of unstable
neurons. Two caveats: these are an unweighted mean over ReLU layers and batches, so they summarise
rather than measure the network-wide fraction; and `Rob_Loss` alone cannot distinguish "the bound is
looser" from "the true margins are smaller" — which is why the stronger verifiers were needed.

### What completeness buys

MTL-IBP's soundness interval — the gap between what an attack can break and what a verifier can
prove, inside which the true robustness lies:

| Verifier | certified | interval |
|---|---|---|
| IBP only | 96.59% | 1.77 pp |
| CROWN | 96.93% | 1.43 pp |
| **OVAL BaB** | **98.25%** | **0.02 pp** |

CC-IBP leaves 9 images of 10,000 undetermined at the 1800 s timeout, pinning its true
robust accuracy to [98.38%, 98.47%] — BaB-certified up to attack-survived. The paper's
98.43% falls inside that interval, so the result is consistent with the published
figure rather than 0.05 pp short of it.

Under branch-and-bound only 2 images of 10,000 remain undetermined, pinning MTL-IBP's true robust accuracy to [98.25%, 98.27%].
Both incomplete bounds were loose in opposite directions: IBP-only understated true robustness by 166 images,
while the step-0.1ε PGD-40 overstated it by a handful images it could not break but the 500-iteration MI-FGSM search inside branch-and-bound could.

CC-IBP's interval is wider: 9 images remain undetermined at the 1800 s timeout, pinning its true robust accuracy to [98.38%, 98.47%].
The paper's 98.43% falls inside it, so the result is consistent with the published figure rather than 0.05 pp short.

---

## What this study does and does not establish

```
| Claim | Status |
|---|---|
| Reproduces the paper's standard accuracy | **Yes** — 99.28 vs 99.25 |
| Reproduces the paper's verified robust accuracy | **Yes, with the paper's verifier** — 98.25 vs 98.38 |
| Reproduces the published figure on the authors' own weights | **Yes** — 9,838/10,000, exact |
| Reproduces the paper's IBP baseline | **No such baseline exists in the paper** |
| Reproduces the paper's PGD accuracy | **No PGD column exists for MNIST** |
| MTL-IBP beats plain IBP on clean accuracy | **Not at n = 1** — +0.35 pp |
| MTL-IBP certifies worse under IBP-only | **Yes** — 1.30 pp |
| Reproduces CC-IBP standard accuracy | **Yes** — 99.30 vs 99.30, exact |
| Reproduces CC-IBP under branch-and-bound | **Yes** — 98.38 vs paper 98.43, within 0.05 pp (5 images) |
| Reproduces CC-IBP on the authors' weights (clean, IBP) | **Yes** — 99.30 / 94.30, exact |
| CC-IBP depends on the verifier more than MTL-IBP | **Yes** — IBP→BaB +393 images vs +166 |
| The shortfall was the verifier, not training | **Yes, measured twice** — 93% / 7% |
| Unstable-ReLU count explains the asymmetry | **No** — ruled out above |
| The verifier changes which method looks better | **Yes** — plain IBP leads by 1.30 pp under IBP-only, trails by 0.07 pp under BaB |
| CROWN closes the gap | **No** — +0 images for plain IBP, +34 for MTL-IBP |
| The paper's stated 5e-5 learning rate is a typo | **Plausible inference, not tested** |
| MTL-IBP is superior to IBP training in general | **Not established** — one seed, one setting, 7-image margin |
```
---

## Repository layout

```
.
├── README.md
├── LICENSE                       MIT, covering this repository's own contents
├── THIRD_PARTY.md                upstream projects, pinned commits, licences
├── environment/
│   ├── setup.sh                  rebuild the environment from scratch
│   └── versions.txt              pip freeze from the machine that produced these results
├── commands/                     every run, as executed
│   ├── 01_train_ibp_baseline.sh
│   ├── 02_train_mtlibp.sh
│   ├── 03_eval_ibp_only.sh       rung 1
│   ├── 04_verify_crown.sh        rung 2
│   ├── 05_verify_bab.sh          rung 3
│   └── 06_run_all.sh
├── scripts/
│   ├── export_perimage.py        pickle verdicts -> CSV (the console never prints these)
│   ├── make_results_table.py     CSVs -> the results table above
│   └── clean_logs.sh             strip tqdm carriage returns from tee'd logs
├── logs/                         training logs, verbatim
├── results/                      evaluation output and per-image verdicts
├── figures/
│   ├── verifier_ladder.png
│   └── make_verifier_ladder.py
└── docs/
    └── SETUP.md                  environment build, and the errors hit on the way
```

**This repository contains no copied upstream source code.** The upstream projects are cloned at
pinned commits by `environment/setup.sh`; what is version-controlled here is the experimental
protocol, the commands as executed, the raw logs, the per-image results and the analysis. No
upstream file was modified — every result comes from stock code invoked with the arguments in
`commands/`.

---

## Trained models

Three checkpoints are attached to the [v1.0 release] (https://github.com/aryastark08/p023-expressive-losses-reproduction/releases/tag/v1.0).
They are 152 MB each, over GitHub's 100 MB per-file limit for committed files, so they are
distributed as release assets rather than tracked in git.

| Model | Download | Size |
|---|---|---|
| Plain IBP baseline, MNIST ε = 0.1 | [`mnist_eps0.1_ibp_baseline.pt`](https://github.com/aryastark08/p023-expressive-losses-reproduction/releases/download/v1.0/mnist_eps0.1_ibp_baseline.pt) | 152 MB |
| MTL-IBP (α = 1e-2), MNIST ε = 0.1 | [`mnist_eps0.1_mtlibp_alpha1e-2.pt`](https://github.com/aryastark08/p023-expressive-losses-reproduction/releases/download/v1.0/mnist_eps0.1_mtlibp_alpha1e-2.pt) | 152 MB |
| CC-IBP (α = 1e-1), MNIST ε = 0.1 | [`mnist_eps0.1_ccibp_alpha1e-1.pt`](https://github.com/aryastark08/p023-expressive-losses-reproduction/releases/download/v1.0/mnist_eps0.1_ccibp_alpha1e-1.pt) | 152 MB |

```
c2c78b5d4fcb684958b3ac4ad3717dfa535907d98edae5758b8f11bc5215612e  mnist_eps0.1_ibp_baseline.pt
bf8efbc3a5a8117bc882f6c1cf4eebcf0390daa2fd4de8c00b7691ad3d5af393  mnist_eps0.1_mtlibp_alpha1e-2.pt
a113d7c9b846bfe31c6dfada1d6dd47de4b77a6aa42649267bf3da555902e71c  mnist_eps0.1_ccibp_alpha1e-1.pt
```

These are the files written by `commands/01_train_ibp_baseline.sh` and
`commands/02_train_mtlibp.sh`, `commands/07_train_ccibp.sh` renamed from `cnn_fast_<timestamp>_ckpt_last`; the contents are
unmodified and the checksums above match the originals byte for byte.

The authors' released MTL-IBP checkpoint is not redistributed here; it is available from the
upstream README's model table:
`https://sail.doc.ic.ac.uk/data/expressive-losses-models-iclr24/mnist-0.1-mtlibp.pt`

Each checkpoint carries `epoch`, `state_dict` and `optimizer` keys and loads with `--load <path>`.
Note `utils.py:185` loads with `strict=False`: a key-name mismatch loads nothing and raises no error, so validate any load by checking clean accuracy first. 98.93% for the baseline, 99.28% for MTL-IBP.

---

## Reproducing

```bash
git clone https://github.com/aryastark08/p023-expressive-losses-reproduction.git && cd https://github.com/aryastark08/p023-expressive-losses-reproduction.git
./environment/setup.sh            # ~10 min; clones upstream at pinned commits
source ~/p023/venv/bin/activate
./commands/06_run_all.sh          # ~12 h end to end
```

Or step by step — training first, with MNIST downloading automatically on the first run:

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

and the aggregation:

```bash
python scripts/export_perimage.py expressive-losses results crown
python scripts/export_perimage.py expressive-losses results bab
python scripts/make_results_table.py
python figures/make_verifier_ladder.py
```

Hardware: NVIDIA RTX 4060 Laptop (8 GB) under WSL2, CUDA 11.8. Total compute ≈ 12 h.
Environment build and troubleshooting: **[`docs/SETUP.md`](docs/SETUP.md)**.

---

## Experimental setup

Confirmed from this study's own `train.log` against the paper's Table 3 and Appendix F.2.

| Parameter | This study | Paper | Match |
|---|---|---|---|
| α (`mtlibp_coeff`) | 1e-2 | 1 × 10⁻² | yes |
| ℓ1 (`l1_coeff`) | 1e-5 | 1 × 10⁻⁵ | yes |
| Training attack | 1 step, size 10.0 | 1 step, η = 10.0ε | yes |
| ε_train | 0.2 (`--train-eps-mul 2.0`) | 0.2 | yes |
| Epochs | 70 | 70 | yes |
| Warm-up + ramp-up | `start=1,length=20` | 0 + 20 | yes |
| LR decay | 50, 60 at factor 0.2 | 50, 60 at 0.2 | yes |
| Batch size | 256 | 256 | yes |
| Gradient clipping | 10.0 | 10 | yes |
| Shi et al. regularizer | λ = 0.5, 20 epochs | 0.5 (MNIST) | yes |
| Initialization | `manual_init`, `init_method=ibp` | Shi et al. low-variance Gaussian | yes |
| **Learning rate** | **5e-4** | **5 × 10⁻⁵** | **no — see Deviations** |
| Optimizer | Adam (β 0.9/0.999, eps 1e-8, wd 0) | **not stated in the paper** | n/a |
| Seed | 100 (from `config/defaults.json`) | not stated | n/a |

The optimizer is a gap recovered from the artifact: Appendix F.2 gives learning rate, batch size,
clipping, initialization and regularization but never names the optimizer. It is Adam.

### The control matches on every argument but the loss

Diffing the two training runs' argument namespaces, exactly five fields differ: `mtlibp`,
`mtlibp_coeff`, `train_att_n_steps`, `train_att_step_size`, and `dir`. Everything else is identical,
including `seed = 100`, so both runs share initialization and data ordering. The first two
differences are the loss; the next two are required by it, since plain IBP has no adversarial term
and therefore needs no attack; the last is bookkeeping.

The two runs' argument namespaces differ in exactly those five fields, but the effective
objective differs in three ways the arguments do not show: the loss itself; the ℓ1
penalty, which `train.py:173` applies only in the expressive-loss branch and silently
ignores for plain IBP even though `--l1_coeff` is passed; and the BatchNorm statistics
used inside the IBP bound, which come from the adversarial batch for the expressive
losses and the clean batch for plain IBP. Read it as the standard IBP recipe against the
MTL-IBP recipe, not a single-variable α ablation.

The paper provides no equivalent control. Its Table 4 `IBP*` row is attributed to Mao et al. (2024)
and the asterisk denotes a network **4× wider** than the paper's own architecture, so comparing
against it would confound the loss with model capacity.

---

## Deviations from the paper

| Deviation | Reason | Impact |
|---|---|---|
| PyTorch 2.0.1 + CUDA 11.8 (upstream README: Python 3.7, PyTorch 1.11 / CUDA 11.3) | no 1.11 build supports the RTX 4060 | none observed — see below |
| Learning rate **5e-4**, the code default (paper Appendix F.2 states **5e-5**) | followed the released command, which passes no `--lr` | none measurable — see below |
| auto_LiRPA pinned to `2553832` | the upstream README pins no commit, so the original build is not reproducible | makes this study reproducible; a deviation only in that the paper specifies nothing |
| Single seed (100) | matches the paper's MNIST methodology — Appendix G.8 repeats only CIFAR-10 ε=8/255 | differences below ~0.3 pp not treated as meaningful |
| `--ib_batch_size 512` (README: 2000) | memory, on an 8 GB card | not a method parameter; does not change verdicts |
| IBP-only and CROWN reported alongside BaB | the paper reports IBP and CROWN/IBP for its own models (Table 6); this study adds them for an IBP-trained control | the weaker
rungs are sound but looser, so those figures are valid lower bounds |

### On the learning rate

The paper's Appendix F.2 states 5 × 10⁻⁵ for all experiments. The upstream README's MNIST command
passes no `--lr`, and `argparser.py:50` defaults to **5 × 10⁻⁴**; neither `config/defaults.json` nor
`config/mnist_0.1.json` sets one. The released command therefore trains at ten times the stated
rate. This study followed the released command.

Evidence that this did not affect the outcome:

| | this study (5e-4) | authors' | difference |
|---|---|---|---|
| clean accuracy | 99.28% | 99.25% | 0.03 pp |
| BaB-certified | 98.25% | 98.38% | 0.13 pp |
| weight norm | 36.87 | 36.72 | 0.4% |
| IBP `Rob_Loss` | 0.1318 | 0.1287 | 2.4% |
| unstable ReLUs | 2.44% | 2.38% | 0.06 pp |

A genuine 10× learning-rate difference producing networks this similar would be surprising. The
economical reading is that the released checkpoints were produced by the released commands — also at
5e-4 — making the Appendix F.2 figure a typographical error. This is inference, not proof; the
alternative is that training is insensitive to learning rate across this range. Re-training at 5e-5
(≈2.6 h for both models) would settle it and was not performed.

### On the software stack

Two independent code paths compute IBP bounds — `train.py --verify` in batches of 256, and
`verify.py` one image at a time — and they agree exactly on all three checkpoints (97.89% / 96.59% /
96.67%), as do clean accuracies. The authors' checkpoint also reproduces the paper's published
standard accuracy of 99.25% exactly. Together these indicate the PyTorch substitution introduced no
behavioural deviation.

---

## Implementation notes

Behaviours of the upstream code that cost time and are not documented in its README.

- **`--method=fast` is required even for evaluation.** `argparser.py:145` defaults `--method` to
  `None`, and `train.py:265` builds `args.model + "_" + args.method`, which executes in verify mode
  too. Omitting it raises `TypeError: can only concatenate str (not "NoneType")`. What `fast`
  selects (`override_neurips2021`) is `args.reg = args.manual_init = True`; both are inert at
  evaluation time.
- **`train.py --verify` always uses IBP**, regardless of `--bounding_algorithm` — `train.py:66`:
  `bounding_algorithm = "IBP"  # at eval time always use IBP`. Tighter certification requires
  `verify.py`.
- **`--verify` writes no log file.** `train.py:19-20` attaches the file handler only when *not*
  verifying, so evaluation output reaches the console alone — always pipe through `tee`. The upside:
  the existence of a `train.log` proves a run was training, making it an authoritative provenance
  record.
- **`trained_models_info.txt` accumulates entries for runs that saved nothing.** `train.py:336-340`
  appends unconditionally, including on `--verify` runs, naming a checkpoint built from a fresh
  timestamp. A line is reliable only if the file it names exists on disk.
- **Evaluation runs inherit unrelated defaults** (`num_epochs=160`, `train_eps_mul=1.0`,
  `num_reg_epochs=81`, `scheduler_opts='start=2,length=80'`). All are inert: `train_eps_mul` applies
  only under `if train:`; epoch and milestone values are training-loop only; `num_reg_epochs` gates
  `reg = t <= num_reg_epochs` with `t = 10000`; and `epsilon_clipping` forces
  `eps = eps_scheduler.get_max_eps()` when not training. Confirmed empirically.
- **`verify.py` needs oval-bab importable even with `--crown_ver`**, because `ver_utils` imports
  `tools.bab_tools.*` at module load. Install it with `--no-deps` or pip resolves a newer torch and
  replaces the working CUDA build.
- **`verify.py` runs are not resumable.** `verify.py:107-112` loads the cached per-image pickle and
  then recomputes unconditionally; there is no skip condition. Totals are always freshly computed, so
  this is a cost rather than a correctness issue, but long runs should be chunked with
  `--start_idx` / `--end_idx`.
- **The per-image cache directory is keyed on a truncated path** — `verify.py:70`:
  `ver_logdir = args.load.split(".")[0] + '_ver'`, split at the *first* dot. Two checkpoints inside
  one directory would share a cache directory and the later run would overwrite the earlier records.
- **A branch-and-bound run overwrites `ver_ok`** in pickles written by an earlier CROWN run, changing
  its meaning from "CROWN verified" to "BaB verified". Export per-stage results before advancing.
- **`load_state_dict(..., strict=False)`** at `utils.py:185` means a key-name mismatch loads nothing
  and raises no error. Validate any checkpoint load by checking clean accuracy first.

---

## Limitations and further work

This study covers two of the 16 configurations in Table 3: MTL-IBP and CC-IBP at MNIST ε = 0.1, each under three verifiers, with a matched plain-IBP control. 
It does not test Exp-IBP (the paper gives no MNIST configuration for it), any larger radius, or any other
dataset, and it does not reproduce the α ablation that is the paper's own central argument.

Ranked by what each would add:

1. **α ablation at ε = 0.1** — training at several α values and certifying each at all three rungs
   would turn the α–verifier coupling from an inference into a measured curve. ~85 min per value;
   each run needs its own `--dir`, per the cache-keying note above.
2. **ε = 0.3** (α = 8×10⁻², ℓ1 = 1×10⁻⁶, `--train-eps-mul 1.334`). The higher α predicts a *smaller*
   verifier gap — a falsifiable consequence of the mechanism above.
3. **Re-training at 5e-5**, to settle whether Appendix F.2 is an erratum.
4. **Multiple seeds** — three per method would make the 7-image final margin interpretable.
5. **CIFAR-10 2/255**, where IBP bounds degrade considerably faster, to test whether the coupling
   strengthens with problem difficulty.

---

## Licence and attribution

This repository's own contents are MIT-licensed (see `LICENSE`). It redistributes no upstream code;
see **[`THIRD_PARTY.md`](THIRD_PARTY.md)** for the upstream projects, their pinned commits and their
licences — `expressive-losses` (MIT, © 2024 Alessandro De Palma), `auto_LiRPA`, and `oval-bab`
(MIT, © 2021 oval-group).
