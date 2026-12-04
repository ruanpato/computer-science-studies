"""Three measurements: the network from scratch beside a convolutional one, with and without changed copies in the
training and on changed test sets; unknown words that the training never heard; and commands in a sound that goes on."""

from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np

from keyword_spotting import model, stream
from keyword_spotting.augment import moved, noisy
from keyword_spotting.clips import RATE, SILENCE, UNKNOWN
from keyword_spotting.mfccs import Recipe
from keyword_spotting.sets import Sets, prepare
from keyword_spotting.siblings import Style, percent, table

DENSE = "from scratch"
CONVOLUTIONAL = "convolutional"


def conditions(sets: Sets) -> dict[str, list]:
    """The test clips in five states; the moves and the noises come from fixed seeds."""
    noises = sets.other_noises
    return {
        "as it is": sets.test,
        "moved 0.1 s": moved(sets.test, 0.1, 101),
        "moved 0.2 s": moved(sets.test, 0.2, 102),
        "noise at 10 dB": noisy(sets.test, noises, (10.0, 10.0), 103),
        "noise at 0 dB": noisy(sets.test, noises, (0.0, 0.0), 104),
    }


def run(
    sets: Sets,
    settings: model.Settings,
    changed: int = 4,
    seeds: int = 3,
    recipe: Recipe | None = None,
    progress: Callable[[str], None] = lambda text: None,
) -> dict:
    """The accuracies of each network, by the number of changed copies, the condition and the seed."""
    from keyword_spotting import convnet

    recipe = recipe or Recipe()
    classes = len(sets.task.classes)
    labels = sets.task.labels(sets.test)
    states = {name: recipe.matrices(c) for name, c in conditions(sets).items()}
    rows = []
    for count in (0, changed):
        ready = prepare(sets, recipe, count)
        held = {name: ready.scaler.apply(m) for name, m in states.items()}
        for kind in (DENSE, CONVOLUTIONAL):
            found: dict[str, list[float]] = {name: [] for name in held}
            for seed in range(1, seeds + 1):
                progress(f"{kind}, {count} changed copies, seed {seed}")
                train = model.train if kind == DENSE else convnet.train
                network, _ = train(
                    ready.train,
                    ready.train_labels,
                    ready.validation,
                    ready.validation_labels,
                    classes,
                    replace(settings, seed=seed),
                )
                for name, matrices in held.items():
                    said = (
                        network.predict(model.flat(matrices))
                        if kind == DENSE
                        else convnet.predict(network, matrices)
                    )
                    found[name].append(float(np.mean(said == labels)))
            size = (
                network.parameter_count
                if kind == DENSE
                else convnet.parameters(network)
            )
            rows.append(
                {"network": kind, "copies": count, "weights": size, "accuracy": found}
            )
    return {
        "source": sets.source,
        "seeds": seeds,
        "train": len(sets.train),
        "validation": len(sets.validation),
        "test": len(sets.test),
        "rows": rows,
    }


def mean(row: dict, condition: str) -> float:
    return float(np.mean(row["accuracy"][condition]))


def report(results: dict, style: Style) -> list[str]:
    names = list(results["rows"][0]["accuracy"])
    rows = [
        [
            f"{row['network']}, {row['copies']} changed copies",
            str(row["weights"]),
            *(percent(mean(row, name)) for name in names),
        ]
        for row in results["rows"]
    ]
    spread = max(
        max(values) - min(values)
        for row in results["rows"]
        for values in row["accuracy"].values()
    )
    return [
        style.bold(
            f"{results['source']}: {results['train']} clips for training, {results['validation']} for validation"
            f" and {results['test']} for the test"
        ),
        "",
        *table(["network and training", "weights", *names], rows),
        "",
        f"Each number is the mean of {results['seeds']} seeds, which differ by {100 * spread:.1f} points at most.",
    ]


@dataclass(frozen=True)
class NewWords:
    """The test clips of unknown words, and how many of them are called unknown."""

    clips: int
    heard: int  # when the training had their words
    unheard: int  # when it had not
    taught: int  # unknown words in the training of the first one


def new_words(
    sets: Sets,
    settings: model.Settings,
    changed: int = 4,
    folds: int = 5,
    progress: Callable[[str], None] = lambda text: None,
) -> NewWords:
    """Unknown words are split into folds; each fold is judged by a network trained without any of its words."""
    recipe, task = Recipe(), sets.task
    unknown = [c for c in sets.test if c.word not in (*task.commands, SILENCE)]
    matrices = recipe.matrices(unknown)
    label = task.classes.index(UNKNOWN)

    def right(without: set[str]) -> np.ndarray:
        part = replace(
            sets,
            train=[c for c in sets.train if c.word not in without],
            validation=[c for c in sets.validation if c.word not in without],
        )
        ready = prepare(part, recipe, changed)
        network, _ = model.train(
            ready.train,
            ready.train_labels,
            ready.validation,
            ready.validation_labels,
            len(task.classes),
            settings,
        )
        return network.predict(model.flat(ready.scaler.apply(matrices))) == label

    words = sorted({c.word for c in unknown})
    taught = {c.word for c in sets.train} - {*task.commands, SILENCE}
    progress("with every word")
    heard, unheard = int(right(set()).sum()), 0
    order = np.random.default_rng(settings.seed).permutation(len(words))
    for part in np.array_split(order, min(folds, len(words))):
        group = {words[i] for i in part}
        progress(f"without {', '.join(sorted(group))}")
        mine = np.array([c.word in group for c in unknown])
        unheard += int(right(group)[mine].sum())
    return NewWords(len(unknown), heard, unheard, len(taught))


def street(
    spotter: model.Spotter, sets: Sets, count: int, seed: int = 1
) -> tuple[stream.Score, float]:
    """`count` test clips of words in a random order, one second apart over a low noise, and how many are announced.

    The second number is the length of the sound in minutes.
    """
    rng = np.random.default_rng(seed)
    spoken = [c for c in sets.test if c.word != SILENCE]
    pause = np.zeros(RATE, dtype=np.float32)
    parts, said = [pause], []
    for i, k in enumerate(rng.permutation(len(spoken))[:count]):
        if spoken[k].word in sets.task.commands:
            said.append((2 * i + 1.5, spoken[k].word))
        parts += [spoken[k].samples, pause]
    sound = np.concatenate(parts)
    sound += rng.normal(0, 1e-3, sound.shape[0]).astype(np.float32)
    moments = stream.listen(spotter, stream.chunks(sound), delay=0.0)
    announced = [(m.time, m.command) for m in moments if m.command]
    return stream.score(said, announced), sound.shape[0] / RATE / 60
