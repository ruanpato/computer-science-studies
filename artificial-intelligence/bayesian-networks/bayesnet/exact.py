"""Exact inference: P(query | evidence) by enumeration and by variable elimination.

Both compute the same sum of products. Enumeration walks over every combination of states of the hidden variables.
Variable elimination moves each sum inside the products that do not depend on it, and keeps the results in factors.
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np

from bayesnet.factors import Factor, factors_of
from bayesnet.network import Evidence, Network, NetworkError

WORLDS_LIMIT = 2**20
FACTOR_LIMIT = 2**26


class ImpossibleEvidence(NetworkError):
    """The evidence has probability 0, so there is nothing to condition on."""


@dataclass(frozen=True)
class Step:
    """One variable eliminated: the factors that mention it, multiplied and added over its states."""

    name: str
    joined: tuple[
        tuple[str, ...], ...
    ]  # the variables of each factor that was multiplied
    factor: Factor  # the result, without the variable
    size: int  # the numbers in the product, before the sum


@dataclass(frozen=True)
class Answer:
    """P(query | evidence), one number for each state of the query."""

    probabilities: np.ndarray
    log_evidence: float  # ln P(evidence)
    multiplications: int
    steps: list[Step] = field(default_factory=list)

    @property
    def evidence(self) -> float:
        return math.exp(self.log_evidence)

    @property
    def largest(self) -> int:
        return max((step.size for step in self.steps), default=1)


def check_question(network: Network, query: str, evidence: Evidence) -> None:
    network[query]
    for name, state in evidence.items():
        if not 0 <= state < network.size(name):
            raise NetworkError(f"{name} has no state number {state}")
    if query in evidence:
        raise NetworkError(
            f"{query} is the question and also part of the evidence; take it out of one of them"
        )


def impossible(network: Network, evidence: Evidence) -> ImpossibleEvidence:
    states = [f"{name}={network[name].states[k]}" for name, k in evidence.items()]
    return ImpossibleEvidence(
        f"{', '.join(states)} cannot happen in {network.name}: its probability is 0, "
        "so nothing can be concluded from it"
    )


def enumeration(network: Network, query: str, evidence: Evidence) -> Answer:
    """Add the probability of every world that agrees with the evidence, once for each state of the query.

    The recursion goes through the variables with parents first. An observed variable multiplies by one number; a hidden
    one adds over its states. The same products are computed again in every branch.
    """
    check_question(network, query, evidence)
    hidden = [n for n in network.names if n != query and n not in evidence]
    if network.worlds(hidden) > WORLDS_LIMIT or len(network.names) > 200:
        raise NetworkError(
            f"enumeration would visit {network.worlds(hidden):,} worlds of {network.name} for each state of {query}; "
            "use variable elimination"
        )
    multiplications = 0

    def total(position: int, world: dict[str, int]) -> float:
        nonlocal multiplications
        if position == len(network.variables):
            return 1.0
        one = network.variables[position]
        row = one.table[tuple(world[parent] for parent in one.parents)]
        if one.name in world:
            multiplications += 1
            return float(row[world[one.name]]) * total(position + 1, world)
        multiplications += len(row)
        return sum(
            float(p) * total(position + 1, {**world, one.name: state})
            for state, p in enumerate(row)
        )

    weights = np.array(
        [total(0, {**evidence, query: state}) for state in range(network.size(query))]
    )
    if not weights.sum() > 0:
        raise impossible(network, evidence)
    return Answer(weights / weights.sum(), math.log(weights.sum()), multiplications)


Scope = frozenset[str]
Cost = Callable[[str, list[Scope], Network], int]


def neighbours(name: str, scopes: list[Scope]) -> Scope:
    """The variables that share a factor with this one: the variables of the factor that eliminating it creates."""
    return frozenset().union(*(s for s in scopes if name in s)) - {name}


def count_neighbours(name: str, scopes: list[Scope], network: Network) -> int:
    return len(neighbours(name, scopes))


def count_numbers(name: str, scopes: list[Scope], network: Network) -> int:
    return network.worlds(neighbours(name, scopes))


def count_new_pairs(name: str, scopes: list[Scope], network: Network) -> int:
    """How many pairs of variables would meet in a factor for the first time."""
    near = neighbours(name, scopes)
    together = {(a, b) for s in scopes for a in s & near for b in s & near if a < b}
    return len(near) * (len(near) - 1) // 2 - len(together)


HEURISTICS: dict[str, Cost] = {
    "min-neighbours": count_neighbours,
    "min-size": count_numbers,
    "min-fill": count_new_pairs,
}
ORDERS = (*HEURISTICS, "forward", "backward")


def relevant(network: Network, query: str, evidence: Evidence) -> Network:
    """The part of the network that decides the answer: the query, the evidence and everything above them.

    The table of any other variable adds up to 1 whatever its parents do, so it can be ignored.
    """
    useful = network.ancestors([query, *evidence])
    if len(useful) == len(network.names):
        return network
    kept = [one for one in network.variables if one.name in useful]
    return Network(network.name, kept, network.about)


def hidden_variables(network: Network, query: str, evidence: Evidence) -> list[str]:
    """What has to be summed out, in the order of the network."""
    return [n for n in network.names if n != query and n not in evidence]


def scopes_of(network: Network, evidence: Evidence) -> list[Scope]:
    """The variables of each factor once the evidence is fixed."""
    return [frozenset(f.names) - set(evidence) for f in factors_of(network)]


def elimination_order(
    network: Network, query: str, evidence: Evidence, how: str = "min-fill"
) -> list[str]:
    """The hidden variables in the order in which to eliminate them.

    `forward` starts at the roots and `backward` at the leaves. The other three are greedy: at each step they take the
    variable that costs least now, by the number of its neighbours, by the size of the new factor or by the pairs of
    variables that meet for the first time. The best order of all is an NP-hard problem of its own.
    """
    hidden = hidden_variables(network, query, evidence)
    if how in ("forward", "backward"):
        return hidden if how == "forward" else hidden[::-1]
    if how not in HEURISTICS:
        raise NetworkError(f"there is no order {how!r}; use {', '.join(ORDERS)}")
    cost = HEURISTICS[how]
    scopes = scopes_of(network, evidence)
    order: list[str] = []
    while hidden:
        best = min(hidden, key=lambda name: cost(name, scopes, network))
        created = neighbours(best, scopes)
        scopes = [s for s in scopes if best not in s] + [created]
        hidden.remove(best)
        order.append(best)
    return order


def largest_product(network: Network, evidence: Evidence, order: Sequence[str]) -> int:
    """The numbers in the largest product that this order needs, without computing any."""
    scopes = scopes_of(network, evidence)
    largest = 1
    for name in order:
        created = neighbours(name, scopes)
        largest = max(largest, network.worlds(created | {name}))
        scopes = [s for s in scopes if name not in s] + [created]
    return largest


def elimination(
    network: Network,
    query: str,
    evidence: Evidence,
    order: str | Sequence[str] = "min-fill",
    prune: bool = True,
) -> Answer:
    """Variable elimination: for each hidden variable, multiply the factors that mention it and add over its states.

    `order` is the name of an order or a list of every hidden variable. Each product is divided by its largest
    number, and the factor keeps the logarithm of what was divided, so that hundreds of observations do not round to 0.
    """
    check_question(network, query, evidence)
    if prune:
        network = relevant(network, query, evidence)
    hidden = hidden_variables(network, query, evidence)
    if isinstance(order, str):
        order = elimination_order(network, query, evidence, order)
    elif sorted(order) != sorted(hidden):
        raise NetworkError(
            f"the order has to name each of {', '.join(hidden) or 'no variables'} once"
        )
    size = largest_product(network, evidence, order)
    if size > FACTOR_LIMIT:
        raise NetworkError(
            f"this order needs a factor with {size:,} numbers; try another order, or sampling"
        )
    factors = [factor.given(evidence) for factor in factors_of(network)]
    steps: list[Step] = []
    multiplications = 0

    def multiply(joined: list[Factor]) -> Factor:
        nonlocal multiplications
        product = joined[0]
        for factor in joined[1:]:
            product = product * factor
            multiplications += product.table.size
        if not product.table.max() > 0:
            raise impossible(network, evidence)
        return product.scaled()

    for name in order:
        joined = [factor for factor in factors if name in factor.names]
        product = multiply(joined)
        result = product.sum_out(name)
        factors = [factor for factor in factors if name not in factor.names]
        factors.append(result)
        scopes = tuple(factor.names for factor in joined)
        steps.append(Step(name, scopes, result, product.table.size))
    # What is left mentions the query or nothing at all. One factor at a time, to keep the scale.
    weights = Factor((query,), np.ones(network.size(query)))
    for factor in factors:
        weights = multiply([weights, factor])
    total = float(weights.table.sum())
    return Answer(
        weights.table / total,
        weights.log_scale + math.log(total),
        multiplications,
        steps,
    )


def joint_table(network: Network) -> Factor:
    """The probability of every world, as one table with an axis for each variable. Only for small networks."""
    if network.worlds() > WORLDS_LIMIT:
        raise NetworkError(
            f"{network.name} has {network.worlds():,} worlds, too many for one table"
        )
    joint = Factor((), np.array(1.0))
    for factor in factors_of(network):
        joint = joint * factor
    return Factor(network.names, joint.spread(network.names))
