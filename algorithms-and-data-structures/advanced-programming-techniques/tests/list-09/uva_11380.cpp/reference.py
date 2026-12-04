"""Plays every sequence of moves, one person and one square at a time."""


def most_safe(area: list, capacity: int) -> int:
    squares = {
        (r, c): kind
        for r, row in enumerate(area)
        for c, kind in enumerate(row)
        if kind != "~"
    }
    start = tuple(p for p, kind in squares.items() if kind == "*"), frozenset()
    seen, pending, most = {start}, [start], 0
    while pending:
        people, drowned = pending.pop()
        most = max(most, sum(squares[place] == "#" for place in people))
        for i, (r, c) in enumerate(people):
            others = people[:i] + people[i + 1 :]
            left = {(r, c)} if squares[r, c] in "*." else set()
            for place in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if place not in squares or place in drowned:
                    continue
                room = capacity if squares[place] == "#" else 1
                state = tuple(sorted((*others, place))), drowned | left
                if others.count(place) < room and state not in seen:
                    seen.add(state)
                    pending.append(state)
    return most


def solve(text: str) -> str:
    out = ""
    words = iter(text.split())
    for rows in words:
        _, capacity = int(next(words)), int(next(words))
        area = [next(words) for _ in range(int(rows))]
        out += f"{most_safe(area, capacity)}\n"
    return out


def generate(rng) -> str:
    cases = []
    for _ in range(3):
        rows, columns = rng.choice([(1, 6), (2, 4), (3, 3), (2, 5), (4, 2)])
        cells = [rng.choice("*~...@@#") for _ in range(rows * columns)]
        while cells.count("*") > 3:
            cells[cells.index("*")] = "."
        while cells.count("@") > 2:
            cells[cells.index("@")] = "."
        while cells.count("#") > 2:
            cells[cells.index("#")] = "~"
        area = ["".join(cells[r * columns : (r + 1) * columns]) for r in range(rows)]
        cases.append(f"{rows} {columns} {rng.randint(1, 3)}\n" + "\n".join(area) + "\n")
    return "\n".join(cases)


def largest(rng) -> str:
    cases = []
    for _ in range(20):
        area = ["".join(rng.choice("****..@@@#") for _ in range(30)) for _ in range(30)]
        cases.append("30 30 10\n" + "\n".join(area) + "\n")
    return "\n".join(cases)


RUNS = 40
