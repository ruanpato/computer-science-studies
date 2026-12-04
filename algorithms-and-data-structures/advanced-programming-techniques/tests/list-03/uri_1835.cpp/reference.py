"""Walks the roads from each point that no walk reached yet and counts the walks."""


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for case in range(1, next(numbers) + 1):
        points, roads = next(numbers), next(numbers)
        pairs = [(next(numbers), next(numbers)) for _ in range(roads)]
        left, walks = set(range(1, points + 1)), 0
        while left:
            walks += 1
            group = {left.pop()}
            while more := {
                p for pair in pairs if group & set(pair) for p in pair if p not in group
            }:
                group |= more
            left -= group
        answer = "a promessa foi cumprida"
        if walks > 1:
            answer = f"ainda falta(m) {walks - 1} estrada(s)"
        out += f"Caso #{case}: {answer}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(5):
        points = rng.randint(1, 9)
        roads = rng.randint(0, min(points * (points - 1) // 2, 10))
        out += f"{points}\n{roads}\n"
        for _ in range(roads):
            out += f"{rng.randint(1, points)} {rng.randint(1, points)}\n"
    return f"5\n{out}"
