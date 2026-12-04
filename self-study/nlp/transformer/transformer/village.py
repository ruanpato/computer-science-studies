"""Bulletins of the radio of Vila Marreca, a village that does not exist, made from a grammar with a seed.

    A pata Gertrudes perdeu o guarda-chuva na lagoa. O tempo segue úmido. Quem achar o guarda-chuva avise a pata Gertrudes.

Each bulletin draws an owner, a thing, a place and the weather, all equally likely, and then repeats the thing and the
owner. Nobody can guess the draws, and nothing else is left to chance, so the best loss that a model can reach on this text
is known: ln(owners x things x places x weathers) nats per bulletin, all of them before the second half.
"""

import math
import random
from itertools import product

OWNERS = (
    "a pata Gertrudes",
    "o gato Bigode",
    "o pato Quincas",
    "a Dona Marreca",
    "o sapo Teodoro",
    "a capivara Jussara",
    "o jacaré Anselmo",
    "a coruja Olímpia",
)
THINGS = (
    "o guarda-chuva",
    "a sanfona",
    "o chapéu de palha",
    "a receita de bolo",
    "o relógio parado",
    "a bicicleta",
    "o pé esquerdo da bota",
    "a panela de pressão",
)
PLACES = (
    "na lagoa",
    "na padaria",
    "no coreto",
    "na fila do correio",
    "no baile",
    "na ponte",
)
WEATHERS = (
    "úmido",
    "bom para patos",
    "ruim para penteados",
    "indeciso",
)
DRAWS = (OWNERS, THINGS, PLACES, WEATHERS)
SEED = 160


def bulletin(owner: str, thing: str, place: str, weather: str) -> str:
    return (
        f"{owner[0].upper()}{owner[1:]} perdeu {thing} {place}. O tempo segue {weather}. "
        f"Quem achar {thing} avise {owner}."
    )


def surprise() -> float:
    """The nats that the draws of one bulletin carry: the lowest loss that a model can have on one."""
    return sum(math.log(len(options)) for options in DRAWS)


def bulletins() -> tuple[list[str], list[str], list[str]]:
    """Training, validation and test. No bulletin of one part is in another, and together they are all that exist."""
    every = [bulletin(*draws) for draws in product(*DRAWS)]
    random.Random(SEED).shuffle(every)
    return every[200:], every[100:200], every[:100]
