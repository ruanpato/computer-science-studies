"""Invented passengers of the Gravy Boat, a ship that never sailed, in the columns of the competition.

The demo and the tests use them in place of the competition files, which cannot be published. Their outcome
follows an invented rule, written below: a logistic function of the sex, the class, childhood, a large
family and a known cabin, plus chance. The rule does not come from the competition data, so a model that
learns it shows that the pipeline works, not anything about the real voyage.
"""

from __future__ import annotations

import math
import random

from titanic.data import Passenger, Voyage

GIVEN_MALE = (
    "Alphonse",
    "Bartholomew",
    "Crispin",
    "Dudley",
    "Ebenezer",
    "Fergus",
    "Horatio",
    "Ignatius",
    "Kipper",
    "Montgomery",
    "Percival",
    "Wilfred",
)
GIVEN_FEMALE = (
    "Augustina",
    "Clementine",
    "Delphine",
    "Fleurette",
    "Gertrude",
    "Hortense",
    "Juniper",
    "Marmalade",
    "Ottoline",
    "Petunia",
    "Tansy",
    "Wilhelmina",
)
SURNAMES = (
    "Bramblesnatch",
    "Crumpet",
    "Fizzwick",
    "Gubbins",
    "Marmaduke",
    "Noodle",
    "Pennyfeather",
    "Puddingham",
    "Puddleford",
    "Quibble",
    "Snoot",
    "Tiddlywink",
    "Tumbleweed",
    "Wobblebottom",
)
RARE_TITLES = ("Dr", "Rev", "Capt", "Col", "the Grand Duchess", "Sir")

RULE = (
    "log-odds of surviving = -1.0 + 2.4 (female) + 1.0 (first class) - 0.9 (third class) + 1.5 (under 12) "
    "- 1.3 (family of 5 or more) + 0.4 (known cabin)"
)


def survival_probability(
    sex: str, pclass: int, age: float, family: int, cabin: bool
) -> float:
    """The invented rule of the Gravy Boat (see RULE)."""
    logit = (
        -1.0
        + 2.4 * (sex == "female")
        + 1.0 * (pclass == 1)
        - 0.9 * (pclass == 3)
        + 1.5 * (age < 12)
        - 1.3 * (family >= 5)
        + 0.4 * cabin
    )
    return 1.0 / (1.0 + math.exp(-logit))


def _passenger(rng: random.Random, passenger_id: int) -> tuple[Passenger, int]:
    pclass = rng.choices((1, 2, 3), weights=(0.24, 0.21, 0.55))[0]
    sex = "female" if rng.random() < 0.36 else "male"
    child = rng.random() < 0.09
    age = (
        round(rng.uniform(0.5, 11.5), 0)
        if child
        else round(min(75.0, max(12.0, rng.gauss(31, 12))), 0)
    )
    if age < 1:
        age = 0.75
    rare = not child and rng.random() < 0.03
    if rare:
        title = rng.choice(RARE_TITLES)
    elif sex == "male":
        title = "Master" if age < 12 else "Mr"
    else:
        title = "Miss" if age < 18 or rng.random() < 0.35 else "Mrs"
    surname = rng.choice(SURNAMES)
    given = rng.choice(GIVEN_FEMALE if sex == "female" else GIVEN_MALE)
    large = rng.random() < 0.08
    sibsp = (
        rng.randint(2, 5)
        if large
        else rng.choices((0, 1, 2), weights=(0.68, 0.26, 0.06))[0]
    )
    parch = (
        rng.randint(1, 3)
        if large or child
        else rng.choices((0, 1, 2), weights=(0.78, 0.13, 0.09))[0]
    )
    cabin_known = rng.random() < {1: 0.8, 2: 0.15, 3: 0.03}[pclass]
    cabin = (
        f"{rng.choice('ABCDE' if pclass == 1 else 'DEFG')}{rng.randint(1, 140)}"
        if cabin_known
        else None
    )
    base = {1: 60.0, 2: 16.0, 3: 8.0}[pclass]
    fare = round(base * math.exp(rng.gauss(0, 0.45)) * (1 + 0.3 * (sibsp + parch)), 2)
    embarked = rng.choices(("C", "Q", "S"), weights=(0.19, 0.09, 0.72))[0]
    probability = survival_probability(sex, pclass, age, sibsp + parch + 1, cabin_known)
    survived = 1 if rng.random() < probability else 0
    passenger = Passenger(
        passenger_id=passenger_id,
        pclass=pclass,
        name=f"{surname}, {title}. {given}",
        sex=sex,
        age=None if rng.random() < 0.2 else age,
        sibsp=sibsp,
        parch=parch,
        ticket=f"GRAVY {rng.randint(100, 9999)}",
        fare=None if rng.random() < 0.01 else fare,
        cabin=cabin,
        embarked=None if rng.random() < 0.005 else embarked,
    )
    return passenger, survived


def voyage(train: int = 600, test: int = 300, seed: int = 1912) -> Voyage:
    """train passengers with outcomes and test passengers without, numbered from 1; the same seed gives
    the same passengers."""
    rng = random.Random(seed)
    labelled = []
    for i in range(1, train + 1):
        p, survived = _passenger(rng, i)
        labelled.append(
            Passenger(**{**p.__dict__, "survived": survived})  # type: ignore[arg-type]
        )
    unlabelled = [_passenger(rng, i)[0] for i in range(train + 1, train + test + 1)]
    return Voyage(
        train=labelled,
        test=unlabelled,
        source=f"{train} + {test} invented passengers of the Gravy Boat (seed {seed})",
        competition=False,
    )
