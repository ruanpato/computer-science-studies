"""The terminal interface: python -m recognition <command> [options]."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from recognition import audio, data, evaluate, normalise, recognisers, report, wer
from recognition.terminal import Style, percent, table

ALL = "all"


def listing(style: Style) -> list[str]:
    names = [*data.MODELS.values(), *data.RECORDINGS]
    rows = [[name, "in data/" if data.find(name) else "not fetched"] for name in names]
    lines = [
        style.bold("Recognisers: " + ", ".join(data.MODELS)),
        "",
        *table(["dataset", "state"], rows),
    ]
    absent = data.missing(names)
    if absent:
        lines += ["", data.fetch_hint(absent)]
    return lines


def word_errors(reference: str, hypothesis: str, level: str, style: Style) -> list[str]:
    reference, hypothesis = (
        normalise.normalise(text, level) for text in (reference, hypothesis)
    )
    steps = wer.align(reference.split(), hypothesis.split())
    c = wer.count(steps)
    counts = ", ".join(
        f"{n} {name}{'' if n == 1 else 's'}"
        for n, name in (
            (c.hits, "hit"),
            (c.substitutions, "substitution"),
            (c.deletions, "deletion"),
            (c.insertions, "insertion"),
            (c.reference, "reference word"),
        )
    )
    defined = c.reference or not c.insertions
    rate = percent(c.rate) if defined else "undefined, with no reference words"
    return [*wer.show(steps), "", counts, style.bold(f"WER: {rate}")]


def names(choice: str) -> list[str]:
    return list(data.MODELS) if choice == ALL else [choice]


def open_input(text: str) -> tuple[str, audio.Audio, str | None]:
    """A WAV file, or fleurs:<n> for the n-th sentence of FLEURS: its label, its audio and what was read."""
    if text.startswith("fleurs:"):
        number = text.removeprefix("fleurs:")
        chosen = data.recordings()
        if not number.isdigit() or not 1 <= int(number) <= len(chosen):
            raise data.DataError(f"{text}: the sentences go from 1 to {len(chosen)}")
        one = chosen[int(number) - 1]
        return text, data.load([one])[0], one.text
    path = Path(text)
    if not path.is_file():
        raise data.DataError(
            f"{text}: no such file. Give a WAV file or fleurs:<n>, the n-th sentence of FLEURS"
        )
    try:
        return path.name, audio.read(path), None
    except audio.AudioError as error:
        raise data.DataError(f"{path.name}: {error}") from error


def transcribe(args: argparse.Namespace, style: Style) -> list[str]:
    label, heard, reference = open_input(args.input)
    found = [
        recognisers.load(name, args.threads).transcribe(heard)
        for name in names(args.model)
    ]
    if args.json:
        return [json.dumps([t.as_dict() for t in found], ensure_ascii=False, indent=2)]
    lines = [style.bold(f"{label}: {heard.seconds:.1f} s")]
    if reference is not None:
        lines.append(f"read: {reference}")
    for transcript in found:
        lines += [
            "",
            style.bold(transcript.recogniser)
            + f": {transcript.seconds:.2f} s, real-time factor {transcript.real_time_factor:.3f}",
        ]
        lines += [
            f"  {s.start:6.2f} to {s.end:6.2f} s  {s.text}" for s in transcript.segments
        ] or ["  (nothing)"]
        if reference is not None:
            c = wer.compare(
                normalise.normalise(reference), normalise.normalise(transcript.text)
            )
            lines.append(f"  WER {percent(c.rate)}")
    return lines


def compare(args: argparse.Namespace, style: Style) -> list[str]:
    chosen = data.recordings(args.sentences)
    loaded = [recognisers.load(name, args.threads) for name in names(args.model)]
    results = evaluate.run(
        [r.text for r in chosen],
        data.load(chosen),
        loaded,
        args.repeat,
        lambda text: print(style.dim(text), file=sys.stderr, flush=True),
    )
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    return [*report.full(results, args.level, style), "", f"wrote {path}"]


def score(args: argparse.Namespace, style: Style) -> list[str]:
    path = Path(args.file)
    if not path.is_file():
        raise data.DataError(f"{path}: no such file; 'compare' writes one")
    results = json.loads(path.read_text(encoding="utf-8"))
    lines = report.full(results, args.level, style)
    if args.worst:
        lines += report.worst(results, args.level, args.worst, style)
    return lines


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m recognition",
        description="Offline speech recognition of Portuguese with Vosk and Whisper, and its word error rate.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def level(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--level",
            choices=normalise.LEVELS,
            default=normalise.NUMBERS,
            help="how much the texts are normalised, default numbers",
        )

    def models(command: argparse.ArgumentParser) -> None:
        command.add_argument("--model", choices=[ALL, *data.MODELS], default=ALL)
        command.add_argument(
            "--threads", type=positive, default=4, help="of Whisper, default 4"
        )

    commands.add_parser("list", help="the recognisers, and what is in data/")
    command = commands.add_parser("wer", help="the alignment and the rate of two texts")
    command.add_argument("reference", help="what was said")
    command.add_argument("hypothesis", help="what was written")
    level(command)
    command = commands.add_parser("normalise", help="a text at each level")
    command.add_argument("text")
    command = commands.add_parser("transcribe", help="what a recording says")
    command.add_argument("input", help="a WAV file or fleurs:<n>")
    command.add_argument("--json", action="store_true", help="print JSON")
    models(command)
    command = commands.add_parser(
        "compare", help="the recognisers on the same sentences of FLEURS"
    )
    command.add_argument(
        "--sentences", type=positive, default=None, help="how many, default all"
    )
    command.add_argument(
        "--repeat",
        type=positive,
        default=1,
        help="rounds over the recordings, default 1",
    )
    command.add_argument(
        "--out", default="build/compare.json", help="where the transcripts are saved"
    )
    models(command)
    level(command)
    command = commands.add_parser("score", help="score the transcripts of a saved file")
    command.add_argument("file", help="a file written by compare")
    command.add_argument(
        "--worst", type=positive, default=None, help="also show the N worst sentences"
    )
    level(command)
    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from recognition.demo import play

        return play(out, style)
    try:
        if args.command == "list":
            lines = listing(style)
        elif args.command == "wer":
            lines = word_errors(args.reference, args.hypothesis, args.level, style)
        elif args.command == "normalise":
            lines = [
                f"{name:<8} {normalise.normalise(args.text, name)}"
                for name in normalise.LEVELS
            ]
        elif args.command == "transcribe":
            lines = transcribe(args, style)
        elif args.command == "compare":
            lines = compare(args, style)
        else:
            lines = score(args, style)
    except (data.DataError, recognisers.MissingLibrary) as error:
        print(str(error), file=out)
        return 2
    print("\n".join(lines), file=out)
    return 0
