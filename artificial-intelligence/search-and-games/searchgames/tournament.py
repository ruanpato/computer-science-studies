"""A tournament of dominoes: every pair of players meets on the same deals, once on each side."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations

from searchgames.domino import deal
from searchgames.players import Match, make_player, play_out


@dataclass
class Score:
    """The games of one player: won, drawn and lost."""

    won: int = 0
    drawn: int = 0
    lost: int = 0

    @property
    def points(self) -> float:
        """One point for a win and half a point for a draw."""
        return self.won + self.drawn / 2

    def add(self, result: int) -> None:
        self.won += result > 0
        self.drawn += result == 0
        self.lost += result < 0


def meet(first: str, second: str, deals: int, seed: int = 0) -> Score:
    """The score of `first` against `second` over `deals` deals, each played twice with the hands swapped.

    Playing a deal from both sides takes the luck of the deal out of the comparison.
    """
    score = Score()
    for number in range(deals):
        position = deal(seed * 10_000 + number)
        for side in (0, 1):
            names = (first, second) if side == 0 else (second, first)
            players = [make_player(name, seed + number) for name in names]
            score.add(play_out(Match(position), players).result(side))
    return score


def round_robin(names: Sequence[str], deals: int, seed: int = 0) -> dict[tuple[str, str], Score]:
    """The score of the first player of every pair, in the order of `names`."""
    return {(a, b): meet(a, b, deals, seed) for a, b in combinations(names, 2)}
