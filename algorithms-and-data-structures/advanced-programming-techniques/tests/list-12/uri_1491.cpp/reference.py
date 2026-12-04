"""Looks at each place of the selection, letter by letter, and then inverts it."""


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    for selections in words:
        word, post = next(words), next(words)
        for _ in range(int(selections)):
            left, right = int(next(words)) - 1, int(next(words))
            part = post[left:right]
            counts = [-1]
            for start in range(len(part) - len(word) + 1):
                piece = part[start : start + len(word)]
                if piece.lower() == word.lower():
                    counts.append(sum(a != b for a, b in zip(piece, word, strict=True)))
            out += f"{max(counts)}\n"
            post = post[:left] + part.swapcase() + post[right:]
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(2):
        letters = rng.choice(["aA", "aAbB", "aAaAb"])
        word = "".join(rng.choices(letters, k=rng.randint(1, 5)))
        post = "".join(
            rng.choices([*letters, word, word.lower()], k=rng.randint(1, 15))
        )
        out += f"15 {word}\n{post}\n"
        for _ in range(15):
            left, right = sorted(rng.choices(range(1, len(post) + 1), k=2))
            out += f"{left} {right}\n"
    return out


def largest(rng) -> str:
    out = "100000 aAaAa\n" + "".join(rng.choices("aA", k=100000)) + "\n"
    for _ in range(100000):
        left, right = sorted(rng.choices(range(1, 100001), k=2))
        out += f"{left} {right}\n"
    return out
