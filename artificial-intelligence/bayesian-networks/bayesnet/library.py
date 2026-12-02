"""The networks of the folder networks/, a question to ask each one, and networks that a function builds at any size."""

from pathlib import Path
from typing import NamedTuple

import numpy as np

from bayesnet.network import Network, NetworkError, Variable
from bayesnet.text import read_file

NETWORKS = Path(__file__).resolve().parents[1] / "networks"
YES_NO = ("yes", "no")


class Question(NamedTuple):
    query: str
    evidence: dict[str, str]


QUESTIONS = {
    "alarm": Question("Burglary", {"JohnCalls": "yes", "MaryCalls": "yes"}),
    "cat": Question("Mood", {"Rug": "coffee", "Memo": "intern"}),
    "printer": Question("Deadline", {"Light": "disco", "Cake": "yes"}),
    "lamp": Question("Upstairs", {"Lamp": "on"}),
    "gossip": Question("Heard01", {f"Whispers{k:02}": "yes" for k in range(1, 13)}),
}


def load(name: str) -> Network:
    """A network by its name, or any file in the text format."""
    if name == "gossip":
        return gossip(12)
    path = NETWORKS / f"{name}.net" if name in QUESTIONS else Path(name)
    if not path.is_file():
        raise NetworkError(
            f"there is no network {name!r}; use {', '.join(QUESTIONS)} or the path of a file"
        )
    return read_file(path)


def gossip(colleagues: int) -> Network:
    """The secret of the boss, what each colleague heard of it, and who whispers by the coffee machine.

    The secret is the only thing that the colleagues share. Eliminating it first ties all of them together in one
    factor with 2^colleagues numbers. Eliminating it last never needs more than four.
    """
    variables = [Variable("Secret", ("merger", "birthday"), (), np.array([0.3, 0.7]))]
    for k in range(1, colleagues + 1):
        heard, whispers = f"Heard{k:02}", f"Whispers{k:02}"
        spread = 0.5 + 0.4 * (k % 3) / 2
        table = np.array([[spread, 1 - spread], [0.2, 0.8]])
        variables.append(Variable(heard, YES_NO, ("Secret",), table))
        table = np.array([[0.8, 0.2], [0.3, 0.7]])
        variables.append(Variable(whispers, YES_NO, (heard,), table))
    about = f"A secret that {colleagues} colleagues may have heard, and who whispers."
    return Network("gossip", variables, about)


def proportion(points: int, a: float, b: float, trials: int) -> Network:
    """The Beta-Binomial model as a network: an unknown rate, and trials that depend on nothing else.

    A rate is a number between 0 and 1, and a network has only a few states for each variable, so the rate takes the
    middles of `points` equal intervals, with the Beta(a, b) density as their prior.
    """
    rates = (np.arange(points) + 0.5) / points
    prior = rates ** (a - 1) * (1 - rates) ** (b - 1)
    names = tuple(f"{rate:.6g}" for rate in rates)
    variables = [Variable("Rate", names, (), prior / prior.sum())]
    table = np.stack([rates, 1 - rates], axis=1)
    for k in range(1, trials + 1):
        variables.append(Variable(f"Walk{k:02}", ("broken", "safe"), ("Rate",), table))
    about = (
        f"The share of walks that break a mug, on {points} values, and {trials} walks."
    )
    return Network("proportion", variables, about)


def chain_of_states(
    states: tuple[str, ...],
    symbols: tuple[str, ...],
    initial: np.ndarray,
    transition: np.ndarray,
    emission: np.ndarray,
    length: int,
) -> Network:
    """A hidden Markov model as a network: one hidden and one visible variable for each moment."""
    variables = []
    for t in range(1, length + 1):
        before = (f"State{t - 1}",) if t > 1 else ()
        table = transition if t > 1 else initial
        variables.append(Variable(f"State{t}", states, before, table))
        variables.append(Variable(f"Symbol{t}", symbols, (f"State{t}",), emission))
    return Network(
        "unrolled", variables, f"A hidden Markov model, {length} moments long."
    )
