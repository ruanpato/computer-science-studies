"""Runs the experiment of plan.toml with the tsp command, and keeps what it gives as three CSV files.

    python3 record.py            run it and write instances.csv, runs.csv and curves.csv
    python3 record.py --check    run it in build/ and fail if a file differs from the stored one
    python3 record.py --plan F --out FOLDER    another plan, in another folder

instances.csv has the cities of each instance and a length that no tour of it can beat. runs.csv and curves.csv
are what tsp compare writes with --csv and --curves.
"""

import argparse
import csv
import io
import platform
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
FILES = ("instances.csv", "runs.csv", "curves.csv")
# The techniques that call exp or pow, whose last bit can depend on the processor.
ROUNDED = ("annealing", "ants")


def tsp(*arguments: str) -> str:
    """What one call of the tsp command prints."""
    done = subprocess.run(
        ["build/tsp", *arguments, "--no-color"],
        cwd=HERE,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if done.returncode != 0:
        sys.exit(f"tsp {' '.join(arguments)} stopped: {done.stderr or done.stdout}")
    return done.stdout


def record(plan: dict[str, Any], out: Path) -> None:
    """Generates the instances, runs every technique on them and writes the three files."""
    out.mkdir(parents=True, exist_ok=True)
    table = ["instance,kind,cities,seed,bound"]
    files = {}
    for name in plan["instances"]:
        kind, cities, seed = name.split("-")
        path = HERE / "build" / "instances" / f"{name}.tsp"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(tsp("generate", kind, cities, "--seed", seed), encoding="utf-8")
        files[name] = str(path)
        found = re.search(r"shorter than ([\d,]+)", tsp("bound", files[name]))
        assert found
        table.append(f"{name},{kind},{cities},{seed},{found[1].replace(',', '')}")
    write(out / "instances.csv", "\n".join(table) + "\n")

    options = [
        *("--with", ",".join(plan["techniques"])),
        *("--budget", str(plan["budget"])),
        *("--runs", str(plan["runs"])),
    ]
    tsp("compare", *files.values(), *options, "--csv", str(out / "runs.csv"))
    chosen = [files[name] for name in plan["curves"]]
    curves = ["--curves", str(out / "curves.csv"), "--parts", str(plan["parts"])]
    tsp("compare", *chosen, *options, *curves)


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


def rows(path: Path) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


def compare(stored: Path, again: Path, strict: bool) -> bool:
    """Whether two files say the same, with the techniques whose lines differ."""
    if stored.read_bytes() == again.read_bytes():
        print(f"ok      {stored.name}: {len(rows(stored)):,} lines, the same again")
        return True
    old, new = rows(stored), rows(again)
    differ: dict[str, int] = {}
    for one, other in zip(old, new, strict=False):
        if one != other:
            who = one.get("technique", "instances")
            differ[who] = differ.get(who, 0) + 1
    words = ", ".join(f"{count} of {who}" for who, count in sorted(differ.items()))
    only_rounding = (
        len(old) == len(new) and bool(differ) and set(differ) <= set(ROUNDED)
    )
    if only_rounding and not strict:
        print(
            f"ok      {stored.name}: the same again, apart from {words}. These techniques call exp and pow, "
            f"and the files come from x86-64, not from {platform.machine()}"
        )
        return True
    print(
        f"FAILED  {stored.name}: {len(old):,} lines stored and {len(new):,} now; {words or 'none'} differ"
    )
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Runs the experiment of plan.toml.")
    parser.add_argument(
        "--check", action="store_true", help="compare with the stored files"
    )
    parser.add_argument("--plan", type=Path, default=HERE / "plan.toml")
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    plan = tomllib.loads(args.plan.read_text(encoding="utf-8"))
    out = HERE / "build" / "again" if args.check else args.out.resolve()
    record(plan, out)
    if args.check:
        strict = platform.machine() in ("x86_64", "AMD64")
        same = [compare(args.out / name, out / name, strict) for name in FILES]
        return 0 if all(same) else 1
    total = len(plan["instances"]) * len(plan["techniques"]) * plan["runs"]
    print(
        f"{total:,} runs of {plan['budget']:,} cost computations: wrote {', '.join(FILES)} in {out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
