"""Puts the works this one builds on at the front of the path, so that their packages can be imported:
linear_algebra (Cholesky, QR and eigenpairs), trees (distances), classifiers (the public datasets) and hmm (the
forward-backward algorithm)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
WORKS = [
    ROOT / "mathematics-for-computing" / "linear-algebra",
    ROOT / "self-study" / "machine-learning" / "trees-and-forests",
    ROOT / "self-study" / "machine-learning" / "logistic-and-naive-bayes",
    ROOT / "self-study" / "bayesian-and-stochastic" / "hidden-markov-models",
]

for work in WORKS:
    if str(work) not in sys.path:
        sys.path.insert(0, str(work))
