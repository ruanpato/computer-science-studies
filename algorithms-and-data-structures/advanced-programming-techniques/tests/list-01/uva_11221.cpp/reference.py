"""Writes the table and reads it in the four ways."""

import string


def solve(text: str) -> str:
    lines = []
    for number, sentence in enumerate(text.splitlines()[1:], 1):
        letters = [c for c in sentence if c in string.ascii_lowercase]
        answer = "No magic :("
        for k in range(1, 101):
            if k * k == len(letters):
                cells = range(k)
                readings = [
                    [letters[r * k + c] for r in cells for c in cells],
                    [letters[r * k + c] for c in cells for r in cells],
                    [letters[r * k + c] for r in cells[::-1] for c in cells[::-1]],
                    [letters[r * k + c] for c in cells[::-1] for r in cells[::-1]],
                ]
                if all(reading == letters for reading in readings):
                    answer = str(k)
        lines.append(f"Case #{number}:\n{answer}\n")
    return "".join(lines)


def generate(rng) -> str:
    sentences = []
    for _ in range(12):
        k = rng.randint(1, 5)
        cells = [[""] * k for _ in range(k)]
        for r in range(k):
            for c in range(k):
                letter = rng.choice("ab")
                for i, j in ((r, c), (c, r)):
                    cells[i][j] = cells[k - 1 - i][k - 1 - j] = letter
        letters = [letter for row in cells for letter in row]
        change = rng.choice(["none", "letter", "length", "swap"])
        if change == "letter":
            letters[rng.randrange(len(letters))] = "c"
        elif change == "length":
            letters.append("a")
        elif change == "swap":
            i, j = rng.randrange(len(letters)), rng.randrange(len(letters))
            letters[i], letters[j] = letters[j], letters[i]
        noise = ["", "", " ", ",", ".", "?", "!", "(", ")"]
        sentences.append("".join(letter + rng.choice(noise) for letter in letters))
    return f"{len(sentences)}\n" + "\n".join(sentences) + "\n"
