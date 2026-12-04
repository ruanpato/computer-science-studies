"""Lists every line of minibuses and buses, and multiplies the colours of its vehicles."""


def lines(length: int):
    if length == 0:
        yield ()
    if length >= 5:
        yield from (("minibus", *rest) for rest in lines(length - 5))
    if length >= 10:
        yield from (("bus", *rest) for rest in lines(length - 10))


def solve(text: str) -> str:
    numbers = list(map(int, text.split()))
    out = ""
    for i in range(0, len(numbers), 3):
        length, minibus, bus = numbers[i : i + 3]
        total = 0
        for line in lines(length):
            total += minibus ** line.count("minibus") * bus ** line.count("bus")
        out += f"{total % 10**6:06}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(4):
        top = rng.choice([9, 10**6, 10**15])
        out += f"{5 * rng.randint(1, 13)} {rng.randint(1, top)} {rng.randint(1, top)}\n"
    return out
