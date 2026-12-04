"""Tries every choice of wooden posts, from the fewest, until no wire around the fence is too long."""

from itertools import combinations, count


def closed(posts: list, size: int) -> bool:
    """Whether the wire between neighbours, 2 metres for each position, has 4 metres at most."""
    posts = sorted(posts)
    return bool(posts) and all(
        b - a <= 2 for a, b in zip(posts, [*posts[1:], posts[0] + size], strict=True)
    )


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    while size := next(numbers):
        state = [next(numbers) for _ in range(size)]
        standing = [i for i in range(size) if state[i]]
        missing = [i for i in range(size) if not state[i]]
        out += next(
            f"{wooden}\n"
            for wooden in count()
            if any(
                closed([*standing, *choice], size)
                for choice in combinations(missing, wooden)
            )
        )
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(6):
        size, chance = rng.randint(5, 11), rng.choice([0, 0.2, 0.5, 1])
        posts = " ".join(str(int(rng.random() < chance)) for _ in range(size))
        out += f"{size}\n{posts}\n"
    return out + "0\n"
