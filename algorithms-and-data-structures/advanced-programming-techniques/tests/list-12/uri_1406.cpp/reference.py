"""Takes the artist off every set of songs and looks for the shortest string of each song."""

from itertools import product


def shortest(fields: list, song: int) -> int | None:
    others = [name for i, names in enumerate(fields) if i != song for name in names]
    for length in range(1, max(map(len, fields[song])) + 1):
        for name in fields[song]:
            for start in range(len(name) - length + 1):
                if not any(name[start : start + length] in other for other in others):
                    return length
    return None


def lowest_sum(songs: list) -> int | None:
    sums = []
    for kept in product([1, 2], repeat=len(songs)):
        fields = [song[:names] for song, names in zip(songs, kept, strict=True)]
        lengths = [shortest(fields, i) for i in range(len(songs))]
        if None not in lengths:
            sums.append(sum(lengths))
    return min(sums, default=None)


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    while size := int(next(words)):
        out += f"{lowest_sum([(next(words), next(words)) for _ in range(size)])}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        songs = []
        while lowest_sum(songs) is None:
            letters = rng.choice(["ab", "abc", "abc_"])

            def name(size: int, letters: str = letters) -> str:
                return "".join(rng.choices(letters, k=rng.randint(1, size)))

            artists = [name(4) for _ in range(rng.randint(1, 3))]
            songs = [(name(5), rng.choice(artists)) for _ in range(rng.randint(1, 6))]
        out += f"{len(songs)}\n" + "".join(f"{a}\n{b}\n" for a, b in songs)
    return out + "0\n"


def largest(rng) -> str:
    out = ""
    for _ in range(20):
        artists = ["".join(rng.choices("abcd_", k=30)) for _ in range(6)]
        out += "30\n"
        for i in range(30):
            out += "".join(rng.choices("abcd_", k=30)) + f"\n{artists[i % 6]}\n"
    return out + "0\n"
