"""The terminal interface: python -m seqtasks [ask | train | maps | lengths | watch | demo]."""

import argparse
import os
import re
import sys
import time
from collections.abc import Sequence
from typing import TextIO

import numpy as np
import torch
from torch import Tensor
from transformer.model import Transformer
from transformer.render import Style, attention_map, legend

from seqtasks.maps import (
    Head,
    accuracy_without_each,
    best_head,
    film,
    needed,
    shares,
)
from seqtasks.models import KINDS, SIZES, Model, accuracy, answer, trained
from seqtasks.runs import open_model, save
from seqtasks.tasks import TASKS, Task

NAMES = {
    "learned": "transformer, learned positions",
    "sinusoidal": "transformer, sines and cosines",
    "none": "transformer, no positions",
    "recurrent": "recurrent network (GRU)",
}
HELP = (
    "copy pato      writes the word again\n"
    "reverse pato   writes it backwards\n"
    "38 + 45        adds, from the units on\n"
    "An empty line ends."
)


def read(line: str) -> tuple[Task, Tensor]:
    """The task and the whole example, with its answer, of a line such as `copy pato` or `38 + 45`."""
    text = line.strip().lower()
    if sum_ := re.fullmatch(r"(?:add\s+)?([0-9]+)\s*\+\s*([0-9]+)", text):
        task = TASKS["add"]
        width = max(len(number) for number in sum_.groups())
        parts = [number.zfill(width) for number in sum_.groups()]
    elif word := re.fullmatch(r"(copy|reverse)\s+([a-z]+)", text):
        task = TASKS[word[1]]
        parts = [word[2]]
    else:
        raise ValueError(
            "write `copy` or `reverse` and a word with letters from a to z, or two numbers such as 38 + 45"
        )
    length = len(parts[0])
    if length > task.longer:
        raise ValueError(
            f"the model has room for {task.longer} {'digits' if task.name == 'add' else 'letters'}, and this has {length}"
        )
    return task, task.solve(torch.tensor([[task.encode(part) for part in parts]]))[0]


def shown(task: Task, row: Sequence[int]) -> tuple[str, str]:
    """The question and the answer of an example, as they are written."""
    text = task.decode(list(row))
    at = text.index(task.symbols[task.asks]) + 1
    return text[:at], text[at:]


def verdict(task: Task, row: Tensor, model: Model, style: Style) -> str:
    question, wanted = shown(task, row.tolist())
    written = task.decode(answer(model, task, task.encode(question), len(wanted) + 1))
    mark = (
        style.green("right")
        if written == wanted
        else style.red(f"wrong, it is {wanted}")
    )
    note = ""
    if task.name == "add":
        digits = wanted.rstrip(".")
        note = style.dim(f"   ({digits} read from the units is {int(digits[::-1])})")
    return f"{question} {style.bold(written)}  {mark}{note}"


def cmd_ask(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    print(style.dim(HELP), file=out)
    while True:
        print("> ", end="", file=out, flush=True)
        line = sys.stdin.readline().strip()
        if not line:
            print(file=out)
            return 0
        try:
            task, row = read(line)
        except ValueError as error:
            print(f"{error}.", file=out)
            continue
        model, _ = open_model(task.name, args.kind, args.threads, say(out, style))
        print(verdict(task, row, model, style), file=out)


def say(out: TextIO, style: Style):
    return lambda text: print(style.dim(text), file=out, flush=True)


def tasks_of(args: argparse.Namespace) -> list[Task]:
    return [TASKS[args.task]] if args.task else list(TASKS.values())


def cmd_train(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    for task in tasks_of(args):
        size = SIZES[task.name]
        print(style.bold(f"{task.name}, {NAMES[args.kind]}"), file=out, flush=True)

        def report(step: int, loss: float, _: float) -> None:
            if step % 250 == 0:
                print(f"  step {step:>5,}   loss {loss:.4f}", file=out, flush=True)

        model, run = trained(
            task, args.kind, size, args.seed, args.threads, report=report
        )
        path = save(task.name, args.kind, size, model, run)
        short, long = accuracy_split(model, task)
        print(
            f"  {model.parameters_count:,} parameters, {run.seconds:.0f} s"
            f"\n  right answers: {short:.1%} of the lengths of the training, {long:.1%} of the longer ones"
            f"\n  saved in {path}",
            file=out,
        )
    return 0


def accuracy_split(model: Model, task: Task, count: int = 500) -> tuple[float, float]:
    """The mean accuracy of the lengths of the training and of the longer ones."""
    shortest, longest = task.train
    inside = accuracy(model, task, range(shortest, longest + 1), count)
    outside = accuracy(model, task, range(longest + 1, task.longer + 1), count)
    return float(np.mean(inside)), float(np.mean(outside))


def length_table(
    task: Task, rows: Sequence[tuple[str, list[float]]], style: Style
) -> list[str]:
    """The accuracy of some models by the length of the input. A bar separates the lengths of the training."""
    shortest, longest = task.train
    lengths = range(shortest, task.longer + 1)

    def line(cells: Sequence[str]) -> str:
        inside = longest - shortest + 1
        return "".join(cells[:inside]) + "  |" + "".join(cells[inside:])

    head = f"{task.name + ', length':<32}" + line([f"{n:>5}" for n in lengths])
    return [
        style.bold(head),
        *(
            f"{name:<32}" + line([f"{value:>5.0%}" for value in values])
            for name, values in rows
        ),
    ]


def cmd_lengths(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    for task in tasks_of(args):
        lengths = range(task.train[0], task.longer + 1)
        rows = []
        for kind in KINDS:
            model, _ = open_model(task.name, kind, args.threads, say(out, style))
            rows.append((NAMES[kind], accuracy(model, task, lengths)))
        print("\n".join(length_table(task, rows, style)) + "\n", file=out, flush=True)
    print(
        "Right answers to test examples that no training has seen. On the right of the bar, the lengths are longer than all"
        "\nof the training. An answer is right when every symbol is.",
        file=out,
    )
    return 0


def map_lines(
    task: Task, row: Tensor, weights: np.ndarray, head: Head, style: Style
) -> list[str]:
    """The map of one head for one example, from the sign that asks on, with the positions needed beside each row."""
    names = list(task.decode(row[:-1].tolist()))
    length = (names.index(task.symbols[task.asks]) + 1) // task.inputs - 1
    wanted = dict(needed(task, length))
    lines = attention_map(weights[head.layer, head.head], names, names, style)
    width = max(len(names) * 2 + 8, 24)
    for i in range(len(names)):
        if i in wanted:
            share = sum(float(weights[head.layer, head.head, i, j]) for j in wanted[i])
            places = " and ".join(f"{names[j]} ({j})" for j in wanted[i])
            line = lines[i + 1]
            plain = re.sub(r"\033\[[0-9]+m", "", line)
            lines[i + 1] = (
                f"{line}{' ' * (width - len(plain))}{share:>4.0%} on {places}"
            )
    return lines


def cmd_maps(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    lines = [args.example] if args.example else ["copy pato", "reverse pato", "738+845"]
    print(legend(), file=out)
    for line in lines:
        task, row = read(line)
        model, _ = open_model(task.name, "learned", args.threads, say(out, style))
        assert isinstance(model, Transformer)
        longest = task.train[1]
        head, share = best_head(model, task, longest)
        weights = model.attention_maps(row[None, :-1])[:, 0].numpy()
        print(f"\n{verdict(task, row, model, style)}", file=out)
        print(
            f"{style.bold(str(head))}, the one that looks the most at what each answer needs: {share:.0%} on average over"
            f" 100 other inputs of length {longest}\n",
            file=out,
        )
        print("\n".join(map_lines(task, row, weights, head, style)), file=out)
        print("\n" + "\n".join(head_table(model, task, longest, style)), file=out)
    return 0


def head_table(model: Transformer, task: Task, length: int, style: Style) -> list[str]:
    """For each head, how much each symbol of the answer takes from what it needs, and the right answers without the head."""
    whole = accuracy(model, task, range(length, length + 1), 300)[0]
    found = shares(model, task, length)
    numbers = "".join(f"{n + 1:>5}" for n in range(found.shape[-1]))
    lines = [
        f"inputs of length {length}: what each symbol of the answer takes, in each head, from the positions that it needs, and",
        f"the right answers with that head switched off ({whole:.0%} with all of them)",
        style.bold(f"  {'symbol':<17}{numbers}   without it"),
    ]
    for gone, right_without in accuracy_without_each(model, task, length).items():
        cells = "".join(
            style.green(f"{share:>5.0%}") if share >= 0.5 else f"{share:>5.0%}"
            for share in found[gone.layer, gone.head]
        )
        lines.append(f"  {gone!s:<17}{cells}   {right_without:>10.0%}")
    return lines


def cmd_watch(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """The map of one example while the model learns. In a terminal each picture takes the place of the one before."""
    task, row = read(args.example)
    size = SIZES[task.name]
    steps = min(size.steps, args.steps or size.steps)
    final, _ = open_model(task.name, "learned", args.threads, say(out, style))
    assert isinstance(final, Transformer)
    head, _ = best_head(final, task, task.train[1])
    print(
        f"{head} of the trained model is the one to follow. {legend()}\n",
        file=out,
        flush=True,
    )
    drawn = 0

    def show(step: int, weights: np.ndarray) -> None:
        nonlocal drawn
        lines = [
            style.bold(f"step {step:,} of {steps:,}"),
            *map_lines(task, row, weights, head, style),
        ]
        if drawn and style.enabled:
            print(f"\033[{drawn}A", end="", file=out)
        clear = "\033[K" if style.enabled else ""
        print("\n".join(line + clear for line in lines), file=out, flush=True)
        drawn = len(lines)
        if style.enabled:
            time.sleep(args.pause)

    from dataclasses import replace

    trained(
        task,
        "learned",
        replace(size, steps=steps),
        threads=args.threads,
        measure=film(row, args.every, show),
        every=args.every,
    )
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from seqtasks.demo import play

    return play(out, style)


COMMANDS = {
    "ask": cmd_ask,
    "train": cmd_train,
    "maps": cmd_maps,
    "lengths": cmd_lengths,
    "watch": cmd_watch,
    "demo": cmd_demo,
}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m seqtasks",
        description="A small transformer that copies, reverses and adds. Without a command, a prompt asks for examples.",
        epilog="A model that is needed and is not in build/ is trained and saved first.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def number(text: str) -> int:
        value = int(text)
        if value < 1:
            raise argparse.ArgumentTypeError("must be 1 or more")
        return value

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--threads", type=number, default=2, help="default 2")
        return added

    def kind(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--kind", choices=KINDS, default="learned", help="the model, default learned"
        )  # fmt: skip

    kind(command("ask", "a prompt that answers `copy pato`, `reverse pato` or `38 + 45`"))  # fmt: skip
    train = command("train", "train and save the model of one task, or of all")
    train.add_argument("task", nargs="?", choices=TASKS)
    train.add_argument("--seed", type=int, default=0)
    kind(train)
    maps = command("maps", "draw where the model looks, and what each head does")
    maps.add_argument("example", nargs="?", help="such as 'copy pato'; default three")
    lengths = command("lengths", "right answers by length, with and without positions")
    lengths.add_argument("task", nargs="?", choices=TASKS)
    watch = command("watch", "the map of one example while the model learns")
    watch.add_argument("example", nargs="?", default="copy pato")
    watch.add_argument("--steps", type=number, help="stop earlier")
    watch.add_argument("--every", type=number, default=20, help="steps between pictures, default 20")  # fmt: skip
    watch.add_argument("--pause", type=float, default=0.1, help="seconds that each picture stays, default 0.1")  # fmt: skip
    commands.add_parser("demo", help="a scripted session that checks each step")

    argv = list(argv)
    if not [item for item in argv if item != "--no-color"]:
        argv.append("ask")
    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("give a command, or nothing at all for the prompt")
    return args


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    out = out or sys.stdout
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return COMMANDS[args.command](args, out, style)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except KeyboardInterrupt:
        print(file=out)
        return 130
