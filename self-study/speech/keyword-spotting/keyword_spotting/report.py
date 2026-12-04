"""Tables and bars for the terminal."""

from collections.abc import Sequence

import numpy as np

from keyword_spotting import evaluate
from keyword_spotting.clips import UNKNOWN
from keyword_spotting.mfccs import Recipe
from keyword_spotting.model import Spotter
from keyword_spotting.sets import Sets
from keyword_spotting.siblings import Style, percent, table

BAR = 30
SHADES = " .:-=+*#%@"


def picture(samples: np.ndarray, recipe: Recipe, rows: int = 10) -> list[str]:
    """The log mel energies of one second in characters, low sounds at the bottom, from 40 dB below the loudest."""
    log_mel = recipe.stages(samples).log_mel
    bands = np.array([part.max(axis=0) for part in np.array_split(log_mel, rows)])
    levels = np.clip((bands - bands.max() + 40) / 40, 0, 1) * (len(SHADES) - 1)
    return [
        "|" + "".join(SHADES[round(float(level))] for level in band) + "|"
        for band in levels[::-1]
    ]


def bars(
    classes: Sequence[str], probabilities: np.ndarray, style: Style, limit: int = 5
) -> list[str]:
    """The most probable classes, each with a bar of its probability."""
    width = max(len(c) for c in classes)
    lines = []
    for place, i in enumerate(np.argsort(-probabilities, kind="stable")[:limit]):
        p = float(probabilities[i])
        line = f"  {classes[i]:<{width}} {100 * p:5.1f}%  {'#' * round(BAR * p)}"
        lines.append(style.green(line.rstrip()) if place == 0 else line.rstrip())
    return lines


def confusion(classes: Sequence[str], matrix: np.ndarray, style: Style) -> list[str]:
    """One row per real class and one column per answer, with the recall and the precision of each class."""
    rates = evaluate.per_class(matrix)
    rows = []
    for i, name in enumerate(classes):
        cells = [str(n) if n else "." for n in matrix[i]]
        cells[i] = style.green(cells[i])
        recall, precision = (
            "none" if np.isnan(rate) else percent(rate) for rate in rates[i]
        )
        rows.append([name, *cells, recall, precision])
    return table(["real \\ said", *classes, "recall", "precision"], rows)


def evaluation(spotter: Spotter, sets: Sets, style: Style) -> list[str]:
    """Everything about one model on the test speakers."""
    classes = sets.task.classes
    labels = sets.task.labels(sets.test)
    said = spotter.predict(sets.test)
    matrix = evaluate.confusion(labels, said, len(classes))
    low, high = evaluate.speaker_interval(sets.test, said == labels)
    baseline = evaluate.majority(sets.task.labels(sets.train), labels)
    people = {c.speaker for c in sets.test if c.speaker}
    lines = [
        style.bold(
            f"accuracy {percent(evaluate.accuracy(matrix))}"
            f" ({percent(low)} to {percent(high)}) on {len(labels)} clips of {len(people)} people"
            " that the training never heard"
        ),
        f"always answering the most frequent class of the training: {percent(baseline)}",
        "",
        *confusion(classes, matrix, style),
        "",
        f"The words of {UNKNOWN!r}, the most missed first:",
    ]
    rows = [
        [
            word,
            str(count),
            str(wrong),
            percent(wrong / count),
            classes[usual] if usual is not None else "-",
        ]
        for word, count, wrong, usual in evaluate.by_word(
            sets.test, labels, said, classes.index(UNKNOWN)
        )
    ]
    lines += table(["word", "clips", "missed", "rate", "mostly taken for"], rows)
    return lines
