"""Who plays dominoes: the referee, what a player is allowed to see, and the players.

The referee (`Match`) holds the whole position. A player gets a `View`, which is what someone at the table
would know, and answers with a piece; draws and passes are not decisions, so the referee makes them. The
`open` player also receives the position itself, hands and pile included: it plays with the pieces face up.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from searchgames.adversarial import alpha_beta, iterative_deepening
from searchgames.domino import (
    DRAW,
    EVERY_PIECE,
    INDEX,
    PASS,
    PIECES,
    SHOWING,
    Piece,
    Position,
    fitting,
    indexes,
)
from searchgames.evaluation import EVALUATIONS, fewest_replies


@dataclass(frozen=True)
class View:
    """What one player knows at a turn.

    `unseen` is the mask of the pieces that are neither in the own hand nor on the table: they are in the
    other hand or in the pile. `missing` is the set of numbers that the other hand is sure not to show,
    because the other player had to draw or pass at those ends.
    """

    hand: int
    left: int
    right: int
    unseen: int
    other_size: int
    pile_size: int
    missing: frozenset[int] = frozenset()

    def moves(self) -> tuple[int, ...]:
        return indexes(fitting(self.hand, self.left, self.right))

    def possible_pieces(self) -> int:
        """The unseen pieces that the other player may hold."""
        impossible = 0
        for number in self.missing:
            impossible |= SHOWING[number]
        return self.unseen & ~impossible

    def guess(self, rng: random.Random) -> Position:
        """A whole position that agrees with everything this player knows, drawn at random."""
        theirs = rng.sample(indexes(self.possible_pieces()), self.other_size)
        other = sum(1 << i for i in theirs)
        pile = list(indexes(self.unseen & ~other))
        rng.shuffle(pile)
        return Position((self.hand, other), self.left, self.right, tuple(pile), 0)


# A player receives its view and the position (which only `open` may look at) and returns a piece.
Player = Callable[[View, Position], int]


@dataclass(frozen=True)
class Event:
    """One action of a match and the position after it."""

    player: int
    move: int
    position: Position


class Match:
    """A game in progress: the position, the line on the table and what each player has shown to lack."""

    def __init__(self, position: Position) -> None:
        self.position = position
        self.line: list[Piece] = []
        self.missing: list[frozenset[int]] = [frozenset(), frozenset()]
        self._drawn = 0  # by the player whose turn it is, in this turn

    def view(self, player: int) -> View:
        p = self.position
        on_table = 0
        for a, b in self.line:
            on_table |= 1 << INDEX[min(a, b), max(a, b)]
        # With small piles some pieces are out of the game; nobody has seen them, but the search needs to
        # know that they are in no hand, so the view counts only the pieces that are in the game.
        in_game = p.hands[0] | p.hands[1] | sum(1 << i for i in p.pile)
        return View(
            hand=p.hands[player],
            left=p.left,
            right=p.right,
            unseen=EVERY_PIECE & in_game & ~p.hands[player] & ~on_table,
            other_size=p.hands[1 - player].bit_count(),
            pile_size=len(p.pile),
            missing=self.missing[1 - player],
        )

    def play(self, move: int) -> Event:
        """Applies an action of the player whose turn it is; a piece that does not fit is refused."""
        before = self.position
        me = before.turn
        if move not in before.moves():
            raise ValueError(f"{move} is not an action of this position")
        ends = frozenset({before.left, before.right})
        self.position = before.play(move)
        if move == DRAW:
            self._drawn += 1
            # The pieces held before the draw show neither end. The new piece may show a number that was
            # known to be missing, so only the ends are sure; a piece that fits is played at once.
            self.missing[me] = ends if self._drawn > 1 else self.missing[me] | ends
        elif move == PASS:
            self.missing[me] = (ends if self._drawn > 0 else self.missing[me]) | ends
            self._drawn = 0
        else:
            self._lay(PIECES[move], before)
            self._drawn = 0
        return Event(me, move, self.position)

    def _lay(self, piece: Piece, before: Position) -> None:
        a, b = piece
        if not self.line:
            self.line.append(piece)
        elif before.right in piece:
            self.line.append(piece if a == before.right else (b, a))
        else:
            self.line.insert(0, piece if b == before.left else (b, a))


def play_out(match: Match, players: Sequence[Player], watch: Callable[[Event], None] | None = None):
    """Plays a match to the end and returns the position it ended in."""
    while not match.position.is_over():
        position = match.position
        move = position.moves()[0]
        if move >= 0:
            move = players[position.turn](match.view(position.turn), position)
        event = match.play(move)
        if watch is not None:
            watch(event)
    return match.position


class RandomPlayer:
    """Plays any piece that fits."""

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def __call__(self, view: View, position: Position) -> int:
        return self.rng.choice(view.moves())


def course_move(hand: Sequence[int], left: int, right: int, unseen: int) -> int | None:
    """The choice of the computer player in domino-game/domino.c, for a hand in the order of its list.

    It ranks the numbers from the one that shows least in the unseen pieces to the one that shows most, and
    plays the first piece that leaves such a number at an end. None when no piece fits.
    """
    if unseen:
        ranking = sorted(range(7), key=lambda n: ((unseen & SHOWING[n]).bit_count(), n))
    else:
        ranking = list(range(7))
    for number in ranking:
        for move in hand:
            a, b = PIECES[move]
            if (b == number and (left < 0 or a in (left, right))) or (
                a == number and (left < 0 or b in (left, right))
            ):
                return move
    return None


class CoursePlayer:
    """The computer player of the game in C, which looks one piece ahead and sees only the table."""

    def __call__(self, view: View, position: Position) -> int:
        return course_move(indexes(view.hand), view.left, view.right, view.unseen)


class OpenPlayer:
    """Iterative deepening with alpha-beta over the real position: it sees both hands and the pile."""

    def __init__(self, evaluation: str = "mobility", depth: int = 8) -> None:
        self.evaluate, self.depth = EVALUATIONS[evaluation], depth

    def __call__(self, view: View, position: Position) -> int:
        moves = position.moves()
        if len(moves) == 1:
            return moves[0]
        return iterative_deepening(position, self.depth, self.evaluate, fewest_replies).move


class FairPlayer:
    """Alpha-beta without seeing the hidden pieces.

    It imagines `worlds` positions that agree with what it knows, finds the value of each of its moves in
    every one of them, and plays the move with the best total. Ties go to the first piece.
    """

    def __init__(
        self, evaluation: str = "mobility", depth: int = 6, worlds: int = 20, seed: int = 0
    ) -> None:
        self.evaluate, self.depth, self.worlds = EVALUATIONS[evaluation], depth, worlds
        self.rng = random.Random(seed)

    def __call__(self, view: View, position: Position) -> int:
        moves = view.moves()
        if len(moves) == 1:
            return moves[0]
        totals = dict.fromkeys(moves, 0.0)
        for _ in range(self.worlds):
            world = view.guess(self.rng)
            for move in moves:
                totals[move] += self._value(world.play(move))
        return max(moves, key=totals.__getitem__)

    def _value(self, position: Position) -> float:
        """The value for player 0, who is this player in every imagined position."""
        if position.is_over():
            return position.result(0)
        value = alpha_beta(position, self.depth - 1, self.evaluate, fewest_replies).value
        return value if position.turn == 0 else -value


class PlayerError(ValueError):
    """A player that does not exist; the message lists the ones that do."""


PLAYERS = {
    "random": "any piece that fits",
    "course": "the computer player of the game in C",
    "fair": "alpha-beta over imagined hands, without looking at the hidden pieces",
    "open": "alpha-beta with every piece face up",
}


def make_player(text: str, seed: int = 0) -> Player:
    """A player from its name, and for `fair` and `open` the evaluation and the depth: `open:pips:6`."""
    name, *settings = text.split(":")
    if name not in PLAYERS:
        raise PlayerError(f"unknown player {name!r}; use one of: {', '.join(PLAYERS)}")
    if name in ("random", "course"):
        if settings:
            raise PlayerError(f"the player {name!r} has no settings, but {text!r} gives some")
        return RandomPlayer(seed) if name == "random" else CoursePlayer()
    if len(settings) > 2:
        raise PlayerError(f"{text!r} has too many parts; write {name}:evaluation:depth")
    options = {}
    if settings:
        if settings[0] not in EVALUATIONS:
            raise PlayerError(
                f"unknown evaluation {settings[0]!r}; use one of: {', '.join(EVALUATIONS)}"
            )
        options["evaluation"] = settings[0]
    if len(settings) == 2:
        if not settings[1].isdigit() or not 2 <= int(settings[1]) <= 30:
            raise PlayerError(f"the depth of {text!r} must be a number from 2 to 30")
        options["depth"] = int(settings[1])
    return OpenPlayer(**options) if name == "open" else FairPlayer(**options, seed=seed)
