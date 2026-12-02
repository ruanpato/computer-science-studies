"""A mixture as a hidden Markov model whose next state does not depend on the one before."""

from typing import NamedTuple

import numpy as np

from clusters import siblings  # noqa: F401  (puts hmm on the path)
from clusters.mixture import Mixture

from hmm import posteriors  # isort: skip


class Read(NamedTuple):
    """The posterior of each component for each sample, the expected count of each pair of components in a row, and
    ln p(X), as the forward-backward algorithm computes them."""

    responsibilities: np.ndarray
    moves: np.ndarray
    log_likelihood: float


def forward_backward(mixture: Mixture, X: np.ndarray) -> Read:
    """The samples read as a sequence. Every row of the transition matrix is the weights of the mixture, so the past
    says nothing, and the posteriors of the hidden Markov model must be the responsibilities of EM.

    The densities of each sample are divided by the largest one, which changes the likelihood by a known factor
    and keeps them from underflowing.
    """
    densities = mixture.log_joint(X) - np.log(mixture.weights)
    largest = densities.max(axis=1, keepdims=True)
    found = posteriors(
        mixture.weights,
        np.tile(mixture.weights, (mixture.k, 1)),
        np.exp(densities - largest),
    )
    gamma, moves, log_likelihood = found
    return Read(gamma, moves, float(log_likelihood + largest.sum()))
