"""Bayesian updating of a binomial proportion with a conjugate Beta prior, written with the standard library.

- special: ln B(a, b), the regularized incomplete beta function and its inverse, the binomial likelihood;
- beta: the Beta distribution, the conjugate update and the posterior predictive Beta-Binomial;
- intervals: equal-tailed and highest-density credible intervals; Wald, Wilson and Clopper-Pearson
  confidence intervals;
- coverage: the exact and the simulated coverage of each interval;
- cli and demo: the terminal interface; plots: the charts, with matplotlib.
"""
