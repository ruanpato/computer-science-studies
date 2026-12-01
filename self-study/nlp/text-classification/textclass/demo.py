"""A scripted session in eight scenes, each followed by a check; it stops with status 1 at the first failure.

It reads only the sample reviews of the work, so it runs the same way with or without the dataset.
"""

import math
from typing import TextIO

import numpy as np

from textclass.data import load
from textclass.errors import CAUSES, analyse, group_counts
from textclass.evaluate import (
    baseline_holdout,
    compare_implementations,
    evaluation_table,
    run_holdout,
    texts_and_labels,
)
from textclass.explain import explain, top_features
from textclass.features import BagOfWords, Tfidf
from textclass.models import Settings
from textclass.text import Analyzer, tokenize

SEED, FOLDS = 74, 5
POSITIVE_WORDS = {
    "adorei",
    "excelente",
    "perfeito",
    "ótima",
    "ótimo",
    "recomendo",
    "lindo",
}
NEGATIVE_WORDS = {"ruim", "péssimo", "horrível", "decepção", "sujo", "frio", "nojento"}


def play(out: TextIO, style) -> int:
    from textclass.cli import (
        agreement_lines,
        evaluation_lines,
        explanation_lines,
        summary,
    )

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

    title("Tokens, bigrams and the mark of negation")
    line = "Não é ruim, mas o café da Dona Marreca é ótimo!"
    plain, marked = tokenize(line), tokenize(line, negation=True)
    say(f"text:     {line}")
    say(f"tokens:   {' '.join(plain)}")
    say(f"negation: {' '.join(marked)}")
    say(f"bigrams:  {' | '.join(Analyzer(2, 2)(line)[:5])} | ...")
    if not check(
        "not_ruim" in marked and "ótimo" in marked and marked[-1] == "!",
        "'ruim' after 'não' becomes not_ruim, the comma ends the scope, and '!' stays a token",
    ):
        return 1

    title("A bag of words and TF-IDF computed by hand")
    texts = ["pão bom", "pão ruim", "café bom bom"]
    say(f"three texts: {texts}; unigrams only")
    bag = BagOfWords(Analyzer(1, 1)).fit(texts)
    counts = bag.transform(texts).toarray()
    say(f"vocabulary: {' '.join(bag.feature_names())}")
    for text, row in zip(texts, counts, strict=True):
        say(f"  {text:<14}{' '.join(f'{int(v)}' for v in row)}")
    tfidf = Tfidf(BagOfWords(Analyzer(1, 1))).fit(texts)
    say(
        "idf = ln((1 + 3) / (1 + df)) + 1: "
        + "   ".join(
            f"{t} {v:.4f}"
            for t, v in zip(tfidf.feature_names(), tfidf.idf_, strict=True)
        )
    )
    row = tfidf.transform(["pão ruim"]).toarray()[0]
    a, b = math.log(4 / 3) + 1, math.log(2) + 1
    by_hand = (a / math.hypot(a, b), b / math.hypot(a, b))
    say(
        f"'pão ruim' -> pão {row[2]:.4f}, ruim {row[3]:.4f}; by hand {by_hand[0]:.4f}, {by_hand[1]:.4f}"
    )
    if not check(
        counts[2].tolist() == [2, 1, 0, 0]
        and abs(row[2] - by_hand[0]) < 1e-12
        and abs(row[3] - by_hand[1]) < 1e-12,
        "'café bom bom' counts bom twice, and the TF-IDF row is (idf pão, idf ruim) divided by its length",
    ):
        return 1

    title("The sample reviews and the majority baseline")
    name, documents = load(sample=True)
    for text in summary(name, documents):
        say(text)
    baseline = baseline_holdout(documents, SEED)
    say(
        f"always guessing the larger class of the training part: accuracy {baseline.accuracy:.2f}"
    )
    if not check(
        abs(baseline.accuracy - 0.5) < 1e-12,
        "the classes are balanced, so the baseline gets half of the held-out texts right",
    ):
        return 1

    title("Both models on counts and on TF-IDF, held out and cross-validated")
    rows = evaluation_table(documents, Settings(), SEED, FOLDS)
    for text in evaluation_lines(rows, FOLDS, style):
        say(text)
    say()
    floor = rows[0].cv_accuracy[0]
    if not check(
        all(row.cv_accuracy[0] > floor + 0.2 for row in rows[1:]),
        "every model beats the baseline by more than 20 points in the 5-fold mean",
    ):
        return 1

    title("The same features in scikit-learn")
    agreement = compare_implementations(documents, Settings(), SEED)
    for text in agreement_lines(agreement, style):
        say(text)
    say()
    if not check(
        all(
            r.same_predictions == 1.0 and r.largest_probability_gap < 1e-4
            for r in agreement
        ),
        "the models of this repository give the labels of scikit-learn, and probabilities within 1e-4",
    ):
        return 1

    title("The terms that weigh most")
    held = run_holdout(documents, Settings(), SEED)
    top = top_features(held.classifier, 8)
    for label, pairs in top.items():
        say(f"toward {label}: " + ", ".join(term for term, _ in pairs))
    found_positive = POSITIVE_WORDS & {t for t, _ in top["positive"]}
    found_negative = NEGATIVE_WORDS & {t for t, _ in top["negative"]}
    if not check(
        len(found_positive) >= 3 and len(found_negative) >= 3,
        "words of praise lead toward positive and words of complaint toward negative",
    ):
        return 1

    title("Why one text got its label")
    text = "O café é ótimo, mas o pão estava frio."
    why = explain(held.classifier, text)
    say(f"> {text}")
    for line in explanation_lines(why, held.classifier.classes_, style, 6):
        say(line)
    score = held.classifier.model_.decision_function(held.classifier.transform([text]))[
        0
    ]
    if not check(
        abs(why.bias + sum(c for _, c in why.contributions) - score) < 1e-9,
        "the contributions of the terms and the bias add up to the score of the model",
    ):
        return 1

    title("The mistakes, grouped by cause")
    tested = [documents[i] for i in held.test]
    texts, labels = texts_and_labels(tested)
    mistakes = analyse(held.classifier, texts, labels)
    groups = group_counts(mistakes)
    say(", ".join(f"{cause} {groups[cause]}" for cause in CAUSES))
    for mistake in mistakes[:3]:
        say(f"  true {mistake.true}, {mistake.cause}: {mistake.explanation.text}")
    wrong = int(np.sum(held.predicted != labels))
    if not check(
        sum(groups.values()) == wrong == len(mistakes),
        f"each of the {wrong} misclassified held-out texts falls in exactly one group",
    ):
        return 1

    print(style.green("All the checks of the demo passed."), file=out)
    return 0
