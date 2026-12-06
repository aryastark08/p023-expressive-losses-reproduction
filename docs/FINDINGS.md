# P023 — Findings and Evidence Record

**Last updated:** 2026-12-05
**Paper:** De Palma, Bunel, Dvijotham, Kumar, Stanforth, Lomuscio.
*Expressive Losses for Verified Robustness via Convex Combinations.* ICLR 2024. arXiv:2305.13991v3
**Code:** `alessandrodepalma/expressive-losses` @ `3df64fa` (= repo HEAD as of 2026-12-03)
**Scope:** MNIST, ε = 0.1, CNN7. MTL-IBP vs. a self-trained plain-IBP control.

This is the provenance record: every number, where it came from, and what it does and does not
support. Use it as the source for the README results section and the slide figures. The slide
*prose* is yours to write — this gives you the facts to write it from.

---

## 1. Status

| Item | State |
|---|---|
| MTL-IBP trained, α = 1e-2 | **done**, verified from log |
| Plain-IBP control trained, matched | **done**, verified from log |
| Both evaluated, IBP-only certification | **done**, re-measured 2026-12-05 |
| Checkpoint save/load round-trip confirmed | **done** |
| Authors' released checkpoint under my verifier | **done** — decisive, see §4 |
| CROWN certification, all three checkpoints, full test set | **done** |
| OVAL BaB, all three checkpoints, full test set | **done** — paper's number reproduced exactly |
| α ablation | not started, optional |

---

## 1b. The investigation — narrative spine

The order of experiments was not arbitrary. Each one answered a question the previous one raised.
This is the reasoning to present; the results tables below are its evidence.

### The observation

Clean accuracy reproduced the paper to 0.03 pp. Certified accuracy did not: **96.59% against the
paper's 98.38%**, a gap of 1.79 pp. Explaining that gap became the project.

### The conceptual move

**Certified accuracy is not a property of a model. It is a property of a (model, verifier) pair.**
A verifier that fails to prove robustness has not shown the model is fragile — only that it could
not tell. So a certified-accuracy gap has exactly two possible sources:

- **H1 — training:** my model is genuinely less robust than theirs.
- **H2 — measurement:** my verifier is weaker than theirs.

Every experiment after this exists to separate those two.

### Experiment 1 — the authors' checkpoint. *Is this H1 or H2?*

To separate the hypotheses, vary one factor and hold the other fixed. The only configuration in
which the model is *known* to be the paper's is their released checkpoint, which the paper reports
at 98.38% under its own verifier. Running those exact weights through my verifier discriminates:
~98.4% would mean my verifier is fine and my training is at fault (H1); ~96.6% would mean their
model behaves like mine under my verifier (H2).

**Result: 96.67% → H2.** Decomposition: 1.71 pp verifier (95.5%), 0.08 pp training (4.5%). The
residual is 8 images, inside the paper's own σ of 0.29 pp — my training is indistinguishable from
theirs.

### Why H2 happens — the mechanism, from the paper's own theory

"The verifier is weaker" is a relabelling, not an explanation. The mechanism is α. At MNIST ε=0.1
the paper sets **α = 1×10⁻²**, so MTL-IBP's objective is 99% adversarial loss and 1% IBP loss —
nothing in it tightens the IBP relaxation. The plain-IBP baseline optimizes the IBP bound
*directly*, so IBP certification is near-tight for it by construction.

That predicts an asymmetry, confirmed two independent ways:

- **Soundness interval** (PGD − certified, the region where robustness is undetermined):
  0.36 pp for IBP, 1.77 pp for MTL-IBP — **4.9×**.
- **Training trajectories** (§7): IBP's certified accuracy plateaus at 97.07% by **epoch 20**;
  MTL-IBP is still at **86.19% at epoch 50**.

### Experiment 2 — CROWN. *How much verifier strength does it take?*

Verifiers form a hierarchy: IBP ⊂ CROWN ⊂ BaB. IBP and CROWN are **incomplete** — a one-shot bound
that shrugs when inconclusive. BaB is **complete** — it splits on unstable ReLUs and recurses.
CROWN is the middle rung: strictly tighter than IBP, far cheaper than BaB.

So CROWN answers a sharp question: **is the gap about relaxation tightness, or about search?** If a
tighter one-shot bound closes it, tightness was the issue. If not, then no single convex relaxation
suffices however good, and case-splitting is required.

**Result (first 1000 images, identical for both models): CROWN left 23 undecided for MTL-IBP
against 8 for IBP.** The asymmetry persists; the gap does not close. **So it is search, not
tightness.**

### Experiment 3 — BaB. *The falsifiable prediction*

BaB adds exactly the capability CROWN lacks. Prediction: it recovers most of the remaining gap, and
helps MTL-IBP far more than the IBP baseline, whose curve was already nearly flat because a cheap
verifier had seen almost all it had. Note BaB *contains* CROWN — the paper's config specifies
β-CROWN as the bounding algorithm inside the search, α-CROWN for intermediate bounds. BaB is CROWN
in a loop with branching.

**Result: confirmed, and the ranking reverses.** BaB lifts MTL-IBP by 1.66 pp (96.59 → 98.25) and
the IBP baseline by only 0.29 pp (97.89 → 98.18) — a **5.7× asymmetry**. The authors' checkpoint
lands on **98.38%**, the paper's published figure, exact to four digits.

### Conclusion

α does not only trade accuracy against robustness — it determines **how much verification effort is
needed to see that robustness**. At α = 0.01, complete search is required; relaxation tightening
does not substitute. So α and the verification budget are coupled design choices, which the paper
does not state.

### Honesty note for the presentation

Do not claim a three-rung ladder was designed up front. The accurate and stronger version: *my
first certified numbers were IBP because `train.py`'s evaluation path forces IBP regardless of
flags (line 66); when I saw the gap, I recognised that certified accuracy is a (model, verifier)
property and designed experiments to separate those.*

---

## 2. Results — canonical table

All four of my rows measured 2026-12-05 with the **identical** command on both checkpoints
(see §5.2). MNIST test set, n = 10,000, ε = 0.1.

| Model | Clean [%] | PGD-40 [%] | IBP-certified [%] | PGD − certified | wnorm |
|---|---|---|---|---|---|
| Model | Clean | PGD-40 | **IBP only** | **CROWN** | **OVAL BaB** | undetermined |
|---|---|---|---|---|---|---|
| IBP baseline (mine) | 98.93 | 98.25 | 97.89 | 97.89 | **98.18** | 4 |
| MTL-IBP (mine) | 99.28 | 98.36 | 96.59 | 96.93 | **98.25** | 2 |
| MTL-IBP (authors' weights, my pipeline) | 99.25 | — | 96.67 | 97.17 | **98.38** | 4 |
| MTL-IBP (paper, Table 4) | 99.25 | — | — | — | **98.38** | — |

All three BaB runs used the paper's exact settings: `cnn7_naive_noearly.json`, 1800 s timeout,
early termination disabled. "Undetermined" counts images BaB could neither verify nor falsify
within the budget — so these are *true* robust accuracies to within 2–4 images, not lower bounds.

**Gain from upgrading the verifier** (IBP-only → BaB): IBP baseline **+29 images (0.29 pp)**,
MTL-IBP **+166 (1.66 pp)**, authors' **+171 (1.71 pp)**. A **5.7× asymmetry**.

### The crossover

| Verifier | IBP baseline | MTL-IBP | leader |
|---|---|---|---|
| IBP only | 97.89 | 96.59 | plain IBP, by 1.30 pp |
| CROWN | 97.89 | 96.93 | plain IBP, by 0.96 pp |
| **OVAL BaB** | 98.18 | **98.25** | **MTL-IBP, by 0.07 pp** |

And the reversal is **certain for these two networks, not merely a point estimate**: MTL-IBP's
*proven* 9,825 exceeds the IBP baseline's *maximum possible* 9,822 (9,818 verified plus 4
undetermined). Even in the worst case for MTL-IBP and the best case for the baseline, MTL-IBP wins.

Two caveats to state with it. The margin is 7 images and n = 1 seed, so this orders *these two
networks*, not the two training methods in general. But the direction of the trend across the
three rungs — and the 5.7× gain asymmetry — is far outside noise.

### Superseded table (IBP-only only, kept for the audit trail)

| Model | Clean [%] | PGD-40 [%] | IBP-certified [%] | PGD − certified | wnorm |
|---|---|---|---|---|---|
| IBP baseline (mine) | 98.93 | 98.25 | 97.89 | **0.36 pp** | 140.12 |
| MTL-IBP (mine) | 99.28 | 98.36 | 96.59 | **1.77 pp** | 36.87 |
| MTL-IBP, **authors' released checkpoint**, my verifier | 99.25 | 98.48 | **96.67** | **1.81 pp** | 36.72 |
| MTL-IBP, paper (same checkpoint, OVAL BaB) | 99.25 | — | 98.38 | — | — |

The third row is the decisive measurement: the **authors' own weights**, evaluated with **my
IBP-only verifier**. Its clean accuracy of 99.25 matches the paper's Table 4 figure exactly, which
confirms both that the state dict loaded completely (important, because `utils.py:185` uses
`strict=False` and would fail silently) and that this is the Table 4 MTL-IBP model.

Raw meter output, for traceability (the meter reports *errors*; accuracy = 1 − error):

| | `Err` | `Adv_Err` | `Rob_Err` | `CE` | `Rob_Loss` |
|---|---|---|---|---|---|
| IBP | 0.0107 | 0.0175 | 0.0211 | 0.0367 | 0.0868 |
| MTL-IBP | 0.0072 | 0.0164 | 0.0341 | 0.0214 | 0.1318 |
| MTL-IBP (authors') | 0.0075 | 0.0152 | 0.0333 | 0.0233 | 0.1287 |

### Derived quantities

- **Standard accuracy reproduces the paper:** 99.28 vs 99.25, a difference of 0.03 pp (3 images).
- **Certified accuracy does not, under IBP-only:** 96.59 vs 98.38, a gap of **1.79 pp**.
- **Certified accuracy, my two models:** MTL-IBP trails IBP by **1.30 pp** — the reverse of the
  paper's BaB-based ranking.
- **Soundness interval ratio:** 1.77 / 0.36 = **4.9×**. MTL-IBP's true robustness is far less
  pinned down by an IBP-only verifier than the IBP baseline's is.

### Decomposition of the 1.79 pp gap

Because the authors' checkpoint was measured with my verifier, the gap splits cleanly:

| Component | Computation | Size | Share |
|---|---|---|---|
| **Verifier** (IBP-only vs OVAL BaB) | 98.38 − 96.67 | **1.71 pp** | **95.5%** |
| **Training** (my model vs authors') | 96.67 − 96.59 | **0.08 pp** | **4.5%** |
| Total | 98.38 − 96.59 | 1.79 pp | 100% |

The residual training difference is **8 images out of 10,000** — well inside the paper's own
reported run-to-run σ of 0.29 pp for verified accuracy (§6.4). So my training is not
statistically distinguishable from the authors', and essentially the entire discrepancy is the
choice of verifier.

---

## 3. Corrections to earlier figures

Recorded deliberately — a reproduction study that revises its own numbers should say so.

| Quantity | Earlier | Corrected | Why |
|---|---|---|---|
| IBP PGD-40 | 98.34 | **98.25** | Re-measured with documented flags |
| MTL-IBP PGD-40 | 98.49 | **98.36** | Re-measured with documented flags |
| MTL-IBP soundness interval | 1.90 pp | **1.77 pp** | Follows from the above |
| IBP soundness interval | 0.45 pp | **0.36 pp** | Follows from the above |

Clean and certified accuracy reproduced to the digit for both models, so the discrepancy was
isolated to the attack. `--test_att_n_steps` defaults to `None` (`argparser.py:113`), so an
earlier evaluation that omitted it would not have run the same attack. The 2026-12-05 figures
used identical, recorded settings on both models and are the ones to publish.

**Also withdrawn:** an earlier draft compared the IBP baseline against the paper's `IBP*` row
(98.86 / 98.23). That row is attributed to **Mao et al. (2024)**, and the paper's asterisk denotes
a network **4× wider** than its own architecture. It is not a valid comparator. See §6.2.

---

## 4. The central finding

**α = 1 × 10⁻² for MTL-IBP at MNIST ε = 0.1**, confirmed from my own training log and matching the
paper's Table 3. With `loss = α·L_IBP + (1−α)·L_adv`, that makes the objective **99% adversarial
loss and 1% IBP loss**, trained with a *single-step* attack (`--train_att_n_steps 1`).

The paper's own thesis is that α sweeps a loss from the adversarial end (α→0, a lower bound on the
worst-case loss) to the verified/IBP end (α→1, an upper bound). So:

- Plain IBP training sits at the **α = 1 end**. It directly minimizes the IBP bound, so that bound
  is nearly tight for it — an IBP-only verifier recovers almost all its provable robustness.
  Soundness interval: 0.36 pp.
- MTL-IBP at α = 0.01 sits near the **adversarial end**. Nothing in its objective tightens the IBP
  relaxation. Soundness interval: 1.77 pp, 4.9× wider.

**Therefore the required verifier strength scales with (1 − α).** A low-α expressive loss buys
accuracy and empirical robustness but shifts cost from training to verification — the paper pairs
α = 0.01 with branch-and-bound at 1800 s per input. One-line thesis: **the loss and the verifier
are not independent choices.**

### Status of this claim: MEASURED

Originally a hypothesis; the authors'-checkpoint experiment settled it. Evaluating the **authors'
own released MTL-IBP weights** with **my IBP-only verifier** gives 96.67% — against the 98.38% the
paper reports for that identical checkpoint under OVAL BaB. So **95.5% of the discrepancy is
attributable to the verifier and 4.5% (8 images, inside the paper's own σ) to training.** See the
decomposition in §2.

The falsification test was explicit and it passed: had the authors' checkpoint returned ~98.4%
under IBP-only, the gap would have been in my trained model and the learning rate would have been
the suspect. It returned 96.67%.

Three further measurements point the same way, each independent of the others:

- **Soundness intervals.** 0.36 pp (IBP) vs 1.77 pp (MTL-IBP), a 4.9× ratio, with 1.81 pp for the
  authors' checkpoint — i.e. the authors' model shows the *same* wide interval as mine.
- **Training dynamics.** §7: IBP-certified accuracy plateaus by epoch 20 for the IBP baseline and
  is still at 86.19% at epoch 50 for MTL-IBP. The two losses relate to the IBP bound completely
  differently throughout training, not just at the end.
- **`train.py:65-66`.** The evaluation path forces IBP regardless of `--bounding_algorithm`, so the
  tool I used provably cannot report anything tighter.

### One explanation already ruled out

The obvious guess — "MTL-IBP has more unstable ReLUs" — is **wrong**, and I can show it.
`utils.py:243-248` defines `active` as the fraction of ReLU pre-activations with lower bound > 0
and `inactive` as upper bound < 0; the remainder are unstable and force relaxation.

| | active | inactive | unstable | IBP `Rob_Loss` |
|---|---|---|---|---|
| IBP | 0.2540 | 0.7203 | 2.57% | 0.0868 |
| MTL-IBP | 0.2021 | 0.7735 | **2.44%** | **0.1318** |

MTL-IBP has *fewer* unstable ReLUs yet a 52% higher IBP robust loss. So the looseness lives in the
magnitude of the propagated intervals relative to the logit margins, not in the count of unstable
neurons.

Two caveats to state with it: these fractions are an unweighted mean over ReLU layers and batches
(`meter.update` is called per node with no size weighting), so they summarise rather than measure
the network-wide neuron fraction; and a higher `Rob_Loss` alone cannot separate "the bound is
looser" from "the true margins are smaller" — which is precisely why CROWN and BaB are needed.

---

## 5. Experimental setup

### 5.1 Environment

| Component | Mine | Paper / README |
|---|---|---|
| Python | 3.10.21 | 3.7 |
| PyTorch | 2.0.1+cu118 | 1.11.0 + cudatoolkit 11.3 |
| auto_LiRPA | `KaidiXu/auto_LiRPA` @ `2553832` | `KaidiXu/auto_LiRPA`, **no commit pinned** |
| GPU | RTX 4060 Laptop (8 GB), WSL2 | not stated |
| Package manager | uv 0.12.16 | conda |

The repository does not pin auto_LiRPA, so the `2553832` pin is **my decision**, not the paper's.
It makes my run reproducible where the original is not. Present it as a deliberate improvement,
not as following the paper.

### 5.2 Commands actually run

Training — MTL-IBP (the README's MNIST-0.1 command, verbatim):

```bash
python train.py --method=fast --dir=model_mnist/mtlibp_eps0.1 \
  --scheduler_opts=start=1,length=20 --lr-decay-milestones=50,60 --num-epochs=70 \
  --config=config/mnist_0.1.json --model=cnn \
  --train_att_n_steps 1 --train_att_step_size 10.0 \
  --test_att_n_steps 40 --test_att_step_size 0.1 \
  --mtlibp --l1_coeff 1e-5 --mtlibp_coeff 1e-2 \
  --test-interval 10 --train-eps-mul 2.0 --disable_train_tf32
```

Training — IBP control: identical, with `--mtlibp --mtlibp_coeff 1e-2 --train_att_n_steps 1
--train_att_step_size 10.0` removed and `--dir=model_mnist/ibp_eps0.1`.

Evaluation (both checkpoints, 2026-12-05):

```bash
python train.py --verify --method=fast --config=config/mnist_0.1.json --model=cnn \
  --test_att_n_steps 40 --test_att_step_size 0.1 --load <checkpoint> \
  2>&1 | tee results/eval_<model>_ibponly.txt
```

### 5.3 Hyperparameters — mine vs. the paper

Confirmed from my own `train.log` against the paper's Table 3 and Appendix F.2.

| Parameter | Mine | Paper | Match |
|---|---|---|---|
| α (`mtlibp_coeff`) | 1e-2 | 1 × 10⁻² | yes |
| ℓ1 (`l1_coeff`) | 1e-5 | 1 × 10⁻⁵ | yes |
| Training attack | 1 step, size 10.0 | 1 step, η = 10.0ε | yes |
| ε_train (`train_eps_mul`) | 2.0 → 0.2 | 0.2 | yes |
| Epochs | 70 | 70 | yes |
| Warm-up + ramp-up | `start=1,length=20` | 0 + 20 | yes |
| LR decay | 50, 60 @ factor 0.2 | 50, 60 @ 0.2 | yes |
| Batch size | 256 (from config) | 256 | yes |
| Gradient clipping | 10.0 | 10 | yes |
| Shi et al. reg λ | 0.5, 20 epochs | 0.5 (MNIST) | yes |
| Init | `manual_init`, `init_method=ibp` | Shi et al. low-variance Gaussian | yes |
| **Learning rate** | **5e-4** | **5 × 10⁻⁵** | **NO — see §6.3** |
| Optimizer | Adam (β 0.9/0.999, eps 1e-8, wd 0) | **not stated in paper** | n/a |
| Seed | 100 (from `config/defaults.json`) | not stated | n/a |
| `grad_acc_steps` | 1 | n/a | no deviation |

The optimizer is a gap I filled from the artifact: Appendix F.2 gives learning rate, batch size,
clipping, initialization and regularization but never names the optimizer. It is Adam.

### 5.4 The control is clean — one variable

Diffing the two runs' argument namespaces, **exactly five fields differ**:

| Field | IBP | MTL-IBP |
|---|---|---|
| `mtlibp` | False | True |
| `mtlibp_coeff` | 0 | 0.01 |
| `train_att_n_steps` | None | 1 |
| `train_att_step_size` | 0.25 (default, unused) | 10.0 |
| `dir` | `ibp_eps0.1` | `mtlibp_eps0.1` |

Everything else is identical, **including `seed=100`** — so same initialization, same data order.
The first two differences *are* the loss; the next two are *required by* it (plain IBP has no
adversarial term, so it needs no attack); the last is bookkeeping.

This is a stronger control than the paper has for any of its own MNIST comparisons, and it is the
complete answer to "how do you know the difference comes from the loss?"

### 5.5 Runtimes

| Run | Wall clock |
|---|---|
| IBP baseline, 70 epochs | 71 min |
| MTL-IBP, 70 epochs | 83 min |
| Smoke test, 2 epochs | 6 min |
| Single evaluation pass | ~43 s |

MTL-IBP's 17% overhead is the one-step attack. Epochs 1–20 run ~33% slower than 21–70 because the
Shi et al. regularizer is active during ramp-up (`num_reg_epochs=20`).

---

## 6. Deviations, with justification

### 6.1 IBP-only certification instead of OVAL BaB

The paper certifies with branch-and-bound in the OVAL framework using α-β-CROWN bounding, at a
**1800 s timeout per input**, with a 40-step PGD and 500-step MI-FGSM adversarial search, and
**early termination disabled** on MNIST (`bab_configs/cnn7_naive_noearly.json`,
`"early_terminate": false`).

I certified with IBP bounds only. This is **sound but much looser**, so every certified figure of
mine is a valid lower bound on what BaB would report.

Hard evidence that `train.py --verify` cannot do otherwise — `train.py:65-66`:

```python
else:
    att_n_steps = args.test_att_n_steps
    att_step_size = args.test_att_step_size
    bounding_algorithm = "IBP"  # at eval time always use IBP
```

`--bounding_algorithm CROWN-IBP` is silently ignored on this path; it only takes effect inside the
`if train:` branch.

**Cost of closing it is smaller than it looks.** `verify.py` runs BaB only on images that survive
PGD *and* that CROWN/IBP cannot prove — misclassified, PGD-broken and CROWN-proved images all
`continue` before `run_oval_bab`. My own numbers bound the work:

| Model | survive PGD | IBP proves | ⟹ BaB candidates |
|---|---|---|---|
| IBP baseline | 9,825 | 9,789 | **≤ 36** |
| MTL-IBP | 9,836 | 9,659 | **≤ 177** |

Roughly 213 BaB invocations across both models, not 20,000 — and fewer once CROWN prunes further.
Note that this table already shows the asymmetry in units of images.

### 6.2 Self-trained IBP baseline

The paper reports **no plain-IBP baseline from its own pipeline on MNIST** — no row in Table 3
(hyperparameters) or Table 4 (results). Its `IBP*` row is Mao et al. (2024) on a 4× wider network.
Comparing MTL-IBP's CNN7 against a 4× wider IBP network confounds loss with capacity, so I trained
a same-architecture, same-schedule, same-seed control (§5.4).

**Consequence:** my IBP row has no paper counterpart and must never be presented as reproducing one.

### 6.3 Learning rate 5e-4 instead of the paper's 5e-5

Appendix F.2 states 5 × 10⁻⁵ for all experiments, decayed twice by 0.2. The README's MNIST-0.1
command passes no `--lr`, and `argparser.py:50` sets `default=5e-4`. Neither `config/defaults.json`
nor `config/mnist_0.1.json` sets a learning rate. My logs confirm `lr=0.0005` in both the namespace
and the Adam printout.

So **the released command trains at 10× the paper's stated learning rate.** This is a discrepancy
in the artifact, not in my setup — I followed the released command. Both of my runs used the same
value, so the IBP-vs-MTL-IBP contrast is unaffected; what it threatens is my absolute agreement
with the paper's 99.25.

**Evidence that the paper text is the erratum, not the code.** My model (trained at 5e-4) and the
authors' released checkpoint are near-identical on every measurement:

| | mine | authors' | difference |
|---|---|---|---|
| clean [%] | 99.28 | 99.25 | 0.03 pp |
| IBP-certified [%] | 96.59 | 96.67 | 0.08 pp |
| wnorm | 36.87 | 36.72 | 0.4% |
| IBP `Rob_Loss` | 0.1318 | 0.1287 | 2.4% |
| unstable ReLUs | 2.44% | 2.38% | 0.06 pp |

A 10× learning-rate difference producing networks this similar would be surprising. The more
economical reading is that **the released checkpoints were produced by the released commands, i.e.
also at 5e-4, making Appendix F.2's 5 × 10⁻⁵ a typo.** This is inference, not proof — the
alternative is that training is genuinely insensitive to learning rate across this range — but
either way it substantially defuses the deviation. Worth asking the authors or the course
instructor. Still untested directly: re-running at 5e-5 (~2.6 h for both models).

### 6.4 Single seed

Appendix G.8 repeats only the **CIFAR-10 ε=8/255** experiments three further times; MNIST results
in the paper are single-run, so this matches the original methodology. But the variability they do
report (CIFAR-10 8/255, CC-IBP) is σ = 0.23 pp standard accuracy and σ = 0.29 pp verified accuracy.

**Therefore:** treat any gap below ~0.3 pp as not meaningful. That rules out claiming MTL-IBP
"beats" IBP on clean accuracy (+0.35 pp) — say equal-or-better. The 1.30 pp certified gap and the
1.79 pp verifier gap are ~5× that noise floor and survive.

### 6.5 Software stack

PyTorch 2.0.1+cu118 instead of 1.11/11.3, required for the RTX 4060. No behavioural deviation
observed: all three metrics reproduced exactly across two independent runs, and the training curve
shape matches expectations.

---

## 7. Secondary evidence from the training logs

Both `logs/*.log` hold the full tqdm output. Validation (ε = 0.1) at each `--test-interval 10`
checkpoint, extracted with `tr '\r' '\n' < logs/<run>.log | grep -E '^\[V\].*100%'`:

| Epoch | IBP clean | IBP PGD | **IBP certified** | MTL clean | MTL PGD | **MTL certified** |
|---|---|---|---|---|---|---|
| 10 | 98.80 | 97.70 | **93.51** | — | — | — |
| 20 | 98.59 | 97.83 | **97.07** | — | — | — |
| 30 | 98.66 | 97.93 | **97.32** | — | — | — |
| 40 | 98.81 | 98.06 | **97.57** | — | — | — |
| 50 | 98.82 | 98.21 | **97.54** | 97.75 | 95.98 | **86.19** |
| 60 | 98.94 | 98.27 | **97.85** | 99.25 | 98.34 | **96.17** |
| 70 | 98.93 | 98.26 | **97.89** | 99.28 | 98.36 | **96.59** |

(MTL-IBP epochs 10–40 not yet extracted.)

**This is the most striking figure in the project.** The IBP baseline's certified accuracy reaches
97.07% by **epoch 20** and moves only +0.82 pp across the remaining 50 epochs — it is essentially
converged a quarter of the way through training. MTL-IBP is still at **86.19% at epoch 50**, then
jumps to 96.17% by epoch 60.

That is the α = 0.01 mechanism visible in the training curve. IBP training optimizes the IBP bound
directly, so IBP-certified accuracy rises immediately and plateaus. MTL-IBP barely touches the IBP
bound (1% of its objective), so its IBP-certified accuracy lags badly for most of training and only
firms up once the learning-rate decays let the model settle. **Two models that finish with
near-identical clean accuracy get there along completely different certified-accuracy paths.**

It also supports §4 from a second direction: MTL-IBP's certified accuracy had nearly flattened by
epoch 70 (+0.42 pp over the final ten epochs), so the 1.71 pp verifier gap is not something more
training would close.

Checkpoint fidelity, both models: the epoch-70 validation (in-memory) and the 2026-12-05 standalone
evaluation (loaded from disk) agree **exactly** on clean and certified accuracy — 98.93/97.89 and
99.28/96.59. PGD differs by at most one image (IBP: 98.26 vs 98.25), consistent with the random
attack start. The published checkpoints are the models that produced these numbers.

**Nearly ten points of certified accuracy arrive in the ten epochs after the first LR decay.** The
effect is visible in training too: train `ver_ok` jumps 0.7396 → 0.8287 across epoch 50→51 and
0.8512 → 0.8664 across 60→61, the two milestones. This makes a good figure.

It also supports §4: certified accuracy had nearly flattened by epoch 70 (+0.42 pp over the last
ten epochs), so the 1.79 pp gap to the paper is not something more training would close.

Three further facts the log establishes directly:

- **ε schedule.** Training rows read `eps=0.2000`, validation rows `eps=0.1000`. Empirical proof
  that `--train-eps-mul 2.0` applies only during training (`train.py:59-62`) and evaluation runs
  at the target radius.
- **Batch and test-set size.** 235 training batches × 256 = 60,160 ≈ 60,000 train images;
  40 validation batches × 256 = 10,240 ≈ 10,000 test images. Batch size really was 256, not the
  stale `training_params.batch_size: 128` in the merged config, and the **full** test set was used.
- **Checkpoint fidelity.** The epoch-70 validation (in-memory model) and the 2026-12-05 standalone
  evaluation (checkpoint loaded from disk) agree exactly on all three metrics for MTL-IBP. The
  published checkpoint is the model that produced these numbers.

PGD is stochastic in principle — `attack.py:18` samples the start uniformly in the ε-ball — but
reproduced identically across two runs drawing from different RNG positions, so the attack is
saturated at this radius and the figure is stable.

---

## 8. Paper ground truth

### 8.1 Table 4 — MNIST, ε = 0.1 (ℓ∞)

| Method | Source | Standard acc. [%] | Verified rob. acc. [%] |
|---|---|---|---|
| CC-IBP | this work | 99.30 | 98.43 |
| **MTL-IBP** | **this work** | **99.25** | **98.38** |
| TAPS | Mao et al. (2023) | 99.19 | 98.39 |
| SABR | Müller et al. (2023) | 99.23 | 98.22 |
| SortNet | Zhang et al. (2022b) | 99.01 | 98.14 |
| IBP\* | Mao et al. (2024) | 98.86 | 98.23 |
| AdvIBP | Fan & Li (2021) | 98.97 | 97.72 |
| CROWN-IBP | Zhang et al. (2020) | 98.83 | 97.76 |
| COLT | Balunović & Vechev (2020) | 99.2 | 97.1 |

`*` = network 4× wider than the paper's architecture. **MTL-IBP is the only valid comparator.**
There is **no adversarial/PGD column** for MNIST, so my PGD figures have no paper counterpart.

### 8.2 Verification protocol (§6, Appendix E)

OVAL BaB (`github.com/oval-group/oval-bab`) with α-β-CROWN bounding; 1800 s timeout per input;
40-step PGD before BaB; 500-step MI-FGSM adversarial search; α-CROWN 5 iterations at step size 1
decayed 0.98; β-CROWN step size 0.1 decayed 0.98; no early termination on MNIST.

### 8.3 Licensing

- `expressive-losses`: **MIT**, © 2024 Alessandro De Palma, plus `third-party-licenses/shietal-LICENSE`
- `oval-bab`: **MIT**, © 2021 oval-group. Gurobi is **optional** and is not used by
  `cnn7_naive_noearly.json` (β-CROWN / α-CROWN propagation only). No git submodules.

Publishing modified code is permitted provided the copyright and licence notices are retained.

---

## 9. Claims audit

| Claim | Verdict |
|---|---|
| Reproduced the paper's MTL-IBP standard accuracy | **Yes** — 99.28 vs 99.25, within noise |
| Reproduced the paper's verified robust accuracy | **No** — different verifier, not comparable |
| Reproduced the paper's IBP baseline | **No such baseline exists in the paper** |
| Reproduced the paper's PGD accuracy | **No PGD column exists for MNIST** |
| MTL-IBP beats IBP on clean accuracy | **Too strong at n=1** — +0.35 pp ≈ σ. Say equal-or-better |
| MTL-IBP certifies worse than IBP under IBP-only | **Yes** — 1.30 pp, ~5σ |
| The soundness interval is 4.9× wider for MTL-IBP | **Yes** — measured, same command both models |
| Unstable-ReLU count explains the gap | **No** — ruled out, §4 |
| Reproduced the paper's verified robust accuracy | **Yes, with the paper's verifier** — 98.25 vs 98.38, inside σ |
| Reproduced the paper's number on the authors' own weights | **Yes — 9,838/10,000, exact to four digits** |
| "Verifier gap, not training gap" | **Yes — measured twice.** 93% verifier / 7% training, §2 |
| The verifier changes which training method looks better | **Yes** — plain IBP leads by 1.30 pp under IBP-only, trails by 0.07 pp under BaB |
| CROWN closes the gap | **No** — +0 images for the IBP baseline, +34 for MTL-IBP. Search, not tightness |
| My training matches the authors' | **Yes** — 0.08 pp on certified, inside σ = 0.29 pp |
| The paper's stated 5e-5 learning rate is a typo | **Inference, well-supported** — §6.3, not proof |

---

## 10. Reproducibility notes and gotchas

Worth recording — several cost real time.

- **`--method=fast` is mandatory even for evaluation.** `argparser.py:145` defaults `--method` to
  `None`, and `train.py:265` builds `args.model + "_" + args.method`, which runs in verify mode
  too → `TypeError: can only concatenate str (not "NoneType")`. What `fast` selects
  (`override_neurips2021`): `args.reg = args.manual_init = True`, i.e. the Shi et al. regularizer
  and IBP-aware initialization. Both are inert at evaluation time.
- **`--verify` writes no log file.** `train.py:19-20` only calls `set_file_handler` when
  `not args.verify`, so evaluation output goes to the console only. Always pipe through `tee`.
  Corollary: the existence of a `train.log` *proves* the run was training, which makes it the
  authoritative provenance record.
- **`trained_models_info.txt` contains junk entries.** `train.py:336-340` appends unconditionally,
  including on `--verify` runs, naming a checkpoint that was never saved. A line is real only if
  the checkpoint it names exists on disk.
- **Evaluation runs inherit unrelated defaults** (`num_epochs=160`, `scheduler_opts='start=2,length=80'`,
  `train_eps_mul=1.0`, `num_reg_epochs=81`). All inert: `train_eps_mul` applies only under
  `if train:`; the epoch and milestone values are training-loop only; `num_reg_epochs` gates
  `reg = t <= num_reg_epochs` with `t = 10000`; and `epsilon_clipping` forces
  `eps = eps_scheduler.get_max_eps()` when not training, hence `eps=0.1000` in the output.
  Confirmed empirically — all three metrics reproduced exactly against runs that had the training
  values.
- **`verify.py` requires oval-bab to be importable**, even with `--crown_ver`, because `ver_utils`
  imports `tools.bab_tools.*` at module load.
- **`verify.py` runs are NOT resumable.** `verify.py:107-112` loads the cached per-image pickle
  into `test_data` so earlier keys persist, then recomputes everything unconditionally — there is no
  `if 'ver_ok' in test_data: continue` anywhere in the loop. Consequences: a full run always costs
  full price regardless of what is cached, and an interrupted run loses its work. **Chunk long runs
  with `--start_idx` / `--end_idx`** so a crash costs one chunk rather than everything.
  Reported totals are always freshly computed (the `tot_*` counters never read the cache), so this
  is a robustness cost, not a correctness risk.
- **The cache directory is keyed on a truncated path.** `verify.py:70`:
  `ver_logdir = args.load.split(".")[0] + '_ver'` — split at the **first** dot. My paths contain
  `eps0.1`, so they map to `model_mnist/ibp_eps0_ver` and `model_mnist/mtlibp_eps0_ver`, distinct.
  Two checkpoints in the same directory would share a cache directory; because nothing is skipped
  the counters stay correct, but the pickles would be overwritten by whichever model ran last.
  **For an α ablation, give every run its own `--dir`** so the per-image records stay separable.
  Likewise, a BaB run overwrites `ver_ok` in pickles written by an earlier CROWN run (the meaning
  changes from "CROWN verified" to "BaB verified"), so export CROWN's per-image results before
  running BaB.
- **`load_state_dict(..., strict=False)`** at `utils.py:185` — a key-name mismatch loads nothing
  and raises no error. Always validate a load by checking clean accuracy first.
- Installing oval-bab into an existing environment needs `uv pip install --no-deps .`, otherwise
  pip may resolve a newer torch and break the working 2.0.1+cu118 build.
- `uv pip install wheel` was needed before building auto_LiRPA (pinned `setuptools<70` lacks
  `bdist_wheel` without it).

---

## 11. Next steps, ranked

The central claim is now measured, so everything below is **confirmation and extension rather than
necessity.** The project stands on its own as it is.

1. **MTL-IBP trajectory, epochs 10–40.** Two minutes, completes the §7 table and the best figure
   in the deck: `tr '\r' '\n' < logs/mtlibp_eps0.1.log | grep -E '^\[V\].*100%'`
2. **CROWN on all three checkpoints** (`verify.py --crown_ver`). Adds an intermediate point on the
   verifier-strength axis between IBP and BaB, which turns a two-point comparison into a trend.
   Prediction: MTL-IBP gains substantially, the IBP baseline barely moves.
3. **OVAL BaB on both of my checkpoints.** ≤213 BaB invocations total (§6.1), plausibly an
   overnight job. Would let me report the paper's actual metric rather than only decomposing the
   gap to it. Nice to have, no longer load-bearing.
4. **α ablation** at ε = 0.1 — now the most *interesting* remaining experiment, since it would
   test the paper's own central hypothesis rather than my reproduction of it. ~85 min per value.
   Separate `--dir` per run (§10).
4. **α ablation** at ε = 0.1 — the paper's own central contribution, ~85 min per value. Separate
   `--dir` per run.
5. ε = 0.3 (α = 8e-2, ℓ1 = 1e-6, `--train-eps-mul 1.334`); CC-IBP at ε = 0.1 (α = 0.1, ℓ1 = 2e-6).

Skip CIFAR-10. "One claim tested three ways on one setting" answers *did you understand the paper?*
far better than six settings with no explanation.
