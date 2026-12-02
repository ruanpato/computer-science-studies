"""What to expect from each sampler before running it, on a network small enough to list its worlds.

The standard error of an estimate is how far it lands from the exact answer, typically. Each one here is exact for a large
number of draws, so a test can say how close is close enough, and a chart can draw the line that the errors have to follow.
"""

import math
from dataclasses import dataclass

import numpy as np

from bayesnet.exact import impossible, joint_table, relevant
from bayesnet.factors import Factor, factors_of
from bayesnet.network import Evidence, Network, NetworkError
from bayesnet.sampling import Blocks, check_blocks
from markov.stationary import frequency_errors

WORLDS = 2**16
GIBBS_WORLDS = 1024


@dataclass(frozen=True)
class Posterior:
    """The worlds that agree with the evidence and can happen, with the probability of each one given the evidence."""

    network: Network
    hidden: tuple[str, ...]
    worlds: np.ndarray  # one row per world, one column per hidden variable
    probabilities: np.ndarray
    evidence: float  # P(evidence)


def posterior(network: Network, query: str, evidence: Evidence) -> Posterior:
    network = relevant(network, query, evidence)
    if network.worlds() > WORLDS:
        raise NetworkError(
            f"{network.name} has {network.worlds():,} worlds, too many to list"
        )
    table = joint_table(network).given(evidence)
    total = float(table.table.sum())
    if not total > 0:
        raise impossible(network, evidence)
    where = np.nonzero(table.table)
    worlds = np.stack(where, axis=1) if table.names else np.empty((1, 0), dtype=int)
    shares = np.atleast_1d(table.table[where]) / total
    return Posterior(network, table.names, worlds, shares, total)


def rejection_error(
    network: Network, query: str, evidence: Evidence, count: int
) -> np.ndarray:
    """sqrt(p (1 - p) / (n P(evidence))): a share of the draws that are kept."""
    known = posterior(network, query, evidence)
    p = shares_of(known, query)
    return np.sqrt(p * (1 - p) / (count * known.evidence))


def shares_of(known: Posterior, query: str) -> np.ndarray:
    return known.probabilities @ indicators(known, query)


def indicators(known: Posterior, query: str) -> np.ndarray:
    """One row per world and one column per state of the query: 1 where the world has that state."""
    column = known.worlds[:, known.hidden.index(query)]
    return (column[:, None] == np.arange(known.network.size(query))).astype(float)


def weighting_error(
    network: Network, query: str, evidence: Evidence, count: int
) -> np.ndarray:
    """sqrt(E[w^2 (f - p)^2] / n) / P(evidence), over the worlds that the sampler draws.

    It draws a world with probability P(world) / w, so the average of w^2 (f - p)^2 is a sum of P(world) w (f - p)^2.
    """
    known = posterior(network, query, evidence)
    weight = Factor((), np.array(1.0))
    for factor in factors_of(known.network, evidence):
        weight = weight * factor.given(evidence)
    w = weight.spread(known.hidden)
    sizes = [known.network.size(name) for name in known.hidden]
    w = np.broadcast_to(w, sizes)[tuple(known.worlds.T)]
    f = indicators(known, query)
    p = known.probabilities @ f
    total = (known.probabilities * w) @ (f - p) ** 2 / known.evidence
    return np.sqrt(total / count)


def groups(known: Posterior, block: tuple[str, ...]) -> np.ndarray:
    """A number for each world. Two worlds share it when they differ only inside the block, so that one update can
    lead from one to the other."""
    others = [k for k, name in enumerate(known.hidden) if name not in block]
    _, label = np.unique(known.worlds[:, others], axis=0, return_inverse=True)
    return label.ravel()


def gibbs_matrix(
    known: Posterior, evidence: Evidence, blocks: Blocks = ()
) -> np.ndarray:
    """One round of Gibbs sampling as a transition matrix over the worlds: one matrix for each update, multiplied."""
    count = len(known.worlds)
    if count > GIBBS_WORLDS:
        raise NetworkError(f"{count:,} worlds are too many for a transition matrix")
    sweep = np.eye(count)
    for block in check_blocks(known.network, evidence, blocks):
        label = groups(known, block)
        together = np.bincount(label, weights=known.probabilities)
        update = (label[:, None] == label) * (known.probabilities / together[label])
        sweep = sweep @ update
    return sweep


def islands(known: Posterior, evidence: Evidence, blocks: Blocks = ()) -> np.ndarray:
    """The island of each world. Gibbs sampling never leaves the island where it starts.

    An update moves between worlds that differ in one block and can both happen. Joining the worlds of each group,
    again and again, leaves one island when every world can be reached.
    """
    island = np.arange(len(known.worlds))
    labels = [groups(known, b) for b in check_blocks(known.network, evidence, blocks)]
    while True:
        before = island.copy()
        for label in labels:
            lowest = np.full(label.max() + 1, len(island))
            np.minimum.at(lowest, label, island)
            island = lowest[label]
        if (island == before).all():
            return np.unique(island, return_inverse=True)[1]


def gibbs_error(
    network: Network, query: str, evidence: Evidence, count: int, blocks: Blocks = ()
) -> np.ndarray:
    """The standard error of a share of consecutive, correlated draws, from the matrix of one round. Infinite when the
    chain cannot reach every world."""
    known = posterior(network, query, evidence)
    if islands(known, evidence, blocks).max() > 0:
        return np.full(network.size(query), math.inf)
    matrix = gibbs_matrix(known, evidence, blocks)
    return frequency_errors(
        matrix, known.probabilities, count, indicators(known, query)
    )


def expected_error(
    method: str,
    network: Network,
    query: str,
    evidence: Evidence,
    count: int,
    blocks: Blocks = (),
) -> np.ndarray:
    if method == "gibbs":
        return gibbs_error(network, query, evidence, count, blocks)
    error = rejection_error if method == "rejection" else weighting_error
    return error(network, query, evidence, count)
