"""A scripted session on the invented text of Vila Marreca: seven scenes, each checked. It needs no file.

It stops with exit status 1 at the first check that fails.
"""

import tempfile
from collections import Counter
from itertools import pairwise
from math import log
from pathlib import Path
from typing import TextIO

import numpy as np

from wordvec import gradient_check, village
from wordvec.evaluation import chance_purity, group_cosines, purity, solve
from wordvec.render import Style, analogy_table, ranking, spark
from wordvec.runs import PLANS, learn, relations_of
from wordvec.training import MODELS, skipgram_examples
from wordvec.vectors import Vectors
from wordvec.vocabulary import NoiseTable, Vocabulary, encode


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out, flush=True)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out, flush=True)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out, flush=True)
        return ok

    plan = PLANS["village"]
    sentences = village.text()
    vocabulary = Vocabulary.build(sentences, plan.min_count)

    title("The gossip of a village of ducks")
    show(
        f"{len(sentences):,} invented sentences. Words keep company by subject, and there is no grammar:",
        "",
        *(" ".join(sentence) for sentence in sentences[:4]),
        "",
        "Nothing in the program says that 'patinho' is a young 'pato'. Only the company does.",
    )
    if not check(
        len(vocabulary) == len({w for s in sentences for w in s}),
        f"the vocabulary has the {len(vocabulary)} words of the text",
    ):
        return 1

    title("Frequent words speak less, and negative words come from a table")
    keep = vocabulary.keep_probabilities(plan.settings.subsample)
    noise = vocabulary.noise_distribution()
    table = NoiseTable(noise)
    share = vocabulary.counts / vocabulary.counts.sum()
    shown = [0, len(vocabulary) // 2, len(vocabulary) - 1]
    show(
        f"{'word':<12}{'count':>7}{'share':>9}{'kept':>8}{'as negative':>13}",
        *(
            f"{vocabulary.words[i]:<12}{vocabulary.counts[i]:>7,}{share[i]:>9.2%}{keep[i]:>8.1%}{noise[i]:>13.2%}"
            for i in shown
        ),
    )
    if not check(
        np.allclose(table.probabilities(), noise),
        "the slots of the table add up to the distribution of the counts raised to 3/4",
    ):
        return 1

    title("From a sentence to examples")
    words = ["o", "pato", "nada", "na", "lagoa"]
    small = encode([words], vocabulary)
    centres, neighbours = skipgram_examples(
        small.ids, small.sentence, 1, np.random.default_rng(0)
    )
    pairs = [
        (vocabulary.words[a], vocabulary.words[b])
        for a, b in zip(centres, neighbours, strict=True)
    ]
    show(
        f"'{' '.join(words)}' with a window of one word gives the pairs (centre, neighbour):",
        "",
        ", ".join(f"({a}, {b})" for a, b in pairs[:4]) + ",",
        ", ".join(f"({a}, {b})" for a, b in pairs[4:]),
    )
    expected = Counter(pairwise(words)) + Counter(pairwise(words[::-1]))
    if not check(
        Counter(pairs) == expected, "each word is paired with both of its neighbours"
    ):
        return 1

    title("The gradients, beside finite differences")
    found = {model: gradient_check.check(model) for model in MODELS}
    show(
        f"{'model':<10}{'matrix':<8}{'largest entry':>14}{'largest difference':>20}",
        *(
            f"{model:<10}{one.matrix:<8}{one.largest:>14.4f}{one.difference:>20.0e}"
            for model, checks in found.items()
            for one in checks
        ),
    )
    if not check(
        all(one.difference < 1e-8 for checks in found.values() for one in checks),
        "no entry differs by more than 0.00000001",
    ):
        return 1

    title("Learning")
    vectors, run = learn(plan, checkpoints=0)
    loss = [value for _, value in run.curve]
    untrained = (plan.settings.negatives + 1) * log(2)
    show(
        f"{run.examples:,} examples in {plan.settings.epochs} epochs, with vectors of {plan.settings.size} numbers.",
        f"loss  {spark(loss[::2])}",
        f"It starts near 6 ln 2 = {untrained:.2f}, the loss of vectors that know nothing, and ends at {loss[-1]:.2f}.",
    )
    if not check(loss[-1] < 0.6 * untrained, "the loss fell by more than 40%"):
        return 1

    title("Words of the same subject, and an analogy")
    same, different = group_cosines(vectors, village.GROUPS)
    answers = vectors.analogy("gato", "gatinho", "pato", 3)
    show(
        "closest to 'sanfona':",
        *ranking(vectors.neighbours("sanfona", 4), style),
        "",
        f"mean cosine inside a group {same:.2f}, across groups {different:.2f}",
        f"nearest word in the same group: {purity(vectors, village.GROUPS):.0%}, "
        f"by chance {chance_purity(village.GROUPS):.0%}",
        "",
        "gato is to gatinho as pato is to:",
        *ranking(answers, style),
        "",
        *analogy_table(solve(vectors, relations_of("village")), style),
        "",
        "The baseline answers with the word closest to 'pato', and does not look at the cats.",
    )
    if not check(
        answers[0][0] == "patinho" and same > different + 0.3,
        "the groups are apart, and the duckling was found",
    ):
        return 1

    title("CBOW, and the file of vectors")
    cbow, _ = learn(plan.of("cbow"), checkpoints=0)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "village.txt"
        cbow.save(path)
        lines = path.read_text(encoding="utf-8").splitlines()
        back = Vectors.load(path)
    show(
        "The same text with the neighbours predicting the centre, saved in the text format of word2vec:",
        "",
        *(line[:60] + ("..." if len(line) > 60 else "") for line in lines[:3]),
    )
    score = solve(cbow, relations_of("village"))[0]
    if not check(
        back.words == cbow.words
        and np.array_equal(back.matrix, cbow.matrix)
        and score.solved == score.asked,
        f"every number came back exactly, and CBOW solves {score.solved} of {score.asked} analogies",
    ):
        return 1

    print(style.bold(f"{scene} scenes, all checked."), file=out)
    return 0
