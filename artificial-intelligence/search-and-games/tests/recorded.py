"""Reads tests/reference/course_moves.txt, which course_moves.c recorded from the program in C."""

from pathlib import Path

from searchgames.domino import INDEX

RECORDED = Path(__file__).parent / "reference" / "course_moves.txt"


def piece(text):
    a, b = sorted(int(digit) for digit in text)
    return INDEX[a, b]


def recorded_moves():
    """One tuple per position: hand in order, left, right, unseen pieces, piece played, ends after it."""
    for line in RECORDED.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        hand, ends, unseen, played, after = (part.strip() for part in line.split("|"))
        left, right = (-1 if end == "-" else int(end) for end in ends.split())
        yield (
            [piece(text) for text in hand.split()],
            left,
            right,
            sum(1 << piece(text) for text in unseen.split()),
            piece(played),
            tuple(int(end) for end in after.split()),
        )
