"""Types each word and follows the rules of the telephone against the whole dictionary."""

from fractions import Fraction


def keys(word: str, words: list) -> int:
    typed, count = word[0], 1
    while typed != word:
        # What follows each word that begins so; the empty string is a word that ends here
        following = {
            w[len(typed) : len(typed) + 1] for w in words if w.startswith(typed)
        }
        count += len(following) > 1
        typed = word[: len(typed) + 1]
    return count


def averages(text: str) -> list[Fraction]:
    words = iter(text.split())
    out = []
    for size in words:
        dictionary = [next(words) for _ in range(int(size))]
        out.append(
            Fraction(sum(keys(w, dictionary) for w in dictionary), len(dictionary))
        )
    return out


def check(text: str, out: str) -> str | None:
    """Any of the two neighbours is right for an average in the middle of them, such as 1.125."""
    expected, lines = averages(text), out.splitlines()
    if len(expected) != len(lines):
        return f"{len(lines)} lines for {len(expected)} dictionaries"
    for average, line in zip(expected, lines, strict=True):
        if len(line.partition(".")[2]) != 2 or abs(Fraction(line) - average) > Fraction(
            1, 200
        ):
            return f"{line!r} and not {float(average):.4f}"
    return None


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        letters = rng.choice(["ab", "abc", "az"])
        words = {
            "".join(rng.choice(letters) for _ in range(rng.randint(1, 7)))
            for _ in range(rng.randint(1, 12))
        }
        words = rng.sample(sorted(words), len(words))
        out += f"{len(words)}\n" + "".join(f"{word}\n" for word in words)
    return out


def largest(rng) -> str:
    out = ""
    for _ in range(3):
        words = set()
        while len(words) < 100000:
            words.add("".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=10)))
        out += "100000\n" + "".join(f"{word}\n" for word in sorted(words))
    return out
