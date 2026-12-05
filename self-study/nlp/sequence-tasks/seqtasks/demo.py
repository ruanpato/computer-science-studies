"""A scripted session with three animals of the pier: a parrot that repeats, a crab that walks backwards and a snail that
keeps the accounts. Each learns its task at a small size, and each scene is checked. It needs no file.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import torch
from transformer.render import Style, legend

from seqtasks.cli import length_table, map_lines, shown, verdict
from seqtasks.maps import best_head, without
from seqtasks.models import SMALL_SIZES, Model, accuracy, trained
from seqtasks.tasks import SMALL, sample

# The least accuracy on test examples of the lengths of the training. With 30 seeds, the lowest was 0.93 for the copy, 1.00 for
# the reverse and 0.91 for the addition.
THRESHOLDS = {"copy": 0.8, "reverse": 0.8, "add": 0.8}
ANIMALS = {
    "copy": (
        "The parrot repeats",
        "Each symbol of the answer is in the word, as far from its beginning as from the sign >.",
    ),
    "reverse": (
        "The crab walks backwards",
        "The first symbol of the answer is the last of the word, and the place to look at moves to the left.",
    ),
    "add": (
        "The snail does the accounts",
        "Each digit needs two digits of the question and the carry, so the answer is written from the units on.",
    ),
}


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

    title("Three questions with known answers")
    generator = torch.Generator().manual_seed(0)
    lines, correct = [], True
    for task in SMALL.values():
        longest = task.train[1]
        rows = sample(task, longest, 200, generator, testing=False)
        lines += [
            f"{task.name:<9}" + "   ".join("".join(shown(task, row)) for row in rows[:4].tolist())
        ]  # fmt: skip
        for row in rows.tolist():
            question, answer = shown(task, row)
            if task.name == "add":
                a, b = question.rstrip("=").split("+")
                correct &= int(answer.rstrip(".")[::-1]) == int(a) + int(b)
            else:
                word = question.rstrip(">")
                correct &= answer == (word if task.name == "copy" else word[::-1]) + "."
    show(
        *lines,
        "",
        "The model reads up to > or =, and must write the rest. One input in eight is never shown in the training, and",
        "only those are in the tests.",
    )
    if not check(correct, "600 answers are those of Python"):
        return 1

    models: dict[str, Model] = {}
    for name, (what, needs) in ANIMALS.items():
        title(what)
        task, size = SMALL[name], SMALL_SIZES[name]
        model, run = trained(task, "learned", size)
        models[name] = model
        shortest, longest = task.train
        found = accuracy(model, task, range(shortest, longest + 1))
        rows = sample(task, longest, 4, torch.Generator().manual_seed(5), testing=True)
        show(
            needs,
            f"{model.parameters_count:,} parameters, {size.steps:,} steps in {run.seconds:.0f} s, loss"
            f" {run.curve[0][1]:.2f} -> {run.curve[-1][1]:.2f}",
            "",
            *(verdict(task, row, model, style) for row in rows),
        )
        mean = sum(found) / len(found)
        if not check(
            mean >= THRESHOLDS[name],
            f"{mean:.1%} of the test examples of length {shortest} to {longest} are right, and {THRESHOLDS[name]:.0%} are asked for",
        ):
            return 1

    title("Where the parrot looks")
    task, model = SMALL["copy"], models["copy"]
    longest = task.train[1]
    head, share = best_head(model, task, longest)
    row = task.solve(torch.tensor([[task.encode("pinga"[:longest])]]))[0]
    weights = model.attention_maps(row[None, :-1])[:, 0].numpy()
    less = accuracy(without(model, head), task, range(longest, longest + 1))[0]
    show(
        f"{head}, with the letter that each row needs on the right:",
        "",
        *map_lines(task, row, weights, head, style),
        "",
        legend(),
        "That is what happened in this head, and not a proof that the answer comes from it. Switched off, the model still",
        f"answers {less:.0%} of the test examples of length {longest}.",
    )
    if not check(
        share >= 0.3,
        f"over 100 test examples, {share:.0%} of what this head takes comes from the letter to be written",
    ):
        return 1

    title("Without positions, and longer than ever seen")
    task = SMALL["reverse"]
    lengths = range(task.train[0], task.longer + 1)
    blind, _ = trained(task, "none", SMALL_SIZES["reverse"])
    rows_of = [
        ("transformer, learned positions", accuracy(models["reverse"], task, lengths)),
        ("transformer, no positions", accuracy(blind, task, lengths)),
    ]
    inside = task.train[1] - task.train[0] + 1
    show(
        *length_table(task, rows_of, style),
        "",
        "On the right of the bar, the words are longer than all of the training: their last places were never trained.",
    )
    (_, sighted), (_, unsighted) = rows_of
    if not check(
        sighted[inside - 1] - unsighted[inside - 1] >= 0.2
        and max(sighted[inside:]) < 0.5,
        "the crab needs to know where each letter is, and does not learn lengths that it never saw",
    ):
        return 1
    print(style.bold(f"{scene} scenes, all checked."), file=out)
    return 0
