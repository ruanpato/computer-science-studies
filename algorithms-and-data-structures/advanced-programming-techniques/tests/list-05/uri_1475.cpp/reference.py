"""Goes from no hole covered to every hole covered, with a patch of any kind at any centimetre."""

from heapq import heappop, heappush


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for holes in numbers:
        around, *lengths = (next(numbers) for _ in range(3))
        where = {next(numbers) for _ in range(holes)}
        patches = {
            (length, frozenset(h for h in where if (h - start) % around <= length))
            for length in lengths
            for start in range(around)
        }
        best, queue = {}, [(0, [])]
        while queue:
            cost, covered = heappop(queue)
            if frozenset(covered) in best:
                continue
            best[frozenset(covered)] = cost
            if len(covered) == len(where):
                out += f"{cost}\n"
                break
            for length, holes_under in patches:
                heappush(queue, (cost + length, sorted(holes_under | set(covered))))
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        around = rng.randint(1, 16)
        holes = rng.randint(1, min(around, 7))
        lengths = [rng.randint(1, around) for _ in range(2)]
        where = rng.sample(range(around), holes)
        out += f"{holes} {around} {lengths[0]} {lengths[1]}\n"
        out += " ".join(map(str, where)) + "\n"
    return out


def largest(rng) -> str:
    where = " ".join(map(str, rng.sample(range(1_000_000), 1000)))
    return f"1000 1000000 700 1900\n{where}\n"
