"""The terminal interface: python -m transformer [ask | train | generate | attention | compare | time | plot | demo]."""

import argparse
import os
import statistics
import sys
import time
from collections.abc import Sequence
from typing import TextIO

import torch

from transformer.corpora import CORPORA, FETCH, DatasetMissing
from transformer.evaluation import Ngrams, Score, score
from transformer.generation import generate
from transformer.model import Transformer
from transformer.plans import PLANS, Plan, changed, make_and_save
from transformer.render import (
    Style,
    attention_map,
    curve_lines,
    legend,
    score_table,
    strongest,
)
from transformer.storage import load
from transformer.tokens import KINDS, Tokens, visible
from transformer.training import Run

DEFAULT = "machado"
ORDERS = {"characters": (3, 5, 7), "subwords": (2, 3, 4)}


class ModelMissing(Exception):
    pass


def plan_of(args: argparse.Namespace, kind: str | None = None) -> Plan:
    return PLANS[args.corpus, kind or args.tokens]


def open_model(
    plan: Plan, out: TextIO, style: Style
) -> tuple[Transformer, Tokens, Run]:
    """The saved model. That of the village is trained now when it is not there: it takes seconds."""
    torch.set_num_threads(plan.settings.threads)
    if plan.path.is_file():
        return load(plan.path)
    if plan.corpus != "village":
        raise ModelMissing(
            f"There is no model in {plan.path}."
            f"\n  Train it with: ./run self-study/nlp/transformer run train --corpus {plan.corpus} --tokens {plan.tokens}"
            "\n  Or use the one of the invented text, trained in seconds, with: --corpus village"
        )
    print(style.dim("Training the model of the invented text."), file=out, flush=True)
    return make_and_save(plan)


def describe(model: Transformer, tokens: Tokens) -> str:
    c = model.config
    return (
        f"{c.layers} layers of {c.heads} heads, width {c.width}, context {c.context}, {tokens.size:,} {tokens.kind},"
        f" {model.parameters_count:,} parameters"
    )


def cmd_train(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    plan = changed(
        plan_of(args),
        **{
            name: getattr(args, name)
            for name in (
                *("vocabulary", "context", "width", "heads", "layers", "dropout"),
                *("steps", "batch", "rate", "seed", "threads"),
            )
        },
    )
    print(
        style.bold(f"{plan.tokens} of the corpus '{plan.corpus}'"), file=out, flush=True
    )

    def report(step: int, train: float, held: float) -> None:
        print(
            f"  step {step:>6,}   training {train:.4f}   validation {held:.4f}",
            file=out,
            flush=True,
        )

    model, tokens, run = make_and_save(plan, report)
    test = score(model, tokens, CORPORA[plan.corpus]().test)
    print(f"  {describe(model, tokens)}", file=out)
    print("\n".join(f"  {line}" for line in curve_lines(run.curve, run.best, style)), file=out)  # fmt: skip
    print(
        f"  test: {test.loss:.4f} nats per token, {test.bits_per_character:.3f} bits per character"
        f"\n  {run.seconds:.0f} s with {plan.settings.threads} threads; saved in {plan.path}",
        file=out,
    )
    return 0


def write(
    model: Transformer,
    tokens: Tokens,
    prompt: str,
    args: argparse.Namespace,
    seed: int,
    out: TextIO,
    style: Style,
) -> None:
    """Print a text while it is generated. The ids of a character may come one by one, so it waits for the whole of it."""
    print(style.bold(prompt), end="", file=out, flush=True)
    start, made, shown = [tokens.end_of_text, *tokens.encode(prompt)], [], ""
    for token in generate(
        model,
        start,
        args.length,
        args.temperature,
        args.top_k,
        seed,
        stop=tokens.end_of_text,
    ):
        made.append(token)
        text = tokens.decode(made)
        if not text.endswith("�"):
            print(text[len(shown) :], end="", file=out, flush=True)
            shown = text
    print(file=out)


def cmd_ask(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    model, tokens, _ = open_model(plan_of(args), out, style)
    print(
        style.dim(
            f"{describe(model, tokens)}. Type the beginning of a text, and the model goes on. An empty line ends."
        ),
        file=out,
    )
    seed = args.seed
    while True:
        print("> ", end="", file=out, flush=True)
        line = sys.stdin.readline().rstrip("\r\n")
        if not line:
            print(file=out)
            return 0
        write(model, tokens, line, args, seed, out, style)
        seed += 1


def cmd_generate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    model, tokens, _ = open_model(plan_of(args), out, style)
    for seed in range(args.seed, args.seed + args.count):
        if args.count > 1:
            print(style.dim(f"-- seed {seed}"), file=out)
        write(model, tokens, " ".join(args.prompt), args, seed, out, style)
    return 0


def cmd_attention(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    model, tokens, _ = open_model(plan_of(args), out, style)
    ids = [tokens.end_of_text, *tokens.encode(" ".join(args.text))]
    if len(ids) > model.config.context:
        raise ValueError(
            f"the text has {len(ids)} tokens, and the model sees {model.config.context}"
        )
    maps = model.attention_maps(torch.tensor([ids]))[:, 0].numpy()
    layers = [len(maps) - 1 if args.layer is None else args.layer - 1]
    heads = range(maps.shape[1]) if args.head is None else [args.head - 1]
    if layers[-1] >= len(maps) or heads[-1] >= maps.shape[1]:
        raise ValueError(f"the model has {describe(model, tokens)}")
    names = [visible(tokens, token) for token in ids]
    print(style.dim(legend()), file=out)
    for layer in layers:
        for head in heads:
            print(style.bold(f"\nlayer {layer + 1}, head {head + 1}"), file=out)
            lines = attention_map(maps[layer, head], names, names, style)
            print("\n".join(lines), file=out)
            print(
                f"the last position looks at {strongest(maps[layer, head], names, -1)}",
                file=out,
            )
    return 0


def compare(
    corpus_name: str, out: TextIO, style: Style
) -> list[tuple[str, str, Score]]:
    """The test text under the n-gram models and the transformers, with both kinds of tokens."""
    corpus = CORPORA[corpus_name]()
    rows: list[tuple[str, str, Score]] = []
    for kind in KINDS:
        model, tokens, _ = open_model(PLANS[corpus_name, kind], out, style)
        name = f"{tokens.size:,} {kind}"
        for order in ORDERS[kind]:
            ngrams = Ngrams(tokens, corpus.train, order)
            ngrams.choose_discount(corpus.validation)
            rows.append((f"{order}-gram", name, ngrams.score(corpus.test)))
        rows.append(("transformer", name, score(model, tokens, corpus.test)))
    return rows


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    rows = compare(args.corpus, out, style)
    print(f"The test part of {CORPORA[args.corpus]().name}\n", file=out)
    print("\n".join(score_table(rows, style)), file=out)
    return 0


def cmd_time(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """The time of the same text with and without the cache."""
    plan = plan_of(args)
    model, tokens, _ = open_model(plan, out, style)
    print(
        f"{describe(model, tokens)}\nmedian of {args.runs} runs, {plan.settings.threads} threads\n",
        file=out,
    )
    head = f"{'tokens':>7}{'without cache':>16}{'with cache':>13}{'ratio':>8}"
    print(style.bold(head), file=out)
    context = model.config.context
    for count in (context // 4, context // 2, context - 1, 2 * context):
        texts, seconds = [], []
        for cache in (False, True):
            taken = []
            for _ in range(args.runs):
                started = time.perf_counter()
                made = list(generate(model, [tokens.end_of_text], count, cache=cache))
                taken.append(time.perf_counter() - started)
            texts.append(made)
            seconds.append(statistics.median(taken))
        if texts[0] != texts[1]:
            print(style.red("the cache changed the text"), file=out)
            return 1
        print(
            f"{count:>7}{seconds[0]:>14.2f} s{seconds[1]:>11.2f} s{seconds[0] / seconds[1]:>7.1f}x",
            file=out,
        )
    print("\nThe text was the same with and without it.", file=out)
    return 0


def cmd_plot(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from transformer.plots import attention_chart, curves_chart

    plan = plan_of(args)
    model, tokens, run = open_model(plan, out, style)
    folder = plan.path.parent / "plots"
    title = f"{plan.tokens} of the corpus '{plan.corpus}'"
    text = args.text or CORPORA[plan.corpus]().test[0]
    ids = [tokens.end_of_text, *tokens.encode(text)][: min(48, model.config.context)]
    maps = model.attention_maps(torch.tensor([ids]))[:, 0].numpy()
    names = [visible(tokens, token) for token in ids]
    for path in (
        curves_chart(folder / f"{plan.path.stem}-losses.svg", run, title),
        attention_chart(folder / f"{plan.path.stem}-attention.svg", maps, names),
    ):
        print(f"wrote {path}", file=out)
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from transformer.demo import play

    return play(out, style)


COMMANDS = {
    "ask": cmd_ask,
    "train": cmd_train,
    "generate": cmd_generate,
    "attention": cmd_attention,
    "compare": cmd_compare,
    "time": cmd_time,
    "plot": cmd_plot,
    "demo": cmd_demo,
}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m transformer",
        description="A small transformer that learns to go on with a text. Without a command, a prompt asks for beginnings.",
        epilog=f"The text is fetched once, from the root of the repository, with: {FETCH}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def number(text: str) -> int:
        value = int(text)
        if value < 1:
            raise argparse.ArgumentTypeError("must be 1 or more")
        return value

    def command(name: str, text: str, tokens: bool = True) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument(
            "--corpus",
            choices=CORPORA,
            default=DEFAULT,
            help=f"the text, default {DEFAULT}; 'village' is invented and needs no file",
        )
        if tokens:
            added.add_argument(
                "--tokens", choices=KINDS, default="subwords", help="default subwords"
            )
        return added

    def drawing(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--temperature",
            type=float,
            default=0.8,
            help="below 1, the likely tokens become likelier; 0 always takes the best; default 0.8",
        )
        added.add_argument(
            "--top-k", type=number, help="draw among the k best tokens only"
        )
        added.add_argument(
            "--length", type=number, default=200, help="most tokens, default 200"
        )
        added.add_argument(
            "--seed", type=int, default=0, help="the same seed gives the same text"
        )

    drawing(command("ask", "a prompt that goes on with what you type"))
    train = command("train", "train the model of a text and save it")
    for name in (
        *("vocabulary", "context", "width", "heads", "layers"),
        *("steps", "batch", "threads"),
    ):
        train.add_argument(f"--{name}", type=number)
    train.add_argument("--dropout", type=float)
    train.add_argument("--rate", type=float, help="the highest learning rate")
    train.add_argument("--seed", type=int)
    added = command("generate", "go on with a text")
    drawing(added)
    added.add_argument("--count", type=number, default=1, help="how many texts")
    added.add_argument("prompt", nargs="*", help="the beginning, or nothing")
    added = command("attention", "draw where each position of a text looks")
    added.add_argument("--layer", type=number, help="default the last one")
    added.add_argument("--head", type=number, help="default all of the layer")
    added.add_argument("text", nargs="+")
    command("compare", "the test text under n-grams and transformers", tokens=False)
    added = command("time", "the time of a text with and without the cache")
    added.add_argument("--runs", type=number, default=5)
    added = command("plot", "write the losses and the attention as SVG files")
    added.add_argument("--text", help="the text of the attention maps")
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
    except DatasetMissing as error:
        print(
            f"{error}.\n  Fetch the text from the root of the repository with: {FETCH}"
            "\n  Or use the invented text with: --corpus village",
            file=out,
        )
        return 2
    except ModelMissing as error:
        print(error, file=out)
        return 2
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except KeyboardInterrupt:
        print(file=out)
        return 130
