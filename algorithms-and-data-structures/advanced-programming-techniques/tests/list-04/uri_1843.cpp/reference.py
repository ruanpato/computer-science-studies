"""Keeps the whole board and tries every sequence of clicks, from the shortest."""

from itertools import count, pairwise, product


def click(board: dict, colour: str) -> dict:
    old = board[0, 0]
    board = dict(board)
    reached, wave = set(), {(0, 0)}
    while wave:
        reached |= wave
        near = {
            (i + a, j + b)
            for i, j in wave
            for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))
        }
        wave = {c for c in near - reached if board.get(c) in (old, colour)}
    return board | dict.fromkeys(reached, colour)


def solve(text: str) -> str:
    rows = text.split()[2:]
    start = {(i, j): c for i, row in enumerate(rows) for j, c in enumerate(row)}
    colours = sorted(set(start.values()))
    for clicks in count():
        for sequence in product(colours, repeat=clicks):
            if any(a == b for a, b in pairwise(sequence)):
                continue
            board = start
            for colour in sequence:
                if colour not in board.values():
                    break
                board = click(board, colour)
            else:
                if len(set(board.values())) == 1:
                    return f"{clicks}\n"
    raise AssertionError


def generate(rng) -> str:
    rows, columns = rng.choice([(1, 5), (2, 3), (2, 4), (3, 3), (4, 2), (3, 4), (1, 1)])
    colours = rng.sample("0123456789", rng.randint(1, 3))
    board = ["".join(rng.choice(colours) for _ in range(columns)) for _ in range(rows)]
    return f"{rows} {columns}\n" + "".join(row + "\n" for row in board)


def largest(rng) -> str:
    return "4 5\n" + "".join(
        "".join(rng.choice("0123456789") for _ in range(5)) + "\n" for _ in range(4)
    )


RUNS = 40
