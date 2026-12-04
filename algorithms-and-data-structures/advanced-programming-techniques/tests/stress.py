"""Compares the solutions with brute force on small random inputs.

A solution <path>, such as list-04/uva_10026.cpp, takes part when tests/<path>/reference.py exists. A second
solution of the same problem, such as list-07/uva_10369_prim.cpp, uses the module of the first one and gets
the same random inputs. That module has:

    solve(text)      the right output for a whole input, found by brute force or by a direct translation of
                     the rules of the problem, never by the algorithm of the solution
    generate(rng)    a small random input, drawn with the random.Random it receives
    check(text, out) only where an input has several right outputs: what is wrong with one of them, or None
    largest(rng)     only where the time is tight: the largest input the problem allows
    RUNS             only to change how many random inputs are compared

Each recorded case in tests/<path>/ also goes through solve or check, so its expected output does not come
from the solution alone. A case whose name starts with "big-" is too large for that and is skipped.

    python3 tests/stress.py                          every solution that has a reference
    python3 tests/stress.py list-04/uva_10026.cpp    only these
    python3 tests/stress.py --seed 7 --runs 1000     other random inputs, and more of them
    python3 tests/stress.py --time                   run each largest input and show the median of five times
"""

import argparse
import importlib.util
import random
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
from types import ModuleType

TESTS = Path(__file__).resolve().parent
WORK = TESTS.parent
RUNS = 60
TIME_LIMIT = 60


def first_solution(source: str) -> str:
    """The solution whose reference this one uses: itself, or the one without the last word of the name."""
    if (TESTS / source / "reference.py").exists():
        return source
    return re.sub(r"(/[a-z]+_\d+)_\w+\.", r"\1.", source)


def load(source: str) -> ModuleType:
    path = TESTS / first_solution(source) / "reference.py"
    spec = importlib.util.spec_from_file_location(
        source.replace("/", "_").replace(".", "_"), path
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(source: str, text: str) -> str:
    """What the solution prints for the input; an error or a run past the limit raises."""
    program = WORK / "build" / Path(source).with_suffix("")
    done = subprocess.run(
        [program],
        check=False,
        input=text,
        capture_output=True,
        text=True,
        timeout=TIME_LIMIT,
    )
    if done.returncode != 0:
        raise RuntimeError(f"exit {done.returncode}")
    return done.stdout


def verdict(module: ModuleType, text: str, output: str) -> str | None:
    """What is wrong with the output, or None."""
    if hasattr(module, "check"):
        return module.check(text, output)
    expected = module.solve(text)
    if output == expected:
        return None
    return f"expected:\n{expected}\nprinted:\n{output}"


def compare(source: str, seed: int, runs: int | None) -> str | None:
    """The first difference between the solution and its reference, or None."""
    module = load(source)
    for case in sorted((TESTS / source).glob("*.in")):
        if case.name.startswith("big-"):
            continue
        expected = case.with_suffix(".expected").read_text(encoding="utf-8")
        wrong = verdict(module, case.read_text(encoding="utf-8"), expected)
        if wrong:
            return f"{case.name}: the recorded output is not right\n{wrong}"
    for number in range(runs or getattr(module, "RUNS", RUNS)):
        text = module.generate(
            random.Random(f"{seed}/{first_solution(source)}/{number}")
        )
        try:
            wrong = verdict(module, text, run(source, text))
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            wrong = str(error)
        if wrong:
            return f"random input {number} of seed {seed}:\n{text}\n{wrong}"
    return None


def show_times(source: str, seed: int) -> None:
    module = load(source)
    if not hasattr(module, "largest"):
        return
    text = module.largest(random.Random(f"{seed}/{first_solution(source)}/largest"))
    times = []
    for _ in range(5):
        start = time.perf_counter()
        run(source, text)
        times.append(time.perf_counter() - start)
    size = len(text) / 1024
    print(f"{source:28} {statistics.median(times):6.2f} s   {size:8.0f} KiB of input")


def main() -> int:
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(
        description=(__doc__ or "").split("\n\n")[0],
        epilog="README.md describes the tests.",
    )
    parser.add_argument("sources", nargs="*", help="such as list-04/uva_10026.cpp")
    parser.add_argument("--seed", type=int, default=127, help="127 by default")
    parser.add_argument("--runs", type=int, help=f"{RUNS} for most by default")
    parser.add_argument("--time", action="store_true", help="time the largest inputs")
    options = parser.parse_args()

    folders = (path.relative_to(TESTS).as_posix() for path in TESTS.glob("list-*/*/"))
    known = sorted(
        source
        for source in folders
        if (TESTS / first_solution(source) / "reference.py").exists()
    )
    for source in options.sources:
        if source not in known:
            print(f"{source}: no reference.py in tests/ for it", file=sys.stderr)
            return 2
    failed = 0
    for source in options.sources or known:
        if options.time:
            show_times(source, options.seed)
            continue
        wrong = compare(source, options.seed, options.runs)
        failed += wrong is not None
        print(f"{'FAILED' if wrong else 'ok    '}  {source}")
        if wrong:
            print("\n".join(f"        | {line}" for line in wrong.splitlines()[:60]))
    if not options.time:
        compared = len(options.sources or known)
        print(
            f"\n{compared} solutions compared with brute force, {failed} with a difference."
        )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
