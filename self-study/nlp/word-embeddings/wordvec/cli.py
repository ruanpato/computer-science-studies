"""The terminal interface: python -m wordvec [train | neighbours | analogy | evaluate | plot | gradients | gensim | demo]."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import TextIO

from wordvec import gradient_check
from wordvec.corpora import CORPORA, WORK, DatasetChanged, DatasetMissing
from wordvec.evaluation import (
    Score,
    chance_purity,
    group_cosines,
    purity,
    solve,
    total,
)
from wordvec.render import Style, analogy_table, percent, ranking, spark
from wordvec.runs import (
    PLANS,
    Plan,
    default_path,
    groups_of,
    learn,
    load_run,
    relations_of,
    save,
)
from wordvec.training import MODELS
from wordvec.vectors import UnknownWord, Vectors

GENSIM = WORK / "reference" / "gensim.json"


class VectorsMissing(Exception):
    pass


def plan_of(args: argparse.Namespace) -> Plan:
    """The plan of the corpus, with what the command line changes."""
    plan = PLANS[args.corpus].of(args.model)
    changes = {
        name: getattr(args, name)
        for name in (
            "size",
            "window",
            "negatives",
            "epochs",
            "subsample",
            "rate",
            "seed",
        )
        if getattr(args, name, None) is not None
    }
    settings = replace(plan.settings, **changes)
    others = {
        name: getattr(args, name)
        for name in ("words", "min_count")
        if getattr(args, name, None) is not None
    }
    return replace(plan, settings=settings, **others)


def vectors_path(args: argparse.Namespace) -> Path:
    return args.vectors or default_path(args.corpus, args.model)


def open_vectors(args: argparse.Namespace, out: TextIO, style: Style) -> Vectors:
    """The saved vectors. Those of the invented text are learned now when they are not there: it takes seconds."""
    path = vectors_path(args)
    if path.is_file():
        return Vectors.load(path)
    if args.vectors or args.corpus != "village":
        command = (
            "train" if args.corpus == "wikipedia" else f"train --corpus {args.corpus}"
        )
        if args.model != "skipgram":
            command += f" --model {args.model}"
        raise VectorsMissing(
            f"There are no vectors in {path}."
            f"\n  Learn them with: ./run self-study/nlp/word-embeddings run {command}"
            "\n  Or use those of the invented text, learned in seconds, with: --corpus village"
        )
    print(style.dim("Learning the vectors of the invented text."), file=out, flush=True)
    vectors, run = learn(plan_of(args))
    save(vectors, run, path)
    return vectors


def cmd_train(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    plan = plan_of(args)
    path = vectors_path(args)
    print(
        style.bold(f"{plan.settings.model} on the corpus '{plan.corpus}'"),
        file=out,
        flush=True,
    )
    vectors, run = learn(plan, lambda line: print(f"  {line}", file=out, flush=True))
    save(vectors, run, path)
    print(
        f"  loss {spark([loss for _, loss in run.curve][::4])}"
        f"\n  {run.examples:,} examples in {run.seconds:.0f} s"
        f"\n  saved {len(vectors):,} vectors of {vectors.matrix.shape[1]} numbers in {path}",
        file=out,
    )
    return 0


def answer(words: Sequence[str], vectors: Vectors, top: int, style: Style) -> list[str]:
    """The neighbours of one word, or the analogy of three."""
    words = [word.casefold() for word in words]
    if len(words) == 1:
        return [
            f"closest to {style.bold(words[0])}:",
            *ranking(vectors.neighbours(words[0], top), style),
        ]
    if len(words) == 2:
        return [
            f"cosine of {words[0]} and {words[1]}: {vectors.similarity(*words):.3f}"
        ]
    if len(words) == 3:
        a, b, c = words
        return [
            f"{a} is to {b} as {style.bold(c)} is to:",
            *ranking(vectors.analogy(a, b, c, top), style),
        ]
    return ["Type one word, two or three."]


def cmd_ask(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    vectors = open_vectors(args, out, style)
    example = "gato gatinho pato" if args.corpus == "village" else "frança paris itália"
    print(
        style.dim(
            f"{len(vectors):,} words. One word gives its neighbours, two their cosine, and three an analogy, as in"
            f" '{example}'. An empty line or Ctrl+D ends."
        ),
        file=out,
    )
    while True:
        print("> ", end="", file=out, flush=True)
        words = sys.stdin.readline().split()
        if not words:
            print(file=out)
            return 0
        try:
            lines = answer(words, vectors, args.top, style)
        except UnknownWord as error:
            lines = [f"{error}."]
        print("\n".join(lines), file=out)


def cmd_query(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    vectors = open_vectors(args, out, style)
    print("\n".join(answer(args.query, vectors, args.top, style)), file=out)
    return 0


def measures(vectors: Vectors, corpus: str, style: Style) -> list[str]:
    scores = solve(vectors, relations_of(corpus))
    lines = [*analogy_table(scores, style), ""]
    if not total(scores).asked:
        lines.insert(-1, "No question has vectors for its four words.")
    groups = groups_of(corpus)
    known = {
        name: tuple(word for word in group if word in vectors)
        for name, group in groups.items()
    }
    known = {name: group for name, group in known.items() if len(group) > 1}
    if len(known) < 2:
        return [*lines, "The words of the groups have no vectors."]
    words = sum(len(group) for group in known.values())
    same, different = group_cosines(vectors, known)
    return [
        *lines,
        style.bold(f"{words} words of {len(known)} groups ({', '.join(known)})"),
        f"  mean cosine in a group     {same:5.2f}",
        f"  mean cosine across groups  {different:5.2f}",
        f"  nearest word in the same group: {purity(vectors, known):.1%}, by chance {chance_purity(known):.1%}",
    ]


def cmd_evaluate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    vectors = open_vectors(args, out, style)
    print(f"{vectors_path(args).name}: {len(vectors):,} words\n", file=out)
    print("\n".join(measures(vectors, args.corpus, style)), file=out)
    return 0


def cmd_plot(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from wordvec.plots import write_plots

    vectors = open_vectors(args, out, style)
    run = load_run(vectors_path(args))
    for path in write_plots(args.out, vectors, run, args.corpus):
        print(f"wrote {path}", file=out)
    return 0


def cmd_gradients(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    head = f"{'model':<10}{'matrix':<8}{'entries':>8}{'largest entry':>15}{'largest difference':>20}"
    print(style.bold(head), file=out)
    worst = 0.0
    for model in MODELS:
        for found in gradient_check.check(model, args.seed or 0):
            worst = max(worst, found.difference / found.largest)
            print(
                f"{model:<10}{found.matrix:<8}{found.entries:>8}{found.largest:>15.4f}{found.difference:>20.1e}",
                file=out,
            )
    return 0 if worst < 1e-7 else 1


def cmd_gensim(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """The saved measures of gensim beside those of the vectors in build/."""
    saved = json.loads(GENSIM.read_text(encoding="utf-8"))
    groups = groups_of(args.corpus)
    head = f"{'vectors':<24}{'seconds':>8}{'analogies':>11}{'top 5':>8}{'baseline':>10}{'same group':>12}{'neighbours':>12}"
    print(
        f"gensim {saved['gensim']} and this work on the corpus '{args.corpus}'\n\n{style.bold(head)}",
        file=out,
    )
    for run in saved["runs"]:
        if run["corpus"] != args.corpus:
            continue
        score = total(
            Score(name, asked, asked, solved, within, baseline)
            for name, (asked, solved, within, baseline) in run["analogies"].items()
        )
        rows = [(f"gensim, {run['model']}", run["seconds"], score, run["purity"], "")]
        args.model = run["model"]
        path = default_path(args.corpus, args.model)
        if path.is_file() or args.corpus == "village":
            vectors = open_vectors(args, out, style)
            mine = load_run(path)
            shared = [
                len({word for word, _ in vectors.neighbours(word, 10)} & set(found))
                for word, found in run["neighbours"].items()
                if word in vectors
            ]
            rows.append(
                (
                    f"this work, {run['model']}",
                    mine.seconds if mine else 0.0,
                    total(solve(vectors, relations_of(args.corpus))),
                    purity(vectors, groups),
                    f"{sum(shared) / max(len(shared), 1):.1f} of 10",
                )
            )
        for name, seconds, score, same, shared_words in rows:
            print(
                f"{name:<24}{seconds:>8.0f}{percent(score.solved, score.asked):>11}"
                f"{percent(score.within, score.asked):>8}{percent(score.baseline, score.asked):>10}"
                f"{same:>12.1%}{shared_words:>12}".rstrip(),
                file=out,
            )
        if len(rows) == 1:
            print(
                f"{'this work, ' + run['model']:<24}  not trained yet: run train --model {run['model']}",
                file=out,
            )
    print(file=out)
    print(
        "same group: the words whose nearest word, among those of the groups, is of their group",
        "neighbours: how many of the ten nearest words are also those of gensim, on average",
        sep="\n",
        file=out,
    )
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from wordvec.demo import play

    return play(out, style)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m wordvec",
        description="Word vectors learned from a Portuguese text. Without a command, a prompt answers with the neighbours"
        " of a word or with an analogy.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument(
            "--corpus",
            choices=CORPORA,
            default="wikipedia",
            help="the text, default wikipedia; 'village' is invented and needs no file",
        )
        added.add_argument(
            "--model", choices=MODELS, default="skipgram", help="default skipgram"
        )
        added.add_argument(
            "--vectors",
            type=Path,
            help="a file of vectors, default build/<corpus>-<model>.txt",
        )
        return added

    def number(text: str) -> int:
        value = int(text)
        if value < 1:
            raise argparse.ArgumentTypeError("must be 1 or more")
        return value

    train = command("train", "learn the vectors of a text and save them")
    train.add_argument(
        "--words", type=number, help="how many words of Wikipedia to read"
    )
    train.add_argument(
        "--min-count", type=number, help="the occurrences that a word needs"
    )
    train.add_argument("--size", type=number, help="the numbers of a vector")
    train.add_argument("--window", type=number, help="the reach of the context")
    train.add_argument("--negatives", type=number, help="negative words per example")
    train.add_argument("--epochs", type=number, help="times to go through the text")
    train.add_argument(
        "--subsample", type=float, help="the threshold of subsampling, 0 for none"
    )
    train.add_argument("--rate", type=float, help="the first learning rate")
    train.add_argument("--seed", type=int, help="the seed of the random numbers")

    ask = command("ask", "a prompt for neighbours and analogies")
    neighbours = command("neighbours", "the words closest to a word")
    neighbours.add_argument("query", nargs=1, metavar="word")
    analogy = command("analogy", "a is to b as c is to which word")
    analogy.add_argument("query", nargs=3, metavar="word", help="a, b and c")
    for added in (ask, neighbours, analogy):
        added.add_argument("--top", type=number, default=8, help="answers, default 8")
    command("evaluate", "the analogies and the groups of words, beside baselines")
    plot = command("plot", "write the map of words and the curves of training")
    plot.add_argument(
        "--out", type=Path, default=Path("build/plots"), help="default build/plots"
    )
    gradients = commands.add_parser(
        "gradients", help="the gradients against finite differences"
    )
    gradients.add_argument("--seed", type=int, help="the seed of the random numbers")
    command("gensim", "the saved measures of gensim beside those of this work")
    commands.add_parser("demo", help="a scripted session that checks each step")

    argv = list(argv)
    if not [item for item in argv if item != "--no-color"]:
        argv.append("ask")
    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("give a command, or nothing at all for the prompt")
    return args


COMMANDS = {
    "train": cmd_train,
    "ask": cmd_ask,
    "neighbours": cmd_query,
    "analogy": cmd_query,
    "evaluate": cmd_evaluate,
    "plot": cmd_plot,
    "gradients": cmd_gradients,
    "gensim": cmd_gensim,
    "demo": cmd_demo,
}


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    out = out or sys.stdout
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return COMMANDS[args.command](args, out, style)
    except (DatasetMissing, DatasetChanged, VectorsMissing) as error:
        print(error, file=out)
        return 2
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except KeyboardInterrupt:
        print(file=out)
        return 130
