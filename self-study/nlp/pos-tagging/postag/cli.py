"""The terminal interface: python -m postag [tag | evaluate | compare | tune | demo]."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

from postag.data import FETCH, CorpusMissing, Parts, load_sample, load_treebank
from postag.evaluate import Report, contenders, evaluate, tune
from postag.render import (
    Style,
    accuracy_table,
    confusion_lines,
    matrix_table,
    score_table,
    tagged_line,
    tagged_table,
)
from postag.tagger import HmmTagger, MostFrequentTag, Settings
from postag.text import Splitter


def load(args: argparse.Namespace) -> Parts:
    return load_sample() if args.sample else load_treebank()


def describe(parts: Parts, part: str) -> list[str]:
    corpora = {"training": parts.train, part: getattr(parts, part)}
    lines = [f"Text: {parts.name}"]
    for name, corpus in corpora.items():
        lines.append(
            f"  {name:<9}{len(corpus.sentences):>6,} sentences {corpus.tokens:>8,} words"
        )
    return lines


def show_tagged(
    text: str, tagger: HmmTagger, splitter: Splitter, table: bool, style: Style
) -> list[str]:
    """The sentence with its tags and, with `table`, one row per word with the posterior of each tag."""
    words = splitter.words(text)
    if not words:
        return ["There is no word to tag."]
    tagged = tagger.tag(words, confidence=True)
    lines = [tagged_line(words, tagged.tags, style)]
    if table:
        known = [tagger.lexicon.known(word, t) for t, word in enumerate(words)]
        lines += ["", *tagged_table(words, tagged, known, style)]
    return lines


def cmd_tag(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = load(args)
    tagger = HmmTagger(parts.train.sentences, Settings(order=args.order))
    splitter = Splitter(parts.train)
    if args.words:
        text = " ".join(args.words)
        print("\n".join(show_tagged(text, tagger, splitter, True, style)), file=out)
        return 0
    print(
        style.dim("Type a sentence in Portuguese; an empty line or Ctrl+D ends."),
        file=out,
    )
    while True:
        print("> ", end="", file=out, flush=True)
        text = sys.stdin.readline().strip()
        if not text:
            print(file=out)
            return 0
        lines = show_tagged(text, tagger, splitter, args.table, style)
        print("\n".join(lines), file=out)


def evaluation(
    parts: Parts, part: str, order: int, style: Style, top: int = 12
) -> tuple[list[str], Report, Report]:
    """The report of one tagger beside the baseline."""
    baseline = MostFrequentTag(parts.train.sentences)
    tagger = HmmTagger(parts.train.sentences, Settings(order=order))
    sentences = getattr(parts, part).sentences
    low, high = evaluate(baseline, sentences), evaluate(tagger, sentences)
    seen, new = high.known[1], high.unknown[1]
    lines = [
        *describe(parts, part),
        f"  of them   {seen:>6,} known and {new:,} unknown words ({new / (seen + new):.1%})",
        "",
        *accuracy_table([(baseline.name, low), (tagger.name, high)], style),
        "",
        f"Confusion matrix of the {tagger.name}, real tags in rows:",
        *matrix_table(high, style),
        "",
        *score_table(high, style),
        "",
        "Most frequent mistakes:",
        *confusion_lines(high, top, style),
    ]
    return lines, low, high


def cmd_evaluate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    lines, _, _ = evaluation(load(args), args.part, args.order, style)
    print("\n".join(lines), file=out)
    return 0


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = load(args)
    print("\n".join([*describe(parts, args.part), ""]), file=out, flush=True)
    sentences = getattr(parts, args.part).sentences
    models = contenders(Settings())
    if args.nltk:
        try:
            import nltk  # noqa: F401
        except ImportError:
            raise ValueError(
                "--nltk needs NLTK; install it with 'pip install nltk', or run the command in the container"
            ) from None
        from postag.reference import NltkHmm, NltkTnt

        models += [(NltkHmm.name, NltkHmm), (NltkTnt.name, NltkTnt)]
    rows = [
        (name, evaluate(make(parts.train.sentences), sentences))
        for name, make in models
    ]
    print("\n".join(accuracy_table(rows, style)), file=out)
    return 0


def cmd_tune(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = load(args)
    print("\n".join([*describe(parts, "dev"), ""]), file=out)
    print(style.bold(f"{'setting':<18}{'value':>7}{'accuracy':>11}"), file=out)
    settings = Settings(order=args.order)
    steps = tune(parts.train.sentences, parts.dev.sentences, settings)
    for name, value, accuracy, chosen in steps:
        shown = "" if name == "start" else f"{value:g}"
        line = f"{name:<18}{shown:>7}{accuracy:>11.4%}"
        mark = style.green(f"{line}  best so far") if chosen else line
        print(mark, file=out, flush=True)
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from postag.demo import play

    return play(out, style)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m postag",
        description="Part-of-speech tagging of Portuguese with a hidden Markov model. "
        "Without a command, a prompt tags each sentence you type.",
        epilog=f"The corpus is fetched once, from the root of the repository, with: {FETCH}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument(
            "--sample",
            action="store_true",
            help="use the sample text of the work in place of the corpus",
        )
        if name != "compare":
            added.add_argument(
                "--order",
                type=int,
                choices=(2, 3),
                default=3,
                help="2 for bigrams of tags, 3 for trigrams (the default)",
            )
        if name in ("evaluate", "compare"):
            added.add_argument(
                "--part",
                choices=("dev", "test"),
                default="test",
                help="the held-out part to measure on, default test",
            )
        return added

    tag = command("tag", "tag a sentence, or each line typed at a prompt")
    tag.add_argument("words", nargs="*", help="the sentence; without it, a prompt")
    tag.add_argument(
        "--table", action="store_true", help="one row per word at the prompt too"
    )
    command("evaluate", "accuracy, confusion matrix and mistakes beside the baseline")
    compare = command("compare", "the baseline, each addition to the model, and NLTK")
    compare.add_argument(
        "--nltk", action="store_true", help="also the two taggers of NLTK"
    )
    command("tune", "try other settings on the development part")
    commands.add_parser("demo", help="a scripted session that checks each step")

    argv = list(argv)
    if not [item for item in argv if item != "--no-color"]:
        argv.append("tag")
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
    command = {
        "tag": cmd_tag,
        "evaluate": cmd_evaluate,
        "compare": cmd_compare,
        "tune": cmd_tune,
        "demo": cmd_demo,
    }[args.command]
    try:
        return command(args, out, style)
    except CorpusMissing as missing:
        print(
            f"The corpus is not here: {missing} does not exist."
            f"\n  Fetch it from the root of the repository with: {FETCH}"
            "\n  Or use the sample text of the work with: --sample",
            file=out,
        )
        return 2
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except KeyboardInterrupt:
        print(file=out)
        return 130
