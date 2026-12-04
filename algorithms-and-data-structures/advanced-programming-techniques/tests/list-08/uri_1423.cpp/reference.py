"""Moves along one road at a time, on foot or in a run that knows how far it can still go."""

from heapq import heappop, heappush


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for _ in range(next(numbers)):
        villages, castles, roads, reach, uses = (next(numbers) for _ in range(5))
        near: dict[int, list] = {v: [] for v in range(1, villages + castles + 1)}
        for _ in range(roads):
            x, y, length = (next(numbers) for _ in range(3))
            near[x].append((y, length))
            near[y].append((x, length))
        # Time, place, uses left, and how far the run under way can still go
        queue, seen = [(0, villages + castles, uses, 0)], set()
        while queue:
            time, *state = heappop(queue)
            if tuple(state) in seen:
                continue
            seen.add(tuple(state))
            place, left, run = state
            if place == 1:
                out += f"{time}\n"
                break
            if left:
                heappush(queue, (time, place, left - 1, reach))
            for other, length in near[place]:
                heappush(queue, (time + length, other, left, 0))
                if length <= run:
                    more = run - length if other <= villages else 0
                    heappush(queue, (time, other, left, more))
    return out


def case(rng, villages: int, castles: int, extra: int, reach: int, uses: int) -> str:
    size = villages + castles
    order = rng.sample(range(1, size + 1), size)
    roads = {frozenset((order[i], rng.choice(order[:i]))) for i in range(1, size)}
    for _ in range(extra):
        roads.add(frozenset(rng.sample(order, 2)))
    out = f"{villages} {castles} {len(roads)} {reach} {uses}\n"
    for road in sorted(map(sorted, roads)):
        out += f"{road[0]} {road[1]} {rng.randint(1, rng.choice([5, 20]))}\n"
    return out


def generate(rng) -> str:
    cases = [
        case(
            rng,
            *(rng.randint(1, 5), rng.randint(1, 4), rng.randint(0, 6)),
            *(rng.randint(1, 25), rng.randint(0, 3)),
        )
        for _ in range(4)
    ]
    return f"{len(cases)}\n" + "".join(cases)


def largest(rng) -> str:
    return "20\n" + "".join(case(rng, 50, 50, 5000, 40, 10) for _ in range(20))
