"""Markov chain Monte Carlo from scratch: draws from a posterior whose constant nobody can compute.

- samplers: random-walk Metropolis-Hastings, Gibbs and Hamiltonian Monte Carlo, for many chains at once, with the
  tuning of their step;
- models: posteriors with an exact answer to compare with, by formula or by quadrature;
- exact: the mean, the standard deviation and the quantiles of a density on a fine grid;
- diagnostics: autocorrelation, effective sample size, R-hat and the Monte Carlo standard error;
- finite: the same samplers on a few states, as transition matrices that can be checked entry by entry;
- report, render, cli and demo: the terminal interface; plots: the charts.

The closed form of the Beta-Binomial model comes from ../beta-binomial, and the stationary distributions and the
tolerances from ../markov-chains. Every random draw comes from numpy.random.default_rng(seed). OpenBLAS, which NumPy
calls, uses one thread unless the variable is already set: the matrices here are small.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

for work in ("beta-binomial", "markov-chains"):
    folder = str(Path(__file__).resolve().parents[2] / work)
    if folder not in sys.path:
        sys.path.insert(0, folder)
