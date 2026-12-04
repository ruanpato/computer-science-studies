"""Goes backwards: finds the channels from which each number of presses leads to the wanted one."""


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    while True:
        start, wanted, size = (next(numbers) for _ in range(3))
        if not (start or wanted or size):
            return out
        forbidden = {next(numbers) for _ in range(size)}
        allowed = set(range(1, 100_001)) - forbidden
        wave, presses = {wanted}, 0
        while wave and start not in wave:
            allowed -= wave
            before = {c - 1 for c in wave} | {c + 1 for c in wave}
            before |= {c // 2 for c in wave if c % 2 == 0}
            before |= {c // 3 for c in wave if c % 3 == 0}
            before |= {2 * c for c in wave}
            wave = before & allowed
            presses += 1
        out += f"{presses if wave else -1}\n"


def generate(rng) -> str:
    out = ""
    for _ in range(2):
        top = rng.choice([8, 30, 1000, 100_000])
        start, wanted = rng.randint(1, top), rng.randint(1, top)
        others = [c for c in range(1, min(top, 60) + 1) if c not in (start, wanted)]
        forbidden = rng.sample(others, rng.randint(0, min(len(others), 40)))
        around = [wanted - 1, wanted + 1, 2 * wanted]
        forbidden += [c for c in around if 0 < c <= 100_000 and c != start]
        forbidden = sorted(set(forbidden))
        out += f"{start} {wanted} {len(forbidden)}\n{' '.join(map(str, forbidden))}\n"
    return out + "0 0 0\n"


RUNS = 15
