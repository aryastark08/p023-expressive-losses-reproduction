# Third-party code and attribution

This repository contains **no copied upstream source code**. It holds the experimental
protocol, run commands, logs, results and analysis for a reproduction study. The upstream
projects are cloned at pinned commits by `environment/setup.sh`.

## expressive-losses

The implementation under study.

- Repository: https://github.com/alessandrodepalma/expressive-losses
- Pinned commit: `3df64fa`
- License: MIT, Copyright (c) 2024 Alessandro De Palma
- The upstream repository additionally carries `third-party-licenses/shietal-LICENSE`,
  covering code derived from Shi et al., *Fast Certified Robust Training with Short
  Warmup* (NeurIPS 2021).

## auto_LiRPA

Bound-propagation library used by the training and IBP/CROWN evaluation paths.

- Repository: https://github.com/KaidiXu/auto_LiRPA (the URL given in the
  expressive-losses README)
- Pinned commit: `2553832`
- Note: the upstream README does not pin a commit. This pin is a decision of this study,
  to make the environment reproducible.

## oval-bab

The branch-and-bound verification framework used for the paper's headline metric.

- Repository: https://github.com/oval-group/oval-bab
- License: MIT, Copyright (c) 2021 oval-group
- Gurobi is optional and is **not** used: the configuration employed here
  (`bab_configs/cnn7_naive_noearly.json`) specifies beta-CROWN / alpha-CROWN propagation only.

## Paper

A. De Palma, R. Bunel, K. Dvijotham, M. P. Kumar, R. Stanforth, A. Lomuscio.
*Expressive Losses for Verified Robustness via Convex Combinations.* ICLR 2024.
arXiv:2305.13991.
