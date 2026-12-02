"""What several tests need: random networks, and the same answers from NumPy."""

import numpy as np

from bayesnet import library
from bayesnet.exact import factors_of
from bayesnet.network import Network, Variable


def question(name: str) -> tuple[Network, str, dict[str, int]]:
    """A network of the library with its usual question."""
    network, usual = library.load(name), library.QUESTIONS[name]
    return network, usual.query, network.evidence(usual.evidence)


def random_network(rng: np.random.Generator, count: int, zeros: float = 0.0) -> Network:
    """Two or three states for each variable, up to three parents, and tables from a flat Dirichlet. `zeros` is the share
    of the numbers that become 0, with at least one left in each row."""
    states = [tuple("abc"[: rng.integers(2, 4)]) for _ in range(count)]
    variables = []
    for k in range(count):
        chosen = rng.choice(k, size=min(k, rng.integers(0, 4)), replace=False)
        parents = sorted(int(one) for one in chosen)
        shape = [len(states[one]) for one in parents]
        table = rng.dirichlet(np.ones(len(states[k])), size=shape)
        dead = rng.random(table.shape) < zeros
        np.put_along_axis(dead, table.argmax(axis=-1)[..., None], False, axis=-1)
        table = np.where(dead, 0.0, table)
        table /= table.sum(axis=-1, keepdims=True)
        names = tuple(f"V{one}" for one in parents)
        variables.append(Variable(f"V{k}", states[k], names, table))
    return Network("random", variables)


def random_question(
    rng: np.random.Generator, network: Network, observed: int
) -> tuple[str, dict[str, int]]:
    names = [str(name) for name in rng.permutation(network.names)]
    return names[0], {
        name: int(rng.integers(network.size(name))) for name in names[1 : observed + 1]
    }


def by_einsum(network: Network, query: str, evidence: dict[str, int]) -> np.ndarray:
    """P(query, evidence) for each state of the query, as one sum of products by numpy.einsum, which knows nothing about
    networks."""
    place = {name: k for k, name in enumerate(network.names)}
    terms: list = []
    for factor in factors_of(network):
        terms += [factor.table, [place[name] for name in factor.names]]
    for name, state in evidence.items():
        terms += [np.eye(network.size(name))[state], [place[name]]]
    return np.einsum(*terms, [place[query]], optimize="greedy")
