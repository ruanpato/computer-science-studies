"""A scripted session on the sample text: six scenes, each checked. It does not need the corpus.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import numpy as np

from postag.data import load_sample
from postag.evaluate import contenders, evaluate
from postag.render import Style, accuracy_table, tagged_line, tagged_table
from postag.tagger import HmmTagger, MostFrequentTag, Settings
from postag.text import Splitter


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out)
        return ok

    parts = load_sample()
    train, test = parts.train.sentences, parts.test.sentences
    settings = Settings()
    bigram = HmmTagger(train, Settings(order=2))
    trigram = HmmTagger(train, settings)
    baseline = MostFrequentTag(train)

    title("A village of ducks, word by word")
    show(
        "The training text has 45 invented sentences about Vila Marreca. Each word has its tag:",
        "",
        *(tagged_line(*zip(*train[i], strict=True), style) for i in (0, 3, 10, 11)),
        "",
        "'nada' is a verb (swims) or a pronoun (nothing), and 'canto' a noun (song) or a verb (I sing).",
    )
    seen = {tag for sentence in train for word, tag in sentence if word == "nada"}
    if not check(seen == {"VERB", "PRON"}, "the training text has both tags of 'nada'"):
        return 1

    title("Which tag follows which")
    size = len(bigram.tags)
    contexts = [("<start>", size)] + [
        (tag, bigram.tags.index(tag)) for tag in ("DET", "NOUN", "VERB", "ADV")
    ]
    outcomes = [*bigram.tags, "<end>"]
    rows = []
    for name, context in contexts:
        row = bigram.bigram[context]
        top = np.argsort(-row)[:4]
        rows.append(
            f"after {name:<8}"
            + "   ".join(f"{outcomes[i]:>5} {row[i]:.3f}" for i in top)
        )
    show("The four likeliest tags after some others, smoothed:", "", *rows)
    if not check(
        np.allclose(bigram.bigram.sum(axis=1), 1)
        and np.allclose(trigram.trigram.sum(axis=2), 1),
        "every row adds up to 1, for one and for two tags of context",
    ):
        return 1

    title("Words that nobody has seen")
    new = ["inauguração", "Anacleto", "dançando", "75"]
    lines = []
    for word in new:
        guess = trigram.lexicon.guess(word, 3)
        top = np.argsort(-guess)[:3]
        lines.append(
            f"{word:<13}"
            + "   ".join(f"{trigram.tags[i]:>5} {guess[i]:.3f}" for i in top)
        )
    show(
        "Their ending, their capital letter and their digits still say something:",
        "",
        *lines,
    )
    best = [trigram.tags[int(trigram.lexicon.guess(w, 3).argmax())] for w in new]
    if not check(
        best == ["NOUN", "PROPN", "VERB", "NUM"],
        "noun, proper noun, verb and number come first",
    ):
        return 1

    title("O pato não nada nada (the duck does not swim at all)")
    words = ["O", "pato", "não", "nada", "nada", "."]
    plain, best_tags = baseline.tag(words), trigram.tag(words, confidence=True)
    show(
        f"{'most frequent tag':<19}{tagged_line(words, plain.tags, style)}",
        f"{'trigram HMM':<19}{tagged_line(words, best_tags.tags, style)}",
        "",
        *tagged_table(words, best_tags, [True] * len(words), style),
    )
    better = trigram.log_score(words, best_tags.tags) > trigram.log_score(
        words, plain.tags
    )
    if not check(
        best_tags.tags[3:5] == ["VERB", "PRON"]
        and len(set(plain.tags[3:5])) == 1
        and better,
        "the baseline gives both the same tag; the model gives verb, then pronoun, with a higher score",
    ):
        return 1

    title("Viterbi against every possible sequence")
    short = ["Eu", "canto", "o", "canto"]
    import hmm.brute_force

    scores = bigram.scores(short)
    every = hmm.brute_force.enumerate_paths(
        bigram.initial, bigram.transition, scores, bigram.final
    )
    found = bigram.tag(short, confidence=True)
    show(
        f"{tagged_line(short, found.tags, style)}",
        "",
        f"{len(bigram.tags)} tags and {len(short)} words make {every.paths:,} sequences, all scored one by one.",
    )
    expected = [bigram.tags[i] for i in every.best_path]
    index = [bigram.tags.index(tag) for tag in found.tags]
    ok = found.tags == expected and np.allclose(
        found.confidence, every.gamma[range(len(short)), index]
    )
    if not check(ok, "the best sequence and the probability of each tag are the same"):
        return 1

    title("Twelve sentences kept apart")
    rows = [(name, evaluate(make(train), test)) for name, make in contenders(settings)]
    typed = "Na janela da padaria, o gato reclama."
    split = Splitter(parts.train).words(typed)
    show(
        "The share of words with the right tag, and of sentences with no mistake:",
        "",
        *accuracy_table(rows, style),
        "",
        "A typed sentence is split as in the training text, na = em + a and da = de + a:",
        "",
        tagged_line(split, trigram.tag(split).tags, style),
    )
    if not check(
        rows[-1][1].accuracy > rows[0][1].accuracy
        and split[:5] == ["Em", "a", "janela", "de", "a"],
        "the trigram model is right more often than the most frequent tag",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
