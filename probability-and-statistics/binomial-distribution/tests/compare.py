#!/usr/bin/env python3
"""Runs the shared cases of the binomial calculator on its C, Fortran and web versions.

Each line of cases.tsv holds n, x and p, and the five probabilities P(X = x), P(X <= x), P(X < x),
P(X >= x) and P(X > x), written as the nearest double to their exact value. The script

1. computes the five probabilities again with exact rational arithmetic (math.comb and Fraction), with no
   code of the three versions, and checks that cases.tsv holds them;
2. gives the same n, x and p to each version asked for, and compares what it returns with the exact values,
   for the shared cases and for a sweep of every n from 1 to 20 and every x from 0 to n;
3. exits with status 1 when a value differs by more than the tolerance of its version.

The C and Fortran programs print six decimals, so their tolerance is half of the sixth decimal. The web
version returns doubles, so its tolerance is relative, a millionth of a millionth.

    python3 tests/compare.py                        all three versions, built beforehand
    python3 tests/compare.py --versions c,fortran   only the programs of cli/
    python3 tests/compare.py --write                write the expected values of cases.tsv again
"""

import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CASES = HERE / "cases.tsv"
COLUMNS = ["name", "n", "x", "p", "exactly", "at_most", "below", "at_least", "above"]
PROBABILITIES = COLUMNS[4:]
SWEEP_P = ["0.1", "0.5", "0.73"]
SIX_DECIMALS = 5.000001e-7
RELATIVE = 1e-12
OPERATORS = {
    "=": "exactly",
    "<=": "at_most",
    "<": "below",
    ">=": "at_least",
    ">": "above",
}
RESULT_LINE = re.compile(r"^P\(x(<=|>=|<|>|=)[0-9.]+\) = ([0-9.]+) = ")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def exact(n: int, x: int, p: str) -> dict[str, Fraction]:
    """The five probabilities for n trials, x successes and probability p, as exact fractions."""
    success = Fraction(p)
    failure = 1 - success
    pmf = [math.comb(n, k) * success**k * failure ** (n - k) for k in range(n + 1)]
    return {
        "exactly": pmf[x],
        "at_most": sum(pmf[: x + 1], Fraction(0)),
        "below": sum(pmf[:x], Fraction(0)),
        "at_least": sum(pmf[x:], Fraction(0)),
        "above": sum(pmf[x + 1 :], Fraction(0)),
    }


def read_cases() -> tuple[list[str], list[dict[str, str]]]:
    """The comment lines of cases.tsv and its cases, each as a dictionary of its columns."""
    comments, cases = [], []
    for line in CASES.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            comments.append(line)
            continue
        fields = line.split("\t")
        if fields[0] == "name":
            if fields != COLUMNS:
                sys.exit(f"{CASES}: the header must be {' '.join(COLUMNS)}")
            continue
        cases.append(dict(zip(COLUMNS, fields)))
    return comments, cases


def write_cases(comments: list[str], cases: list[dict[str, str]]) -> None:
    lines = comments + ["\t".join(COLUMNS)]
    for case in cases:
        values = exact(int(case["n"]), int(case["x"]), case["p"])
        case.update({name: repr(float(values[name])) for name in PROBABILITIES})
        lines.append("\t".join(case[column] for column in COLUMNS))
    CASES.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(cases)} cases to {CASES.relative_to(ROOT)}")


def run_program(program: Path, n: int, x: int, p: str) -> dict[str, float]:
    """The five probabilities that a program of cli/ prints for the condition -1."""
    result = subprocess.run(
        [str(program)],
        input=f"{n}\n{x}\n{p}\n-1\n",
        capture_output=True,
        text=True,
        check=False,
    )
    values = {}
    for line in ANSI.sub("", result.stdout).splitlines():
        match = RESULT_LINE.match(line)
        if match:
            values[OPERATORS[match.group(1)]] = float(match.group(2))
    if result.returncode != 0 or len(values) != 5:
        raise RuntimeError(
            f"{program.name} {n} {x} {p}: exit {result.returncode}\n{result.stdout}"
        )
    return values


def run_web(inputs: list[tuple[int, int, str]]) -> list[dict[str, float]]:
    """The five probabilities that the module of the web version returns, for every input at once."""
    script = ROOT / "web" / "scripts" / "probabilities.mjs"
    text = "".join(f"{n} {x} {p}\n" for n, x, p in inputs)
    result = subprocess.run(
        ["node", str(script)], input=text, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"node {script.name}: exit {result.returncode}\n{result.stderr}"
        )
    rows = [line.split() for line in result.stdout.splitlines()]
    return [dict(zip(PROBABILITIES, map(float, row))) for row in rows]


VERSIONS = {
    "c": ROOT / "cli" / "build" / "binomial-distribution",
    "fortran": ROOT / "cli" / "build" / "binomial-distribution-fortran",
    "web": ROOT / "web" / "build" / "js" / "binomial.js",
}
BUILD_HINT = {
    "c": "run make in cli/",
    "fortran": "run make in cli/",
    "web": "run the build of web/ (see web/README.md)",
}


def within(version: str, got: float, want: Fraction) -> bool:
    if version == "web":
        return abs(Fraction(got) - want) <= RELATIVE * abs(want)
    return abs(Fraction(got) - want) <= Fraction(SIX_DECIMALS)


def compare(
    version: str, inputs: list[tuple[int, int, str]]
) -> tuple[list[str], float]:
    """The differences beyond tolerance between a version and the exact values, and the largest one."""
    if version == "web":
        if shutil.which("node") is None:
            raise RuntimeError("node is not installed")
        results = run_web(inputs)
    else:
        # The program runs from a copy in a temporary folder, which starts many times faster than one in a
        # folder mounted into a container.
        with tempfile.TemporaryDirectory() as folder:
            program = Path(shutil.copy2(VERSIONS[version], folder))
            results = [run_program(program, n, x, p) for n, x, p in inputs]
    problems, largest = [], 0.0
    for (n, x, p), got in zip(inputs, results, strict=True):
        want = exact(n, x, p)
        for name in PROBABILITIES:
            difference = abs(got[name] - float(want[name]))
            if version == "web" and want[name] != 0:
                difference /= float(want[name])
            largest = max(largest, difference)
            if not within(version, got[name], want[name]):
                problems.append(
                    f"n={n} x={x} p={p} {name}: got {got[name]!r}, exact {float(want[name])!r}"
                )
    return problems, largest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--versions", default="c,fortran,web", help="comma-separated: c, fortran, web"
    )
    parser.add_argument(
        "--write", action="store_true", help="write the expected values of cases.tsv"
    )
    args = parser.parse_args()
    comments, cases = read_cases()
    if args.write:
        write_cases(comments, cases)
        return 0

    failed = False
    stale = []
    for case in cases:
        values = exact(int(case["n"]), int(case["x"]), case["p"])
        stale += [
            f"{case['name']} {name}: file {case[name]}, exact {float(values[name])!r}"
            for name in PROBABILITIES
            if float(case[name]) != float(values[name])
        ]
    if stale:
        failed = True
        print("FAILED  cases: cases.tsv does not hold the exact values")
        print("\n".join(f"        | {line}" for line in stale))
    else:
        print(
            f"ok      cases: the {len(cases)} cases of cases.tsv hold the exact values"
        )

    shared = [(int(case["n"]), int(case["x"]), case["p"]) for case in cases]
    sweep = [(n, x, p) for p in SWEEP_P for n in range(1, 21) for x in range(n + 1)]
    runs = (
        (f"{len(shared)} shared cases", shared),
        (
            f"{len(sweep)} points of the sweep, every x of every n <= 20 for p = {', '.join(SWEEP_P)}",
            sweep,
        ),
    )
    for version in args.versions.split(","):
        if version not in VERSIONS:
            parser.error(
                f"unknown version {version!r}; the versions are c, fortran and web"
            )
        if not VERSIONS[version].exists():
            print(
                f"FAILED  {version}: {VERSIONS[version].relative_to(ROOT)} is missing; {BUILD_HINT[version]}"
            )
            failed = True
            continue
        tolerance = (
            "relative 1e-12" if version == "web" else "5e-7, half of the sixth decimal"
        )
        for what, inputs in runs:
            try:
                problems, largest = compare(version, inputs)
            except RuntimeError as error:
                problems, largest = [str(error)], math.nan
            if problems:
                failed = True
                print(
                    f"FAILED  {version}: {what}: {len(problems)} values beyond the tolerance ({tolerance})"
                )
                print("\n".join(f"        | {line}" for line in problems[:10]))
            else:
                print(
                    f"ok      {version}: {what}, largest difference {largest:.1e} (tolerance {tolerance})"
                )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
