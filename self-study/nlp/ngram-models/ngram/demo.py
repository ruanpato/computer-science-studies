"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

It reads the Bosque corpus when it has been fetched, and the sample text of the work otherwise.
"""

from fractions import Fraction
from itertools import pairwise
from typing import TextIO

import numpy as np

from ngram.counts import NgramCounts, Vocabulary, windows
from ngram.evaluate import compare, perplexity, split
from ngram.generate import detokenize, generate, suggest
from ngram.models import MLE, AddK, KneserNey, Laplace
from ngram.text import letters, read_sentences, tokenize

TOY = [["o", "gato", "come"], ["o", "pato", "come"], ["o", "gato", "dorme"]]


def play(out: TextIO, style, sample: bool = False) -> int:
    from ngram.cli import CORPUS, FETCH, SAMPLE, split_report, table

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str = "") -> None:
        print(f"   {text}" if text else "", file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return ok

    use_corpus = not sample and CORPUS.is_file()
    path = CORPUS if use_corpus else SAMPLE
    name = (
        f"the corpus {path.name}" if use_corpus else "the sample text of Vila Marreca"
    )
    if not sample and not use_corpus:
        say(
            style.dim(
                f"The corpus is not fetched ({FETCH}); the demo reads the sample text."
            )
        )
        say()

    title("Tokens and sentence markers")
    line = "O pato Quincas come 2,5 pães de milho, e a pata Gertrudes diz-lhe: chega!"
    tokens = tokenize(line)
    say(f"text:   {line}")
    say(f"tokens: {' '.join(tokens)}")
    grams = list(windows(tokens[:4], 3, 3))
    say("the trigrams of 'o pato quincas come', padded with two <s> and one </s>:")
    say("  " + "   ".join(" ".join(g) for g in grams))
    if not check(
        "diz-lhe" in tokens
        and "2,5" in tokens
        and len(grams) == 5
        and grams[0][:2] == ("<s>", "<s>"),
        "the clitic and the decimal stay whole, and a 4-word sentence gives 4 + 1 trigrams",
    ):
        return 1

    title("A corpus of three sentences, computed by hand")
    say(
        "Corpus: 'o gato come', 'o pato come', 'o gato dorme'. Bigrams, d = 1/2 for Kneser-Ney."
    )
    vocab = Vocabulary.from_sentences(TOY, open_vocabulary=False)
    counts = NgramCounts(TOY, 2, vocab)
    laplace, kn = Laplace(counts), KneserNey(counts, 0.5)
    say(f"a closed vocabulary of |V| = {len(vocab)} targets: {' '.join(vocab.targets)}")
    for word, history in (("pato", ["o"]), ("dorme", ["pato"]), ("</s>", ["dorme"])):
        say(
            f"P({word} | {history[0]}):  MLE {MLE(counts).prob(word, history):.4f}"
            f"   Laplace {laplace.prob(word, history):.4f}   KN {kn.prob(word, history):.4f}"
        )
    if not check(
        abs(laplace.prob("pato", ["o"]) - float(Fraction(2, 9))) < 1e-12
        and abs(kn.prob("pato", ["o"]) - float(Fraction(5, 24))) < 1e-12,
        "P(pato | o) is (1 + 1) / (3 + 6) = 2/9 with Laplace and 1/6 + 1/24 = 5/24 with Kneser-Ney",
    ):
        return 1

    title(f"Reading {name}")
    sentences = read_sentences(path)
    data = split(sentences, 73)
    train_vocab = Vocabulary.from_sentences(data.train, 2)
    say("\n   ".join(split_report(name, data, train_vocab)))
    say()
    bigrams = NgramCounts(data.train, 2, train_vocab).ngrams[2]
    say(
        "the five most frequent bigrams: "
        + "   ".join(" ".join(g) for g, _ in bigrams.most_common(5))
    )
    if not check(
        len(data.train) + len(data.validation) + len(data.test) == len(sentences)
        and split(sentences, 73).test == data.test,
        "the three parts hold every sentence once, and the same seed cuts them the same way",
    ):
        return 1

    title("Every distribution sums to one")
    counts3 = NgramCounts(data.train, 3, train_vocab)
    models = [
        Laplace(counts3),
        AddK(counts3, 0.01),
        KneserNey(counts3),
        KneserNey(counts3, backoff=True),
    ]
    histories = [s[:i] for s in data.validation[:20] for i in range(len(s) + 1)]
    worst_sum, smallest = 0.0, 1.0
    for model in models:
        for history in histories:
            p = model.distribution(history)
            worst_sum = max(worst_sum, abs(p.sum() - 1.0))
            smallest = min(smallest, float(p.min()))
    say(
        f"{len(models)} trigram models x {len(histories)} contexts of the validation part"
    )
    say(f"largest |sum - 1| = {worst_sum:.2e}, smallest probability = {smallest:.2e}")
    if not check(
        worst_sum < 1e-9 and smallest > 0.0,
        "the probabilities of every context sum to 1, and no word gets probability 0",
    ):
        return 1

    title("Perplexity on held-out text")
    _, rows = compare(data, (1, 2, 3), 2)
    for row in table(rows, style):
        say(row)
    say()
    smoothed = [row for row in rows if row.method != "MLE"]
    best3 = min((row for row in rows if row.order == 3), key=lambda row: row.test)
    say(f"best trigram model on the test part: {best3.method} ({best3.parameter})")
    if not check(
        all(np.isfinite(row.test) for row in smoothed)
        and all(
            not np.isfinite(row.test)
            for row in rows
            if row.method == "MLE" and row.order > 1
        ),
        "every smoothed model has a finite perplexity, and MLE meets an unseen bigram and gets infinity",
    ):
        return 1

    title("Generating text with a seed")
    model = KneserNey(counts3, 0.75)
    first = generate(model, seed=2026, count=3, max_words=25)
    for words in first:
        say(detokenize(words))
    say()
    for history in (["o"], ["não"]):
        pairs = suggest(model, history, 4)
        say(
            f"after '{' '.join(history)}': "
            + "   ".join(f"{w} {p:.3f}" for w, p in pairs)
        )
    if not check(
        generate(model, seed=2026, count=3, max_words=25) == first,
        "the same seed draws the same sentences",
    ):
        return 1

    title("Letters instead of words")
    letter_train = [letters(s) for s in data.train]
    letter_test = [letters(s) for s in data.test]
    letter_vocab = Vocabulary.from_sentences(letter_train, 1)
    letter_counts = NgramCounts(letter_train, 2, letter_vocab)
    pairs = letter_counts.ngrams[2].most_common(8)
    say(
        "the most frequent letter bigrams (_ is the space): "
        + "  ".join("".join(g) for g, _ in pairs)
    )
    scores = [
        perplexity(KneserNey(NgramCounts(letter_train, n, letter_vocab)), letter_test)
        for n in (1, 2, 3, 4)
    ]
    say(
        "perplexity per letter, orders 1 to 4: "
        + "   ".join(f"{s:.2f}" for s in scores)
    )
    if not check(
        all(a > b for a, b in pairwise(scores)),
        "each longer letter context predicts the held-out letters better",
    ):
        return 1

    print(style.green("All the checks of the demo passed."), file=out)
    return 0
