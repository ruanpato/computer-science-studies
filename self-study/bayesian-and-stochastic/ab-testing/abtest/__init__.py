"""Two variants, two unknown rates, and which one to keep.

- counts: what was seen of each variant, and the invented cases;
- posterior: the probability that B is better by draws, by quadrature and by an exact sum, the expected loss of each
  choice, and the distribution of the difference;
- ztest: the two-proportion z test, its interval, and how often it rejects when the rates are equal;
- tables: the same quantities for every pair of counts at once, from a recurrence;
- looks: what happens to a rule that looks at the data many times, by runs and without draws;
- analysis: all that is said about two variants, from their counts and a prior;
- report, cli and demo: the terminal interface; plots: the charts.

The Beta distribution comes from ../beta-binomial, the normal from probability-and-statistics/monte-carlo, and the tables
and the tolerances from ../markov-chains. Every random draw comes from numpy.random.default_rng(seed). OpenBLAS, which
NumPy calls, uses one thread unless the variable is already set.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[4]
STUDIES = "self-study/bayesian-and-stochastic"
for work in (
    f"{STUDIES}/beta-binomial",
    f"{STUDIES}/markov-chains",
    "probability-and-statistics/monte-carlo",
):
    folder = str(ROOT / work)
    if folder not in sys.path:
        sys.path.insert(0, folder)
