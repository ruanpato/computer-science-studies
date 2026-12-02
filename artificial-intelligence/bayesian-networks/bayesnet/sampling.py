"""Approximate inference: draw worlds at random and count.

The three samplers answer P(query | evidence) with a share of the draws. They differ in what they do with the evidence:
rejection sampling throws away the worlds that disagree with it, likelihood weighting forces it and weighs each world by how
well it explains it, and Gibbs sampling walks from one world that agrees with it to another.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from bayesnet.exact import check_question, relevant
from bayesnet.factors import Factor, factors_of
from bayesnet.network import Evidence, Network, NetworkError
from mcmc import diagnostics
from mcmc.samplers import Update, categorical, gibbs

METHODS = ("rejection", "weighting", "gibbs")
CHAINS = 10
BATCH = 100_000

# Which variables a Gibbs update draws together. One each, unless something else is asked for.
Blocks = Sequence[Sequence[str]]


@dataclass(frozen=True)
class Estimate:
    """What a sampler says about P(query | evidence), and how much to believe it."""

    method: str
    probabilities: np.ndarray  # not a number when no draw could be used
    errors: np.ndarray  # the standard errors, estimated from the same draws
    drawn: int
    used: int  # the draws that agree with the evidence
    effective: (
        float  # how many independent draws of the right distribution are worth the same
    )
    rhat: float = math.nan  # only for Gibbs: far above 1 when its chains disagree

    @property
    def answered(self) -> bool:
        return self.used > 0


def pick(rows: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """One state per row, with the probabilities of that row: the first whose cumulative sum passes a uniform number.

    The sums are divided by the last one, which rounding can leave just under 1, so that every number falls somewhere.
    A state with probability 0 has the same sum as the one before it, and is never the first to pass.
    """
    ends = rows.cumsum(axis=1)
    ends /= ends[:, -1:]
    return (rng.random(len(rows))[:, None] < ends).argmax(axis=1)


def forward_samples(
    network: Network, count: int, rng: np.random.Generator, evidence: Evidence
) -> tuple[np.ndarray, np.ndarray]:
    """Worlds drawn with parents first, one row each, and the logarithm of the weight of each world.

    An observed variable is not drawn. It keeps its state, and the weight is multiplied by the probability of that
    state given the parents that came out.
    """
    worlds = np.empty((count, len(network.names)), dtype=int)
    weights = np.zeros(count)
    place = {name: k for k, name in enumerate(network.names)}
    for k, one in enumerate(network.variables):
        rows = one.table[tuple(worlds[:, place[p]] for p in one.parents)]
        rows = np.broadcast_to(rows, (count, len(one.states)))
        if one.name in evidence:
            worlds[:, k] = evidence[one.name]
            with np.errstate(divide="ignore"):
                weights += np.log(rows[:, evidence[one.name]])
        else:
            worlds[:, k] = pick(rows, rng)
    return worlds, weights


def no_answer(network: Network, query: str, method: str, drawn: int) -> Estimate:
    nothing = np.full(network.size(query), math.nan)
    return Estimate(method, nothing, nothing, drawn, 0, 0.0)


def check_count(count: int) -> None:
    if count < 1:
        raise NetworkError(f"the number of samples must be 1 or more, not {count}")


def rejection(
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    rng: np.random.Generator,
) -> Estimate:
    """Draw worlds from the network as if nothing was known, and keep those that agree with the evidence.

    What is kept has exactly the right distribution. The price is the rest: on average only a share P(evidence) is kept.
    """
    check_question(network, query, evidence)
    check_count(count)
    network = relevant(network, query, evidence)
    column = network.names.index(query)
    observed = [network.names.index(name) for name in evidence]
    tally = np.zeros(network.size(query))
    for start in range(0, count, BATCH):
        worlds, _ = forward_samples(network, min(BATCH, count - start), rng, {})
        agree = (worlds[:, observed] == list(evidence.values())).all(axis=1)
        tally += np.bincount(worlds[agree, column], minlength=len(tally))
    used = int(tally.sum())
    if not used:
        return no_answer(network, query, "rejection", count)
    shares = tally / used
    errors = np.sqrt(shares * (1 - shares) / used)
    return Estimate("rejection", shares, errors, count, used, float(used))


def weighting(
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    rng: np.random.Generator,
) -> Estimate:
    """Likelihood weighting: fix the evidence, draw the rest, and let each world count as much as it explains.

    Every draw is used, but a few may carry nearly all the weight. (sum w)^2 / sum w^2 is how many draws of equal weight
    would know as much.
    """
    check_question(network, query, evidence)
    check_count(count)
    network = relevant(network, query, evidence)
    column = network.names.index(query)
    states: list[np.ndarray] = []
    logs: list[np.ndarray] = []
    for start in range(0, count, BATCH):
        worlds, weights = forward_samples(
            network, min(BATCH, count - start), rng, evidence
        )
        states.append(worlds[:, column])
        logs.append(weights)
    log_weights = np.concatenate(logs)
    top = log_weights.max()
    if top == -math.inf:
        return no_answer(network, query, "weighting", count)
    weights = np.exp(log_weights - top)
    chosen = np.concatenate(states)[:, None] == np.arange(network.size(query))
    shares = weights @ chosen / weights.sum()
    errors = np.sqrt(weights**2 @ (chosen - shares) ** 2) / weights.sum()
    return Estimate(
        "weighting",
        shares,
        errors,
        count,
        int((weights > 0).sum()),
        float(weights.sum() ** 2 / (weights**2).sum()),
    )


def log_conditional(
    factors: Sequence[Factor],
    names: Sequence[str],
    block: Sequence[str],
    states: np.ndarray,
) -> np.ndarray:
    """ln P(block = each combination | all the other variables), up to a constant, for each row of states.

    Only the factors that mention the block matter: its own tables and those of its children. The rest of the product is
    the same for every combination. `factors` hold logarithms.
    """
    place = {name: k for k, name in enumerate(names)}
    total = np.zeros((len(states), *[1] * len(block)))
    for factor in factors:
        if not set(block) & set(factor.names):
            continue
        others = tuple(name for name in factor.names if name not in block)
        table = factor.spread((*others, *block))
        rows = tuple(states[:, place[name]].astype(int) for name in others)
        total = total + (table[rows] if others else table[None])
    return total.reshape(len(states), -1)


def check_blocks(
    network: Network, evidence: Evidence, blocks: Blocks
) -> list[tuple[str, ...]]:
    """Every hidden variable in some block. The ones that no block names get one of their own."""
    result = [tuple(block) for block in blocks]
    named = [name for block in result for name in block]
    for name in named:
        network[name]
        if name in evidence:
            raise NetworkError(f"{name} is observed, so it cannot be in a block")
    if len(set(named)) < len(named):
        raise NetworkError("a variable can be in one block only")
    alone = [n for n in network.names if n not in evidence and n not in named]
    return result + [(name,) for name in alone]


def gibbs_updates(
    network: Network, evidence: Evidence, blocks: Blocks = ()
) -> list[Update]:
    """One update for each block: new states for it, drawn from its distribution given its Markov blanket."""
    with np.errstate(divide="ignore"):
        logs = [Factor(f.names, np.log(f.table)) for f in factors_of(network)]

    def update_of(block: tuple[str, ...]) -> Update:
        columns = [network.names.index(name) for name in block]
        sizes = [network.size(name) for name in block]
        near = [factor for factor in logs if set(block) & set(factor.names)]

        def update(states: np.ndarray, rng: np.random.Generator) -> None:
            weights = log_conditional(near, network.names, block, states)
            drawn = categorical(weights, rng)
            states[:, columns] = np.stack(np.unravel_index(drawn, sizes), axis=1)

        return update

    return [update_of(block) for block in check_blocks(network, evidence, blocks)]


def starting_worlds(
    network: Network, evidence: Evidence, chains: int, rng: np.random.Generator
) -> np.ndarray:
    """Worlds that agree with the evidence and can happen, chosen without their weights, so that they start far apart."""
    for _ in range(50):
        worlds, weights = forward_samples(network, 2000, rng, evidence)
        possible = np.unique(worlds[weights > -math.inf], axis=0)
        if len(possible):
            return possible[rng.integers(len(possible), size=chains)]
    raise NetworkError(
        "Gibbs sampling found no world to start from in 100,000 draws: the evidence is impossible or nearly so. "
        "Variable elimination can tell which"
    )


def gibbs_sampling(
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    rng: np.random.Generator,
    blocks: Blocks = (),
    chains: int = CHAINS,
    warmup: int | None = None,
) -> Estimate:
    """Walk among the worlds that agree with the evidence, drawing one variable at a time given all the others.

    Several chains share the `count` draws, after a warm-up that is thrown away, a tenth of each chain and at least
    100 rounds. Consecutive draws look alike, so they are worth fewer independent ones. The loop is the one of the work
    on Markov chain Monte Carlo, with its diagnostics.
    """
    check_question(network, query, evidence)
    if chains < 2:
        raise NetworkError(f"Gibbs sampling needs 2 or more chains, not {chains}")
    if count < 8 * chains:
        raise NetworkError(
            f"Gibbs sampling with {chains} chains needs {8 * chains} samples or more, not {count}"
        )
    network = relevant(network, query, evidence)
    length = count // chains
    warmup = max(100, length // 10) if warmup is None else warmup
    start = starting_worlds(network, evidence, chains, rng)
    run = gibbs(gibbs_updates(network, evidence, blocks), start, length, rng, warmup)
    draws = run.draws[..., network.names.index(query)]
    chosen = draws[..., None] == np.arange(network.size(query))
    shares = chosen.mean(axis=(0, 1))
    sizes, rhats = [], []
    for state in range(len(shares)):
        indicator = chosen[..., state].astype(float)
        sizes.append(diagnostics.effective_size(indicator))
        rhats.append(diagnostics.rhat(indicator))
    errors = np.sqrt(shares * (1 - shares) / sizes)
    return Estimate(
        "gibbs", shares, errors, draws.size, draws.size, min(sizes), max(rhats)
    )


def sample(
    method: str,
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    rng: np.random.Generator,
    blocks: Blocks = (),
) -> Estimate:
    if method == "rejection":
        return rejection(network, query, evidence, count, rng)
    if method == "weighting":
        return weighting(network, query, evidence, count, rng)
    if method == "gibbs":
        return gibbs_sampling(network, query, evidence, count, rng, blocks)
    raise NetworkError(f"there is no sampler {method!r}; use {', '.join(METHODS)}")
