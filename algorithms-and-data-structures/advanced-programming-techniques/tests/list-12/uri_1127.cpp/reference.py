"""Writes the excerpt in each of the twelve keys and looks for it at each place of the song."""

SOUNDS = {"A": 0, "B": 2, "C": 3, "D": 5, "E": 7, "F": 8, "G": 10}


def sound(name: str) -> int:
    return (SOUNDS[name[0]] + {"": 0, "#": 1, "b": -1}[name[1:]]) % 12


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    while song_size := int(next(words)):
        size = int(next(words))
        song = [sound(next(words)) for _ in range(song_size)]
        excerpt = [sound(next(words)) for _ in range(size)]
        keys = [[(note + key) % 12 for note in excerpt] for key in range(12)]
        places = range(song_size - size + 1)
        found = any(song[i : i + size] in keys for i in places)
        out += "S\n" if found else "N\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(5):
        names = rng.sample([a + b for a in "ABCDEFG" for b in ("", "#", "b")], 3)
        song = [rng.choice(names) for _ in range(rng.randint(1, 30))]
        excerpt = [rng.choice(names) for _ in range(rng.randint(1, min(6, len(song))))]
        out += f"{len(song)} {len(excerpt)}\n{' '.join(song)}\n{' '.join(excerpt)}\n"
    return out + "0 0\n"


def largest(_rng) -> str:
    song, excerpt = "A " * 99999 + "B", "C " * 9999 + "D#"
    return f"100000 10000\n{song}\n{excerpt}\n" * 10 + "0 0\n"
