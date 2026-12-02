"""What the commands measure: methods side by side, errors as the samples grow, and orders of elimination."""

import math
import time
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from bayesnet import exact, theory
from bayesnet.library import gossip
from bayesnet.network import Evidence, Network, NetworkError
from bayesnet.sampling import (
    METHODS,
    Blocks,
    Estimate,
    forward_samples,
    gibbs_updates,
    sample,
    starting_worlds,
)
from mcmc.samplers import gibbs

LIMIT = (
    4.5  # standard errors; a right program goes beyond them about 7 times in a million
)


@dataclass(frozen=True)
class Verdict:
    """An estimate beside the exact answer."""

    estimate: Estimate
    exact: np.ndarray
    errors: np.ndarray  # how far from the exact answer each share should be, typically
    from_theory: (
        bool  # whether the errors come from the network, and not from the draws
    )

    @property
    def distances(self) -> np.ndarray:
        """How many standard errors apart, for each state."""
        gaps = np.abs(self.estimate.probabilities - self.exact)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(gaps < 1e-12, 0.0, gaps / self.errors)

    @property
    def healthy(self) -> bool:
        """What the draws say about themselves, without the exact answer."""
        one = self.estimate
        if not one.answered:
            return False
        if one.method == "gibbs":
            return one.rhat < 1.01 and one.effective >= 400
        return one.effective >= 100

    @property
    def agrees(self) -> bool:
        return self.estimate.answered and bool((self.distances <= LIMIT).all())


def judge(
    network: Network,
    query: str,
    evidence: Evidence,
    estimate: Estimate,
    truth: np.ndarray,
    blocks: Blocks = (),
) -> Verdict:
    """The errors come from theory when the network is small enough to list its worlds and a chain can reach all of them.

    Otherwise they are the ones of as many independent draws as these are worth. They use the exact probability: ten draws
    that all say yes would estimate that their error is 0.
    """
    try:
        errors = theory.expected_error(
            estimate.method, network, query, evidence, estimate.drawn, blocks
        )
        if np.isfinite(errors).all():
            return Verdict(estimate, truth, errors, True)
    except NetworkError:
        pass
    with np.errstate(divide="ignore"):
        errors = np.sqrt(truth * (1 - truth) / estimate.effective)
    return Verdict(estimate, truth, errors, False)


def compare(
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    seed: int,
    methods: Sequence[str] = METHODS,
    blocks: Blocks = (),
) -> tuple[exact.Answer, list[Verdict]]:
    """The exact answer and the one of each sampler, each with a generator of its own from the same seed."""
    answer = exact.elimination(network, query, evidence)
    verdicts = []
    for method in methods:
        rng = np.random.default_rng([seed, METHODS.index(method)])
        estimate = sample(method, network, query, evidence, count, rng, blocks)
        verdicts.append(
            judge(network, query, evidence, estimate, answer.probabilities, blocks)
        )
    return answer, verdicts


@dataclass(frozen=True)
class Growth:
    """One sampler as its samples grow, over many runs that do not know of each other."""

    method: str
    counts: tuple[int, ...]
    answers: tuple[int, ...]  # how many runs had an answer at all
    measured: tuple[float, ...]  # the root of the average squared error of those runs
    expected: tuple[float, ...]  # what theory says
    first: np.ndarray  # the answer of the first run, at each count


def running_shares(
    method: str,
    network: Network,
    query: str,
    evidence: Evidence,
    runs: int,
    top: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """shares[run, n - 1] of the first state of the query, after the first n draws of each run."""
    network = exact.relevant(network, query, evidence)
    column = network.names.index(query)
    if method == "gibbs":
        start = starting_worlds(network, evidence, runs, rng)
        updates = gibbs_updates(network, evidence)
        chosen = gibbs(updates, start, top, rng, warmup=100).draws[..., column] == 0
        weights = np.ones((runs, top))
    else:
        fixed = evidence if method == "weighting" else {}
        worlds, logs = forward_samples(network, runs * top, rng, fixed)
        chosen = (worlds[:, column] == 0).reshape(runs, top)
        if method == "rejection":
            seen = [network.names.index(name) for name in evidence]
            agree = (worlds[:, seen] == list(evidence.values())).all(axis=1)
            weights = agree.astype(float).reshape(runs, top)
        else:
            weights = np.exp(logs).reshape(runs, top)
    totals = weights.cumsum(axis=1)
    with np.errstate(invalid="ignore"):
        return (weights * chosen).cumsum(axis=1) / totals


def growth(
    network: Network,
    query: str,
    evidence: Evidence,
    counts: Sequence[int],
    runs: int,
    seed: int,
) -> list[Growth]:
    """How the error of each sampler shrinks, for the probability of the first state of the query."""
    truth = float(exact.elimination(network, query, evidence).probabilities[0])
    results = []
    for method in METHODS:
        rng = np.random.default_rng([seed, METHODS.index(method)])
        unit = theory.expected_error(method, network, query, evidence, 1)[0]
        if not math.isfinite(unit):
            raise NetworkError(
                "Gibbs sampling cannot reach every world here, so its error does not shrink; see the command query"
            )
        shares = running_shares(
            method, network, query, evidence, runs, max(counts), rng
        )[:, [n - 1 for n in counts]]
        answered = np.isfinite(shares)
        squares = np.where(answered, shares - truth, 0.0) ** 2
        alive = answered.sum(axis=0)
        with np.errstate(invalid="ignore"):
            measured = np.sqrt(squares.sum(axis=0) / alive)
        results.append(
            Growth(
                method,
                tuple(counts),
                tuple(int(n) for n in alive),
                tuple(float(one) for one in measured),
                tuple(float(unit / math.sqrt(n)) for n in counts),
                shares[0],
            )
        )
    return results


@dataclass(frozen=True)
class Trial:
    """One order of elimination on one question."""

    how: str
    order: list[str]
    largest: int
    multiplications: int | None  # None when the order was not run
    seconds: float


def race_orders(network: Network, query: str, evidence: Evidence) -> list[Trial]:
    """Every order of elimination on the same question. The time is the best of five."""
    network = exact.relevant(network, query, evidence)
    trials = []
    for how in exact.ORDERS:
        order = exact.elimination_order(network, query, evidence, how)
        largest = exact.largest_product(network, evidence, order)
        if largest > exact.FACTOR_LIMIT:
            trials.append(Trial(how, order, largest, None, math.nan))
            continue
        times = []
        for _ in range(5):
            before = time.perf_counter()
            answer = exact.elimination(network, query, evidence, order)
            times.append(time.perf_counter() - before)
        trials.append(Trial(how, order, largest, answer.multiplications, min(times)))
    return trials


def gossip_question(colleagues: int) -> tuple[Network, str, dict[str, int]]:
    """What did the first colleague hear, when everybody whispers?"""
    return (
        gossip(colleagues),
        "Heard01",
        {f"Whispers{k:02}": 0 for k in range(1, colleagues + 1)},
    )


def beliefs(network: Network, evidence: Evidence) -> dict[str, np.ndarray]:
    """P(variable | evidence) for every variable. An observed one is certain."""
    found = {}
    for name in network.names:
        if name in evidence:
            found[name] = np.eye(network.size(name))[evidence[name]]
        else:
            found[name] = exact.elimination(network, name, evidence).probabilities
    return found
