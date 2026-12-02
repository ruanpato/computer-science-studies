"""The gambler's ruin: bets of one coin until the purse is empty or reaches a goal."""

import math

import numpy as np

from markov.chain import Chain


def check(p: float, start: int, goal: int) -> None:
    if not 0 <= p <= 1:
        raise ValueError(f"the probability of a bet must be between 0 and 1, not {p}")
    if goal < 2:
        raise ValueError(f"the goal must be at least 2 coins, not {goal}")
    if not 0 <= start <= goal:
        raise ValueError(
            f"the purse must start between 0 and {goal} coins, not {start}"
        )


def ruin_probability(p: float, start: int, goal: int) -> float:
    """The probability of losing everything before reaching the goal, with p of winning each bet.

    With r = (1 - p) / p it is (r^i - r^N) / (1 - r^N), and 1 - i / N when the game is fair. The powers of r
    may be too large for a double, and 1 - r^N loses its digits near a fair game. Both go away with
    e^x - 1 and x = ln r: the fraction is r^i (1 - r^(N-i)) / (1 - r^N), or the same with 1 / r when r > 1.
    """
    check(p, start, goal)
    if start in (0, goal):
        return 1.0 if start == 0 else 0.0
    if p in (0.0, 1.0):
        return 1.0 - p
    x = math.log1p(-p) - math.log(p)
    if x == 0:
        return 1 - start / goal
    if x > 0:
        return math.expm1(-x * (goal - start)) / math.expm1(-x * goal)
    return math.exp(x * start) * math.expm1(x * (goal - start)) / math.expm1(x * goal)


def expected_bets(p: float, start: int, goal: int) -> float:
    """The expected number of bets: (i - N P(win)) / (q - p), and i (N - i) when the game is fair.

    Each bet changes the purse by p - q on average, so the bets times that is how much the purse changes in all.
    """
    check(p, start, goal)
    if abs(2 * p - 1) < 1e-9:
        return float(start * (goal - start))
    win = 1 - ruin_probability(p, start, goal)
    return (start - goal * win) / (1 - 2 * p)


def ruin_chain(p: float, goal: int) -> Chain:
    """The same game as an absorbing chain: the states are the coins in the purse, from 0 to the goal."""
    check(p, 0, goal)
    table = np.zeros((goal + 1, goal + 1))
    table[0, 0] = table[goal, goal] = 1.0
    for coins in range(1, goal):
        table[coins, coins + 1] = p
        table[coins, coins - 1] = 1 - p
    return Chain(tuple(str(coins) for coins in range(goal + 1)), table)


def play(
    p: float, start: int, goal: int, games: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Whether each game ended in ruin, and after how many bets."""
    check(p, start, goal)
    purses = np.full(games, start)
    bets = np.zeros(games, dtype=int)
    going = np.arange(games) if 0 < start < goal else np.arange(0)
    while len(going):
        purses[going] += np.where(rng.random(len(going)) < p, 1, -1)
        bets[going] += 1
        now = purses[going]
        going = going[(now > 0) & (now < goal)]
    return purses == 0, bets
