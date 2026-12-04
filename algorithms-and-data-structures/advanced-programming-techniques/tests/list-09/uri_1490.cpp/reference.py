"""Decides square by square whether to place a rook, against every rook placed before."""


def most_rooks(board: list) -> int:
    size = len(board)
    squares = [(i, j) for i in range(size) for j in range(size) if board[i][j] == "."]

    def attack(one: tuple, other: tuple) -> bool:
        (a, b), (c, d) = one, other
        if a == c:
            return "X" not in board[a][min(b, d) : max(b, d)]
        if b == d:
            return all(board[i][b] == "." for i in range(min(a, c), max(a, c)))
        return False

    def place(index: int, rooks: list) -> int:
        if index == len(squares):
            return len(rooks)
        best = place(index + 1, rooks)
        if not any(attack(squares[index], rook) for rook in rooks):
            best = max(best, place(index + 1, [*rooks, squares[index]]))
        return best

    return place(0, [])


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    for size in words:
        out += f"{most_rooks([next(words) for _ in range(int(size))])}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        size, pawns = rng.randint(1, 4), rng.choice([1, 2, 3])
        out += f"{size}\n"
        for _ in range(size):
            out += "".join(
                "X" if rng.randint(1, 6) <= pawns else "." for _ in range(size)
            )
            out += "\n"
    return out


def largest(rng) -> str:
    out = ""
    for pawns in range(1, 51):
        out += "100\n"
        for _ in range(100):
            out += "".join(
                "X" if rng.randint(1, 100) <= pawns else "." for _ in range(100)
            )
            out += "\n"
    return out
