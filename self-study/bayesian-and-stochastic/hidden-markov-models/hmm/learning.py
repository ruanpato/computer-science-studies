"""Learning: Baum-Welch, which is expectation-maximisation for hidden Markov models."""

from collections.abc import Sequence
from itertools import permutations
from typing import NamedTuple

import numpy as np

from hmm.inference import posteriors
from hmm.model import Model, random_model


class Fit(NamedTuple):
    model: Model
    history: list[float]  # ln P(data) before the first update and after each one
    converged: bool


def expected_counts(
    model: Model, sequences: Sequence[np.ndarray]
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """The E step: the expected starts, transitions and emissions of the sequences, and ln P(data)."""
    n, m = model.emission.shape
    starts, moves, emissions = np.zeros(n), np.zeros((n, n)), np.zeros((m, n))
    total = 0.0
    for observations in sequences:
        gamma, xi, log_likelihood = posteriors(
            model.initial, model.transition, model.likelihoods(observations)
        )
        starts += gamma[0]
        moves += xi
        np.add.at(emissions, observations, gamma)
        total += log_likelihood
    return starts, moves, emissions.T, total


def normalise(counts: np.ndarray, old: np.ndarray) -> np.ndarray:
    """Each row divided by its sum; a row without counts keeps its old probabilities."""
    totals = counts.sum(axis=-1, keepdims=True)
    return np.where(totals > 0, counts / np.where(totals > 0, totals, 1), old)


def baum_welch(
    model: Model,
    sequences: Sequence[np.ndarray],
    max_iterations: int = 200,
    tolerance: float = 1e-6,
    update_initial: bool = True,
) -> Fit:
    """Repeats the E and M steps from `model` until ln P(data) grows less than `tolerance`.

    Each update cannot lower the likelihood. The result is a local maximum that depends on the starting model,
    and a probability that starts at zero stays at zero.
    """
    if not len(sequences):
        raise ValueError("there is no sequence to learn from")
    history: list[float] = []
    while True:
        starts, moves, emissions, log_likelihood = expected_counts(model, sequences)
        history.append(log_likelihood)
        if len(history) > 1 and history[-1] - history[-2] < tolerance:
            return Fit(model, history, True)
        if len(history) > max_iterations:
            return Fit(model, history, False)
        model = Model(
            model.states,
            model.symbols,
            normalise(starts, model.initial) if update_initial else model.initial,
            normalise(moves, model.transition),
            normalise(emissions, model.emission),
            model.about,
        )


def best_of_restarts(
    states: Sequence[str],
    symbols: Sequence[str],
    sequences: Sequence[np.ndarray],
    restarts: int,
    rng: np.random.Generator,
    max_iterations: int = 200,
    tolerance: float = 1e-6,
) -> tuple[Fit, list[Fit]]:
    """Baum-Welch from `restarts` random models: the fit with the highest likelihood, and all of them."""
    fits = [
        baum_welch(
            random_model(states, symbols, rng), sequences, max_iterations, tolerance
        )
        for _ in range(restarts)
    ]
    return max(fits, key=lambda fit: fit.history[-1]), fits


def aligned(learned: Model, truth: Model) -> Model:
    """The learned model with its states in the order that brings the emissions closest to the known model.

    The names of hidden states mean nothing to the likelihood: swapping two states gives the same model.
    """
    best = min(
        permutations(range(len(learned.states))),
        key=lambda order: np.abs(learned.emission[list(order)] - truth.emission).sum(),
    )
    model = learned.reorder(best)
    return Model(
        truth.states,
        model.symbols,
        model.initial,
        model.transition,
        model.emission,
        model.about,
    )
