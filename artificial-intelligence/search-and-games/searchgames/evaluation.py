"""Evaluation functions and a move ordering for dominoes.

An evaluation guesses the value of an unfinished position for a player who sees both hands. Every guess
stays strictly between -WIN and WIN, so that a game that is won for sure is always preferred to one that
only looks good.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from searchgames.domino import PIECES, SHOWING, Position, fitting, indexes

PIPS = tuple(a + b for a, b in PIECES)


def pieces(position: Position, player: int) -> float:
    """How many pieces more the other player holds: the smaller hand wins the game."""
    return position.hands[1 - player].bit_count() - position.hands[player].bit_count()


def pips(position: Position, player: int) -> float:
    """How many pips more the other player holds, on a scale of a tenth of a piece each."""
    mine = sum(PIPS[i] for i in indexes(position.hands[player]))
    theirs = sum(PIPS[i] for i in indexes(position.hands[1 - player]))
    return (theirs - mine) / 10


def mobility(position: Position, player: int) -> float:
    """Pieces, plus half a piece for each piece that fits the ends now, and the same against the other."""
    ends = position.left, position.right
    mine = fitting(position.hands[player], *ends).bit_count()
    theirs = fitting(position.hands[1 - player], *ends).bit_count()
    return pieces(position, player) + (mine - theirs) / 2


def zero(position: Position, player: int) -> float:
    """No guess at all: only finished games count."""
    return 0


EVALUATIONS: dict[str, Callable[[Position, int], float]] = {
    "pieces": pieces,
    "pips": pips,
    "mobility": mobility,
    "zero": zero,
}


def fewest_replies(position: Position, moves: Sequence[int]) -> Sequence[int]:
    """Tries first the pieces that leave the other player the fewest replies; ties keep their order."""
    theirs = position.hands[1 - position.turn]

    def replies(move: int) -> int:
        after = position.play(move)
        return (theirs & (SHOWING[after.left] | SHOWING[after.right])).bit_count()

    return sorted(moves, key=replies)
