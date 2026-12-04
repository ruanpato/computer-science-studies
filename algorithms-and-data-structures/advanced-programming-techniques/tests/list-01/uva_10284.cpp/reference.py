"""Asks of each empty square whether some piece reaches it, with the geometry of the move."""


def reaches(board: dict, piece: str, start: tuple, end: tuple) -> bool:
    down, right = end[0] - start[0], end[1] - start[1]
    far, near = max(abs(down), abs(right)), min(abs(down), abs(right))
    kind = piece.lower()
    if kind == "p":
        return abs(right) == 1 and down == (-1 if piece == "P" else 1)
    if kind == "n":
        return (near, far) == (1, 2)
    if kind == "k":
        return far == 1
    straight, diagonal = near == 0, near == far
    if not (straight and kind in "rq" or diagonal and kind in "bq"):
        return False
    return not any(
        (start[0] + down * step // far, start[1] + right * step // far) in board
        for step in range(1, far)
    )


def solve(text: str) -> str:
    lines = []
    for fen in text.split():
        for digit in "12345678":
            fen = fen.replace(digit, " " * int(digit))
        rows = fen.split("/")
        board = {
            (r, c): rows[r][c] for r in range(8) for c in range(8) if rows[r][c] != " "
        }
        safe = 0
        for square in [(r, c) for r in range(8) for c in range(8)]:
            if square not in board:
                safe += not any(reaches(board, p, s, square) for s, p in board.items())
        lines.append(f"{safe}\n")
    return "".join(lines)


def generate(rng) -> str:
    fens = []
    for _ in range(5):
        filled = rng.choice([0.05, 0.1, 0.2, 0.5])
        rows = []
        for _ in range(8):
            row = "".join(
                rng.choice("PNBRQKpnbrqk") if rng.random() < filled else " "
                for _ in range(8)
            )
            for empty in range(8, 0, -1):
                row = row.replace(" " * empty, str(empty))
            rows.append(row)
        fens.append("/".join(rows))
    return "\n".join(fens) + "\n"


RUNS = 30
