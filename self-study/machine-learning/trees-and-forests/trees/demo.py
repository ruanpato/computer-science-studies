"""A scripted session: eight scenes, each checked. It stops with exit status 1 at the first check that fails."""

from typing import TextIO

import numpy as np

from trees import experiments
from trees.cli import (
    Style,
    comparison_lines,
    forest_lines,
    importance_lines,
    map_lines,
    oob_lines,
    small_tree,
    split_lines,
    validation_lines,
)
from trees.data import load
from trees.impurity import decrease, entropy, gini
from trees.reference import compare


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

    title(
        "Jurema and the ten hats",
        "The goat Jurema of Vila Sossego ate five of ten hats. What is the best first question about a hat?",
        "The one whose two answers are the purest, by the entropy or by the Gini impurity.",
    )
    hats = load("ten-hats")
    show(split_lines(hats, "entropy", 5, style))
    if not check(
        np.isclose(decrease([5, 5], [4, 0], [1, 5], entropy), 0.6099865)
        and np.isclose(decrease([5, 5], [4, 0], [1, 5], gini), 1 / 3),
        "by hand, the smell of cheese at 3.5 gains 1 - 0.6 x 0.650 = 0.610 bits, and 1/2 - 1/6 = 1/3 of Gini",
    ):
        return 1

    title(
        "The tree asks again",
        "The same search on each answer, until the groups are pure. The hat of 16 cm does not fit in her mouth.",
    )
    tree = small_tree()
    show(tree)
    if not check(
        len(tree) == 6 and "brim (cm) <= 14.5?  [1, 5] 0.650" in tree[3],
        "two questions and three leaves: no cheese, ignored; cheese and a brim up to 14.5 cm, eaten",
    ):
        return 1

    title(
        "The pasture, as two kinds of neighbours see it",
        "Jurema is tied to a stake, so she eats the hats that land in a circle, except for 8% of odd fates.",
        "One neighbour believes every odd fate; fifteen neighbours outvote them.",
    )
    one, fifteen = experiments.pasture_map("1-nn"), experiments.pasture_map("15-nn")
    show(map_lines("1-nn", one, style))
    show(map_lines("15-nn", fifteen, style))
    if not check(
        one.training == 1.0 and fifteen.agreement > one.agreement + 0.04,
        "one neighbour is perfect on its own hats, and fifteen know the rope better by more than four points",
    ):
        return 1

    title(
        "The pasture, as a tree and a forest see it",
        "A tree cuts along the axes, so the circle becomes a box. A hundred deep trees, each on other hats,",
        "vote for something round again.",
    )
    maps = {
        name: experiments.pasture_map(name)
        for name in ("stump", "small-tree", "full-tree", "forest")
    }
    show(map_lines("small-tree", maps["small-tree"], style))
    show(map_lines("forest", maps["forest"], style))
    agreement = {name: found.agreement for name, found in maps.items()}
    if not check(
        agreement["stump"] < agreement["full-tree"] < agreement["small-tree"]
        and agreement["forest"] > agreement["small-tree"],
        "from the worst to the best: one question, a tree without limits, a small tree, the forest",
    ):
        return 1

    title(
        "Why look at fewer features?",
        "Breast Cancer Wisconsin (Diagnostic): 569 samples of 30 measurements, a public dataset that comes with",
        "scikit-learn. A tree that sees one measurement per node is weak and unlike the others; one that sees all",
        "30 repeats them. The vote needs trees that are good and different.",
    )
    cancer = load("breast-cancer")
    rows = experiments.forest_table(cancer)
    show(forest_lines(cancer, rows, 100, 2026, style))
    if not check(
        rows[0].likeness < rows[1].likeness < rows[-1].likeness
        and all(row.forest > row.tree for row in rows),
        "two trees agree more when they see more features, and every forest is better than its mean tree",
    ):
        return 1

    title(
        "A validation set for free",
        "Each tree misses about 37% of the samples. They can judge it, and no data has to be held out.",
    )
    found = experiments.out_of_bag(cancer)
    show(oob_lines(cancer, found, 2026, style))
    if not check(
        abs(found.oob[-1] - found.folds[-1]) < 0.01 and found.voted[24] > 0.99,
        "with 200 trees, the out-of-bag error is within a point of the one of 5 folds",
    ):
        return 1

    title(
        "Which columns matter? Two importances disagree",
        "400 hats with their serial number, their price and whether they have a ribbon. Jurema does not read.",
    )
    wardrobe = load("wardrobe")
    weights = experiments.importances(wardrobe)
    show(importance_lines(wardrobe, weights, 10, 2026, style))
    if not check(
        weights.impurity[3:5].min() > 0.08 and weights.test.mean[3:].max() < 0.02,
        "the impurity gives the price and the serial number 8% each or more; the shuffles on new hats, nothing",
    ):
        return 1

    title(
        "The same answers as scikit-learn, and an honest comparison",
        "The models of both programs on the same split; then the three families by nested cross-validation.",
    )
    reference = compare(cancer)
    show(comparison_lines(cancer, reference, 2026, style))
    families = {family.name: family for family in experiments.validate(n_trees=20)}
    show(validation_lines(list(families.values()), style))
    trees = [row for row in reference if row.model.startswith("tree")]
    if not check(
        len(trees) == 4
        and all(row.detail.endswith(" 0 different") for row in trees)
        and all(row.agreement == 1.0 for row in reference if "NN" in row.model)
        and families["forest of 20"].estimate > families["tree"].estimate,
        "the neighbours answer alike, no split differs where the best one is unique, and the forest beats a tree",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
