"""The terminal interface: python -m keyword_spotting <command> [options]."""

import argparse
import json
import os
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import TextIO

import numpy as np

from keyword_spotting import inputs, model, report, sets, speech, stream, whistles
from keyword_spotting.clips import RATE, UNKNOWN
from keyword_spotting.mfccs import Recipe
from keyword_spotting.siblings import Style, percent, table, wav

BUILD = Path(__file__).resolve().parents[1] / "build"
MICROPHONE = "-"


def model_path(name: str | None, given: Sequence[str] = ()) -> Path:
    """The file of a model. Without a name, whistles choose theirs; the rest, that of speech when it is trained."""
    if name is None:
        saved = BUILD / f"{sets.SPEECH}.json"
        whistled = given and all(text.startswith("whistle:") for text in given)
        if whistled or not saved.is_file():
            return BUILD / f"{sets.WHISTLES}.json"
        return saved
    return BUILD / f"{name}.json" if name in sets.SOURCES else Path(name)


def listing(style: Style) -> list[str]:
    absent = speech.missing()
    rows = [
        [name, "not fetched" if name in absent else "in data/"]
        for name in speech.ARCHIVES
    ]
    rows += [
        [
            f"model of {source}",
            "trained" if model_path(source).is_file() else "not trained",
        ]
        for source in sets.SOURCES
    ]
    lines = [
        style.bold("Commands of speech:   ") + ", ".join(speech.TASK.commands),
        style.bold("Commands of whistles: ") + ", ".join(whistles.TASK.commands),
        f"  other whistles:      {', '.join((*whistles.OTHERS, *whistles.UNHEARD))}",
        "",
        *table(["what", "state"], rows),
    ]
    return lines + ["", speech.fetch_hint(absent)] if absent else lines


def settings(args: argparse.Namespace) -> model.Settings:
    return model.Settings(
        hidden=tuple(args.hidden),
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        seed=args.seed,
    )


def note(style: Style):
    return lambda text: print(style.dim(text), file=sys.stderr, flush=True)


def fit_spotter(
    chosen: sets.Sets, options: model.Settings, changed: int, progress=None
) -> tuple[model.Spotter, model.Curve, sets.Prepared]:
    recipe = Recipe()
    ready = sets.prepare(chosen, recipe, changed)
    network, curve = model.train(
        ready.train,
        ready.train_labels,
        ready.validation,
        ready.validation_labels,
        len(chosen.task.classes),
        options,
        progress,
    )
    spotter = model.Spotter(chosen.task, recipe, ready.scaler, network, chosen.source)
    return spotter, curve, ready


def train(args: argparse.Namespace, style: Style) -> list[str]:
    chosen = sets.load(args.source)
    spotter, curve, ready = fit_spotter(
        chosen, settings(args), args.copies, note(style)
    )
    path = model_path(args.out or args.source)
    spotter.save(path)
    return [
        style.bold(
            f"{spotter.network!r}: {spotter.network.parameter_count} weights, trained on {len(ready.train)} clips"
        ),
        f"epoch {curve.best} of {len(curve.accuracies)} was kept: {max(curve.accuracies):.1%} on the validation speakers",
        f"wrote {path}",
        "",
        *report.evaluation(spotter, chosen, style),
    ]


def evaluation(args: argparse.Namespace, style: Style) -> list[str]:
    from keyword_spotting import experiments

    spotter = model.Spotter.load(model_path(args.model))
    chosen = sets.load(spotter.source)
    if not args.stream:
        return report.evaluation(spotter, chosen, style)
    score, minutes = experiments.street(spotter, chosen, args.stream)
    said = score.right + score.wrong + score.missed
    if not said:
        return [f"no command among {args.stream} test clips; ask for more"]
    return [
        style.bold(f"{said} commands among other words, in {minutes:.1f} minutes:"),
        f"  {score.right} announced right ({percent(score.right / said)})",
        f"  {score.wrong} announced as another command ({percent(score.wrong / said)})",
        f"  {score.missed} missed ({percent(score.missed / said)})",
        f"  {score.false} announcements of nothing, {score.false / minutes:.1f} per minute",
    ]


def classify(args: argparse.Namespace, style: Style) -> list[str]:
    path = model_path(args.model, args.inputs)
    spotter = model.Spotter.load(path)
    classes = spotter.task.classes
    lines, answers = [], []
    for text in args.inputs:
        sound = inputs.load(text)
        samples, remark = inputs.one_second(sound)
        found = spotter.probabilities(samples)
        answer = classes[int(found.argmax())]
        answers.append(
            {
                "input": text,
                "answer": answer,
                "probabilities": {
                    c: round(float(p), 4) for c, p in zip(classes, found, strict=True)
                },
            }
        )
        lines += [style.bold(f"{sound.label}: {answer}")]
        lines += [style.dim(f"  {r}") for r in (*sound.remarks, remark) if r]
        lines += [*report.bars(classes, found, style), ""]
    if args.json:
        return [json.dumps(answers, ensure_ascii=False, indent=2)]
    return [*lines, style.dim(f"model: {path.name}, trained on {spotter.source}")]


def raw_pieces(source) -> Iterator[np.ndarray]:
    """Pieces of a tenth of a second of 16-bit little-endian mono samples at 16 kHz, until the source ends."""
    while data := source.read(2 * stream.STEP):
        yield np.frombuffer(data[: len(data) // 2 * 2], dtype="<i2") / 32768.0


def moment_line(moment: stream.Moment, classes: Sequence[str], style: Style) -> str:
    best = int(moment.probabilities.argmax())
    p = float(moment.probabilities[best])
    line = f"{moment.time:7.1f} s  {classes[best]:<10} {100 * p:5.1f}%  {'#' * round(20 * p):<20}"
    return (
        style.green(f"{line}  >> {moment.command}") if moment.command else line.rstrip()
    )


def listen(args: argparse.Namespace, style: Style, out: TextIO) -> list[str]:
    """Prints one line per announcement, or the whole line of time with --all; a terminal shows it as it goes."""
    path = model_path(args.model, [args.input])
    spotter = model.Spotter.load(path)
    if args.input == MICROPHONE:
        label, pieces, delay = "standard input", raw_pieces(sys.stdin.buffer), 0.5
    else:
        sound = inputs.load(args.input)
        label, pieces, delay = sound.label, stream.chunks(sound.samples), 0.0
    print(
        style.bold(f"listening to {label}, with the model {path.name}"),
        file=out,
        flush=True,
    )
    live = style.enabled and not args.all
    rule = stream.Rule(threshold=args.threshold)
    announced, moments = [], 0
    for moment in stream.listen(spotter, pieces, rule, delay):
        moments += 1
        line = moment_line(moment, spotter.task.classes, style)
        if moment.command:
            announced.append((moment.time, moment.command))
        if live:
            end = "\n" if moment.command else ""
            print(f"\r\033[K{line}", end=end, file=out, flush=True)
        elif args.all or moment.command:
            print(line, file=out, flush=True)
    if live:
        print("\r\033[K", end="", file=out)
    if not moments:
        raise inputs.InputError(f"{label}: 'listen' needs at least one second of sound")
    seconds = (moments - 1) / 10 + 2 * delay
    found = f"{len(announced)} command{'' if len(announced) == 1 else 's'}"
    return [f"{found} in {seconds:.1f} s"]


def compare(args: argparse.Namespace, style: Style) -> list[str]:
    import torch

    from keyword_spotting import experiments

    torch.set_num_threads(args.threads)
    results = experiments.run(
        sets.load(args.source),
        settings(args),
        args.copies,
        args.seeds,
        progress=note(style),
    )
    path = BUILD / f"compare-{args.source}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    return [*experiments.report(results, style), f"wrote {path}"]


def new_words(args: argparse.Namespace, style: Style) -> list[str]:
    from keyword_spotting import experiments

    found = experiments.new_words(
        sets.load(args.source),
        settings(args),
        args.copies,
        args.folds,
        note(style),
    )
    return [
        style.bold(
            f"{found.clips} test clips of words that are not commands, called {UNKNOWN!r}:"
        ),
        f"  {percent(found.heard / found.clips)} by a network that learned from {found.taught} of those words",
        f"  {percent(found.unheard / found.clips)} by networks that never heard the word they judge",
    ]


def save(args: argparse.Namespace) -> list[str]:
    found = [inputs.load(text) for text in args.inputs]
    gap = np.zeros(round(args.pause * RATE), dtype=np.float32)
    parts = [part for sound in found for part in (gap, sound.samples)]
    samples = np.concatenate(parts[1:])
    path = wav.write(args.out, RATE, samples)
    return [
        f"wrote {path}: {samples.shape[0] / RATE:.1f} s, {', then '.join(s.label for s in found)}"
    ]


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def pause(text: str) -> float:
    value = float(text)
    if not 0 <= value <= 60:
        raise argparse.ArgumentTypeError("must be between 0 and 60 seconds")
    return value


def share(text: str) -> float:
    value = float(text)
    if not 0 < value <= 1:
        raise argparse.ArgumentTypeError("must be above 0 and up to 1")
    return value


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m keyword_spotting",
        description="Recognises short commands, spoken or whistled, from MFCCs with a small neural network.",
        epilog="An input is a WAV file, whistle:<word>[:<neighbour>] or speech:<word>[:<n>], a test recording.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    commands.add_parser("list", help="the commands, and what is in data/ and in build/")

    def training(command: argparse.ArgumentParser, changed: int) -> None:
        default = model.Settings()
        command.add_argument("source", choices=sets.SOURCES)
        command.add_argument(
            "--hidden",
            type=positive,
            nargs="+",
            default=default.hidden,
            help="units of each hidden layer",
        )
        command.add_argument("--epochs", type=positive, default=default.epochs)
        command.add_argument(
            "--learning-rate", type=float, default=default.learning_rate
        )
        command.add_argument("--seed", type=int, default=default.seed)
        command.add_argument(
            "--copies",
            type=int,
            default=changed,
            help=f"changed copies of the training set, default {changed}",
        )

    def trained(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--model",
            help="speech, whistles or a saved file; by default, whistles for whistles and, if trained, speech for the rest",
        )

    command = commands.add_parser("train", help="train the network, test it, save it")
    training(command, 4)
    command.add_argument("--out", help="where the model is saved")
    command = commands.add_parser("evaluate", help="test a saved model")
    trained(command)
    command.add_argument(
        "--stream",
        type=positive,
        metavar="N",
        help="listen to N test clips in a row instead",
    )
    command = commands.add_parser("classify", help="say which command a sound is")
    command.add_argument("inputs", nargs="+", metavar="input")
    command.add_argument("--json", action="store_true", help="print JSON")
    trained(command)
    command = commands.add_parser("listen", help="find the commands of a longer sound")
    command.add_argument(
        "input", help="an input, or - for raw 16-bit mono samples at 16 kHz"
    )
    command.add_argument("--all", action="store_true", help="print every tenth")
    command.add_argument(
        "--threshold", type=share, default=stream.Rule.threshold, help="default 0.7"
    )
    trained(command)
    command = commands.add_parser("save", help="write inputs, joined, to a WAV file")
    command.add_argument("inputs", nargs="+", metavar="input")
    command.add_argument("--out", default="build/sound.wav")
    command.add_argument(
        "--pause", type=pause, default=0.5, help="seconds between inputs, default 0.5"
    )
    command = commands.add_parser(
        "compare", help="the network from scratch and a convolutional one"
    )
    training(command, 4)
    command.add_argument("--seeds", type=positive, default=3)
    command.add_argument("--threads", type=positive, default=1, help="of PyTorch")
    command = commands.add_parser(
        "new-words", help="unknown words that the training never heard"
    )
    training(command, 4)
    command.add_argument("--folds", type=positive, default=5)
    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from keyword_spotting.demo import play

        return play(out, style)
    try:
        if args.command == "list":
            lines = listing(style)
        elif args.command == "train":
            lines = train(args, style)
        elif args.command == "evaluate":
            lines = evaluation(args, style)
        elif args.command == "classify":
            lines = classify(args, style)
        elif args.command == "listen":
            lines = listen(args, style, out)
        elif args.command == "save":
            lines = save(args)
        elif args.command == "compare":
            lines = compare(args, style)
        else:
            lines = new_words(args, style)
    except (inputs.InputError, speech.DataError, model.ModelError) as error:
        print(str(error), file=out)
        return 2
    print("\n".join(lines), file=out)
    return 0
