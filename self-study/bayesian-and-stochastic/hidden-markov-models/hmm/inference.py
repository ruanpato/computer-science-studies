"""The forward and backward recurrences, with scaling and with logarithms, and the posteriors they give.

Every function takes the probability of each observation in each state, `likelihoods[t, i]` = b_i(o_t), or its
logarithm. `final`, when given, holds the probability of ending after each state; without it, a sequence may
end anywhere.
"""

from typing import NamedTuple

import numpy as np

from hmm.model import Model, safe_log


class Forward(NamedTuple):
    alpha: np.ndarray  # alpha[t, i] = P(q_t = i | o_1 ... o_t), each row adds up to 1
    scales: (
        np.ndarray
    )  # scales[t] = P(o_t | o_1 ... o_{t-1}), whose product is the likelihood
    log_likelihood: float


class Posteriors(NamedTuple):
    gamma: np.ndarray  # gamma[t, i] = P(q_t = i | o)
    xi: np.ndarray  # xi[i, j] = sum over t of P(q_t = i, q_{t+1} = j | o)
    log_likelihood: float


def forward_scaled(
    initial: np.ndarray,
    transition: np.ndarray,
    likelihoods: np.ndarray,
    final: np.ndarray | None = None,
) -> Forward:
    """The forward recurrence, divided at each step by the sum of the row so that it never underflows."""
    length, n = likelihoods.shape
    alpha = np.zeros((length, n))
    scales = np.zeros(length)
    for t in range(length):
        predicted = initial if t == 0 else alpha[t - 1] @ transition
        row = predicted * likelihoods[t]
        scales[t] = row.sum()
        if scales[t] == 0:  # no state can explain the observations up to t
            return Forward(alpha, scales, -np.inf)
        alpha[t] = row / scales[t]
    log_likelihood = float(np.log(scales).sum())
    if final is not None:
        log_likelihood += float(safe_log(alpha[-1] @ final))
    return Forward(alpha, scales, log_likelihood)


def backward_scaled(
    transition: np.ndarray,
    likelihoods: np.ndarray,
    scales: np.ndarray,
    final: np.ndarray | None = None,
) -> np.ndarray:
    """The backward recurrence with the scales of the forward one, so alpha[t] * beta[t] is the posterior."""
    length, n = likelihoods.shape
    beta = np.ones((length, n))
    if final is not None:
        beta[-1] = final
    for t in range(length - 2, -1, -1):
        beta[t] = transition @ (likelihoods[t + 1] * beta[t + 1]) / scales[t + 1]
    return beta


def log_sum(values: np.ndarray, axis: int = -1) -> np.ndarray:
    """ln of the sum of exp(values), with the largest value taken out first; all -inf gives -inf."""
    largest = values.max(axis=axis, keepdims=True)
    shift = np.where(np.isfinite(largest), largest, 0.0)
    total = safe_log(np.exp(values - shift).sum(axis=axis, keepdims=True)) + shift
    return total.squeeze(axis=axis)


def forward_log(
    log_initial: np.ndarray,
    log_transition: np.ndarray,
    log_likelihoods: np.ndarray,
    log_final: np.ndarray | None = None,
) -> tuple[np.ndarray, float]:
    """ln alpha_t(i) = ln P(o_1 ... o_t, q_t = i), and ln P(o)."""
    log_alpha = np.empty_like(log_likelihoods, dtype=float)
    log_alpha[0] = log_initial + log_likelihoods[0]
    for t in range(1, len(log_likelihoods)):
        arriving = log_sum(log_alpha[t - 1][:, None] + log_transition, axis=0)
        log_alpha[t] = arriving + log_likelihoods[t]
    last = log_alpha[-1] if log_final is None else log_alpha[-1] + log_final
    return log_alpha, float(log_sum(last))


def backward_log(
    log_transition: np.ndarray,
    log_likelihoods: np.ndarray,
    log_final: np.ndarray | None = None,
) -> np.ndarray:
    """ln beta_t(i) = ln P(o_{t+1} ... o_T | q_t = i)."""
    log_beta = np.zeros_like(log_likelihoods, dtype=float)
    if log_final is not None:
        log_beta[-1] = log_final
    for t in range(len(log_likelihoods) - 2, -1, -1):
        leaving = log_transition + log_likelihoods[t + 1] + log_beta[t + 1]
        log_beta[t] = log_sum(leaving, axis=1)
    return log_beta


def posteriors(
    initial: np.ndarray,
    transition: np.ndarray,
    likelihoods: np.ndarray,
    final: np.ndarray | None = None,
) -> Posteriors:
    """The probability of each state at each position, and the expected count of each transition."""
    alpha, scales, log_likelihood = forward_scaled(
        initial, transition, likelihoods, final
    )
    if log_likelihood == -np.inf:
        raise ValueError("the model gives probability zero to this sequence")
    beta = backward_scaled(transition, likelihoods, scales, final)
    ending = 1.0 if final is None else float(alpha[-1] @ final)
    gamma = alpha * beta / ending
    arriving = likelihoods[1:] * beta[1:] / scales[1:, None]
    xi = transition * (alpha[:-1].T @ arriving) / ending
    return Posteriors(gamma, xi, log_likelihood)


def log_likelihood(model: Model, observations: np.ndarray) -> float:
    """ln P(o) under the model."""
    return forward_scaled(
        model.initial, model.transition, model.likelihoods(observations)
    ).log_likelihood
