"""The terminal interface: python -m synthesis <command> [options]."""

import argparse
import json
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

import numpy as np

from synthesis import (
    batch,
    compare,
    data,
    engines,
    listening,
    phones,
    pictures,
    report,
)
from synthesis.siblings import normalise, recogniser_data, recognisers, wav, wer

Style, percent, table = report.Style, report.percent, report.table

ALL = "all"
NONE = "none"
BETWEEN = 0.35  # seconds of silence between two sentences read aloud
PARAGRAPH = 0.8


def listing(style: Style) -> list[str]:
    needs = {"piper": data.PIPER, "coqui-onnx": data.COQUI}
    written = batch.available()
    rows, absent = [], []
    for name in engines.NAMES:
        lacking = data.missing(needs.get(name, ()))
        absent += lacking
        if name == engines.GTTS:
            state = "needs the network: scripts/gtts_voice.py"
        elif name == "pyttsx3":
            state = "uses the voice of the system"
        elif name == "bip-bop":
            state = "ready, needs no model"
        else:
            state = "not fetched" if lacking else "in data/"
        rows.append([name, "yes" if name in written else "no", state])
    lines = [
        style.bold(
            f"Voices, and whether they said the {len(data.sentences())} sentences"
        ),
        *table(["voice", "files", "state"], rows),
    ]
    return lines + (["", data.fetch_hint(absent)] if absent else [])


def show_phones(text: str, with_espeak: bool, style: Style) -> list[str]:
    words = phones.transcribe(text)
    lines = []
    for word in words:
        shown = " ".join(
            style.bold(f"'{p.symbol}") if p.stressed else p.symbol for p in word.phones
        )
        lines.append(f"{shown} {word.pause}".rstrip())
    if with_espeak:
        steps = compare.phone_steps(text)
        lines += [
            "",
            "ref is eSpeak NG, and hyp the rules of this work",
            *wer.show(steps),
        ]
        found = wer.count(steps)
        lines += ["", "eSpeak NG above, the rules of this work below", *wer.show(steps)]
        lines.append(
            style.bold(f"{found.errors} of {found.reference} phones differ: ")
            + percent(found.rate)
        )
    return lines


def split(text: str) -> list[list[str]]:
    """The sentences of each paragraph; an empty line separates paragraphs."""
    paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text)]
    return [re.split(r"(?<=[.!?…])\s+", p) for p in paragraphs if p]


def read_aloud(engine: engines.Engine, text: str) -> engines.Speech:
    """A whole text as one sound, a sentence at a time, with silences between."""
    parts, rate = [], 0
    for paragraph in split(text):
        for sentence in paragraph:
            speech = engine.synthesise(sentence)
            rate = speech.rate
            parts += [speech.samples, np.zeros(round(BETWEEN * rate))]
        parts.append(np.zeros(round((PARAGRAPH - BETWEEN) * rate)))
    if not rate:
        raise data.DataError("there is nothing to read in the text")
    return engines.Speech(np.concatenate(parts), rate)


def speak(args: argparse.Namespace) -> list[str]:
    if args.file == "-":
        text = sys.stdin.read()
    else:
        path = Path(args.file)
        if not path.is_file():
            raise data.DataError(
                f"{args.file}: no such file. Give a text file, or - for the standard input"
            )
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            raise data.DataError(f"{args.file}: the text must be in UTF-8") from error
    speech = read_aloud(engines.load(args.voice, args.threads), text)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav.write(out, speech.rate, speech.samples)
    return [f"{args.voice} read {speech.seconds:.1f} s of speech into {out}"]


def voices(chosen: Sequence[str] | None) -> list[str]:
    """The voices asked for, or all that have files."""
    names = list(chosen or batch.available())
    if not names:
        raise data.DataError(
            "no voice has files yet. Run a script of scripts/ first, for example "
            "python scripts/bip_bop.py"
        )
    return names


def run_compare(args: argparse.Namespace, style: Style) -> list[str]:
    names = voices(args.voice)
    if args.recogniser == NONE:
        loaded = []
    else:
        every = list(recogniser_data.MODELS)
        wanted = every if args.recogniser == ALL else [args.recogniser]
        loaded = [recognisers.load(name, args.threads) for name in wanted]
    results = compare.run(
        names,
        loaded,
        progress=lambda text: print(style.dim(text), file=sys.stderr, flush=True),
    )
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    return [*report.full(results, args.level, style), "", f"wrote {path}"]


def run_score(args: argparse.Namespace, style: Style) -> list[str]:
    path = Path(args.file)
    if not path.is_file():
        raise data.DataError(f"{path}: no such file; 'compare' writes one")
    results = json.loads(path.read_text(encoding="utf-8"))
    lines = report.full(results, args.level, style)
    if args.worst and compare.recogniser_names(results):
        lines += report.worst(results, args.level, args.worst, style)
    return lines


def chosen_sentence(number: int) -> int:
    count = len(data.sentences())
    if number > count:
        raise data.DataError(f"the sentences go from 1 to {count}")
    return number - 1


def spectrogram(args: argparse.Namespace, style: Style) -> list[str]:
    k = chosen_sentence(args.sentence)
    said = {name: batch.read(data.VOICES / name)[1][k] for name in voices(args.voice)}
    text = data.sentences()[k]
    if args.svg:
        return [f"wrote {pictures.svg(said, text, Path(args.svg))}"]
    return [style.bold(text), "", *pictures.text(said)]


def blind(args: argparse.Namespace) -> list[str]:
    names = voices(args.voice)
    total = len(data.sentences())
    chosen = np.linspace(0, total - 1, min(args.sentences, total)).round().astype(int)
    said = {name: batch.read(data.VOICES / name)[1] for name in names}
    folder = Path(args.out)
    if (folder / listening.KEY).exists():
        raise data.DataError(
            f"{folder} already has a session: finish it, or give another folder with --out"
        )
    count = listening.prepare(said, [int(k) for k in chosen], folder, args.seed)
    return [
        (
            f"{count} files in {folder}, in a drawn order: {len(names)} voices, "
            f"{len(chosen)} sentences."
        ),
        (
            f"Listen to each one and fill in {listening.SHEET} with marks from 1 to 5; "
            f"do not open {listening.KEY}."
        ),
        f"Then: python -m synthesis tally {folder}",
    ]


def run_tally(folder: Path, style: Style) -> list[str]:
    for name in (listening.SHEET, listening.KEY):
        if not (folder / name).is_file():
            raise data.DataError(f"{folder} has no {name}; 'blind' prepares a session")
    marks = listening.tally(folder / listening.SHEET, folder / listening.KEY)
    rows = []
    for name, found in marks.items():
        row = [name, str(len(found[listening.QUESTIONS[0]]))]
        for question in listening.QUESTIONS:
            mean, error = listening.summary(found[question])
            row.append(f"{mean:.2f} ± {error:.2f}")
        rows.append(row)
    return [
        style.bold("Mean mark and standard error, from 1 to 5, of one listener"),
        *table(["voice", "files", *listening.QUESTIONS], sorted(rows)),
    ]


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m synthesis",
        description="Portuguese speech synthesis: a formant synthesiser, and four tools compared with it.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def common(command: argparse.ArgumentParser, what: str) -> None:
        command.add_argument(
            "--voice",
            action="append",
            choices=engines.NAMES,
            help=f"{what}; repeat it for more, default all that have files",
        )

    def level(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--level",
            choices=normalise.LEVELS,
            default=normalise.NUMBERS,
            help="how much the texts are normalised, default numbers",
        )

    commands.add_parser("list", help="the voices, and what is in data/")
    command = commands.add_parser("phones", help="the phones of a text, by the rules")
    command.add_argument("text")
    command.add_argument(
        "--espeak", action="store_true", help="compare them with those of eSpeak NG"
    )
    command = commands.add_parser(
        "speak", help="read a text file aloud into a WAV file"
    )
    command.add_argument(
        "file", help="a text file in UTF-8, or - for the standard input"
    )
    command.add_argument("--voice", choices=list(engines.ENGINES), default="bip-bop")
    command.add_argument("--out", default="build/speech.wav")
    command.add_argument("--threads", type=positive, default=4)
    command = commands.add_parser(
        "compare", help="check, time and transcribe the files that the scripts wrote"
    )
    common(command, "a voice")
    command.add_argument(
        "--recogniser",
        choices=[ALL, NONE, *recogniser_data.MODELS],
        default=ALL,
        help="who listens to the files, default all",
    )
    command.add_argument("--threads", type=positive, default=4, help="of Whisper")
    command.add_argument("--out", default="build/compare.json")
    level(command)
    command = commands.add_parser("score", help="the tables of a saved comparison")
    command.add_argument("file", help="a file written by compare")
    command.add_argument(
        "--worst", type=positive, default=None, help="also show the N worst sentences"
    )
    level(command)
    command = commands.add_parser(
        "spectrogram", help="the same sentence by each voice, one under the other"
    )
    command.add_argument("sentence", type=positive, help="the number of the sentence")
    command.add_argument("--svg", help="write an SVG file instead")
    common(command, "a voice")
    command = commands.add_parser("blind", help="prepare a blind listening session")
    common(command, "a voice")
    command.add_argument("--sentences", type=positive, default=5, help="default 5")
    command.add_argument("--seed", type=int, default=121, help="of the order")
    command.add_argument("--out", default="build/blind")
    command = commands.add_parser("tally", help="the marks of a filled-in session")
    command.add_argument("folder", nargs="?", default="build/blind")
    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from synthesis.demo import play

        return play(out, style)
    actions = {
        "list": lambda: listing(style),
        "phones": lambda: show_phones(args.text, args.espeak, style),
        "speak": lambda: speak(args),
        "compare": lambda: run_compare(args, style),
        "score": lambda: run_score(args, style),
        "spectrogram": lambda: spectrogram(args, style),
        "blind": lambda: blind(args),
        "tally": lambda: run_tally(Path(args.folder), style),
    }
    try:
        lines = actions[args.command]()
    except (data.DataError, engines.MissingEngine, recognisers.MissingLibrary) as error:
        print(str(error), file=out)
        return 2
    print("\n".join(lines), file=out)
    return 0
