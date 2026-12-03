"""The CSV file of the sorting bench: one line for each algorithm, input and size."""

import csv
from dataclasses import dataclass
from pathlib import Path

from algorithm_analysis.errors import AnalysisError

BENCH = Path(__file__).resolve().parents[2] / "data-structures" / "sorting-bench"
RECORDED = BENCH / "measurements.csv"
METRICS = {"comparisons": "comparisons", "time": "median_us"}


@dataclass(frozen=True)
class Series:
    """One measure of an algorithm on an input, by size."""

    algorithm: str
    input: str
    sizes: tuple[int, ...]
    values: tuple[float, ...]

    @property
    def points(self) -> list[tuple[int, float]]:
        return list(zip(self.sizes, self.values, strict=True))


class Measurements(dict[str, Series]):
    """The series by name, such as "merge random". A short run of the bench has only some."""

    def __missing__(self, name: str) -> Series:
        raise AnalysisError(
            f"The file has no {name}. The charts need the whole run of the sorting bench."
        )


def read(path: Path = RECORDED, metric: str = "comparisons") -> Measurements:
    """The series of the file, in the order of the file."""
    column = METRICS[metric]
    found: dict[tuple[str, str], list[tuple[int, float]]] = {}
    try:
        with path.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                value = float(row[column])
                points = found.setdefault((row["algorithm"], row["input"]), [])
                points.append((int(row["size"]), value))
    except OSError as error:
        raise AnalysisError(
            f"Cannot read {path}: {error.strerror}. Give the CSV file of the sorting bench with --csv."
        ) from error
    except (KeyError, TypeError, ValueError, csv.Error) as error:
        raise AnalysisError(
            f"{path} is not a CSV file of the sorting bench: its columns are algorithm, input, size, "
            "comparisons and median_us, among others."
        ) from error
    if not found:
        raise AnalysisError(f"{path} has no measurements.")
    return Measurements(
        (
            f"{algorithm} {kind}",
            Series(algorithm, kind, *map(tuple, zip(*sorted(points), strict=True))),
        )
        for (algorithm, kind), points in found.items()
    )


def per_search(series: Series) -> Series:
    """The binary insertion sort makes one binary search for each item. What it takes for 2n items and not for n is
    n searches, among n to 2n - 1 items: their average, for each n."""
    pairs = zip(series.points, series.points[1:], strict=False)
    found = [(n, (more - less) / n) for (n, less), (m, more) in pairs if m == 2 * n]
    if not found:
        raise AnalysisError(
            f"The file has only one size of {series.algorithm} {series.input}, and a search takes two."
        )
    sizes, values = zip(*found, strict=True)
    return Series(series.algorithm, series.input, sizes, values)
