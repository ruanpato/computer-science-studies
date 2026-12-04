"""The stored runs: what plan.toml says, what the CSV files have, and the observations that the tests take."""

import csv
import math
import tomllib
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

FOLDER = Path(__file__).resolve().parent.parent / "experiment"
SUMMARIES: dict[str, Callable[[Sequence[int]], float]] = {
    "median": median,
    "mean": mean,
    "best": min,
    "worst": max,
}
RUN_COLUMNS = (
    "instance",
    "cities",
    "technique",
    "seed",
    "budget",
    "reads",
    "candidates",
    "cost",
    "reference",
    "reference_from",
)


@dataclass(frozen=True)
class Plan:
    instances: tuple[str, ...]
    techniques: tuple[str, ...]
    budget: int
    runs: int
    curves: tuple[str, ...]
    parts: int
    summary: str
    level: float
    zeros: str


@dataclass(frozen=True)
class Instance:
    name: str
    kind: str
    cities: int
    bound: int  # no tour is shorter


@dataclass(frozen=True)
class Experiment:
    plan: Plan
    instances: tuple[Instance, ...]
    costs: dict[tuple[str, str], tuple[int, ...]]  # by instance and technique, by seed
    curves: dict[tuple[str, str], tuple[tuple[int | None, ...], ...]]  # run, then part

    @property
    def techniques(self) -> tuple[str, ...]:
        return self.plan.techniques

    def of_kind(self, kind: str) -> list[Instance]:
        return [one for one in self.instances if one.kind == kind]

    def summaries(
        self, instances: Sequence[Instance] | None = None, summary: str | None = None
    ) -> list[list[float]]:
        """One number per instance, a row, and technique, a column. These are the observations."""
        what = SUMMARIES[summary or self.plan.summary]
        return [
            [what(self.costs[one.name, who]) for who in self.techniques]
            for one in (self.instances if instances is None else instances)
        ]

    def gaps(self, technique: str) -> list[float]:
        """How far the median of each instance is above its lower bound, in per cent."""
        return [
            100 * (median(self.costs[one.name, technique]) / one.bound - 1)
            for one in self.instances
        ]


def log_ratios(one: Sequence[float], other: Sequence[float]) -> list[float]:
    """The differences that Wilcoxon's test takes: the logarithms of the ratios, below 0 when the first is shorter."""
    return [math.log(a) - math.log(b) for a, b in zip(one, other, strict=True)]


def percent(log_ratio: float) -> float:
    """A logarithm of a ratio as how much longer the first tour is, in per cent."""
    return 100 * math.expm1(log_ratio)


def read_plan(path: Path) -> Plan:
    text = tomllib.loads(path.read_text(encoding="utf-8"))
    analysis = text["analysis"]
    if analysis["summary"] not in SUMMARIES or analysis["correction"] != "holm":
        raise ValueError(f"{path.name} asks for an analysis that is not here")
    return Plan(
        tuple(text["instances"]),
        tuple(text["techniques"]),
        text["budget"],
        text["runs"],
        tuple(text["curves"]),
        text["parts"],
        analysis["summary"],
        analysis["level"],
        analysis["zeros"],
    )


def read_csv(path: Path, columns: Sequence[str]) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file)
        if rows.fieldnames != list(columns):
            raise ValueError(f"{path.name} does not have the columns {list(columns)}")
        return list(rows)


def load(folder: Path = FOLDER) -> Experiment:
    """Reads an experiment and checks that it has every run of its plan, once, and nothing else."""
    plan = read_plan(folder / "plan.toml")
    table = read_csv(
        folder / "instances.csv", ("instance", "kind", "cities", "seed", "bound")
    )
    instances = tuple(
        Instance(row["instance"], row["kind"], int(row["cities"]), int(row["bound"]))
        for row in table
    )
    if tuple(one.name for one in instances) != plan.instances:
        raise ValueError("instances.csv does not have the instances of plan.toml")
    bounds = {one.name: one for one in instances}

    found: dict[tuple[str, str, int], int] = {}
    for row in read_csv(folder / "runs.csv", RUN_COLUMNS):
        key = row["instance"], row["technique"], int(row["seed"])
        cost, cities = int(row["cost"]), int(row["cities"])
        if key in found or int(row["budget"]) != plan.budget:
            raise ValueError(f"runs.csv has a run that is not in the plan: {key}")
        one = bounds.get(key[0])
        if one is None or cities != one.cities or cost < one.bound:
            raise ValueError(f"runs.csv and instances.csv do not agree about {key}")
        if int(row["reads"]) > plan.budget * cities:
            raise ValueError(f"{key} used more than its budget")
        found[key] = cost
    seeds = range(1, plan.runs + 1)
    wanted = {
        (name, who, seed)
        for name in plan.instances
        for who in plan.techniques
        for seed in seeds
    }
    if found.keys() != wanted:
        raise ValueError("runs.csv does not have every run of the plan once")
    costs = {
        (name, who): tuple(found[name, who, seed] for seed in seeds)
        for name in plan.instances
        for who in plan.techniques
    }
    return Experiment(
        plan, instances, costs, read_curves(folder / "curves.csv", plan, costs)
    )


def read_curves(
    path: Path, plan: Plan, costs: dict[tuple[str, str], tuple[int, ...]]
) -> dict[tuple[str, str], tuple[tuple[int | None, ...], ...]]:
    """The best cost of each run after each part of the budget, or None while it had no tour."""
    columns = ("instance", "technique", "seed", "budget_used", "cost")
    found: dict[tuple[str, str], list[list[int | None]]] = {}
    for row in read_csv(path, columns):
        runs = found.setdefault((row["instance"], row["technique"]), [])
        if len(runs) < int(row["seed"]):
            runs.append([])
        runs[-1].append(int(row["cost"]) if row["cost"] else None)
    wanted = {(name, who) for name in plan.curves for who in plan.techniques}
    if found.keys() != wanted:
        raise ValueError("curves.csv does not have the instances of the plan")
    for key, runs in found.items():
        if [len(run) for run in runs] != [plan.parts] * plan.runs:
            raise ValueError(f"curves.csv does not have every part of {key}")
        if tuple(run[-1] for run in runs) != costs[key]:
            raise ValueError(f"the curves of {key} do not end at the costs of runs.csv")
    return {key: tuple(tuple(run) for run in runs) for key, runs in found.items()}
