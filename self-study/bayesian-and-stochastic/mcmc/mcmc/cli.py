"""The terminal interface: python -m mcmc models | sample | tune | compare | pymc | explore | balance | plot |
demo."""

import argparse
import os
import sys
import time
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from markov.chain import Chain
from markov.render import Style, comparison_table, matrix_table, number, table
from markov.stationary import balance_gap, by_linear_solve
from mcmc import diagnostics
from mcmc.finite import snacks
from mcmc.models import MODELS, Model, load_model, surface
from mcmc.reference import LIMIT, against_pymc, load_reference
from mcmc.render import correlogram, density_map, trace
from mcmc.report import SAMPLERS, Plan, comparisons, health, race, sample
from mcmc.samplers import Run

EXAMPLES = """examples:
  python -m mcmc sample mugs
  python -m mcmc sample pastel --sampler gibbs
  python -m mcmc sample hills --scale 0.3         (chains that never meet)
  python -m mcmc tune shelf
  python -m mcmc compare ridge
  python -m mcmc explore ridge --sampler hmc
"""


def models_report(style: Style) -> list[str]:
    lines: list[str] = []
    for name in MODELS:
        model = load_model(name)
        lines += [*([""] if lines else []), style.bold(name), model.about]
        rows = []
        for quantity, exact in zip(model.quantities, model.exact, strict=True):
            low, high = exact.interval()
            rows.append((quantity, *map(number, (exact.mean, exact.sd, low, high))))
        lines += ["", *table(("exact", "mean", "sd", "2.5%", "97.5%"), rows, style)]
    return lines


def describe(plan: Plan, run: Run) -> str:
    size = f"{run.chains} chains of {run.draws.shape[1]:,} draws after {plan.warmup:,} of warm-up, seed {plan.seed}"
    if plan.sampler == "gibbs":
        return f"gibbs, {size}"
    return (
        f"{plan.sampler}, {size}; scale {run.scale:.3g}, {run.acceptance:.1%} accepted"
    )


def health_table(model: Model, run: Run, style: Style) -> list[str]:
    found = health(model, run)
    rows = [
        (
            one.name,
            f"{one.effective:,.0f}",
            f"{one.rhat:.4f}",
            f"{one.rank_rhat:.4f}",
            f"{one.lag_one:.3f}",
        )
        for one in found
    ]
    header = ("", "effective draws", "R-hat", "rank R-hat", "lag 1")
    lines = table(header, rows, style)
    if all(one.good for one in found):
        lines.append(
            style.green(
                "R-hat is below 1.01 and there are 400 effective draws or more."
            )
        )
    else:
        lines.append(
            style.red(
                "R-hat is 1.01 or more, or the effective draws are below 400: do not use these draws."
            )
        )
    return lines


def sample_report(model: Model, plan: Plan, style: Style) -> list[str]:
    run = sample(model, plan)
    values = model.natural(run.draws)
    lines = [describe(plan, run), ""]
    for k, name in enumerate(model.quantities):
        lines += [style.bold(f"Trace of {name}"), *trace(values[..., k], style), ""]
    rho = diagnostics.autocorrelation(values[..., 0], 50)
    lines += [style.bold(f"Autocorrelation of {model.quantities[0]}")]
    lines += [*correlogram(rho, (1, 2, 5, 10, 20, 50), style), ""]
    lines += [*health_table(model, run, style), ""]
    lines += comparison_table(comparisons(model, run), style)
    return lines


def tune_report(
    model: Model, plan: Plan, scales: Sequence[float], style: Style
) -> list[str]:
    """What the size of the proposal does: too small and the chain crawls, too large and it stays where it is."""
    rows = []
    for scale in scales:
        run = sample(
            model,
            Plan("metropolis", plan.chains, plan.draws, plan.warmup, scale, plan.seed),
        )
        found = health(model, run)
        rows.append(
            (
                f"{scale:g}",
                f"{run.acceptance:.1%}",
                f"{max(one.lag_one for one in found):.3f}",
                f"{min(one.effective for one in found):,.0f}",
                f"{max(one.rhat for one in found):.3f}",
            )
        )
    best = max(range(len(rows)), key=lambda k: float(rows[k][3].replace(",", "")))
    title = (
        f"{plan.chains} chains of {plan.draws:,} draws for each scale, seed {plan.seed}"
    )
    header = ("scale", "accepted", "lag 1", "effective draws", "R-hat")
    lines = [style.bold(title), *table(header, rows, style)]
    lines[2 + best] = style.green(lines[2 + best])
    return [*lines, f"The most effective draws: scale {rows[best][0]}."]


def compare_report(
    model: Model, plan: Plan, style: Style, timed: bool = True
) -> list[str]:
    results = race(model, plan)
    rows = []
    for one in results:
        row = [
            one.sampler,
            f"{one.run.acceptance:.1%}",
            f"{one.effective:,.0f}",
            f"{one.rhat:.4f}",
            f"{one.run.evaluations * one.run.chains:,}",
            f"{one.per_thousand:,.1f}",
        ]
        rows.append([*row, f"{one.seconds:.2f}"] if timed else row)
    header = [
        "sampler", "accepted", "effective draws", "R-hat", "evaluations", "per 1,000",
    ]  # fmt: skip
    total = plan.chains * plan.draws
    title = f"{total:,} draws of {model.name} from each sampler, seed {plan.seed}"
    lines = [style.bold(title)]
    lines += table([*header, "seconds"] if timed else header, rows, style)
    if len(results) < len(SAMPLERS):
        lines.append(f"No Gibbs sampler: {model.no_gibbs}.")
    return lines


def pymc_report(seed: int, style: Style) -> list[str]:
    """Metropolis, the exact answer and the saved summaries of PyMC, one row for each number."""
    reference = load_reference()
    lines = against_pymc(reference, seed)
    settings, versions = reference["settings"], reference["versions"]
    size = f"{settings['chains']} chains of {settings['draws']:,} draws"
    theirs = f"{settings['sampler']}, {size}, seed {settings['seed']}"
    names = {"low": "2.5%", "high": "97.5%"}
    rows = [
        (
            f"{one.model}: {names.get(one.statistic, one.statistic)} of {one.quantity}",
            number(one.exact),
            number(one.ours.value),
            number(one.theirs.value),
            f"{one.distance:.2f}",
        )
        for one in lines
    ]
    header = ("", "exact", "this work", "PyMC", "apart")
    found = [
        f"This work: Metropolis, 4 chains of 20,000 draws, seed {seed}.",
        f"PyMC {versions['pymc']}: {theirs}, saved by reference/run_pymc.py.",
        "",
        *table(header, rows, style),
    ]
    wrong = [row[0] for row, one in zip(rows, lines, strict=True) if not one.agrees]
    if wrong:
        text = f"More than {LIMIT} standard errors apart: {', '.join(wrong)}."
        return [*found, style.red(text)]
    text = f"This work and PyMC are within {LIMIT} standard errors of their difference."
    return [*found, style.green(text)]


def balance_report(style: Style) -> list[str]:
    chain, target = snacks()
    flow = Chain(chain.states, chain.transition).transition * target[:, None]
    lines = [
        "Sir Pounce picks a snack with weights 1, 2 and 3. Metropolis proposes one of the other two, and accepts",
        "with probability min(1, weight of the new one / weight of the old one).",
        "",
        *matrix_table(chain, style),
        "",
        style.bold("The flow from each row to each column, target * probability"),
    ]
    rows = [
        (state, *(number(value) for value in row))
        for state, row in zip(chain.states, flow, strict=True)
    ]
    lines += table(("from \\ to", *chain.states), rows, style)
    pi = by_linear_solve(chain.transition)
    shares = "  ".join(f"{s} {p:.4f}" for s, p in zip(chain.states, pi, strict=True))
    lines += [
        "",
        f"The table is symmetric up to {balance_gap(chain.transition, target):.0e}: detailed balance.",
        f"Stationary distribution by linear solve: {shares}.",
        "Weights over their sum:                  "
        + "  ".join(f"{s} {p:.4f}" for s, p in zip(chain.states, target, strict=True))
        + ".",
    ]
    return lines


def explore(
    model: Model, plan: Plan, steps: int, delay: float, out: TextIO, style: Style
) -> None:
    """One chain on the map of the density, redrawn in place on a terminal; elsewhere, only the last frame."""
    chart = surface(model, 70, 24)
    warm = Plan(plan.sampler, 1, steps, plan.warmup, plan.scale, plan.seed)
    run = sample(model, warm)
    places = run.draws[0]
    height = 0
    frames = range(1, steps + 1) if delay > 0 else [steps]
    for frame in frames:
        if height:
            print(f"\033[{height}A\033[J", end="", file=out)
        stays = int((np.diff(places[:frame], axis=0) == 0).all(axis=1).sum())
        lines = [
            style.bold(f"{plan.sampler} on {model.name}, draw {frame} of {steps}"),
            *density_map(chart, places[:frame], style),
            f"'@' now, '+' the last draws, 'o' the older ones; {stays} draws stayed where they were.",
        ]
        print("\n".join(lines), file=out, flush=True)
        height = len(lines)
        if delay > 0 and frame < steps:
            time.sleep(delay)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m mcmc",
        description="Markov chain Monte Carlo from scratch, on posteriors whose exact answer is known.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)
    known = ", ".join(MODELS)

    def command(name: str, text: str, default: str = "") -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        if default:
            added.add_argument(
                "model", nargs="?", default=default, help=f"{known}; default {default}"
            )
            added.add_argument(
                "--warmup",
                type=int,
                default=1000,
                help="draws to throw away, default 1000",
            )
            added.add_argument(
                "--seed", type=int, default=2026, help="seed of the draws, default 2026"
            )
        return added

    def sampler(added: argparse.ArgumentParser, default: str) -> None:
        added.add_argument(
            "--sampler", choices=SAMPLERS, default=default, help=f"default {default}"
        )
        added.add_argument(
            "--scale",
            type=float,
            help="fix the size of the proposal instead of tuning it",
        )

    command("models", "the models and their exact answers")
    many = []
    one = command(
        "sample", "draw from a posterior and compare with the exact one", "mugs"
    )
    sampler(one, "metropolis")
    many.append(one)
    tune = command("tune", "what the size of the proposal does to Metropolis", "mugs")
    tune.add_argument(
        "--scales",
        type=float,
        nargs="+",
        default=[0.05, 0.2, 0.6, 1.2, 2.4, 5, 10, 30],
        help="the scales to try",
    )
    many.append(tune)
    many.append(command("compare", "every sampler on the same model", "ridge"))
    for added in many:
        added.add_argument("--chains", type=int, default=4, help="default 4")
        added.add_argument(
            "--draws", type=int, default=5000, help="draws of each chain, default 5000"
        )
    walk = command("explore", "watch a chain on the map of a density", "ridge")
    sampler(walk, "metropolis")
    walk.add_argument(
        "--steps", type=int, default=150, help="draws to show, default 150"
    )
    walk.add_argument(
        "--delay", type=float, default=0.08, help="seconds between draws on a terminal"
    )
    saved = command(
        "pymc", "the posteriors of PyMC, saved, beside the ones of this work"
    )
    saved.add_argument(
        "--seed", type=int, default=2026, help="seed of this work, default 2026"
    )
    command("balance", "detailed balance of Metropolis on three states")
    plot = command("plot", "write the SVG charts, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")
    plot.add_argument("--seed", type=int, default=2026, help="default 2026")
    command("demo", "a scripted session that checks each scene")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    least = {"chains": 2, "draws": 100, "warmup": 0, "seed": 0, "steps": 2, "delay": 0}
    for name, low in least.items():
        value = getattr(args, name, None)
        if value is not None and value < low:
            raise ValueError(f"--{name} must be {low} or more, not {value}")


def run(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    check_numbers(args)
    if args.command == "models":
        lines = models_report(style)
    elif args.command == "pymc":
        lines = pymc_report(args.seed, style)
    elif args.command == "balance":
        lines = balance_report(style)
    elif args.command == "plot":
        try:
            from mcmc.plots import write_plots
        except ImportError:
            print(
                "The charts need matplotlib, which is not installed. "
                "Install it with 'pip install matplotlib', or run the command in the container.",
                file=out,
            )
            return 3
        lines = [
            f"wrote {path.as_posix()}" for path in write_plots(args.out, args.seed)
        ]
    else:
        model = load_model(args.model)
        plan = Plan(
            getattr(args, "sampler", "metropolis"),
            getattr(args, "chains", 1),
            getattr(args, "draws", 0),
            args.warmup,
            getattr(args, "scale", None),
            args.seed,
        )
        if args.command == "explore":
            delay = args.delay if style.enabled else 0
            explore(model, plan, args.steps, delay, out, style)
            return 0
        if args.command == "sample":
            lines = sample_report(model, plan, style)
        elif args.command == "tune":
            lines = tune_report(model, plan, args.scales, style)
        else:
            lines = compare_report(model, plan, style)
    print("\n".join(lines), file=out)
    return 0


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from mcmc.demo import play

        return play(out, style)
    try:
        return run(args, out, style)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
