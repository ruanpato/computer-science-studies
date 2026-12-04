"""Sweeps the block layer by layer and counts each time the laser turns on."""


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    while True:
        height, length = next(numbers), next(numbers)
        if not height:
            return out
        shape = [next(numbers) for _ in range(length)]
        pieces = 0
        for layer in range(height, 0, -1):
            on = False
            for x in shape:
                if x < layer and not on:
                    pieces += 1
                on = x < layer
        out += f"{pieces}\n"


def generate(rng) -> str:
    out = ""
    for _ in range(6):
        height, length = rng.randint(1, 9), rng.randint(1, 12)
        shape = " ".join(str(rng.randint(0, height)) for _ in range(length))
        out += f"{height} {length}\n{shape}\n"
    return out + "0 0\n"
