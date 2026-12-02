"""Decoding: the most likely path as a whole, and the most likely state at each position."""

from typing import NamedTuple

import numpy as np

from hmm.inference import posteriors
from hmm.model import Model, safe_log


class Decoded(NamedTuple):
    path: np.ndarray  # the best state at each position
    log_probability: float  # ln P(o, path)
    log_delta: (
        np.ndarray
    )  # log_delta[t, i] = ln of the best path that ends in state i at t
    previous: (
        np.ndarray
    )  # previous[t, i] = the state before i on that path; -1 at the first position


def viterbi(
    log_initial: np.ndarray,
    log_transition: np.ndarray,
    log_likelihoods: np.ndarray,
    log_final: np.ndarray | None = None,
) -> Decoded:
    """The path with the highest joint probability, in log space. A tie goes to the state listed first.

    `log_likelihoods[t, i]` = ln b_i(o_t) and `log_final[i]` = ln of the probability of ending after state i,
    when the model has one. A path of probability zero has log_probability -inf.
    """
    length, n = log_likelihoods.shape
    log_delta = np.empty((length, n))
    previous = np.full((length, n), -1)
    columns = np.arange(n)
    log_delta[0] = log_initial + log_likelihoods[0]
    for t in range(1, length):
        arriving = log_delta[t - 1][:, None] + log_transition
        previous[t] = arriving.argmax(axis=0)
        log_delta[t] = arriving[previous[t], columns] + log_likelihoods[t]
    last = log_delta[-1] if log_final is None else log_delta[-1] + log_final
    path = np.empty(length, dtype=int)
    path[-1] = last.argmax()
    for t in range(length - 1, 0, -1):
        path[t - 1] = previous[t, path[t]]
    return Decoded(path, float(last[path[-1]]), log_delta, previous)


def decode(model: Model, observations: np.ndarray) -> Decoded:
    """Viterbi with the tables of a model."""
    return viterbi(
        safe_log(model.initial),
        safe_log(model.transition),
        safe_log(model.likelihoods(observations)),
    )


def posterior_decoding(
    model: Model, observations: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The state with the highest posterior at each position, and the posteriors.

    It maximises the expected number of right states, but the states are chosen one by one, so the path they
    form may have probability zero.
    """
    gamma = posteriors(
        model.initial, model.transition, model.likelihoods(observations)
    ).gamma
    return gamma.argmax(axis=1), gamma


def path_log_probability(
    model: Model, observations: np.ndarray, path: np.ndarray
) -> float:
    """ln P(o, path): the initial state, then each transition and each emission."""
    emitted = model.emission[path, observations]
    moved = model.transition[path[:-1], path[1:]]
    factors = np.concatenate([[model.initial[path[0]]], moved, emitted])
    return float(safe_log(factors).sum())
