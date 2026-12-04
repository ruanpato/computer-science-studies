"""Relaxes every position from its neighbours until nothing changes."""


def solve(text: str) -> str:
    rows = text.split()[2:]
    maze = {(i, j): c for i, row in enumerate(rows) for j, c in enumerate(row)}
    energy = {p: 0 if c == "H" else 10**9 for p, c in maze.items() if c != "#"}
    changed = True
    while changed:
        changed = False
        for (i, j), value in energy.items():
            near = [(i, j + 1), (i + 1, j), (i, j - 1), (i - 1, j)]
            beast = int(maze[i, j]) if maze[i, j].isdigit() else 0
            best = min(energy.get(p, 10**9) for p in near) + beast
            if best < value:
                energy[i, j] = best
                changed = True
    answer = next(energy[p] for p, c in maze.items() if c == "E")
    return f"{answer}\n" if answer < 10**9 else "ARTSKJID\n"


def generate(rng) -> str:
    rows, columns = rng.randint(2, 8), rng.randint(2, 8)
    letters = rng.choice(["..##123456789", "####.123", "..19", "#5"])
    cells = [rng.choice(letters) for _ in range(rows * columns)]
    start, end = rng.sample(range(rows * columns), 2)
    cells[start], cells[end] = "H", "E"
    lines = ["".join(cells[i * columns :][:columns]) + "\n" for i in range(rows)]
    return f"{rows} {columns}\n" + "".join(lines)


def largest(rng) -> str:
    rows = [[rng.choice(".123456789") for _ in range(500)] for _ in range(500)]
    rows[0][0], rows[-1][-1] = "H", "E"
    return "500 500\n" + "".join("".join(row) + "\n" for row in rows)
