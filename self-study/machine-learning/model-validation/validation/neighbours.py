"""Puts the works this one builds on at the front of the path, so that their packages can be imported:
regression, classifiers, linear_algebra (which regression needs) and beta_binomial."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORKS = [
    ROOT / "self-study" / "machine-learning" / "linear-regression",
    ROOT / "self-study" / "machine-learning" / "logistic-and-naive-bayes",
    ROOT / "self-study" / "bayesian-and-stochastic" / "beta-binomial",
    ROOT / "mathematics-for-computing" / "linear-algebra",
]

for work in WORKS:
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
