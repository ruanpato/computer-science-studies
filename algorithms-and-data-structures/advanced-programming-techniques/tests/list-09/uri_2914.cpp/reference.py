"""Divides each number up to N by everything up to K and counts those that end in 1."""


def solve(text: str) -> str:
    numbers = list(map(int, text.split()))[1:]
    out = ""
    for limit, prime in zip(numbers[::2], numbers[1::2], strict=True):
        count = 0
        for number in range(2, limit + 1):
            left = number
            for divisor in range(2, min(prime, number) + 1):
                while left % divisor == 0:
                    left //= divisor
            count += left == 1
        out += f"{count}\n"
    return out


def generate(rng) -> str:
    out = "8\n"
    for _ in range(8):
        out += f"{rng.randint(2, 60)} {rng.randint(2, rng.choice([8, 70]))}\n"
    return out


def largest(rng) -> str:
    out = "50000\n"
    for _ in range(50000):
        out += f"{rng.randint(90000, 100000)} {rng.randint(2, 100000)}\n"
    return out
