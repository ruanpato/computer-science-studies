"""Cuts copies of the bitmap: a bitmap is a list of rows, and its quarters are lists of rows too.

An input in the D format comes from this compression, so the right answer to it is the bitmap it started
from; solve finds that bitmap by writing the symbols on a list of positions.
"""


def quarters(rows: list) -> list:
    r, c = (len(rows) + 1) // 2, (len(rows[0]) + 1) // 2
    parts = [
        [row[:c] for row in rows[:r]],
        [row[c:] for row in rows[:r]],
        [row[:c] for row in rows[r:]],
        [row[c:] for row in rows[r:]],
    ]
    return [part for part in parts if part and part[0]]


def compressed(rows: list) -> str:
    symbols = {symbol for row in rows for symbol in row}
    if len(symbols) == 1:
        return symbols.pop()
    return "D" + "".join(compressed(part) for part in quarters(rows))


def expanded(symbols: list, rows: int, columns: int) -> str:
    """Takes the symbols it uses from the front of the list."""
    bits = [""] * (rows * columns)
    pending = [[[r * columns + c for c in range(columns)] for r in range(rows)]]
    while pending:
        area = pending.pop()
        symbol = symbols.pop(0)
        if symbol == "D":
            pending += quarters(area)[::-1]
        else:
            for position in (p for row in area for p in row):
                bits[position] = symbol
    return "".join(bits)


def show(kind: str, rows: int, columns: int, symbols: str) -> str:
    lines = [symbols[i : i + 50] for i in range(0, len(symbols), 50)]
    return f"{kind}{rows:4}{columns:4}\n" + "\n".join(lines) + "\n"


def solve(text: str) -> str:
    out = ""
    lines = text.splitlines()
    while lines[0] != "#":
        kind, rows, columns = lines[0].split()
        rows, columns = int(rows), int(columns)
        end = 1
        while lines[end] != "#" and " " not in lines[end]:
            end += 1
        symbols = "".join(lines[1:end])
        if kind == "B":
            table = [symbols[r * columns : (r + 1) * columns] for r in range(rows)]
            out += show("D", rows, columns, compressed(table))
        else:
            out += show("B", rows, columns, expanded(list(symbols), rows, columns))
        lines = lines[end:]
    return out


def generate(rng) -> str:
    text = ""
    for _ in range(8):
        rows, columns = rng.randint(1, 9), rng.randint(1, 14)
        ones = rng.choice([0, 0.1, 0.5, 0.9, 1])
        bits = "".join("01"[rng.random() < ones] for _ in range(rows * columns))
        if rng.random() < 0.5:
            text += show("B", rows, columns, bits)
        else:
            table = [bits[r * columns : (r + 1) * columns] for r in range(rows)]
            text += show("D", rows, columns, compressed(table))
    return text + "#\n"
