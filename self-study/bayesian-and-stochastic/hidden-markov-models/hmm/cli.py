"""The terminal interface: python -m hmm models | likelihood | decode | trellis | sample | learn | plot | demo."""

import argparse
import os
import sys
import time
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from hmm.brute_force import enumerate_paths
from hmm.decoding import decode, path_log_probability, posterior_decoding
from hmm.inference import (
    backward_log,
    forward_log,
    forward_scaled,
    log_likelihood,
    log_sum,
    posteriors,
)
from hmm.learning import aligned, best_of_restarts
from hmm.model import Model, load_model, model_names, safe_log
from hmm.render import (
    Style,
    history_chart,
    initials,
    model_tables,
    number,
    position_table,
    strips,
    trellis,
)

DEFAULT_SEQUENCES = {
    "weather": ["nap", "box", "splash"],
    "coffee": ["silence", "silence", "beep", "beep"],
    "dice": ["2", "5", "6", "6", "6", "4", "1", "3"],
}
TABLED = 12  # observations that fit in a table or in the trellis
ENUMERATED = 20_000  # paths that a report enumerates without making the reader wait


def probability(log_value: float) -> str:
    """P and ln P; a probability below the smallest double is only shown as a logarithm."""
    value = np.exp(log_value)
    shown = (
        number(float(value)) if value > 0 or log_value == -np.inf else "below 1e-308"
    )
    return f"{shown}  (ln {log_value:.6f})"


def likelihood_report(
    model: Model, observations: np.ndarray, style: Style
) -> list[str]:
    """Problem 1: forward and backward, scaled and in logarithms, and the enumeration when it is short."""
    b = model.likelihoods(observations)
    tables = [safe_log(table) for table in (model.initial, model.transition, b)]
    log_alpha, log_p = forward_log(*tables)
    log_beta = backward_log(*tables[1:])
    scaled = forward_scaled(model.initial, model.transition, b)
    lines: list[str] = []
    if len(observations) <= TABLED:
        columns = [
            ("alpha, forward", np.exp(log_alpha)),
            ("beta, backward", np.exp(log_beta)),
        ]
        lines += [*position_table(model, observations, columns, style), ""]
    from_beta = float(log_sum(tables[0] + tables[2][0] + log_beta[0]))
    paths = len(model.states) ** len(observations)
    lines += [
        f"{'forward, last row added up':<30}{probability(log_p)}",
        f"{'forward with scaling':<30}{probability(scaled.log_likelihood)}",
        f"{'backward, first row':<30}{probability(from_beta)}",
    ]
    if paths <= ENUMERATED:
        total = enumerate_paths(model.initial, model.transition, b).likelihood
        name = f"all {paths} paths, one by one"
        lines.append(f"{name:<30}{probability(float(safe_log(np.array(total))))}")
    else:
        n, length = len(model.states), len(observations)
        lines.append(f"Enumerating the {n}^{length} paths would take too long.")
    return lines


def decode_report(
    model: Model,
    observations: np.ndarray,
    style: Style,
    truth: np.ndarray | None = None,
) -> list[str]:
    """Problem 2: the Viterbi path and the state-by-state choice, in a table or, when long, in strips."""
    best = decode(model, observations)
    choice, gamma = posterior_decoding(model, observations)
    lines: list[str] = []
    if len(observations) <= TABLED:
        lines += position_table(
            model, observations, [("posterior P(state | all)", gamma)], style, choice
        )
        lines += ["", f"{'Viterbi':<11}{' '.join(model.states[i] for i in best.path)}"]
        lines.append(f"{'':<11}P(path, sequence) = {probability(best.log_probability)}")
        lines.append(f"{'Posterior':<11}{' '.join(model.states[i] for i in choice)}")
        other = path_log_probability(model, observations, choice)
        lines.append(f"{'':<11}P(path, sequence) = {probability(other)}")
        if other == -np.inf:
            lines.append(
                f"{'':<11}"
                + style.red(
                    "This path is impossible: the states were chosen one by one."
                )
            )
        if truth is not None:
            lines.append(f"{'Truth':<11}{' '.join(model.states[i] for i in truth)}")
    else:
        letters, marks = initials(model.states), initials(model.symbols)
        rows = [("sees", [marks[k] for k in observations])]
        if truth is not None:
            rows.append(("truth", [letters[i] for i in truth]))
        rows.append(("Viterbi", [letters[i] for i in best.path]))
        rows.append(("posterior", [letters[i] for i in choice]))
        lines += strips(rows, style)
        names = ", ".join(
            f"{letter} = {state}"
            for letter, state in zip(letters, model.states, strict=True)
        )
        lines += ["", f"{names}; ln P(path, sequence) = {best.log_probability:.6f}"]
    if truth is not None:
        for name, path in (("Viterbi", best.path), ("posterior", choice)):
            right = int((path == truth).sum())
            lines.append(
                f"{name} is right in {right} of {len(truth)} positions ({right / len(truth):.1%})"
            )
    return lines


def learn_report(
    model: Model,
    length: int,
    restarts: int,
    iterations: int,
    seed: int,
    style: Style,
) -> list[str]:
    """Problem 3: Baum-Welch on a sequence drawn from the model, and what it learned beside the truth."""
    rng = np.random.default_rng(seed)
    _, observations = model.sample(length, rng)
    best, fits = best_of_restarts(
        model.states, model.symbols, [observations], restarts, rng, iterations, 1e-4
    )
    lines = [
        (
            f"{length} symbols drawn from the true model with seed {seed}; "
            f"{restarts} random starting models."
        ),
        "",
        style.bold(f"{'restart':>9}  {'iterations':>10}  {'ln P(data)':>14}  stopped"),
    ]
    for index, fit in enumerate(fits, 1):
        reason = "converged" if fit.converged else "at the limit"
        line = f"{index:>9}  {len(fit.history) - 1:>10}  {fit.history[-1]:>14.6f}  {reason}"
        lines.append(style.green(line) if fit is best else line)
    reference = log_likelihood(model, observations)
    lines.append(f"{'true':>9}  {'':>10}  {reference:>14.6f}")
    learned = aligned(best.model, model)
    lines += ["", "The best restart:", *history_chart(best.history, style)]
    lines += ["", "True model:", *model_tables(model, style)]
    lines += ["", "Learned model, states matched by their emissions:"]
    lines += model_tables(learned, style)
    gaps = [
        float(np.abs(getattr(learned, name) - getattr(model, name)).max())
        for name in ("transition", "emission")
    ]
    lines += [
        "",
        f"Largest error: {gaps[0]:.4f} in a transition, {gaps[1]:.4f} in an emission.",
    ]
    return lines


def show_trellis(
    model: Model, observations: np.ndarray, delay: float, out: TextIO, style: Style
) -> None:
    """One frame for each position, then the best path read backwards; redrawn in place on a terminal."""
    decoded = decode(model, observations)
    length = len(observations)
    height = 0
    for frame in range(1, length + 2):
        finished = frame > length
        if height and delay > 0:
            print(f"\033[{height}A\033[J", end="", file=out)
        elif height:
            print(file=out)
        lines = trellis(
            model, observations, decoded, style, min(frame, length), show_path=finished
        )
        if finished:
            names = " ".join(model.states[i] for i in decoded.path)
            lines += ["", f"Read backwards from the best last node: {names}"]
        else:
            lines += ["", f"t = {frame}: each node keeps its best arrival."]
        print("\n".join(lines), file=out, flush=True)
        height = len(lines)
        if delay > 0 and not finished:
            time.sleep(delay)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m hmm",
        description="Hidden Markov models: how likely a sequence is, which states explain it, and how to "
        "learn the model from it.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        if name not in ("models", "demo"):
            added.add_argument(
                "--model",
                default="dice" if name in ("learn", "plot") else "weather",
                help=f"{', '.join(model_names())} or a .json file",
            )
        return added

    def sequence(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "symbols", nargs="*", help="the observations, such as: nap box splash"
        )

    def seed(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--seed", type=int, default=2026, help="seed of the draws, default 2026"
        )

    command("models", "the models that come with the program")
    sequence(command("likelihood", "how likely a sequence is: forward and backward"))
    decode_command = command(
        "decode", "the hidden states: Viterbi and posterior decoding"
    )
    sequence(decode_command)
    decode_command.add_argument(
        "--sample",
        type=int,
        metavar="LENGTH",
        help="decode a sequence drawn from the model, beside the true states",
    )
    seed(decode_command)
    trellis_command = command("trellis", "the trellis of Viterbi, one step at a time")
    sequence(trellis_command)
    trellis_command.add_argument(
        "--delay",
        type=float,
        default=0.8,
        help="seconds between steps on a terminal, default 0.8; 0 prints every step below the last",
    )
    sample_command = command("sample", "a sequence drawn from a model")
    sample_command.add_argument("--length", type=int, default=60, help="default 60")
    seed(sample_command)
    for name, text in (
        ("learn", "Baum-Welch on a sequence drawn from a known model"),
        ("plot", "write the SVG charts, with matplotlib"),
    ):
        added = command(name, text)
        added.add_argument(
            "--length", type=int, default=2000, help="symbols to draw, default 2000"
        )
        added.add_argument(
            "--restarts", type=int, default=4, help="random starting models, default 4"
        )
        added.add_argument(
            "--iterations", type=int, default=200, help="at most this many, default 200"
        )
        seed(added)
        if name == "plot":
            added.add_argument(
                "--out",
                default="build/plots",
                help="folder of the charts, default build/plots",
            )
    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    for name in ("length", "restarts", "iterations", "sample"):
        value = getattr(args, name, None)
        if value is not None and value < 1:
            raise ValueError(f"--{name} must be at least 1, not {value}")
    if getattr(args, "seed", 0) < 0:
        raise ValueError(f"--seed must be 0 or more, not {args.seed}")
    if getattr(args, "delay", 0) < 0:
        raise ValueError(f"--delay must be 0 or more, not {args.delay}")


def observed(args: argparse.Namespace, model: Model) -> np.ndarray:
    symbols = args.symbols or DEFAULT_SEQUENCES.get(args.model)
    if not symbols:
        raise ValueError(
            f"write the observations after the options; the symbols are {', '.join(model.symbols)}"
        )
    return model.encode(symbols)


def run(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    def show(lines: list[str]) -> None:
        print("\n".join(lines), file=out)

    check_numbers(args)
    if args.command == "models":
        for index, name in enumerate(model_names()):
            model = load_model(name)
            show([*([""] if index else []), style.bold(name), model.about])
            show(["", *model_tables(model, style)])
        return 0
    model = load_model(args.model)
    if args.command == "likelihood":
        show(likelihood_report(model, observed(args, model), style))
    elif args.command == "decode":
        truth = None
        if args.sample:
            if args.symbols:
                raise ValueError("give either the observations or --sample, not both")
            truth, observations = model.sample(
                args.sample, np.random.default_rng(args.seed)
            )
        else:
            observations = observed(args, model)
        show(decode_report(model, observations, style, truth))
    elif args.command == "trellis":
        observations = observed(args, model)
        if len(observations) > TABLED:
            raise ValueError(
                f"the trellis shows at most {TABLED} observations; use decode for longer sequences"
            )
        show_trellis(
            model, observations, args.delay if style.enabled else 0, out, style
        )
    elif args.command == "sample":
        states, observations = model.sample(
            args.length, np.random.default_rng(args.seed)
        )
        show([" ".join(model.symbols[k] for k in observations)])
        show([style.dim("states: " + " ".join(model.states[i] for i in states))])
    elif args.command == "learn":
        show(
            learn_report(
                model, args.length, args.restarts, args.iterations, args.seed, style
            )
        )
    elif args.command == "plot":
        try:
            from hmm.plots import write_plots
        except ImportError:
            print(
                "The charts need matplotlib, which is not installed. "
                "Install it with 'pip install matplotlib', or run the command in the container.",
                file=out,
            )
            return 3
        rng = np.random.default_rng(args.seed)
        _, observations = model.sample(args.length, rng)
        _, fits = best_of_restarts(
            model.states,
            model.symbols,
            [observations],
            args.restarts,
            rng,
            args.iterations,
            1e-4,
        )
        truth, short = model.sample(200, rng)
        gamma = posteriors(
            model.initial, model.transition, model.likelihoods(short)
        ).gamma
        for path in write_plots(
            model,
            fits,
            log_likelihood(model, observations),
            truth,
            decode(model, short).path,
            gamma,
            args.out,
        ):
            show([f"wrote {path.as_posix()}"])
    return 0


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from hmm.demo import play

        return play(out, style)
    try:
        return run(args, out, style)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
