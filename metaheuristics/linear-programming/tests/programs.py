"""Programs for the tests: typed in one line, or random with a seed."""

import random
from fractions import Fraction

from lp.model import RELATIONS, Constraint, Model, Variable
from lp.reader import read


def written(text: str) -> Model:
    """A program with ; in the place of the line breaks."""
    return read(text.replace(";", "\n"), "test")


def draw(rng: random.Random, integer: bool = False, boxed: bool = False) -> Model:
    """Up to five variables and five constraints, with every kind of bound and relation, so that many programs have no
    feasible point, or no best one. boxed gives every variable two bounds."""
    names = [f"x{j}" for j in range(rng.randint(1, 5))]
    variables = []
    for name in names:
        lower = rng.choice(
            [Fraction(0), Fraction(0), Fraction(rng.randint(-5, 3)), None]
        )
        upper = (
            Fraction(rng.randint(-6, 16), 2) if boxed or rng.random() < 0.4 else None
        )
        if boxed:
            lower = Fraction(rng.randint(-4, 1))
        variables.append(Variable(name, lower, upper, integer and rng.random() < 0.8))
    rows = [
        Constraint(
            f"row{i}",
            {
                name: Fraction(rng.randint(-5, 9))
                for name in names
                if rng.random() < 0.8
            },
            rng.choice(["<=", *RELATIONS]),
            Fraction(rng.randint(-10, 30)),
        )
        for i in range(rng.randint(0, 5))
    ]
    return Model(
        "random",
        rng.random() < 0.5,
        {name: Fraction(rng.randint(-5, 9)) for name in names},
        variables,
        rows,
    )
