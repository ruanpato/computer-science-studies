"""The exploratory analysis: the empty fields of each list, survival by each main variable, and the charts.

Every number here is an aggregate over groups of passengers; no row is printed. The charts are SVG files
written into build/, made when the command runs and never committed.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from titanic.data import Passenger
from titanic.features import deck_of, family_kind, raw_title, title_group

AGE_BANDS = (
    (0, 12, "0-11"),
    (12, 18, "12-17"),
    (18, 30, "18-29"),
    (30, 45, "30-44"),
    (45, 60, "45-59"),
)


def age_band(age: float | None) -> str:
    if age is None:
        return "unknown"
    for low, high, label in AGE_BANDS:
        if low <= age < high:
            return label
    return "60+"


def family_size(p: Passenger) -> int:
    return p.sibsp + p.parch + 1


@dataclass(frozen=True)
class Variable:
    name: str
    what: str
    key: Callable[[Passenger], str]
    order: Sequence[str] = ()


VARIABLES = (
    Variable("sex", "sex", lambda p: p.sex, ("female", "male")),
    Variable("class", "ticket class", lambda p: str(p.pclass), ("1", "2", "3")),
    Variable(
        "title",
        "honorific, grouped",
        lambda p: title_group(raw_title(p.name)),
        ("Mr", "Mrs", "Miss", "Master", "Rare"),
    ),
    Variable(
        "age",
        "age band",
        lambda p: age_band(p.age),
        [b[2] for b in AGE_BANDS] + ["60+", "unknown"],
    ),
    Variable(
        "family",
        "family size: alone, 2 to 4, 5 or more",
        lambda p: family_kind(family_size(p)),
        ("alone", "small", "large"),
    ),
    Variable(
        "port",
        "port of embarkation",
        lambda p: p.embarked or "unknown",
        ("C", "Q", "S", "unknown"),
    ),
    Variable(
        "cabin",
        "cabin known",
        lambda p: "known" if p.cabin else "unknown",
        ("known", "unknown"),
    ),
    Variable("deck", "deck of the first cabin", lambda p: deck_of(p.cabin), ()),
)
BY_NAME = {v.name: v for v in VARIABLES}


@dataclass(frozen=True)
class Group:
    value: str
    passengers: int
    survivors: int

    @property
    def rate(self) -> float:
        return self.survivors / self.passengers if self.passengers else 0.0


def survival_by(passengers: Sequence[Passenger], variable: Variable) -> list[Group]:
    """The passengers and survivors of each value of a variable, in the variable's order (others after,
    alphabetically)."""
    counts: dict[str, list[int]] = {}
    for p in passengers:
        if p.survived is None:
            raise ValueError("survival_by needs passengers with an outcome")
        entry = counts.setdefault(variable.key(p), [0, 0])
        entry[0] += 1
        entry[1] += p.survived
    order = [v for v in variable.order if v in counts] + sorted(
        v for v in counts if v not in variable.order
    )
    return [Group(v, counts[v][0], counts[v][1]) for v in order]


FIELDS = ("age", "fare", "cabin", "embarked")


def empty_fields(passengers: Sequence[Passenger]) -> dict[str, int]:
    """How many passengers have each field that can be empty left empty."""
    return {
        "age": sum(p.age is None for p in passengers),
        "fare": sum(p.fare is None for p in passengers),
        "cabin": sum(p.cabin is None for p in passengers),
        "embarked": sum(p.embarked is None for p in passengers),
    }


def summary(passengers: Sequence[Passenger]) -> dict[str, float]:
    ages = sorted(p.age for p in passengers if p.age is not None)
    fares = sorted(p.fare for p in passengers if p.fare is not None)

    def median(values: list[float]) -> float:
        if not values:
            return float("nan")
        mid = len(values) // 2
        return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2

    return {
        "passengers": len(passengers),
        "age median": median(ages),
        "age min": ages[0] if ages else float("nan"),
        "age max": ages[-1] if ages else float("nan"),
        "fare median": median(fares),
        "family median": median(sorted(float(family_size(p)) for p in passengers)),
    }


def plot_all(passengers: Sequence[Passenger], folder: Path, title: str) -> list[Path]:
    """One SVG chart of the survival rate for each variable, and one of the age of survivors and of the
    others; returns the paths written."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"svg.hashsalt": "titanic", "font.size": 10})
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    overall = sum(p.survived or 0 for p in passengers) / len(passengers)
    for variable in VARIABLES:
        groups = survival_by(passengers, variable)
        fig, ax = plt.subplots(figsize=(6, 3.4))
        labels = [g.value for g in groups]
        ax.bar(labels, [g.rate for g in groups], color="#3b6ea8", width=0.6)
        ax.axhline(overall, color="#888888", linewidth=1, linestyle="--")
        ax.text(
            len(labels) - 0.5,
            overall,
            " all",
            va="bottom",
            ha="right",
            color="#666666",
            fontsize=8,
        )
        for i, g in enumerate(groups):
            ax.text(
                i,
                g.rate,
                f"{g.rate:.0%}\nn={g.passengers}",
                ha="center",
                va="bottom",
                fontsize=8,
            )
        ax.set_ylim(0, 1.15)
        ax.set_ylabel("survival rate")
        ax.set_title(f"{title}: survival by {variable.what}", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        path = folder / f"survival-by-{variable.name}.svg"
        fig.savefig(path, metadata={"Date": None})
        plt.close(fig)
        written.append(path)
    fig, ax = plt.subplots(figsize=(6, 3.4))
    bins = list(range(0, 85, 5))
    for outcome, label, colour in (
        (1, "survived", "#3b6ea8"),
        (0, "did not", "#c8a04a"),
    ):
        ages = [
            p.age for p in passengers if p.age is not None and p.survived == outcome
        ]
        ax.hist(ages, bins=bins, alpha=0.65, label=label, color=colour)
    ax.set_xlabel("age (passengers with a known age)")
    ax.set_ylabel("passengers")
    ax.set_title(f"{title}: age of survivors and of the others", fontsize=10)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path = folder / "age-by-outcome.svg"
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    written.append(path)
    return written


def plot_curve(
    sizes: Sequence[float],
    train: Sequence[float],
    test: Sequence[float],
    path: Path,
    title: str,
) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"svg.hashsalt": "titanic", "font.size": 10})
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.plot(sizes, train, marker="o", color="#c8a04a", label="training folds")
    ax.plot(sizes, test, marker="o", color="#3b6ea8", label="validation fold")
    ax.set_xlabel("passengers in the training folds")
    ax.set_ylabel("accuracy")
    ax.set_title(title, fontsize=10)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    return path


def plot_importance(
    rows: Sequence[tuple[str, float, float]], path: Path, title: str
) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"svg.hashsalt": "titanic", "font.size": 10})
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = list(reversed(rows))
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.barh(
        [r[0] for r in ordered],
        [r[1] for r in ordered],
        xerr=[r[2] for r in ordered],
        color="#3b6ea8",
    )
    ax.set_xlabel("drop in validation accuracy when the column is shuffled")
    ax.set_title(title, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    return path
