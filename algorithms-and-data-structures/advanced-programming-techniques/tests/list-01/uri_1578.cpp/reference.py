"""Builds each column as text, padded to its widest value, and reads the columns side by side."""


def solve(text: str) -> str:
    blocks = []
    numbers = iter(map(int, text.split()))
    for number in range(4, next(numbers) + 4):
        size = next(numbers)
        rows = [[next(numbers) ** 2 for _ in range(size)] for _ in range(size)]
        columns = []
        for column in zip(*rows, strict=True):
            width = len(str(max(column)))
            columns.append([str(value).rjust(width) for value in column])
        lines = [" ".join(row) for row in zip(*columns, strict=True)]
        blocks.append(f"Quadrado da matriz #{number}:\n" + "\n".join(lines) + "\n")
    return "\n".join(blocks)


def generate(rng) -> str:
    out = ""
    matrices = rng.randint(1, 4)
    for _ in range(matrices):
        size = rng.randint(1, 5)
        out += f"{size}\n"
        for _ in range(size):
            row = [rng.randint(0, 2 ** rng.choice([1, 8, 32]) - 1) for _ in range(size)]
            out += " ".join(map(str, row)) + "\n"
    return f"{matrices}\n{out}"
