"""A scripted session: seven scenes, each checked. It stops with exit status 1 at the first check that fails."""

from typing import TextIO

import numpy as np

from validation import case_study, curves, leakage, tradeoff
from validation.cli import (
    Style,
    comparison_lines,
    curve_lines,
    fold_lines,
    leakage_lines,
    study_lines,
    tradeoff_lines,
)
from validation.data import ROOSTER_NOISE, rooster_truth
from validation.folds import StratifiedKFold, is_partition
from validation.models import Polynomial
from validation.reference import compare


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, *story: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        for line in story:
            print(f"   {line}", file=out)
        print(file=out)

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
        return bool(ok)

    title(
        "Folds dealt like cards",
        "23 loaves came out of the oven, the first 6 of them burnt (class 1). Cut in their order, plain folds",
        "put almost all the burnt ones in one fold. The stratified folds deal each class to the folds in turn.",
    )
    loaves = np.repeat([1, 0], [6, 17])
    show(fold_lines(loaves, 5, None, style))
    show(fold_lines(loaves, 5, 1, style))
    splits = list(StratifiedKFold(5, 1).split(loaves, loaves))
    burnt = [int(loaves[validation].sum()) for _, validation in splits]
    if not check(
        is_partition(splits, 23) and max(burnt) - min(burnt) <= 1,
        "the stratified folds share no loaf, cover all 23, and differ by at most one burnt loaf",
    ):
        return 1

    title(
        "The same numbers as scikit-learn",
        "The splits, the scores of each fold, the curves and a nested search, on the same data.",
    )
    show(comparison_lines(style))
    if not check(
        all(row.gap < 1e-6 for row in compare()),
        "every number agrees with scikit-learn's to better than 1e-6",
    ):
        return 1

    title(
        "Maestro Percival and the two ways to be wrong",
        "How loud does the rooster of Vila Sossego crow, from 4:00 to 8:00? The meter is cheap: 3 dB of noise.",
        "Imagine 500 mornings with the same times and other noise, and fit a polynomial to each. A low degree",
        "is wrong in the same way every morning (bias); a high degree is wrong in a new way (variance).",
    )
    show(tradeoff_lines(range(13), 0.0, 25, ROOSTER_NOISE, 500, 0, style))
    x = np.linspace(-1.0, 1.0, 25)
    f = rooster_truth(x)
    agree = []
    for degree in range(13):
        parts = tradeoff.simulate(lambda d=degree: Polynomial(d), x, f, ROOSTER_NOISE)
        agree.append(abs(parts.total - parts.error) < 4 * parts.error_se)
        agree.append(
            np.isclose(
                tradeoff.exact(lambda d=degree: Polynomial(d), x, f, ROOSTER_NOISE)[1],
                ROOSTER_NOISE**2 * (degree + 1) / 25,
            )
        )
    if not check(
        all(agree),
        "bias squared + variance + noise is the measured error, and the variance is sigma^2 (degree + 1) / n",
    ):
        return 1

    title(
        "Would more crows help? Two learning curves",
        "A straight line: the two scores meet early, far above the noise of 9 dB^2. More crows will not help.",
        "Degree 9: the training error is too good to be true and the gap closes as crows arrive. They help.",
    )
    line = curves.learning("rooster", 1, 2026)
    wiggly = curves.learning("rooster", 9, 2026)
    show(curve_lines(line, style))
    show(curve_lines(wiggly, style))

    def gap(shown: curves.Shown, i: int) -> float:
        return float((shown.curve.validation[i] - shown.curve.train[i]).mean())

    if not check(
        line.curve.validation[-1].mean() > 4 * ROOSTER_NOISE**2
        and gap(wiggly, -1) < gap(wiggly, 0) / 10
        and wiggly.curve.validation[-1].mean() < 1.5 * ROOSTER_NOISE**2,
        "the line stays above 36 dB^2; degree 9 ends below 13.5 with a gap ten times smaller",
    ):
        return 1

    title(
        "Which degree? A validation curve beside the truth",
        "40 crows and 5 folds choose a degree. The last column is the risk on new crows, which only an",
        "invented rooster can tell.",
    )
    degrees = curves.validation("rooster", 2026)
    show(curve_lines(degrees, style))
    means = degrees.curve.validation.mean(axis=1)
    chosen = degrees.metric.best(means)
    if not check(
        degrees.truth[chosen] < 1.1 * degrees.truth.min()
        and np.argmin(degrees.curve.train.mean(axis=1)) == len(means) - 1,
        f"degree {degrees.curve.values[chosen]} is within 10% of the best risk; the training error would pick 12",
    ):
        return 1

    title(
        "Madame Zuleika predicts the pie contest",
        "She writes down 2000 omens for each of 60 bakers. A coin gives the ribbons, so nobody can do better",
        "than half. Her method: keep the 20 omens that match the ribbons best, then cross-validate.",
    )
    show(leakage_lines(20, 13, style))
    leak = leakage.selection_leak()
    if not check(
        leak.outside.mean() > 0.8
        and abs(leak.inside.mean() - 0.5) < 0.05
        and abs(leak.new.mean() - 0.5) < 0.05,
        "above 80% with the omens chosen outside the folds, a coin flip with the pipeline and on new bakers",
    ):
        return 1

    title(
        "A complete case study: Breast Cancer Wisconsin (Diagnostic)",
        "427 samples to study and 142 that nobody looks at until the end.",
    )
    study = case_study.run()
    show(study_lines(study, style))
    final = study.measurements[-1]
    if not check(
        len(np.intersect1d(study.development, study.held_out)) == 0
        and final.accuracy_interval.lower
        > study.measurements[0].accuracy_interval.upper
        and final.accuracy_interval.contains(study.procedure.outer.mean()),
        "the chosen model beats the majority class beyond both intervals, and its own holds the nested estimate",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
