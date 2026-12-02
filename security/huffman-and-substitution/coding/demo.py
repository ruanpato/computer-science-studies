"""A scripted session in eight scenes, each followed by a check; it stops with status 1 at the first failure."""

import random

from coding.container import FormatError, compress, decompress
from coding.huffman import build_tree, count_symbols, encoded_bits, is_prefix_free
from coding.report import analyse, code_table, size_table, tree_view
from coding.substitution import (
    PORTUGUESE,
    InvalidKey,
    Key,
    OutsideAlphabet,
    in_groups,
    prepare,
)
from coding.terminal import Style, bar

WORD = b"CAPIVARA"
SEED = 1905


def letter_counts(text: str) -> list[tuple[str, int]]:
    """The letters a to z of a text, capitals included, from the most to the least frequent."""
    folded = text.lower()
    counts = {chr(c): folded.count(chr(c)) for c in range(ord("a"), ord("z") + 1)}
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


class Stage:
    def __init__(self, style: Style) -> None:
        self.style = style
        self.scene = 0

    def title(self, text: str) -> None:
        self.scene += 1
        print(self.style.bold(f"== Scene {self.scene}. {text}"))

    def say(self, *lines: str) -> None:
        for line in lines:
            print(f"   {line}" if line else "")

    def check(self, ok: bool, text: str) -> None:
        if not ok:
            print(self.style.red(f"   FAILED: {text}"))
            raise AssertionError(text)
        print(self.style.green(f"   checked: {text}"))
        print()


def play(sample: bytes, style: Style) -> int:
    stage = Stage(style)
    try:
        huffman_scenes(stage, sample)
        cipher_scenes(stage, sample.decode("utf-8"))
    except AssertionError:
        return 1
    print(style.green("All the checks of the demo passed."))
    return 0


def huffman_scenes(stage: Stage, sample: bytes) -> None:
    style = stage.style

    stage.title("From the letters of a word to a tree")
    stage.say(
        "CAPIVARA has 8 letters: 3 A, and one each of C, I, P, R and V. The two lightest"
    )
    stage.say("nodes are joined until one is left; 0 goes up and 1 goes down.")
    stage.say(*tree_view(build_tree(count_symbols(WORD)), style))
    result = analyse(WORD)
    stage.check(
        result.from_tree[ord("A")] == "11" and result.payload_bits == 20,
        "the most frequent letter has one of the shortest codes, and the word takes 20 bits, not 64",
    )

    stage.title("The code table, and the canonical code with the same lengths")
    stage.say(*code_table(result, style))
    stage.say("", "CAPIVARA = " + " ".join(result.canonical[s] for s in WORD))
    stage.check(
        is_prefix_free(result.canonical.values())
        and is_prefix_free(result.from_tree.values())
        and encoded_bits(result.counts, result.from_tree) == 20,
        "in both tables no code is the beginning of another, so the bits need no separators",
    )

    stage.title("A secret report, compressed and restored")
    blob = compress(sample)
    result = analyse(sample)
    stage.say(*code_table(result, style, 6), "", *size_table(result, style))
    stage.check(
        decompress(blob) == sample
        and result.entropy <= result.average < result.entropy + 1,
        "the file comes back byte by byte, and the average code is within 1 bit of the entropy",
    )

    stage.title("The files that are no fun")
    noise = random.Random(SEED).randbytes(4096)
    cases = [
        ("an empty file", b""),
        ("the letter Z, 4,096 times", b"Z" * 4096),
        ("4,096 random bytes", noise),
    ]
    for name, data in cases:
        stage.say(f"{name:<26} {len(data):>5,} -> {len(compress(data)):>5,} bytes")
    stage.check(
        all(decompress(compress(data)) == data for _, data in cases)
        and len(compress(noise)) > len(noise),
        "all come back; one symbol takes one bit, and noise grows, because it has nothing to save",
    )

    stage.title("A damaged file is refused")
    damaged = bytearray(blob)
    damaged[-20] ^= 0b0001_0000
    refusals = []
    for name, data in (
        ("one bit changed", bytes(damaged)),
        ("the last 10 bytes cut", blob[:-10]),
        ("not a .huf file", sample),
    ):
        try:
            decompress(data)
        except FormatError as error:
            refusals.append(name)
            stage.say(f"{name:<22} {error}")
    stage.check(
        len(refusals) == 3, "the header and the checksum catch the three of them"
    )


def cipher_scenes(stage: Stage, report: str) -> None:
    style = stage.style

    stage.title("The substitution cipher: a key is a shuffled alphabet")
    key = Key.generate(SEED)
    stage.say(
        f"plain   {' '.join(key.alphabet)}",
        f"cipher  {style.green(' '.join(key.letters))}",
    )
    line = "A última pamonha sumiu!"
    stage.say("", line, style.cyan(key.encrypt(line)), key.decrypt(key.encrypt(line)))
    try:
        Key("pamonha")
        message = ""
    except InvalidKey as error:
        message = str(error)
    stage.say("", "The key 'pamonha' is refused:", f"  {message}")
    stage.check(
        key.decrypt(key.encrypt(report)) == report and "repeats a" in message,
        "the whole report comes back, and a key that is not a permutation says what is wrong",
    )

    stage.title("What is outside the alphabet")
    line = "Não há pão às 7h."
    plain = prepare(line, accents="strip")
    wide = Key.generate(SEED, PORTUGUESE)
    rows = [
        ("kept as it is", key.encrypt(line)),
        ("accents stripped", key.encrypt(plain)),
        (
            "only letters, in groups",
            in_groups(key.encrypt(prepare(plain, others="drop"))),
        ),
        ("38-letter alphabet", wide.encrypt(line)),
    ]
    stage.say(f"{'the text':<26}{line}")
    for name, cipher in rows:
        stage.say(f"{name:<26}{style.cyan(cipher)}")
    try:
        prepare(line, others="reject")
        message = ""
    except OutsideAlphabet as error:
        message = str(error)
    stage.say(f"{'refused':<26}{message}")
    stage.check(
        wide.decrypt(rows[3][1]) == line
        and key.decrypt(rows[0][1]) == line
        and key.decrypt(rows[1][1]) == plain
        and "'ã'" in message,
        "an accent that is kept gives its letter away; the 38-letter alphabet hides it",
    )

    stage.title("The cipher changes the letters and keeps their counts")
    plain = prepare(report, accents="strip")
    cipher = key.encrypt(plain)
    top_plain, top_cipher = letter_counts(plain), letter_counts(cipher)
    most = top_plain[0][1]
    for (a, count_a), (b, count_b) in zip(top_plain[:6], top_cipher[:6], strict=True):
        stage.say(
            f"{a} {count_a:>4} {bar(count_a / most):<24}   "
            f"{style.cyan(b)} {count_b:>4} {style.cyan(bar(count_b / most))}"
        )
    before, after = len(compress(plain.encode())), len(compress(cipher.encode()))
    stage.say(
        "", f"compressed: the text {before:,} bytes, its ciphertext {after:,} bytes"
    )
    stage.check(
        [n for _, n in top_plain] == [n for _, n in top_cipher] and before == after,
        "the same counts and the same Huffman size: that is the way in for frequency analysis",
    )
