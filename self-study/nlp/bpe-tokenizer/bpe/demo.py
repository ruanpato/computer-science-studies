"""A scripted session in eight scenes, each followed by a check; it stops with status 1 at the first failure.

It learns from the Bosque treebank when it has been fetched, and from the sample text of the work otherwise.
"""

from itertools import pairwise
from typing import TextIO

from bpe.corpus import FETCH, available, load_sample, load_treebank
from bpe.evaluate import by_size, by_unit
from bpe.pieces import count_pieces, split_pieces
from bpe.render import (
    Style,
    explain_lines,
    show_lines,
    size_table,
    token_line,
    unit_table,
    visible,
)
from bpe.storage import dumps, loads
from bpe.tokenizer import END_OF_TEXT, Tokenizer
from bpe.train import train, train_naive

SENTENCE = "A pata Gertrudes reescreveu a ata da corrida: o pato Quincas não ganhou. 🦆"
HARD = {
    "an empty text": "",
    "accents in one code point": "pão, maçã, açaí, vovó",
    "the same accents as combining marks": "pão, maçã",
    "emoji joined by invisible characters": "👩🏽‍🌾 ❤️",
    "blanks and line ends": "  dois   espaços\t\r\n\n  fim \n",
    "other alphabets": "Ωραία λίμνη, 鴨の池, بطة",
    "control characters": "\x00\x1b[0m\x7f ",
}


def play(out: TextIO, style: Style, sample: bool = False) -> int:
    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str = "") -> None:
        print(f"   {text}" if text else "", file=out)

    def check(ok: bool, text: str) -> bool:
        line = style.green(f"checked: {text}") if ok else style.red(f"FAILED: {text}")
        print(f"   {line}\n", file=out)
        return ok

    if not sample and not available():
        sample = True
        say(
            style.dim(
                f"The corpus is not fetched ({FETCH}); the demo learns from the sample text."
            )
        )
        say()

    title("A text is bytes, cut into pieces")
    text = "O pato comeu 3 pães."
    pieces = split_pieces(text)
    say(f"text:   {text}")
    say(f"pieces: {token_line([p.encode() for p in pieces], style)}")
    say(f"the bytes of 'pães': {' '.join(f'{b:02x}' for b in 'pães'.encode())}")
    if not check(
        "".join(pieces) == text and len("pães".encode()) == 5,
        "the pieces side by side are the text, and 'ã' takes two of the five bytes of 'pães'",
    ):
        return 1

    title("The merges of 'papa pata pato', one at a time")
    lines, small = explain_lines("papa pata pato", 10, style)
    for line in lines:
        say(line)
    if not check(
        [small.tokens[i] for i in range(256, small.size)] == [b"pa", b" pa", b" pat"],
        "three merges: 'pa', then ' pa' before 'pat' because its ids are lower in the tie, then ' pat'",
    ):
        return 1

    title("Two trainings, the same merges")
    counts = count_pieces(load_sample().train)
    say("the sample text, 200 merges: counting every pair again at each step, and")
    say("updating only the counts of the pieces that changed")
    slow, fast = train_naive(counts, 200), train(counts, 200)
    if not check(slow == fast, "pair by pair and count by count, they are equal"):
        return 1

    parts = load_sample() if sample else load_treebank()
    title(f"A vocabulary learned from {parts.name}")
    tokenizer = Tokenizer(train(count_pieces(parts.train), 4096 - 257))
    learned = tokenizer.tokens[256 : 256 + len(tokenizer.merges)]
    say(
        f"{len(parts.train):,} sentences, {len(learned):,} merges, {tokenizer.size:,} ids"
    )
    say(f"the first tokens:   {' '.join(visible(t) for t in learned[:16])}")
    longest = sorted(learned, key=len, reverse=True)[:6]
    say(f"the longest tokens: {' '.join(visible(t) for t in longest)}")
    written = dumps(tokenizer)
    again = loads(written)
    if not check(
        again.merges == tokenizer.merges
        and dumps(again) == written
        and len(set(tokenizer.tokens)) == tokenizer.size,
        f"saved as {len(written.splitlines()):,} lines of text and read back, it is the same; no token is repeated",
    ):
        return 1

    title("A sentence in tokens")
    for line in show_lines(tokenizer, SENTENCE, style):
        say(line)
    ids = tokenizer.encode(SENTENCE)
    if not check(
        tokenizer.decode(ids) == SENTENCE and len(ids) < len(SENTENCE.encode()),
        "the ids give the same sentence back, and there are fewer of them than bytes",
    ):
        return 1

    title("Texts that are hard to give back")
    same = []
    for name, hard in HARD.items():
        ids = tokenizer.encode(hard)
        same.append(tokenizer.decode(ids) == hard)
        say(f"{name:<37}{len(hard):>3} characters {len(ids):>3} ids")
    bird = tokenizer.encode("🦩")
    say(
        f"without its last id, a flamingo becomes {tokenizer.decode(bird[:-1])!a}: half a character"
    )
    if not check(
        all(same) and "�" in tokenizer.decode(bird[:-1]),
        "every text comes back character by character, and only a cut inside one loses it",
    ):
        return 1

    title("Tokens per word on held-out text")
    sizes = [257, 300, 400, 500, 1024, 2048, 4096]
    sizes = [size for size in sizes if size <= tokenizer.size]
    rows = by_size(tokenizer, sizes, parts.test)
    for line in size_table(rows, style):
        say(line)
    say()
    units = by_unit(tokenizer, parts.train, parts.test)
    for line in unit_table(units, style):
        say(line)
    if not check(
        all(a.tokens > b.tokens for a, b in pairwise(rows)) and units[-1].unseen > 0,
        "each larger vocabulary needs fewer tokens; words are the shortest, and some have no id at all",
    ):
        return 1

    title("The end of a text")
    first, second = "O pato nada.", f"O gato escreveu {END_OF_TEXT} no muro."
    ids = [*tokenizer.encode(first), tokenizer.end_of_text, *tokenizer.encode(second)]
    say(f"two documents in one sequence, separated by the id {tokenizer.end_of_text}:")
    say(f"  {tokenizer.decode(ids)!a}")
    if not check(
        ids.count(tokenizer.end_of_text) == 1
        and tokenizer.encode(END_OF_TEXT, special=True) == [tokenizer.end_of_text],
        "the name written by the cat is text; it is the special id only when the program asks for it",
    ):
        return 1

    print(style.green("All the checks of the demo passed."), file=out)
    return 0
