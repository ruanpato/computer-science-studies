"""Bayesian networks from scratch: a graph of small tables that stands for one enormous table.

- network: the variables, the arrows and the conditional probability tables, with every check on them;
- text: the text format of a network, read with the line of each mistake and written back;
- factors: tables over a few variables, with their product, their sums and their slices;
- exact: inference by enumeration and by variable elimination, and the orders of elimination;
- sampling: rejection sampling, likelihood weighting and Gibbs sampling;
- theory: the exact standard error of each sampler on a small network;
- separation: conditional independence read from the arrows;
- library: the networks of the folder networks/ and others that a function builds at any size;
- report, render, cli and demo: the terminal interface; plots: the charts.

The loop of the Gibbs sampler and the diagnostics of its chains come from the works on Markov chain Monte Carlo and on
Markov chains of this repository. Every random draw comes from numpy.random.default_rng(seed).
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

STUDIES = Path(__file__).resolve().parents[3] / "self-study/bayesian-and-stochastic"
for work in ("beta-binomial", "markov-chains", "mcmc"):
    folder = str(STUDIES / work)
    if folder not in sys.path:
        sys.path.insert(0, folder)
