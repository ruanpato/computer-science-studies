"""The figures of the case study, computed from project.toml: the errors of the estimates and the drops of the burndown."""

import tomllib
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

DATA = Path(__file__).with_name("project.toml")


@dataclass(frozen=True)
class Estimates:
    """What the team estimated for each task and the total time the task took, in minutes."""

    estimated: list[int]
    total: list[int]

    @property
    def errors(self) -> list[int]:
        return [total - estimated for estimated, total in zip(self.estimated, self.total, strict=True)]

    @property
    def ratios(self) -> list[float]:
        return [total / estimated for estimated, total in zip(self.estimated, self.total, strict=True)]

    @property
    def signed_error(self) -> int:
        return sum(self.errors)

    @property
    def absolute_error(self) -> int:
        return sum(abs(error) for error in self.errors)

    @property
    def ratio(self) -> float:
        return sum(self.total) / sum(self.estimated)


@dataclass(frozen=True)
class Burndown:
    """The readings of a burndown chart: the ideal line and the actual one, which may have fewer readings."""

    ideal: list[float]
    actual: list[float]

    @property
    def drops(self) -> list[float]:
        """How much the remaining work fell from each reading to the next."""
        return [before - after for before, after in pairwise(self.actual)]

    @property
    def last_share(self) -> float:
        """The share of the whole recorded fall that belongs to the last drop."""
        return self.drops[-1] / sum(self.drops)


def load() -> dict:
    with DATA.open("rb") as file:
        return tomllib.load(file)


def estimates_of(data: dict) -> Estimates:
    tasks = data["estimates"]
    return Estimates([task["estimated"] for task in tasks], [task["total"] for task in tasks])


def burndown_of(data: dict) -> Burndown:
    return Burndown(data["sprint1"]["ideal"], data["sprint1"]["actual"])


def report(data: dict) -> str:
    estimates, burndown = estimates_of(data), burndown_of(data)
    rows = zip(data["estimates"], estimates.errors, estimates.ratios, strict=True)
    lines = [
        "Five tasks of sprint 1, in minutes",
        "",
        f"{'task':<20}{'estimated':>10}{'total':>7}{'error':>7}{'ratio':>7}",
    ]
    lines += [
        f"{task['en']:<20}{task['estimated']:>10}{task['total']:>7}{error:>+7}{ratio:>7.2f}"
        for task, error, ratio in rows
    ]
    estimated, total = sum(estimates.estimated), sum(estimates.total)
    lines += [
        f"{'sum':<20}{estimated:>10}{total:>7}{estimates.signed_error:>+7}{estimates.ratio:>7.2f}",
        "",
        f"Error when tasks make up for one another: {estimates.signed_error}. When they do not: {estimates.absolute_error}.",
        "",
        "Burndown of sprint 1 (unit " + data["sprint1"]["unit"] + ")",
        "",
        f"{'reading':<9}{'ideal':>6}{'actual':>8}{'fall':>6}",
    ]
    actual = [f"{value:g}" for value in burndown.actual]
    falls = ["", *(f"{drop:g}" for drop in burndown.drops)]
    for index, ideal in enumerate(burndown.ideal):
        if index < len(actual):
            lines.append(f"{index + 1:<9}{ideal:>6g}{actual[index]:>8}{falls[index]:>6}".rstrip())
        else:
            lines.append(f"{index + 1:<9}{ideal:>6g}  not recorded")
    lines += ["", f"The last fall is {burndown.last_share:.0%} of all the work burned in the readings."]
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(load()))
