"""Any longest sequence is right: checks the one printed and tries every subset for a longer one."""

from itertools import combinations, pairwise


def is_valid(chosen: list) -> bool:
    return all(a[0] < b[0] and a[1] > b[1] for a, b in pairwise(chosen))


def check(text: str, output: str) -> str | None:
    numbers = list(map(int, text.split()))
    elephants = list(zip(numbers[::2], numbers[1::2]))
    length, *sequence = map(int, output.split())
    if output != "".join(f"{n}\n" for n in [length, *sequence]):
        return f"not one number per line:\n{output}"
    if length != len(sequence) or len(set(sequence)) != length:
        return f"the sequence does not have {length} elephants:\n{output}"
    if not all(1 <= n <= len(elephants) for n in sequence):
        return f"no such elephant:\n{output}"
    if not is_valid([elephants[n - 1] for n in sequence]):
        return f"the sequence is out of order:\n{output}"
    for longer in combinations(sorted(elephants), length + 1):
        if is_valid(longer):
            return f"a longer sequence is {longer}:\n{output}"
    return None


def generate(rng) -> str:
    limit = rng.choice([4, 12, 10000])
    lines = [
        f"{rng.randint(1, limit)} {rng.randint(1, limit)}"
        for _ in range(rng.randint(1, 12))
    ]
    return "\n".join(lines) + "\n"


RUNS = 100
