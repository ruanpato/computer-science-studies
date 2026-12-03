"""What the tests share: the controllers of the folder, and random ones."""

from __future__ import annotations

import random
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from fuzzy.language import parse_controller
from fuzzy.model import And, Controller, FuzzySet, Is, Or, Rule, Variable

ROOT = Path(__file__).resolve().parent.parent


def controller(name: str) -> Controller:
    return parse_controller((ROOT / "controllers" / f"{name}.fuzzy").read_text(encoding="utf-8"))


def random_variable(rng: random.Random, name: str) -> Variable:
    """Two to five sets with whole corners in 0..100, some with vertical sides, and gaps between them."""
    sets = []
    for i in range(rng.randint(2, 5)):
        while True:
            corners = sorted(rng.randint(0, 20) * 5 for _ in range(4))
            if rng.random() < 0.4:
                corners[2] = corners[1]
            if corners[3] - corners[0] >= 10:
                break
        sets.append(FuzzySet(f"{name}{i}", tuple(map(Fraction, corners))))
    return Variable(name, "", Fraction(0), Fraction(100), tuple(sets))


def random_controller(rng: random.Random) -> Controller:
    inputs = tuple(random_variable(rng, name) for name in ("p", "q"))
    output = random_variable(rng, "z")

    def term() -> Is:
        variable = rng.choice(inputs)
        return Is(variable.name, rng.choice(variable.sets).name, rng.random() < 0.2)

    def option() -> Is | And:
        terms = tuple(term() for _ in range(rng.randint(1, 3)))
        return terms[0] if len(terms) == 1 else And(terms)

    rules = []
    for _ in range(rng.randint(1, 8)):
        options = tuple(option() for _ in range(rng.choice((1, 1, 2))))
        condition = options[0] if len(options) == 1 else Or(options)
        rules.append(Rule(condition, rng.choice(output.sets).name))
    return Controller(inputs, output, tuple(rules))


def run(arguments: str) -> subprocess.CompletedProcess:
    """python -m fuzzy with the arguments of one line of a shell, without quotes in them."""
    return subprocess.run(
        [sys.executable, "-m", "fuzzy", *arguments.split()],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def sessions(document: str) -> list[tuple[str, list[str]]]:
    """The commands of the text blocks of a document that start with '$ python -m fuzzy', with their output."""
    found = []
    for block in re.findall(r"^```text\n(.*?)^```$", document, re.MULTILINE | re.DOTALL):
        for part in re.split(r"^\$ ", block, flags=re.MULTILINE)[1:]:
            command, _, output = part.partition("\n")
            if command.startswith("python -m fuzzy "):
                found.append(
                    (command.removeprefix("python -m fuzzy "), output.strip("\n").split("\n"))
                )
    return found


def matches(expected: list[str], printed: list[str]) -> bool:
    """Whether the lines are the printed ones; a line with '...' stands for any number of them."""
    if not expected:
        return not printed
    if expected[0].strip() == "...":
        return any(matches(expected[1:], printed[i:]) for i in range(len(printed) + 1))
    return bool(printed) and expected[0] == printed[0] and matches(expected[1:], printed[1:])
