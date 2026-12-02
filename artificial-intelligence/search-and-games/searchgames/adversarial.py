"""Minimax, alpha-beta pruning and iterative deepening over any two-player game of alternating interests.

The value of a position is always from the point of view of the player who asks (`player`): that player
maximises and the other minimises. Who moves next is read from the position, because in dominoes a player
who draws moves again.

As in search.py, a position is expanded when its successors are computed. Finished games and positions at
the depth limit are leaves: they are not expanded and have a count of their own.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass, field
from typing import Protocol


class Game(Protocol):
    """What the algorithms ask of a position."""

    @property
    def turn(self) -> int: ...

    def moves(self) -> Sequence: ...

    def play(self, move) -> Game: ...

    def is_over(self) -> bool: ...

    def result(self, player: int) -> float: ...


Evaluation = Callable[[Game, int], float]
# Sorts the moves of a position, the most promising for the player who moves first.
Ordering = Callable[[Game, Sequence], Sequence]


@dataclass
class Count:
    """The work of a search: the positions expanded, the finished games reached, and the positions at the
    depth limit, whose value was estimated."""

    expanded: int = 0
    finished: int = 0
    estimated: int = 0


@dataclass
class Choice:
    """The best move found, its value, the work, and the line of best play that the value stands for."""

    move: Hashable
    value: float
    count: Count
    line: tuple = ()
    depth: int | None = None
    iterations: list[tuple[int, Hashable, float, int]] = field(default_factory=list)
    solved: bool = False  # no value was estimated: this is the value of the whole game


def minimax(game: Game, depth: int | None, evaluate: Evaluation) -> Choice:
    """The value of every line of play up to `depth` actions (None for the whole game)."""
    count, me = Count(), game.turn

    def value_of(position: Game, left: float) -> tuple[float, tuple]:
        if position.is_over():
            count.finished += 1
            return position.result(me), ()
        if left <= 0:
            count.estimated += 1
            return evaluate(position, me), ()
        count.expanded += 1
        mine = position.turn == me
        best, line = -math.inf if mine else math.inf, ()
        for move in position.moves():
            value, rest = value_of(position.play(move), left - 1)
            if value > best if mine else value < best:
                best, line = value, (move, *rest)
        return best, line

    value, line = value_of(game, _limit(game, depth))
    return Choice(line[0], value, count, line, depth, solved=not count.estimated)


def alpha_beta(
    game: Game, depth: int | None, evaluate: Evaluation, order: Ordering | None = None
) -> Choice:
    """The value of minimax without visiting the branches that cannot change it.

    alpha is the value that the maximising player is already sure of on the way to the position, and beta
    the one the minimising player is sure of. A position whose value is proved to be outside
    (alpha, beta) will not be reached by two players who play well, so the rest of its moves is skipped.
    """
    count, me = Count(), game.turn

    def value_of(position: Game, left: float, alpha: float, beta: float) -> tuple[float, tuple]:
        if position.is_over():
            count.finished += 1
            return position.result(me), ()
        if left <= 0:
            count.estimated += 1
            return evaluate(position, me), ()
        count.expanded += 1
        moves = position.moves()
        if order is not None and len(moves) > 1:
            moves = order(position, moves)
        mine = position.turn == me
        best, line = -math.inf if mine else math.inf, ()
        for move in moves:
            value, rest = value_of(position.play(move), left - 1, alpha, beta)
            if value > best if mine else value < best:
                best, line = value, (move, *rest)
            if mine:
                alpha = max(alpha, best)
            else:
                beta = min(beta, best)
            if alpha >= beta:
                break
        return best, line

    value, line = value_of(game, _limit(game, depth), -math.inf, math.inf)
    return Choice(line[0], value, count, line, depth, solved=not count.estimated)


def iterative_deepening(
    game: Game, depth: int, evaluate: Evaluation, order: Ordering | None = None
) -> Choice:
    """Alpha-beta to depth 1, 2, ... `depth`, where each pass tries the best line of the last one first.

    The count adds up every pass. `iterations` keeps the depth, move, value and expanded positions of each.
    The passes stop early when one reaches the end of every line of play it needs.
    """
    total, choice, iterations = Count(), None, []
    for limit in range(1, depth + 1):
        choice = alpha_beta(game, limit, evaluate, _line_first(game, choice, order))
        total.expanded += choice.count.expanded
        total.finished += choice.count.finished
        total.estimated += choice.count.estimated
        iterations.append((limit, choice.move, choice.value, choice.count.expanded))
        if choice.solved:
            break
    if choice is None:
        raise ValueError(f"the depth must be at least 1, not {depth}")
    return Choice(
        choice.move, choice.value, total, choice.line, choice.depth, iterations, choice.solved
    )


def _line_first(game: Game, choice: Choice | None, order: Ordering | None) -> Ordering | None:
    """An ordering that puts the moves of the line of an earlier choice first, then follows `order`."""
    if choice is None:
        return order
    favourites, position = {}, game
    for move in choice.line:
        favourites[position] = move
        position = position.play(move)

    def ordering(position: Game, moves: Sequence) -> Sequence:
        if order is not None:
            moves = order(position, moves)
        favourite = favourites.get(position)
        if favourite is None:
            return moves
        return [favourite, *(move for move in moves if move != favourite)]

    return ordering


def _limit(game: Game, depth: int | None) -> float:
    if depth is not None and depth < 1:
        raise ValueError(f"the depth must be at least 1, not {depth}")
    if game.is_over():
        raise ValueError("the game is over: there is no move to choose")
    return math.inf if depth is None else depth
