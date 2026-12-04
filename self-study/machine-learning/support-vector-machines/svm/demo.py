"""A scripted session: eight scenes, each checked. It stops with exit status 1 at the first check that fails."""

from itertools import pairwise
from typing import TextIO

import numpy as np

from svm import experiments, reference
from svm.cli import (
    Style,
    by_hand,
    comparison_lines,
    hand_lines,
    kernel_lines,
    knob_lines,
    problem_lines,
    race_lines,
)
from svm.data import load
from svm.draw import LEGEND, paint, picture
from svm.linear import LinearSVM
from svm.machine import KernelSVM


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
        for line in "\n".join(lines).splitlines():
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

    def drawing(model, data, support) -> list[str]:
        return [
            *paint(picture(model.decision_function, data.X, data.y, support), style),
            LEGEND,
        ]

    title(
        "The widest road, by hand",
        "The geese of Dona Zulmira eat the tomatoes of Seu Anselmo. The council of Vila Sossego wants a road between",
        "them, as wide as possible. Six stakes mark three geese and three plants. Which ones decide where it goes?",
    )
    stakes = by_hand("six-stakes")
    show(hand_lines("six-stakes", style))
    if not check(
        np.allclose(np.sort(np.abs(stakes.beta_)), [1 / 8, 1 / 8, 1 / 4])
        and abs(stakes.half_width_ - np.sqrt(2)) < 1e-9,
        "three stakes with alpha 1/8, 1/8 and 1/4 hold the road, and it is 2 sqrt(2) wide",
    ):
        return 1

    title(
        "A calm day",
        "The same question for sixty of them. Three support vectors hold the road. The other 57 could go home, and the",
        "road would stay where it is: here it is measured again without them.",
    )
    village = load("village")
    all_of_them = KernelSVM(1.0, "linear").fit(village.X, village.y)
    held = all_of_them.support_
    alone = KernelSVM(1.0, "linear").fit(village.X[held], village.y[held])
    show(drawing(all_of_them, village, held))
    if not check(
        len(held) == 3 and abs(alone.half_width_ - all_of_them.half_width_) < 1e-3,
        f"{2 * all_of_them.half_width_:.3f} m wide with sixty samples, and {2 * alone.half_width_:.3f} m with three",
    ):
        return 1

    title(
        "After a windy night",
        "Geese among tomatoes: no road separates them. Now each one on the road, or across it, costs C times how far in",
        "it is. The machine is trained by subgradient descent, and the dual says how far from the best it stopped.",
    )
    windy = load("windy")
    descent = LinearSVM(1.0).fit(windy.X, windy.y)
    margins = (2 * windy.y - 1) * descent.decision_function(windy.X)
    show(drawing(descent, windy, np.flatnonzero(margins <= 1.01)))
    if not check(
        descent.converged_ and descent.gap_ <= 1e-3 * descent.primal_,
        f"{len(descent.history_):,} steps, and no line has a value more than 0.1% below this one's",
    ):
        return 1

    title(
        "Two ways to the same line",
        "The descent walks on the line itself. Sequential minimal optimisation moves the multipliers of the samples, two",
        "at a time. Both close the gap between the primal and the dual.",
    )
    data = experiments.parts(windy)
    race = experiments.race(data, 1.0)
    show(race_lines(windy, 1.0, 2026, style))
    gaps = [gap for _, gap in race.stages]
    if not check(
        gaps[-1] < 1e-2 and race.gain_steps < race.slope_steps,
        "the gap of the descent falls below 1%, and choosing a pair by its gain saves steps over its slope",
    ):
        return 1

    title(
        "What C and gamma do",
        "C is the price of a sample on the road. gamma says how far each support vector is heard.",
    )
    show(knob_lines(load("ditches"), 2026, style))
    widths = [row.half_width for row in experiments.knob_table(data, kernel="linear")]
    cells = experiments.grid(experiments.parts(load("ditches")))
    scores = np.array([[row.new for row in line] for line in cells])
    if not check(
        all(a > b for a, b in pairwise(widths[:5]))
        and scores.max() > 0.96
        and scores[-1].max() < 0.8,
        "the road narrows as C grows; the best pair is right on 96% of the new samples, and gamma = 10 on less than 80%",
    ):
        return 1

    title(
        "The pond",
        "The geese sit in a round pond and the tomatoes grow around it. No straight line helps, so a linear machine",
        "gives everybody the same answer. With a kernel the same algorithm bends the road.",
    )
    pond = load("pond")
    show(kernel_lines(pond, 1.0, 2026, style))
    bent = KernelSVM(1.0, "rbf", gamma=0.05).fit(pond.X, pond.y)
    show(drawing(bent, pond, bent.support_))
    rows = {
        row.name: row for row in experiments.kernel_table(experiments.parts(pond), 1.0)
    }
    if not check(
        rows["linear"].new < 0.78 and rows["rbf"].new > 0.9,
        "right on 76% of the new samples with a line, as by always saying tomato, and on 92% with the RBF kernel",
    ):
        return 1

    title(
        "The same answers as scikit-learn",
        "Breast Cancer Wisconsin (Diagnostic), a public dataset that comes with scikit-learn: the same kernels, the same",
        "C, and the value of the problem at each solution.",
    )
    cancer = load("breast-cancer")
    compared = reference.compare_kernels(experiments.parts(cancer), 1.0)
    show(comparison_lines(cancer, 1.0, compared, style))
    if not check(
        all(
            row.agreement == 1.0 and abs(row.ours / row.reference - 1) < 1e-5
            for row in compared
        ),
        "four kernels, the same answer for every new sample, and values equal to five digits",
    ):
        return 1

    title(
        "Read the small print",
        "Three classes of scikit-learn, or options of them, draw a linear machine. They do not solve the same problem.",
    )
    lines = reference.linear_models(data, 1.0)
    show(problem_lines(windy, 1.0, lines, style))
    table = np.array([line.values for line in lines])
    least = table.min(axis=0)
    winners = [
        set(np.flatnonzero(c <= m * 1.001)) for c, m in zip(table.T, least, strict=True)
    ]
    if not check(
        winners == [{0, 1}, {2, 3}, {4}],
        "each model is the best of its own problem; LinearSVC() charges for the intercept and squares the losses",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
