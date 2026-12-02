"""Dominoes for two, with the rules of the game in algorithms-and-data-structures/data-structures.

- The 28 pieces go from 0-0 to 6-6. Each player starts with seven, and the other fourteen are the pile.
- A piece goes at an end of the line whose number it matches; one that fits both ends goes on the right.
- A player with no piece that fits draws from the pile, as many times as it takes, and passes when the
  pile is empty.
- The game ends when a hand is empty, or when nobody can play and the pile is empty. The smaller hand wins,
  by number of pieces; equal hands are a draw.

A `Position` holds the two hands and the order of the pile, so it is the game as someone who sees every
piece knows it. What one player knows is a `View`, in players.py.
"""

from __future__ import annotations

import random
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import lru_cache

Piece = tuple[int, int]  # the two numbers, the smaller first

PIECES: tuple[Piece, ...] = tuple((a, b) for a in range(7) for b in range(a, 7))
INDEX = {piece: i for i, piece in enumerate(PIECES)}
HAND_SIZE = 7
DRAW = -1
PASS = -2
WIN = 100  # the value of a won game; a lost one is worth -WIN and a draw 0

# The pieces that show each number, as a mask over PIECES.
SHOWING = tuple(sum(1 << i for i, piece in enumerate(PIECES) if n in piece) for n in range(7))
EVERY_PIECE = (1 << len(PIECES)) - 1


def hand_of(pieces: Iterable[Piece]) -> int:
    """The mask of some pieces, written in any order and either way round."""
    mask = 0
    for a, b in pieces:
        mask |= 1 << INDEX[min(a, b), max(a, b)]
    return mask


@lru_cache(maxsize=1 << 16)
def indexes(mask: int) -> tuple[int, ...]:
    """The numbers of the pieces of a mask, in the order of PIECES."""
    return tuple(i for i in range(len(PIECES)) if mask >> i & 1)


def pieces_of(mask: int) -> list[Piece]:
    return [PIECES[i] for i in indexes(mask)]


def fitting(hand: int, left: int, right: int) -> int:
    """The pieces of a hand that can be played; any of them on an empty table (left = -1)."""
    return hand if left < 0 else hand & (SHOWING[left] | SHOWING[right])


@dataclass(frozen=True, slots=True)
class Position:
    """The hands of players 0 and 1, the ends of the line (-1 when the table is empty), the pile in the
    order it is drawn, and whose turn it is."""

    hands: tuple[int, int]
    left: int
    right: int
    pile: tuple[int, ...]
    turn: int = 0

    def moves(self) -> tuple[int, ...]:
        """The actions of the player whose turn it is: pieces by number, or DRAW, or PASS. Never empty:
        ask `is_over` first."""
        playable = fitting(self.hands[self.turn], self.left, self.right)
        if playable:
            return indexes(playable)
        return (DRAW,) if self.pile else (PASS,)

    def play(self, move: int) -> Position:
        """The position after an action. After a draw it is still the turn of the same player."""
        me = self.turn
        if move == DRAW:
            return Position(
                self._with_hand(self.hands[me] | 1 << self.pile[0]),
                self.left,
                self.right,
                self.pile[1:],
                me,
            )
        if move == PASS:
            return Position(self.hands, self.left, self.right, self.pile, 1 - me)
        a, b = PIECES[move]
        left, right = self.left, self.right
        if left < 0:
            left, right = a, b
        elif a == right:
            right = b
        elif b == right:
            right = a
        elif a == left:
            left = b
        else:
            left = a
        return Position(
            self._with_hand(self.hands[me] & ~(1 << move)), left, right, self.pile, 1 - me
        )

    def _with_hand(self, hand: int) -> tuple[int, int]:
        return (hand, self.hands[1]) if self.turn == 0 else (self.hands[0], hand)

    def is_over(self) -> bool:
        first, second = self.hands
        return (
            not first
            or not second
            or not (self.pile or fitting(first | second, self.left, self.right))
        )

    def result(self, player: int) -> int:
        """The value of a finished game for a player: WIN, 0 or -WIN."""
        mine, theirs = self.hands[player].bit_count(), self.hands[1 - player].bit_count()
        return WIN * ((mine < theirs) - (mine > theirs))


def deal(seed: int, hand_size: int = HAND_SIZE, pile_size: int | None = None) -> Position:
    """A shuffled deal. Smaller hands and piles give the small games of the tests and of `prune`."""
    largest = len(PIECES) - 2 * hand_size
    if not 1 <= hand_size <= len(PIECES) // 2:
        raise ValueError(f"a hand has from 1 to {len(PIECES) // 2} pieces, not {hand_size}")
    if pile_size is None:
        pile_size = largest
    if not 0 <= pile_size <= largest:
        raise ValueError(f"with hands of {hand_size}, the pile has from 0 to {largest} pieces")
    order = list(range(len(PIECES)))
    random.Random(seed).shuffle(order)
    hands = [sum(1 << i for i in order[k * hand_size : (k + 1) * hand_size]) for k in (0, 1)]
    pile = tuple(order[2 * hand_size : 2 * hand_size + pile_size])
    return Position((hands[0], hands[1]), -1, -1, pile)


def random_positions(seed: int, count: int, hand_size: int, pile_size: int) -> Iterator[Position]:
    """Unfinished positions from games played at random: one per deal, a few actions into the game."""
    rng = random.Random(seed)
    found = 0
    while found < count:
        position = deal(rng.randrange(1 << 30), hand_size, pile_size)
        for _ in range(rng.randrange(hand_size + 2)):
            following = position.play(rng.choice(position.moves()))
            if following.is_over():
                break
            position = following
        yield position
        found += 1
