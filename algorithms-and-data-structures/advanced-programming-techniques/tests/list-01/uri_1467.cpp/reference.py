"""Counts how many players show each value: the winner is the only one to show theirs."""


def solve(text: str) -> str:
    out = ""
    for line in text.splitlines():
        shown = line.split()
        alone = [i for i in range(3) if shown.count(shown[i]) == 1]
        out += ("ABC"[alone[0]] if alone else "*") + "\n"
    return out


def generate(rng) -> str:
    return "".join(
        " ".join(rng.choice("01") for _ in range(3)) + "\n" for _ in range(8)
    )


RUNS = 10
