"""The model: hidden states, visible symbols and three tables of probabilities."""

import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

MODELS = Path(__file__).resolve().parents[1] / "models"
TOLERANCE = 1e-8


def safe_log(probabilities: np.ndarray) -> np.ndarray:
    """The natural logarithm, with log 0 = -inf and no warning."""
    with np.errstate(divide="ignore"):
        return np.log(probabilities)


@dataclass(frozen=True)
class Model:
    """A hidden Markov model with N states and M symbols.

    initial[i] = P(q_1 = i), transition[i, j] = P(q_{t+1} = j | q_t = i) and
    emission[i, k] = P(o_t = k | q_t = i).
    """

    states: tuple[str, ...]
    symbols: tuple[str, ...]
    initial: np.ndarray
    transition: np.ndarray
    emission: np.ndarray
    about: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "states", tuple(self.states))
        object.__setattr__(self, "symbols", tuple(self.symbols))
        n, m = len(self.states), len(self.symbols)
        if n == 0 or m == 0:
            raise ValueError("a model needs at least one state and one symbol")
        for kind, names in (("state", self.states), ("symbol", self.symbols)):
            if len(set(names)) != len(names):
                raise ValueError(f"a {kind} name is repeated")
        shapes = {"initial": (n,), "transition": (n, n), "emission": (n, m)}
        for name, shape in shapes.items():
            try:
                table = np.array(getattr(self, name), dtype=float)
            except (TypeError, ValueError):
                raise ValueError(f"{name} is not a table of numbers") from None
            if table.shape != shape:
                raise ValueError(
                    f"{name} has shape {table.shape}, but {n} states and {m} symbols need {shape}"
                )
            if not (table >= 0).all():
                raise ValueError(f"{name} has a number that is not a probability")
            if np.abs(table.sum(axis=-1) - 1).max() > TOLERANCE:
                raise ValueError(
                    f"the probabilities of {name} do not add up to 1 in every row"
                )
            table.setflags(write=False)
            object.__setattr__(self, name, table)

    def encode(self, symbols: Iterable[str]) -> np.ndarray:
        """The indices of a sequence of symbols; an unknown symbol is an error that lists the known ones."""
        index = {symbol: k for k, symbol in enumerate(self.symbols)}
        codes = []
        for symbol in symbols:
            if symbol not in index:
                raise ValueError(
                    f"the model has no symbol {symbol!r}; it has {', '.join(self.symbols)}"
                )
            codes.append(index[symbol])
        if not codes:
            raise ValueError("the sequence is empty")
        return np.array(codes, dtype=int)

    def likelihoods(self, observations: Sequence[int]) -> np.ndarray:
        """b[t, i] = P(o_t | q_t = i), the only thing the algorithms need to know about the emissions."""
        return self.emission[:, np.asarray(observations, dtype=int)].T

    def sample(
        self, length: int, rng: np.random.Generator
    ) -> tuple[np.ndarray, np.ndarray]:
        """A path of hidden states and the symbols it emits, of the given length."""
        n, m = self.emission.shape
        states = np.empty(length, dtype=int)
        observations = np.empty(length, dtype=int)
        distribution = self.initial
        for t in range(length):
            states[t] = rng.choice(n, p=distribution)
            observations[t] = rng.choice(m, p=self.emission[states[t]])
            distribution = self.transition[states[t]]
        return states, observations

    def reorder(self, order: Sequence[int]) -> "Model":
        """The same model with its states in another order."""
        order = list(order)
        return Model(
            tuple(self.states[i] for i in order),
            self.symbols,
            self.initial[order],
            self.transition[np.ix_(order, order)],
            self.emission[order],
            self.about,
        )


def random_model(
    states: Sequence[str], symbols: Sequence[str], rng: np.random.Generator
) -> Model:
    """A model whose rows are drawn uniformly over the distributions (a flat Dirichlet)."""
    n, m = len(states), len(symbols)
    return Model(
        tuple(states),
        tuple(symbols),
        rng.dirichlet(np.ones(n)),
        rng.dirichlet(np.ones(n), size=n),
        rng.dirichlet(np.ones(m), size=n),
    )


def model_names() -> list[str]:
    return sorted(path.stem for path in MODELS.glob("*.json"))


def load_model(name: str) -> Model:
    """A model of the folder models/ by its name, or any .json file with the same fields."""
    path = MODELS / f"{name}.json" if name in model_names() else Path(name)
    if not path.is_file():
        raise ValueError(
            f"there is no model {name!r}; use {', '.join(model_names())} or a .json file"
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        fields = (data["states"], data["symbols"], data["initial"])
        fields += (data["transition"], data["emission"], data.get("about", ""))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError(f"{path} is not valid JSON: {error}") from None
    except (KeyError, TypeError, AttributeError):
        raise ValueError(
            f"{path} needs the fields states, symbols, initial, transition and emission"
        ) from None
    return Model(*fields)
