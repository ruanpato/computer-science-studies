"""The charts and the growth table of the sorting bench, with the standard library only.

    python3 charts.py [CSV [FOLDER]]

Reads the measurements, by default the recorded ones next to this file, and writes four SVG files to the folder, by
default build/sorting-bench: comparisons and time, each on linear and on log-log axes. Then it prints, for each
algorithm and input, by how much the last doubling of the size multiplied the comparisons and the time, next to
what the growth of the algorithm says.

Each file has a panel per algorithm, all with the same axes, and a line per input. The colours follow the theme of
the reader, light or dark, and each mark has a title that a browser shows when the pointer is over it.
"""

import csv
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = ("random", "sorted", "reversed", "duplicates")
ALGORITHMS = {
    "insertion": "insertion sort",
    "binary-insertion": "binary insertion sort",
    "selection": "selection sort",
    "list-insertion": "insertion sort of the list",
    "list-selection": "selection sort of the list",
    "merge": "merge sort",
    "quick": "quick sort",
    "heap": "heap sort",
    "qsort": "qsort() of the C library",
}
GROWTHS: dict[str, Callable[[float], float]] = {
    "n": lambda n: n,
    "n log n": lambda n: n * math.log2(n),
    "n^2": lambda n: n * n,
}
# The growth of the comparisons and of the time of each algorithm, the same for every input or in the order of INPUTS.
# The C standard promises nothing about qsort(), so there is nothing to expect from it.
EXPECTED: dict[str, tuple[Sequence[str], Sequence[str]]] = {
    "insertion": (("n^2", "n", "n^2", "n^2"),) * 2,
    "binary-insertion": (("n log n",) * 4, ("n^2", "n log n", "n^2", "n^2")),
    "selection": (("n^2",) * 4,) * 2,
    "list-insertion": (("n^2",) * 4,) * 2,
    "list-selection": (("n^2",) * 4,) * 2,
    "merge": (("n log n",) * 4,) * 2,
    "quick": (("n log n", "n^2", "n^2", "n^2"),) * 2,
    "heap": (("n log n",) * 4,) * 2,
}


@dataclass(frozen=True)
class Measurement:
    """A line of the CSV file, without the fastest and the slowest run."""

    algorithm: str
    input: str
    size: int
    comparisons: int
    stack_bytes: int
    median_us: float


def read(path: Path) -> list[Measurement]:
    """The measurements of a file. Raises ValueError when it is not one that sorting_bench wrote."""
    rows = []
    with path.open(encoding="utf-8", newline="") as file:
        for number, row in enumerate(csv.DictReader(file), 2):
            try:
                rows.append(
                    Measurement(
                        row["algorithm"],
                        row["input"],
                        int(row["size"]),
                        int(row["comparisons"]),
                        int(row["stack_bytes"]),
                        float(row["median_us"]),
                    )
                )
            except (KeyError, TypeError, ValueError):
                raise ValueError(f"line {number} is not a measurement") from None
            if rows[-1].algorithm not in ALGORITHMS or rows[-1].input not in INPUTS:
                raise ValueError(f"line {number} has an unknown algorithm or input")
    if not rows:
        raise ValueError("there are no measurements in it")
    return rows


# Numbers


def short_count(value: float) -> str:
    for size, unit in ((1e9, "G"), (1e6, "M"), (1e3, "k")):
        if value >= size:
            return f"{value / size:.4g}{unit}"
    return f"{value:.4g}"


def short_time(microseconds: float) -> str:
    for size, unit in ((1e6, "s"), (1e3, "ms"), (1, "µs")):
        if microseconds >= size:
            return f"{microseconds / size:.3g} {unit}"
    return f"{microseconds * 1000:.3g} ns" if microseconds else "0"


@dataclass(frozen=True)
class Metric:
    title: str
    value: Callable[[Measurement], float]
    short: Callable[[float], str]
    guides: str  # what the dashed lines count
    unit: float  # and how much one of them is worth on the axis


METRICS = {
    "comparisons": Metric(
        "Comparisons", lambda row: row.comparisons, short_count, "comparisons", 1
    ),
    "time": Metric(
        "Processor time, median of the runs",
        lambda row: row.median_us,
        short_time,
        "nanoseconds",
        0.001,
    ),
}

# Charts

STYLE = """
  .surface { fill: #fcfcfb } .ink { fill: #0b0b0b } .muted { fill: #52514e }
  .grid { stroke: #e4e3df } .axis { stroke: #8a8983 }
  .guide { stroke: #8a8983; stroke-dasharray: 5 4; fill: none }
  text { font: 12px system-ui, sans-serif } .title { font-size: 16px; font-weight: 600 }
  .name { font-size: 13px; font-weight: 600 }
  .line { fill: none; stroke-width: 2; stroke-linejoin: round }
  .mark { stroke: #fcfcfb; stroke-width: 1 }
  .random { stroke: #2a78d6 } .sorted { stroke: #eb6834 } .reversed { stroke: #1baf7a } .duplicates { stroke: #4a3aa7 }
  .mark.random { fill: #2a78d6 } .mark.sorted { fill: #eb6834 }
  .mark.reversed { fill: #1baf7a } .mark.duplicates { fill: #4a3aa7 }
  .mark.random, .mark.sorted, .mark.reversed, .mark.duplicates { stroke: #fcfcfb }
  @media (prefers-color-scheme: dark) {
    .surface { fill: #1a1a19 } .ink { fill: #f0efec } .muted { fill: #c3c2b7 }
    .grid { stroke: #34332f } .axis, .guide { stroke: #8a8983 }
    .random { stroke: #3987e5 } .sorted { stroke: #d95926 } .reversed { stroke: #199e70 } .duplicates { stroke: #9085e9 }
    .mark.random { fill: #3987e5 } .mark.sorted { fill: #d95926 }
    .mark.reversed { fill: #199e70 } .mark.duplicates { fill: #9085e9 }
    .mark.random, .mark.sorted, .mark.reversed, .mark.duplicates { stroke: #1a1a19 }
  }
"""
COLUMNS, PANEL_WIDTH, PANEL_HEIGHT = 3, 270, 190
LEFT, TOP, GAP_X, GAP_Y, RIGHT, BOTTOM = 64, 118, 92, 62, 56, 48


@dataclass(frozen=True)
class Scale:
    """Where the values of an axis go, between 0 and 1, and the ones that get a label."""

    low: float
    high: float
    ticks: Sequence[float]
    logarithmic: bool

    def place(self, value: float) -> float:
        if self.logarithmic:
            return math.log(value / self.low) / math.log(self.high / self.low)
        return (value - self.low) / (self.high - self.low)


def linear_scale(largest: float) -> Scale:
    step = 10.0 ** math.floor(math.log10(largest))
    if largest / step < 2:
        step /= 2
    elif largest / step > 5:
        step *= 2
    count = math.ceil(largest / step)
    return Scale(0, count * step, [step * i for i in range(count + 1)], False)


def size_scale(sizes: Sequence[int], logarithmic: bool) -> Scale:
    if not logarithmic:
        largest = max(sizes)
        return Scale(0, largest, [largest * i / 4 for i in range(5)], False)
    low, high = min(sizes), max(max(sizes), 2 * min(sizes))
    doublings = round(math.log2(high / low))
    every = max(1, math.ceil(doublings / 3))
    return Scale(low, high, [low * 2**i for i in range(0, doublings + 1, every)], True)


def decade_scale(values: Sequence[float]) -> Scale:
    low = math.floor(math.log10(max(0.001, min(values))))
    high = max(low + 1, math.ceil(math.log10(max(values))))
    every = 1 if high - low <= 4 else 2
    return Scale(
        10.0**low, 10.0**high, [10.0**i for i in range(low, high + 1, every)], True
    )


def marker(kind: str, x: float, y: float, title: str) -> str:
    """A shape per input, so that the colour is not the only thing that tells them apart."""
    attributes = f'class="mark {kind}"'
    if kind == "random":
        shape = f'circle {attributes} cx="{x:.1f}" cy="{y:.1f}" r="4"'
    elif kind == "sorted":
        shape = f'rect {attributes} x="{x - 3.5:.1f}" y="{y - 3.5:.1f}" width="7" height="7"'
    else:
        corners = (
            ((0, -5), (4.5, 3.5), (-4.5, 3.5))
            if kind == "reversed"
            else ((0, -5), (5, 0), (0, 5), (-5, 0))
        )
        points = " ".join(f"{x + dx:.1f},{y + dy:.1f}" for dx, dy in corners)
        shape = f'polygon {attributes} points="{points}"'
    name = shape.split()[0]
    return f"<{shape}><title>{escape(title)}</title></{name}>"


def panel(
    rows: Sequence[Measurement],
    algorithm: str,
    metric: Metric,
    scales: tuple[Scale, Scale],
    origin: tuple[int, int],
) -> list[str]:
    """The chart of an algorithm, with the corner at the top left in origin."""
    (across, up), (left, top) = scales, origin
    bottom, right = top + PANEL_HEIGHT, left + PANEL_WIDTH

    def point(size: float, value: float) -> tuple[float, float]:
        return (
            left + across.place(size) * PANEL_WIDTH,
            bottom - up.place(value) * PANEL_HEIGHT,
        )

    body = [
        f'<text class="ink name" x="{left}" y="{top - 12}">{escape(ALGORITHMS[algorithm])}</text>'
    ]
    for tick in up.ticks:
        y = point(across.low, tick)[1]
        body += [
            f'<line class="grid" x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}"/>',
            f'<text class="muted" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{metric.short(tick)}</text>',
        ]
    for tick in across.ticks:
        x = point(tick, up.ticks[0])[0]
        body += [
            f'<line class="axis" x1="{x:.1f}" x2="{x:.1f}" y1="{bottom}" y2="{bottom + 4}"/>',
            f'<text class="muted" x="{x:.1f}" y="{bottom + 18}" text-anchor="middle">{tick:,.0f}</text>',
        ]
    body.append(
        f'<line class="axis" x1="{left}" x2="{right}" y1="{bottom}" y2="{bottom}"/>'
    )
    if up.logarithmic:
        for name, growth in GROWTHS.items():
            # A straight line from the first size to where it leaves the panel, in short steps since n log n bends.
            steps = [across.low * 2 ** (i / 8) for i in range(400)]
            inside = [
                n
                for n in steps
                if n <= across.high * 1.0001
                and up.low <= growth(n) * metric.unit <= up.high
            ]
            if len(inside) < 2:
                continue
            places = [point(n, growth(n) * metric.unit) for n in inside]
            path = " ".join(f"{x:.1f},{y:.1f}" for x, y in places)
            x, y = places[-1]
            place = (
                f'x="{x + 4:.1f}" y="{y + 4:.1f}"'
                if x > right - 2
                else f'x="{x:.1f}" y="{y - 3:.1f}" text-anchor="middle"'
            )
            body += [
                f'<polyline class="guide" points="{path}"/>',
                f'<text class="muted" {place}>{name.replace("^2", "²")}</text>',
            ]
    for kind in INPUTS:
        line = sorted(
            (row for row in rows if row.algorithm == algorithm and row.input == kind),
            key=lambda row: row.size,
        )
        places = [point(row.size, max(up.low, metric.value(row))) for row in line]
        path = " ".join(f"{x:.1f},{y:.1f}" for x, y in places)
        body.append(f'<polyline class="line {kind}" points="{path}"/>')
        body += [
            marker(
                kind,
                x,
                y,
                f"{ALGORITHMS[algorithm]}, {kind}, {row.size:,} items: {row.comparisons:,} comparisons, "
                f"{short_time(row.median_us)}",
            )
            for row, (x, y) in zip(line, places, strict=True)
        ]
    return body


def chart(rows: Sequence[Measurement], metric: Metric, logarithmic: bool) -> str:
    """An SVG file with a panel per algorithm. The linear one stops at the last size that every line reaches."""
    if not logarithmic:
        lines = {(row.algorithm, row.input) for row in rows}
        shared = min(
            max(row.size for row in rows if (row.algorithm, row.input) == line)
            for line in lines
        )
        rows = [row for row in rows if row.size <= shared]
    values = [metric.value(row) for row in rows]
    scales = (
        size_scale([row.size for row in rows], logarithmic),
        decade_scale(values) if logarithmic else linear_scale(max(values)),
    )
    present = [
        name for name in ALGORITHMS if any(row.algorithm == name for row in rows)
    ]
    lines_of_panels = math.ceil(len(present) / COLUMNS)
    width = LEFT + COLUMNS * PANEL_WIDTH + (COLUMNS - 1) * GAP_X + RIGHT
    height = TOP + lines_of_panels * (PANEL_HEIGHT + GAP_Y) - GAP_Y + BOTTOM
    kind = "log-log" if logarithmic else "linear"
    title = f"{metric.title}, by the number of items ({kind} axes)"
    body = [f'<text class="ink title" x="20" y="32">{escape(title)}</text>']
    x = 26
    for name in INPUTS:
        body += [
            marker(name, x, 56, name),
            f'<text class="ink" x="{x + 10}" y="60">{name}</text>',
        ]
        x += 34 + 7 * len(name)
    if logarithmic:
        body += [
            f'<line class="guide" x1="{x}" x2="{x + 24}" y1="56" y2="56"/>',
            f'<text class="ink" x="{x + 30}" y="60">n, n log₂ n and n² {metric.guides}</text>',
        ]
    for number, algorithm in enumerate(present):
        row, column = divmod(number, COLUMNS)
        origin = (
            LEFT + column * (PANEL_WIDTH + GAP_X),
            TOP + row * (PANEL_HEIGHT + GAP_Y),
        )
        body += panel(rows, algorithm, metric, scales, origin)
    return "\n".join(
        [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
                f'height="{height}" role="img" aria-label="{escape(title)}">'
            ),
            f"<style>{STYLE}</style>",
            f'<rect class="surface" width="{width}" height="{height}"/>',
            *body,
            "</svg>",
            "",
        ]
    )


# The growth table

HEADER = (
    f"{'algorithm':<27}{'input':<11}{'items':>9}{'comparisons':>13}{'time':>9}"
    f"{'measured':>10}  {'expected':<13}{'measured':>8}  {'expected'}"
)


def doubling(growth: str, size: int) -> float:
    """By how much the last doubling, up to the size, multiplies a cost with this growth."""
    return GROWTHS[growth](size) / GROWTHS[growth](size / 2)


def growth_table(rows: Sequence[Measurement]) -> str:
    """The last doubling of each algorithm and input, measured and expected."""
    by_key = {(row.algorithm, row.input, row.size): row for row in rows}
    lines = [
        "How much the last doubling of the size multiplied the comparisons and the time, and what the growth says",
        "",
        f"{'':67}{'comparisons times':^23}{'time times':^23}".rstrip(),
        HEADER,
    ]
    for algorithm, name in ALGORITHMS.items():
        for number, kind in enumerate(INPUTS):
            sizes = [
                row.size
                for row in rows
                if (row.algorithm, row.input) == (algorithm, kind)
            ]
            if not sizes:
                continue
            size = max(sizes)
            last = by_key[algorithm, kind, size]
            before = by_key.get((algorithm, kind, size // 2))
            cells = []
            for metric, place in (("comparisons", 0), ("time", 1)):
                value = METRICS[metric].value
                cells.append(
                    f"{value(last) / max(0.001, value(before)):>8.2f}"
                    if before
                    else f"{'-':>8}"
                )
                expected = (
                    EXPECTED[algorithm][place][number] if algorithm in EXPECTED else ""
                )
                cells.append(
                    f"{f'{doubling(expected, size):.2f} {expected}' if expected else '-':<13}"
                )
            lines.append(
                (
                    f"{name:<27}{kind:<11}{size:>9,}{last.comparisons:>13,}{short_time(last.median_us):>9}  "
                    f"{cells[0]}  {cells[1]}{cells[2]}  {cells[3]}"
                ).rstrip()
            )
    return "\n".join(lines)


def main(arguments: Sequence[str]) -> int:
    if len(arguments) > 2 or any(argument.startswith("-") for argument in arguments):
        print("usage: python3 charts.py [CSV [FOLDER]]", file=sys.stderr)
        return 2
    path = Path(arguments[0]) if arguments else HERE / "measurements.csv"
    folder = (
        Path(arguments[1])
        if len(arguments) > 1
        else HERE.parent / "build" / "sorting-bench"
    )
    try:
        rows = read(path)
    except (OSError, ValueError) as error:
        print(f"{path} cannot be read: {error}.", file=sys.stderr)
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    print(growth_table(rows) + "\n")
    print(f"Measurements: {path}")
    for name, metric in METRICS.items():
        for logarithmic in (False, True):
            file = folder / f"{name}-{'log-log' if logarithmic else 'linear'}.svg"
            file.write_text(
                chart(rows, metric, logarithmic), encoding="utf-8", newline="\n"
            )
            print(f"Chart:        {file}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
