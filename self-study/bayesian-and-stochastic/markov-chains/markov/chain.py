"""A finite Markov chain: named states and the probabilities of moving between them."""

import json
import math
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

CHAINS = Path(__file__).resolve().parents[1] / "chains"
TOLERANCE = 1e-8


@dataclass(frozen=True)
class Chain:
    """transition[i, j] = P(next state is j | current state is i), so every row adds up to 1."""

    states: tuple[str, ...]
    transition: np.ndarray
    about: str = ""

    def __post_init__(self) -> None:
        states = tuple(self.states)
        object.__setattr__(self, "states", states)
        if not states:
            raise ValueError("a chain needs at least one state")
        if len(set(states)) != len(states):
            raise ValueError("a state name is repeated")
        try:
            table = np.array(self.transition, dtype=float)
        except (TypeError, ValueError):
            raise ValueError(
                "the transition matrix is not a table of numbers"
            ) from None
        n = len(states)
        if table.shape != (n, n):
            raise ValueError(
                f"the transition matrix has shape {table.shape}, but {n} states need {(n, n)}"
            )
        if not (table >= 0).all():
            raise ValueError(
                "the transition matrix has a number that is not a probability"
            )
        for state, total in zip(states, table.sum(axis=1), strict=True):
            if abs(total - 1) > TOLERANCE:
                raise ValueError(f"the row of {state} adds up to {total:.6g}, not 1")
        table.setflags(write=False)
        object.__setattr__(self, "transition", table)

    def __len__(self) -> int:
        return len(self.states)

    def index(self, name: str) -> int:
        if name not in self.states:
            raise ValueError(
                f"the chain has no state {name!r}; it has {', '.join(self.states)}"
            )
        return self.states.index(name)

    def simulate(self, steps: int, rng: np.random.Generator, start: int) -> np.ndarray:
        """A trajectory: the start and the states after each of the given number of steps."""
        # A uniform draw falls in one of the pieces into which the row cuts the interval from 0 to 1. The sum of a
        # row may be 1 only up to rounding, so it is divided by its own total: the last piece ends at exactly 1.
        ends = np.cumsum(self.transition, axis=1)
        rows = (ends / ends[:, -1:]).tolist()
        path = [start]
        state = start
        for draw in rng.random(steps).tolist():
            state = bisect_right(rows[state], draw)
            path.append(state)
        return np.array(path)

    def after(self, steps: int, start: np.ndarray) -> np.ndarray:
        """The distribution of the state after some steps, from a distribution of the first one: start P^steps."""
        return start @ np.linalg.matrix_power(self.transition, steps)


def concentrated(size: int, state: int) -> np.ndarray:
    """The distribution of somebody who knows the state: 1 there and 0 elsewhere."""
    start = np.zeros(size)
    start[state] = 1.0
    return start


def reachable(transition: np.ndarray) -> np.ndarray:
    """reach[i, j]: j can be reached from i in zero or more steps. Warshall's closure of the arrows."""
    reach = (transition > 0) | np.eye(len(transition), dtype=bool)
    for k in range(len(transition)):
        reach |= np.outer(reach[:, k], reach[k])
    return reach


def classes(transition: np.ndarray) -> list[tuple[list[int], bool]]:
    """The communicating classes, in the order of their first state, and whether each one is closed.

    Two states communicate when each can be reached from the other; a class is closed when nothing leaves it.
    """
    reach = reachable(transition)
    both = reach & reach.T
    found: list[tuple[list[int], bool]] = []
    seen: set[int] = set()
    for i in range(len(transition)):
        if i not in seen:
            members = np.flatnonzero(both[i])
            seen.update(members.tolist())
            closed = bool((reach[i] == both[i]).all())
            found.append((members.tolist(), closed))
    return found


def period(transition: np.ndarray, members: Sequence[int]) -> int:
    """The greatest common divisor of the lengths of the loops inside a class; 0 when it has no loop.

    With the distance d of each state from the first one, an arrow from i to j closes loops whose lengths
    differ by multiples of d(i) + 1 - d(j), and the divisor of those numbers is the period.
    """
    inside = set(members)
    distance = {members[0]: 0}
    queue = [members[0]]
    divisor = 0
    for i in queue:
        for j in np.flatnonzero(transition[i]).tolist():
            if j in inside:
                if j not in distance:
                    distance[j] = distance[i] + 1
                    queue.append(j)
                divisor = math.gcd(divisor, distance[i] + 1 - distance[j])
    return divisor


def mermaid(chain: Chain) -> str:
    """The transition diagram as a Mermaid flowchart, which GitHub draws."""
    lines = ["flowchart LR"]
    lines += [f"    s{i}(({name}))" for i, name in enumerate(chain.states)]
    for i, row in enumerate(chain.transition):
        for j in np.flatnonzero(row).tolist():
            lines.append(f"    s{i} -->|{row[j]:.4g}| s{j}")
    return "\n".join(lines)


def chain_names() -> list[str]:
    return sorted(path.stem for path in CHAINS.glob("*.json"))


def load_chain(name: str) -> Chain:
    """A chain of the folder chains/ by its name, or any .json file with states and transition."""
    path = CHAINS / f"{name}.json" if name in chain_names() else Path(name)
    if not path.is_file():
        raise ValueError(
            f"there is no chain {name!r}; use {', '.join(chain_names())} or a .json file"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        fields = (data["states"], data["transition"], data.get("about", ""))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError(f"{path} is not valid JSON: {error}") from None
    except (KeyError, TypeError, AttributeError):
        raise ValueError(f"{path} needs the fields states and transition") from None
    return Chain(*fields)
