"""What the tests share: the worlds of the folder, random problems, and a search that knows no shortcut."""

from __future__ import annotations

import random
import re
import subprocess
import sys
from itertools import product
from pathlib import Path

from strips.language import load_problem
from strips.model import Action, Domain, Fact, Predicate, Problem, State
from strips.validate import apply

ROOT = Path(__file__).resolve().parent.parent
WORLDS = ROOT / "worlds"


def world(name: str) -> Problem:
    """world('blocks/sussman')"""
    return load_problem(WORLDS / f"{name}.problem")


def every_action(problem: Problem, state: State) -> dict[str, State]:
    """The actions that can happen and their states, by trying every schema on every choice of objects.

    The actions that change nothing are not there.
    """
    found = {}
    for action in problem.domain.actions:
        for arguments in product(problem.objects, repeat=len(action.parameters)):
            try:
                after = apply(action, arguments, state)
            except ValueError:
                continue
            if after != state:
                found[str(Fact(action.name, arguments))] = after
    return found


def shortest(problem: Problem, most: int) -> int | None:
    """The fewest actions to the goal: every sequence of 0 actions, then of 1, then of 2, up to `most`.

    It has no estimate and skips no sequence; the actions of each state are kept, to be found only once.
    """
    goal = frozenset(problem.goal)
    actions: dict[State, list[State]] = {}

    def reaches(state: State, left: int) -> bool:
        if left == 0:
            return goal <= state
        if state not in actions:
            actions[state] = list(every_action(problem, state).values())
        return any(reaches(after, left - 1) for after in actions[state])

    start = frozenset(problem.start)
    return next((length for length in range(most + 1) if reaches(start, length)), None)


def random_problem(rng: random.Random) -> Problem:
    """Seven facts without objects, up to eight actions with random parts, and one to four facts to reach."""
    facts = [Fact(f"p{i}") for i in range(7)]
    actions = []
    for i in range(rng.randint(3, 8)):
        needs = rng.sample(facts, rng.randint(0, 2))
        adds = rng.sample(facts, rng.randint(1, 3))
        deletes = [f for f in rng.sample(facts, rng.randint(0, 2)) if f not in adds]
        actions.append(Action(f"a{i}", (), tuple(needs), tuple(adds), tuple(deletes)))
    domain = Domain("random", tuple(Predicate(f.predicate) for f in facts), tuple(actions))
    start = rng.sample(facts, rng.randint(0, 3))
    goal = rng.sample(facts, rng.randint(1, 4))
    return Problem("random", domain, ("thing",), tuple(start), tuple(goal))


def run(arguments: str) -> subprocess.CompletedProcess:
    """python -m strips with the arguments of one line of a shell, without quotes in them."""
    words: list[str] = []
    for word in arguments.split():
        pattern = any(sign in word for sign in "*?[")
        names = [p.relative_to(ROOT).as_posix() for p in ROOT.glob(word)] if pattern else []
        words += sorted(names) or [word]
    return subprocess.run(
        [sys.executable, "-m", "strips", *words],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def sessions(document: str) -> list[tuple[str, list[str]]]:
    """The commands of the text blocks of a document that start with '$ python -m strips', with their output."""
    found = []
    for block in re.findall(r"^```text\n(.*?)^```$", document, re.MULTILINE | re.DOTALL):
        for part in re.split(r"^\$ ", block, flags=re.MULTILINE)[1:]:
            command, _, output = part.partition("\n")
            if command.startswith("python -m strips "):
                found.append(
                    (command.removeprefix("python -m strips "), output.strip("\n").split("\n"))
                )
    return found


def matches(expected: list[str], printed: list[str]) -> bool:
    """Whether the lines are the printed ones; a line with '...' stands for any number of them."""
    if not expected:
        return not printed
    if expected[0].strip() == "...":
        return any(matches(expected[1:], printed[i:]) for i in range(len(printed) + 1))
    return bool(printed) and expected[0] == printed[0] and matches(expected[1:], printed[1:])
