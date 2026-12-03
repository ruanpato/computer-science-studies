"""The command line: a controller drawn, followed step by step, measured, checked, simulated and plotted."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import numpy as np

from fuzzy import exact, render, stall
from fuzzy.analysis import (
    exact_centroid,
    largest_fall,
    largest_rise,
    sampling_errors,
    surface,
)
from fuzzy.check import check as check_rules
from fuzzy.inference import METHODS, POINTS, Grid, Inference, NoRuleFires, defuzzify, infer
from fuzzy.language import LanguageError, number, parse_controller, plain
from fuzzy.model import Controller
from fuzzy.render import Palette, amount, fraction, table, wants_color

DESCRIPTION = """\
A fuzzy controller with Mamdani inference. Words such as warm and sticky are fuzzy sets, the rules are lines
of text such as "if temperature is warm and humidity is sticky then fan is brisk", and every step between the
readings and the output can be seen."""

EXAMPLES = """\
examples:
  python -m fuzzy show controllers/brigadeiro-stall.fuzzy
  python -m fuzzy infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55
  python -m fuzzy sweep controllers/brigadeiro-split.fuzzy humidity temperature=27
  python -m fuzzy surface controllers/brigadeiro-stall.fuzzy
  python -m fuzzy monotone controllers/brigadeiro-*.fuzzy
  python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy
  python -m fuzzy plot controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55

The format of the files is in README.md. --no-color or the NO_COLOR variable turns colours off."""


class UsageError(Exception):
    """Something the person at the keyboard can fix; the message says how."""


# Reading the arguments


def load(path: str) -> Controller:
    try:
        return parse_controller(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        raise UsageError(f"cannot read {path}: {error.strerror}") from None
    except UnicodeDecodeError:
        raise UsageError(f"{path} is not a text file in UTF-8") from None
    except LanguageError as error:
        lines = (f"{path}:{m.line}: {m.text}" for m in error.mistakes)
        raise UsageError("\n".join(lines)) from None


def read_values(texts: list[str], controller: Controller, names: list[str]) -> dict[str, Fraction]:
    """'temperature=28' and so on: one reading for each of the names."""
    values: dict[str, Fraction] = {}
    for text in texts:
        name, separator, value = text.lower().partition("=")
        if not separator:
            raise UsageError(f"{text!r} is not a reading; write it as {names[0]}=28")
        if name not in names:
            raise UsageError(f"there is no reading {name!r} to give; there is: {', '.join(names)}")
        if name in values:
            raise UsageError(f"{name} is given twice")
        try:
            values[name] = number(value)
        except ValueError as error:
            raise UsageError(f"{name}: {error}") from None
    for name in names:
        if name not in values:
            variable = controller.by_name[name]
            raise UsageError(
                f"the reading of {name} is missing; write {name}=N, with N from "
                f"{plain(variable.low)} to {plain(variable.high)}"
            )
    return values


def readings(args: argparse.Namespace, controller: Controller) -> dict[str, Fraction]:
    return read_values(args.readings, controller, [v.name for v in controller.inputs])


def follow(args: argparse.Namespace, controller: Controller) -> Inference:
    method = getattr(args, "method", "centroid")
    points = getattr(args, "points", POINTS)
    try:
        return infer(controller, readings(args, controller), method, points)
    except ValueError as error:
        raise UsageError(str(error)) from None
    except NoRuleFires as error:
        raise UsageError(f"{error}; 'check' shows where that happens") from None


def whole(low: int, high: int) -> Callable[[str], int]:
    def read(text: str) -> int:
        if not text.isascii() or not text.isdecimal() or not low <= int(text) <= high:
            raise argparse.ArgumentTypeError(f"{text!r} is not a whole number from {low} to {high}")
        return int(text)

    return read


# The commands


def title(controller: Controller, path: str, p: Palette) -> str:
    return p.paint("bold", controller.title or Path(path).stem)


def show(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    print(title(controller, args.controller, p))
    for variable in (*controller.inputs, controller.output):
        kind = "output" if variable is controller.output else "input"
        unit = f" in {variable.unit}" if variable.unit else ""
        print("\n  " + p.paint("head", f"{kind} {variable.name}{unit}"))
        print("\n".join(f"    {line}" for line in render.sets(variable, p)))
    print("\n  " + p.paint("head", "rules"))
    for i, rule in enumerate(controller.rules, start=1):
        print(f"  {i:>3}. {controller.rule_text(rule)}")
    if controller.otherwise is not None:
        print(f"       otherwise {plain(controller.otherwise)}")


def show_inference(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    result = follow(args, controller)
    output = controller.output
    print(title(controller, args.controller, p))

    print(p.paint("head", "\n1. Fuzzify: how much each reading belongs to each set"))
    for variable in controller.inputs:
        said, used = result.readings[variable.name], result.used[variable.name]
        note = f", outside the universe, so {plain(used)} is used" if said != used else ""
        print(f"  {variable.name} = {amount(said, variable.unit)}{note}")
        for item in variable.sets:
            print(f"    {item.name}: {fraction(result.degrees[variable.name, item.name])}")

    print(p.paint("head", "\n2. Evaluate the rules: 'and' is the smaller degree, 'or' the larger"))
    for i, firing in enumerate(result.firings, start=1):
        text = f"{i:>3}. {controller.rule_text(firing.rule)}: {fraction(firing.strength)}"
        print(text if firing.strength else p.paint("dim", text))

    print(p.paint("head", f"\n3. Clip: each set of {output.name} is cut at its strongest rule"))
    names = max(len(item.name) for item in output.sets)
    xs = output.grid(render.WIDTH)
    together = np.zeros(len(xs))
    for item in output.sets:
        height = result.heights[item.name]
        clipped = np.minimum(item.sample(xs), float(height))
        together = np.maximum(together, clipped)
        print(f"  {item.name.ljust(names)} |{render.curve(clipped)}| {fraction(height)}")

    print(p.paint("head", "\n4. Aggregate: the highest of the clipped sets"))
    print(f"  {' ' * names} |{render.curve(together)}|")
    print(f"  {' ' * names}  {render.scale(output)}")
    if result.by_default:
        print(p.paint("warm", "  no rule fires, so there is no curve"))
        print(p.paint("head", "\n5. Defuzzify: without a curve, the 'otherwise' of the file"))
        print(f"  {output.name} = {p.paint('bold', amount(result.output, output.unit))}")
        return
    parts = exact.pieces(output, result.heights)
    rows = [
        [f"{float(x):.4f}" for x in (q.start, q.end, q.first, q.last, q.area, q.moment)]
        for q in parts
    ]
    area, moment = sum(q.area for q in parts), sum(q.moment for q in parts)
    rows.append(["", "", "", "total", f"{float(area):.4f}", f"{float(moment):.4f}"])
    print("\n  as straight pieces, with the height at both ends of each one:\n")
    print(table(("from", "to", "height", "to", "area", "moment"), rows, ">>>>>>", p))

    print(p.paint("head", f"\n5. Defuzzify: {METHODS[args.method]}"))
    print(f"  {output.name} = {p.paint('bold', amount(result.output, output.unit))}")
    if args.method == "centroid":
        true = exact_centroid(result)
        print(f"  from {args.points} points of the curve: {result.output:.6f}")
        print(f"  from the pieces, moment / area: {float(true):.6f}, exactly {true}")


def sweep(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    name = args.input.lower()
    if name not in controller.by_name:
        names = ", ".join(v.name for v in controller.inputs)
        raise UsageError(f"there is no input {name!r}; there is: {names}")
    others = [v.name for v in controller.inputs if v.name != name]
    if not others and args.readings:
        raise UsageError(f"{name} is the only input, so there is nothing else to fix")
    fixed = read_values(args.readings, controller, others) if others else {}
    grid, output = Grid(controller), controller.output
    low, high = (
        float(end) for end in (controller.by_name[name].low, controller.by_name[name].high)
    )
    values = np.linspace(low, high, args.steps)
    still = {key: np.full(args.steps, float(value)) for key, value in fixed.items()}
    outputs = grid.outputs({name: values, **still}, args.method)
    where = ", ".join(f"{key} = {plain(value)}" for key, value in fixed.items())
    print(title(controller, args.controller, p))
    print(f"  {output.name} as {name} grows" + (f", with {where}" if where else ""))
    print()
    before = None
    for value, result in zip(values, outputs, strict=True):
        left = f"  {value:>8.4g}  "
        if np.isnan(result):
            print(left + p.paint("bad", "no rule fires"))
            before = None
            continue
        falls = before is not None and result < before - 0.005
        mark = p.paint("warm", "  falls") if falls else ""
        before = result
        drawn = render.bar(result, float(output.low), float(output.high))
        print(f"{left}{result:>8.2f}  {drawn}{mark}".rstrip())


def show_surface(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    if len(controller.inputs) != 2:
        raise UsageError("a surface needs two inputs; 'sweep' follows one of them")
    first, second = controller.inputs
    grid, output = Grid(controller), controller.output
    axes, values = surface(grid, {first.name: 11, second.name: 11}, args.method)
    low, high = float(output.low), float(output.high)
    print(title(controller, args.controller, p))
    print(
        f"  {output.name} for each {first.name} (rows) and {second.name} (columns), {args.method}"
    )
    print()
    print(p.paint("head", " " * 10 + "".join(f"{x:>6.4g}" for x in axes[second.name])))
    for x, row in zip(axes[first.name], values, strict=True):
        cells = [
            p.shade((value - low) / (high - low), f"{value:>6.1f}")
            if np.isfinite(value)
            else p.paint("bad", "     -")
            for value in row
        ]
        print("  " + p.paint("head", f"{x:>7.4g}") + " " + "".join(cells))
    fine = surface(grid, {first.name: 121, second.name: 121}, args.method)[1]
    print()
    print(
        f"  over 121 x 121 readings it goes from {np.nanmin(fine):.2f} to {np.nanmax(fine):.2f}, and "
        f"the universe from {plain(output.low)} to {plain(output.high)}"
    )


def methods(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    result = follow(args, controller)
    if result.by_default:
        raise UsageError("no rule fires for these readings, so there is no curve to read")
    output = controller.output
    print(title(controller, args.controller, p))
    used = result.used
    print("  " + ", ".join(f"{v.name} = {amount(used[v.name], v.unit)}" for v in controller.inputs))
    print()
    xs = np.linspace(0, len(result.ys) - 1, render.WIDTH).round().astype(int)
    print(f"  {render.curve(result.curve[xs])}")
    print(f"  {render.scale(output)}")
    print()
    rows = []
    for method, what in METHODS.items():
        value = float(defuzzify(result.ys, result.curve, method))
        rows.append((method, f"{value:.2f}", what))
    print(table(("method", output.name, "what it is"), rows, "<><", p))


def errors(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    result = follow(args, controller)
    if result.by_default:
        raise UsageError("no rule fires for these readings, so there is nothing to integrate")
    true = exact_centroid(result)
    print(title(controller, args.controller, p))
    print(f"  the exact centroid is {true}, about {float(true):.6f}")
    print()
    counts = (11, 21, 51, 101, 201, 501, 1001, 10001)
    rows = [
        (count, f"{trapezoidal:+.6f}", f"{plain_sum:+.6f}")
        for count, trapezoidal, plain_sum in sampling_errors(result, counts)
    ]
    print(table(("points", "trapezoidal rule", "plain sums"), rows, ">>>", p))
    print()
    print("  how far each centroid is from the exact one; the controller uses the trapezoidal rule")


def monotone(args: argparse.Namespace, p: Palette) -> None:
    rows = []
    for path in args.controllers:
        controller = load(path)
        if len(controller.inputs) > 2:
            raise UsageError(f"{path} has more than two inputs, too many to measure here")
        axes, values = surface(
            Grid(controller), {v.name: 241 for v in controller.inputs}, args.method
        )
        for name in axes:
            for kind, find in (("falls", largest_fall), ("rises", largest_rise)):
                move = find(axes, values, name)
                stem = Path(path).stem
                if move.size < 0.005:
                    rows.append((stem, name, kind, "never", ""))
                    continue
                where = f"{name} {move.at[name]:.4g} to {move.until:.4g}"
                where += "".join(f", {k} {at:.4g}" for k, at in move.at.items() if k != name)
                change = f"{move.before:.2f} to {move.after:.2f} for {where}"
                rows.append((stem, name, kind, f"{move.size:.2f}", change))
    print(p.paint("bold", f"The largest fall and rise as one input grows ({args.method})"))
    print("  over 241 readings of each input, from any earlier reading to any later one")
    print()
    print(table(("controller", "input", "output", "by", "where"), rows, "<<<><", p))


def check(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    print(title(controller, args.controller, p))
    print(f"  inputs: {len(controller.inputs)}, rules: {len(controller.rules)}")
    print()
    findings = check_rules(controller)
    for finding in findings:
        label = p.paint("bad", "problem") if finding.serious else p.paint("warm", "remark ")
        print(f"  {label}  line {finding.line}: {finding.text}")
    if not findings:
        print("  Every reading has a rule, and every set is used.")
    if any(finding.serious for finding in findings):
        raise SystemExit(1)


def afternoons(controller: Controller, path: str, method: str) -> dict[str, stall.Afternoon]:
    """The same afternoon with the fuzzy controller, a thermostat and a fan that does not change."""
    if {v.name for v in controller.inputs} != {"temperature", "humidity"}:
        raise UsageError(
            f"the stall has a temperature and a humidity, and {path} does not use both"
        )
    if any(finding.serious for finding in check_rules(controller)):
        raise UsageError(f"{path} has readings without an answer; 'check' shows them")
    return {
        "fuzzy": stall.simulate(stall.fuzzy_control(Grid(controller), method)),
        "thermostat": stall.simulate(stall.thermostat()),
        "fixed at 60 %": stall.simulate(stall.fixed(60)),
    }


def simulate(args: argparse.Namespace, p: Palette) -> None:
    controller = load(args.controller)
    runs = afternoons(controller, args.controller, args.method)
    print(p.paint("bold", "An afternoon at the stall, from 14:00 to 18:00"))
    print("  a pot of brigadeiro is on the stove where the line under the charts is thick")
    width = 60
    pot = "".join("━" if stall.cooking((i + 0.5) * 240 / width) else "─" for i in range(width))
    panels = (
        ("temperature", "°C", 24, 36, 3),
        ("humidity", "%", 40, 80, 2),
        ("fan", "%", 0, 100, 2),
    )
    for name, run in runs.items():
        print("\n  " + p.paint("head", name))
        for field, unit, low, high, rows in panels:
            for i, line in enumerate(
                render.line_chart(getattr(run, field), low, high, rows, width)
            ):
                left = (
                    f"{field} {high} {unit}" if i == 0 else f"{low} {unit}" if i == rows - 1 else ""
                )
                print(f"  {left:>18} |{line}|")
        print(f"  {'':>18}  {pot}")
    print()
    runs["no fan"] = stall.simulate(stall.fixed(0))
    rows = [
        (
            name,
            f"{run.temperature.max():.1f}",
            f"{run.time(run.temperature >= stall.MELTS):g}",
            f"{run.humidity.max():.1f}",
            f"{run.time(run.humidity >= stall.SOGGY):g}",
            f"{run.time(run.fan >= stall.WINDY):g}",
            f"{run.energy:.1f}",
            f"{run.travel:.0f}",
        )
        for name, run in runs.items()
    ]
    headers = ("", "hottest", "melting", "dampest", "soggy", "windy", "energy", "travel")
    print(table(headers, rows, "<>>>>>>>", p))
    print()
    print(
        f"  melting, soggy, windy: minutes at {stall.MELTS:g} °C, {stall.SOGGY:g} % of humidity or"
    )
    print(
        f"  {stall.WINDY:g} % of the fan, or more. energy: % of the energy at full speed, which goes"
    )
    print("  with the cube of the speed. travel: all the changes of speed, added up.")


def plot(args: argparse.Namespace, p: Palette) -> None:
    from fuzzy import plots

    controller = load(args.controller)
    result = follow(args, controller) if args.readings else None
    if result is not None and result.by_default:
        raise UsageError("no rule fires for these readings, so there is no inference to draw")

    def path(name: str) -> Path:
        return Path(args.dir) / f"{Path(args.controller).stem}-{name}.{args.format}"

    made = [plots.membership_plot(controller, path("sets"))]
    if len(controller.inputs) == 2:
        made.append(plots.surface_plot(Grid(controller), path("surface"), args.method))
    if result is not None:
        made.append(plots.inference_plot(result, path("inference")))
        made.append(plots.methods_plot(result, path("methods")))
    if {v.name for v in controller.inputs} == {"temperature", "humidity"}:
        runs = afternoons(controller, args.controller, args.method)
        made.append(plots.afternoon_plot(runs, path("afternoon")))
    for item in made:
        print(item.as_posix())


# The parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m fuzzy",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--no-color", action="store_true", help="print without colours")
    reads = argparse.ArgumentParser(add_help=False)
    reads.add_argument(
        "--method", choices=METHODS, default="centroid", help="how to read the curve (centroid)"
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, run: Callable, text: str, method: bool = False) -> argparse.ArgumentParser:
        parents = [common, reads] if method else [common]
        command = commands.add_parser(name, help=text, description=text, parents=parents)
        command.set_defaults(run=run)
        if name != "monotone":
            command.add_argument("controller", metavar="FILE", help="a .fuzzy file")
        return command

    def take_readings(command: argparse.ArgumentParser, count: str = "+") -> None:
        command.add_argument(
            "readings", metavar="NAME=VALUE", nargs=count, help="a reading, as in temperature=28"
        )

    add("show", show, "draw the sets and list the rules")
    c = add("infer", show_inference, "follow one reading through the five steps", method=True)
    take_readings(c)
    c.add_argument(
        "--points",
        type=whole(2, 1_000_000),
        default=POINTS,
        metavar="N",
        help=f"points of the output universe ({POINTS})",
    )
    c = add("sweep", sweep, "the output as one input grows and the others stay", method=True)
    c.add_argument("input", metavar="INPUT", help="the input that grows")
    take_readings(c, "*")
    c.add_argument(
        "--steps", type=whole(2, 1001), default=21, metavar="N", help="readings of the input (21)"
    )
    add("surface", show_surface, "a table of the output over both inputs", method=True)
    c = add("methods", methods, "read the same curve with every method of defuzzification")
    take_readings(c)
    c = add("errors", errors, "the error of the centroid against the number of points")
    take_readings(c)
    c = add("monotone", monotone, "measure where the output falls or rises", method=True)
    c.add_argument("controllers", metavar="FILE", nargs="+", help="one or more .fuzzy files")
    add("check", check, "look for readings without a rule, unused sets and repetition")
    add("simulate", simulate, "an afternoon at the stall, with a thermostat beside it", method=True)
    c = add("plot", plot, "write the charts, as SVG or PNG files", method=True)
    take_readings(c, "*")
    c.add_argument("--dir", default="build/plots", metavar="DIR", help="(build/plots)")
    c.add_argument("--format", choices=("svg", "png"), default="svg", help="(svg)")
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        # The pictures need more characters than some consoles of Windows have by default.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    palette = Palette(wants_color(args.no_color, sys.stdout))
    try:
        args.run(args, palette)
    except UsageError as error:
        sys.stdout.flush()
        for line in str(error).splitlines():
            print(f"fuzzy: {line}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    return 0
