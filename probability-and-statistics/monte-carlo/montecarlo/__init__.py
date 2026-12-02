"""Probability distributions and Monte Carlo simulation, from uniform random numbers up.

- distributions: the Poisson, the normal, the exponential and a few others: their mass or density, their distribution
  function, their moments, and draws that start from uniform numbers;
- special: the normal and the Student t, with their quantiles;
- limit: the central limit theorem, and how far the sample mean is from a normal;
- estimate: quantities found by throwing random points, and four ways to spend the same number of points;
- intervals: confidence intervals for a mean and for a proportion, and how often they hold the truth;
- bootstrap: intervals that resample the data;
- testing: the z test and the t test, their errors, their power, and what peeking does;
- report, cli and demo: the terminal interface; plots and page: the charts and an interactive page.

The tables and the comparisons come from the work on Markov chains of this repository, and the incomplete beta function
from the one on the Beta-Binomial model. Every uniform number comes from numpy.random.default_rng(seed).
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

STUDIES = Path(__file__).resolve().parents[3] / "self-study/bayesian-and-stochastic"
for work in ("beta-binomial", "markov-chains"):
    folder = str(STUDIES / work)
    if folder not in sys.path:
        sys.path.insert(0, folder)
