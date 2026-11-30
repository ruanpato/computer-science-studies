"""A scripted session: seven scenes, each checked. It stops with exit status 1 at the first check that fails."""

from fractions import Fraction
from typing import TextIO

import numpy as np

from classifiers.data import load
from classifiers.experiments import calibrate, compare, inputs, make, split
from classifiers.gradient_check import check_binary, check_softmax
from classifiers.metrics import class_scores, confusion_matrix, rank_auc, roc_auc


def play(out: TextIO, style) -> int:
    from classifiers.cli import (
        calibration_lines,
        comparison_table,
        matrix_lines,
        report_lines,
    )

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str) -> None:
        print(f"   {text}", file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return ok

    title("The gradient of the loss, checked by finite differences")
    say(
        "Before trusting gradient descent, compare the gradient of J with central differences"
    )
    say(
        "(J(w + h e_j) - J(w - h e_j)) / 2h at a random point, for the sigmoid and for the softmax."
    )
    binary_error = check_binary(seed=1)
    softmax_error = check_softmax(seed=1)
    say(
        f"largest relative error: sigmoid {binary_error:.1e}, softmax {softmax_error:.1e}"
    )
    print(file=out)
    if not check(
        binary_error < 1e-6 and softmax_error < 1e-6,
        "both gradients agree with the finite differences to better than 1e-6",
    ):
        return 1

    title("The Leaven & Forget bakery: will the sourdough rise?")
    say(
        "240 invented loaves, by hours of proofing and kitchen temperature. Logistic regression and the"
    )
    say("Gaussian Naive Bayes, each set beside scikit-learn's on the same split.")
    print(file=out)
    bakery = load("sourdough")
    show(comparison_table(bakery, 2026, 1.0, 1.0, style))
    rows = compare(bakery, 2026)
    if not check(
        all(
            row.max_probability_gap < 1e-5
            and row.ours.accuracy == row.reference.accuracy
            for row in rows
        ),
        "the probabilities differ from scikit-learn's by less than 1e-5 and the accuracies are equal",
    ):
        return 1

    title("Precision, recall and F1 by hand: the bakery's smoke alarm")
    say(
        "Ten mornings; 1 means smoke. The alarm rang on mornings 2, 3, 5, 8 and 9; there was smoke on"
    )
    say(
        "2, 3, 4 and 9. So TP = 3, FP = 2, FN = 1: precision 3/5, recall 3/4, F1 = 2 * 3 / (5 + 4) = 2/3."
    )
    print(file=out)
    truth = np.array([0, 1, 1, 1, 0, 0, 0, 0, 1, 0])
    alarm = np.array([0, 1, 1, 0, 1, 0, 0, 1, 1, 0])
    matrix, labels = confusion_matrix(truth, alarm)
    show(matrix_lines(matrix, ["no smoke", "smoke"], style))
    scores = class_scores(matrix, labels)
    loudness = np.array([0.1, 0.9, 0.8, 0.3, 0.7, 0.2, 0.1, 0.6, 0.95, 0.3])
    if not check(
        np.isclose(scores.precision[1], float(Fraction(3, 5)))
        and np.isclose(scores.recall[1], float(Fraction(3, 4)))
        and np.isclose(scores.f1[1], float(Fraction(2, 3)))
        and np.isclose(roc_auc(truth, loudness), rank_auc(truth, loudness)),
        "precision 3/5, recall 3/4, F1 2/3; the ROC area of the loudness equals P(smoke louder than no smoke)",
    ):
        return 1

    title("Dona Quiteria's fruit stall: three classes with the softmax")
    say(
        "300 invented fruits by weight and fizz. The softmax gives one weight vector per fruit."
    )
    print(file=out)
    stall = load("fruit-stall")
    show(report_lines(stall, "logistic", 2026, 1.0, 1.0, style))
    parts = split(stall, 2026)
    X_train, y_train = inputs("logistic", stall, parts, "train")
    X_test, _ = inputs("logistic", stall, parts, "test")
    proba = make("logistic").fit(X_train, y_train).predict_proba(X_test)
    if not check(
        np.allclose(proba.sum(axis=1), 1.0) and (proba > 0).all(),
        "each row of probabilities is positive and adds up to 1",
    ):
        return 1

    title("The Vila Sossego post office sorts letters by their words")
    say(
        "180 invented letters as counts of nine words: a lost cat, the pie contest or a noise complaint."
    )
    say(
        "The multinomial Naive Bayes with Laplace smoothing; the words that point most to each topic:"
    )
    print(file=out)
    mail = load("village-mail")
    model = make("multinomial-nb").fit(mail.X, mail.y)
    top = model.most_informative_features(mail.feature_names, top=3)
    show(
        [
            f"{mail.label(code):<16}"
            + ", ".join(f"{word} ({margin:+.2f})" for word, margin in words)
            for code, words in top.items()
        ]
    )
    expected = [
        {"cat", "whiskers", "reward"},
        {"pie", "crust", "prize"},
        {"drums", "midnight", "rooster"},
    ]
    if not check(
        all({word for word, _ in top[code]} == expected[code] for code in range(3)),
        "each topic is told by its own three words",
    ):
        return 1

    title(
        "Breast Cancer Wisconsin: 30 measurements of cell nuclei, malignant or benign"
    )
    say(
        "A public dataset that comes with scikit-learn. The same comparison, on real measurements."
    )
    print(file=out)
    cancer = load("breast-cancer")
    show(comparison_table(cancer, 2026, 1.0, 1.0, style))
    rows = compare(cancer, 2026)
    if not check(
        all(
            row.max_probability_gap < 1e-4
            and row.ours.accuracy == row.reference.accuracy
            for row in rows
        ),
        "the probabilities differ from scikit-learn's by less than 1e-4 and the accuracies are equal",
    ):
        return 1

    title("Are the probabilities honest? Calibration on held-out data")
    say(
        "The Gaussian Naive Bayes multiplies 30 correlated likelihoods as if they were independent, so"
    )
    say(
        "it is too sure of itself. Platt scaling and isotonic regression, fitted on a calibration part:"
    )
    print(file=out)
    lines = calibration_lines(cancer, 2026, 5, style)
    show(lines[: lines.index("") + 2])
    rows = calibrate(cancer, 2026, 5)
    brier = {(row.model, row.method): row.brier for row in rows}
    if not check(
        brier[("gaussian-nb", "platt")] < brier[("gaussian-nb", "none")]
        and brier[("gaussian-nb", "isotonic")] < brier[("gaussian-nb", "none")],
        "both methods lower the Brier score of the Gaussian Naive Bayes on the test part",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
