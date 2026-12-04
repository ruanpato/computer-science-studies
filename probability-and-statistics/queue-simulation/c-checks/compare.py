"""Compares the simulated queue with the CPU scheduling simulator that run-checks.sh has built.

python3 compare.py record <schedule>    writes ../tests/cpu-scheduling
python3 compare.py saved <schedule>     those files are what the scheduler prints
python3 compare.py random <schedule>    the times of random workloads
python3 compare.py summary <schedule>   the averages over time, which the two programs compute in different ways
python3 compare.py wrong <schedule>     the files that are refused
"""

import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from queueing import ROOT, workload

SAVED = HERE.parent / "tests/cpu-scheduling"
SAMPLES = ROOT / "operating-systems/cpu-scheduling/workloads"
GENERATED = "busy-afternoon"
RECIPE = "--seed 149 --count 40 --mean-gap 5 --mean-burst 4"
WORKLOADS = 300
WRONG = {
    "no process": "# nobody\n\n",
    "two fields": "toast 0 2\nsoup 1\n",
    "five fields": "toast 0 2 1 1\n",
    "a burst of 0": "toast 0 0\n",
    "a negative arrival": "toast -1 2\n",
    "a fraction": "toast 0 1.5\n",
    "a word": "toast 0 2\nsoup 1 half\n",
    "a late arrival": "toast 1000000001 1\n",
    "a priority of 100": "toast 0 2 100\n",
    "a long name": "an-extremely-long-sandwich 0 2\n",
    "a strange name": "p@stel 0 2\n",
    "two equal names": "toast 0 2\nsoup 0 1\ntoast 4 1\n",
    "too much work": "toast 0 9999999\nsoup 0 2\n",
}


def schedule(program: str, arguments: str, text: str = "") -> tuple[int, str, str]:
    done = subprocess.run(
        [program, *arguments.split()],
        input=text,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return done.returncode, done.stdout, done.stderr


def served(program: str, text: str, *more: str) -> str:
    status, printed, errors = schedule(
        program, " ".join(["run - --policy fcfs", *more]), text
    )
    if status != 0:
        raise SystemExit(f"schedule ended with {status}: {errors}{text}")
    return printed


def files(program: str) -> dict[str, str]:
    """What ../tests/cpu-scheduling has to hold."""
    found = {
        f"{path.stem}.csv": served(program, path.read_text(encoding="utf-8"), "--csv")
        for path in sorted(SAMPLES.glob("*.txt"))
    }
    text = schedule(program, f"generate {RECIPE}")[1]
    found[f"{GENERATED}.txt"] = text
    found[f"{GENERATED}.csv"] = served(program, text, "--csv")
    return found


def record(program: str) -> list[str]:
    SAVED.mkdir(exist_ok=True)
    for name, text in files(program).items():
        (SAVED / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {name}")
    return []


def saved(program: str) -> list[str]:
    found = files(program)
    names = {path.name for path in SAVED.iterdir()}
    wrong = [f"{name} should not be there" for name in names - set(found)]
    for name, text in found.items():
        if name not in names or (SAVED / name).read_text(encoding="utf-8") != text:
            wrong.append(f"{name} is not what the scheduler prints; see --record")
    return wrong


def random_texts(program: str) -> list[str]:
    """Workloads of 1 to 120 processes, from an idle CPU to one that never catches up. Half of them have the lines shuffled, and
    with means this small many processes arrive, start and finish at the same instant."""
    rng = Random(149)
    texts = []
    for seed in range(WORKLOADS):
        recipe = (
            f"--seed {seed} --count {rng.randint(1, 120)} "
            f"--mean-gap {rng.randint(1, 8)} --mean-burst {rng.randint(1, 8)}"
        )
        lines = schedule(program, f"generate {recipe}")[1].splitlines()
        if seed % 2:
            rng.shuffle(lines)
        texts.append("\n".join(lines) + "\n")
    return texts


def random(program: str) -> list[str]:
    wrong, ties = [], 0
    for text in random_texts(program):
        processes = workload.parse(text.splitlines(), "-")
        ties += len(processes) - len({one.arrival for one in processes})
        if "\n".join(workload.csv(processes)) + "\n" != served(program, text, "--csv"):
            wrong.append(text)
    print(f"{WORKLOADS} workloads, {ties} arrivals together with another")
    return wrong if ties > 100 else ["there are too few ties to say anything"]


def summary(program: str) -> list[str]:
    """The scheduler prints two decimals. It adds up the waits of the processes, and the queue counts the time with each number
    of customers inside."""
    pattern = re.compile(
        r"busy for +([\d.]+) % of the (\d+) units.*?([\d.]+) in the ready queue",
        re.DOTALL,
    )
    wrong = []
    for text in random_texts(program)[::10]:
        result, _ = workload.serve(workload.parse(text.splitlines(), "-"))
        busy, end, length = pattern.search(served(program, text)).groups()
        close = (
            abs(100 * result.utilisation - float(busy)) <= 0.005 + 1e-9
            and result.simulation.clock == int(end)
            and abs(result.queue_length - float(length)) <= 0.005 + 1e-9
        )
        if not close:
            wrong.append(f"{busy} {end} {length}:\n{text}")
    return wrong


def wrong_files(program: str) -> list[str]:
    """Both refuse the file. Where the scheduler names a line, the queue names the same one."""
    wrong = []
    for name, text in WRONG.items():
        status, _, errors = schedule(program, "run -", text)
        theirs = re.search(r":(\d+): ", errors)
        try:
            workload.parse(text.splitlines(), "-")
        except ValueError as error:
            print(f"{name}: {error}")
            ours = re.search(r":(\d+): ", str(error))
            same = ours is None or theirs is None or ours[1] == theirs[1]
            if status == 0 or not same:
                wrong.append(f"{name}: {errors}")
        else:
            wrong.append(f"{name} was accepted")
    return wrong


CHECKS: dict[str, Callable[[str], list[str]]] = {
    "record": record,
    "saved": saved,
    "random": random,
    "summary": summary,
    "wrong": wrong_files,
}

if __name__ == "__main__":
    differences = CHECKS[sys.argv[1]](sys.argv[2])
    print("\n".join(differences[:5]))
    sys.exit(1 if differences else 0)
