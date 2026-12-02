"""One estimate for everything: counts plus a prior worth some imagined observations.

For counts n_k of outcomes k with total n, a prior distribution p and a strength s, the estimate is
(n_k + s p_k) / (n + s). It is the mean of a Dirichlet posterior, the many-sided version of the Beta prior of
self-study/bayesian-and-stochastic/beta-binomial. With many counts it is their share; with none it is the
prior. The prior of a context is the estimate of a shorter context, so the models back off by themselves.
"""

import numpy as np


def with_prior(counts: np.ndarray, prior: np.ndarray, strength: float) -> np.ndarray:
    """(counts + strength * prior) / (total + strength), on the last axis. A row without counts is the prior."""
    total = counts.sum(axis=-1, keepdims=True)
    if strength > 0:
        return (counts + strength * prior) / (total + strength)
    return np.where(total > 0, counts / np.where(total > 0, total, 1), prior)
