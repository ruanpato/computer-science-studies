"""The command line: checking a base, both strategies, consultations, comparisons and drawings."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import ClassVar, TextIO

from expert import draw, explain
from expert.check import check as check_base
from expert.inference import (
    Backward,
    Event,
    Frame,
    backward,
    forward,
    goals_of,
    initial_memory,
    unmet,
)
from expert.language import (
    UNKNOWN,
    Case,
    Fact,
    KnowledgeBase,
    LanguageError,
    Question,
    fact_problem,
    parse_base,
    parse_case,
    parse_fact,
)

DESCRIPTION = """\
A small expert system shell. Rules are written in a text file, as in "if dashboard is dark then battery is
flat". The shell chains them forwards from what is known, or backwards from what is to be found out, asks for
what is missing, and explains how it reached a conclusion and why it asks a question."""

EXAMPLES = """\
examples:
  python -m expert consult knowledge/pamonha-car.rules
  python -m expert consult knowledge/creatures.rules --case cases/creatures/pipe.case
  python -m expert forward knowledge/pamonha-car.rules cases/pamonha-car/farofa.case
  python -m expert prove knowledge/gossip.rules "party is no surprise" cases/gossip/bread.case --trace
  python -m expert compare knowledge/pamonha-car.rules cases/pamonha-car/*.case
  python -m expert check knowledge/gossip.rules
  python -m expert draw knowledge/gossip.rules

The format of the files is in README.md. --no-color or the NO_COLOR variable turns colours off."""


class UsageError(Exception):
    """Something the person at the keyboard can fix; the message says how."""


class Leave(Exception):
    """The person ended the consultation."""


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "bad": "31",
        "good": "32",
        "warm": "33",
        "head": "36",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, style: str, text: str) -> str:
        return f"\033[{self.CODES[style]}m{text}\033[0m" if self.enabled else text


def wants_color(no_color: bool, stream: TextIO) -> bool:
    """Colours only on a terminal, and never with --no-color or the NO_COLOR variable."""
    return not no_color and not os.environ.get("NO_COLOR") and stream.isatty()


def table(headers: Sequence[str], rows: Sequence[Sequence[object]], align: str, p: Palette) -> str:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  " + "  ".join(padded).rstrip()

    return "\n".join([p.paint("head", line(headers)), *map(line, cells)])


def count(number: int, noun: str) -> str:
    """'1 rule', '2 rules'."""
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


# Reading files and facts


def _read(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise UsageError(f"cannot read {path}: {error.strerror}") from None
    except UnicodeDecodeError:
        raise UsageError(f"{path} is not a text file in UTF-8") from None


def _mistakes(path: str, error: LanguageError) -> UsageError:
    return UsageError("\n".join(f"{path}:{m.line}: {m.text}" for m in error.mistakes))


def load_base(path: str) -> KnowledgeBase:
    try:
        return parse_base(_read(path))
    except LanguageError as error:
        raise _mistakes(path, error) from None


def load_case(path: str, base: KnowledgeBase) -> Case:
    try:
        return parse_case(_read(path), base)
    except LanguageError as error:
        raise _mistakes(path, error) from None


def read_goal(text: str, base: KnowledgeBase) -> Fact:
    """A fact typed by a person, checked against the base."""
    try:
        fact = parse_fact(text)
    except ValueError as error:
        raise UsageError(str(error)) from None
    if fact.value == UNKNOWN:
        raise UsageError("'unknown' is an answer, not something that can be established")
    if problem := fact_problem(fact, base):
        raise UsageError(problem)
    return fact


# The conversation


def _input(prompt: str) -> str:
    """One line from the person, without surrounding spaces. A script's answers are shown as they are read."""
    try:
        answer = input(prompt).strip()
    except EOFError:
        print()
        raise Leave from None
    if not sys.stdin.isatty():
        print(answer)
    return answer


class Conversation:
    """Asks the questions of a consultation at the terminal, and explains why when asked to."""

    def __init__(self, palette: Palette) -> None:
        self.p = palette

    def ask(self, question: Question, reasoning: Sequence[Frame]) -> str | None:
        print(self.p.paint("bold", question.text))
        for i, value in enumerate(question.values, start=1):
            print(f"  {i}. {value}")
        level = 0
        while True:
            answer = " ".join(_input("answer> ").lower().split())
            if answer == "why":
                print("\n".join(f"  {line}" for line in explain.why(reasoning, level)))
                level += 1
            elif answer == "quit":
                raise Leave
            elif answer in ("unknown", "?"):
                return None
            elif (value := self._value(question, answer)) is not None:
                return value
            else:
                last = len(question.values)
                print(f"  Type a number from 1 to {last}, the answer itself, or 'unknown'.")
                print("  'why' tells what the answer is for, and 'quit' ends the consultation.")

    @staticmethod
    def _value(question: Question, answer: str) -> str | None:
        if answer.isdecimal() and 1 <= int(answer) <= len(question.values):
            return question.values[int(answer) - 1]
        if answer in question.values:
            return answer
        starts = [value for value in question.values if answer and value.startswith(answer)]
        return starts[0] if len(starts) == 1 else None

    def talk(self, base: KnowledgeBase, memory: dict) -> None:
        """Answers questions about the reasoning until the person leaves."""
        print("\nAsk 'how FACT', 'why not FACT' or 'known', or type 'quit'.")
        while True:
            words = _input("question> ")
            lower = words.lower()
            try:
                if lower == "quit":
                    return
                if lower == "known":
                    lines = _known_lines(memory)
                elif lower.startswith("how "):
                    lines = explain.how(read_goal(words[4:], base), memory)
                elif lower.startswith(("why not ", "whynot ")):
                    start = lower.index("not ") + 4
                    lines = explain.why_not(read_goal(words[start:], base), base, memory)
                else:
                    lines = ["Type 'how FACT', 'why not FACT', 'known' or 'quit'."]
            except UsageError as error:
                lines = [f"{error}."]
            print("\n".join(f"  {line}" for line in lines))


def _known_lines(memory: dict) -> list[str]:
    lines = []
    for fact, reason in memory.items():
        source = reason.source
        lines.append(f"{fact} ({source if isinstance(source, str) else 'rule ' + source.name})")
    return lines or ["Nothing yet."]


def _trace_line(event: Event, p: Palette) -> str:
    styles = {"proved": "good", "failed": "dim", "asked": "warm", "loop": "bad", "again": "bad"}
    pad = "  " * (event.depth + 1)
    text = f"asks: {event.text}" if event.kind == "asked" else event.text
    return pad + (p.paint(styles[event.kind], text) if event.kind in styles else text)


# The commands


def check(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    print(p.paint("bold", base.title or args.base))
    rules, questions = count(len(base.rules), "rule"), count(len(base.questions), "question")
    print(f"  {rules}, {questions}, {count(len(base.facts), 'given fact')}")
    if base.goal:
        goals = [fact.value for fact in base.candidates(base.goal)]
        print(f"  goal: {base.goal} ({', '.join(goals)})")
    findings = check_base(base)
    print()
    for finding in findings:
        label = p.paint("bad", "problem") if finding.serious else p.paint("warm", "remark ")
        print(f"  {label}  line {finding.line}: {finding.text}")
    if not findings:
        print("  Nothing suspicious.")
    if any(finding.serious for finding in findings):
        raise SystemExit(1)


def run_forward(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    case = load_case(args.case, base)
    goal = read_goal(args.how, base) if args.how else None
    result = forward(base, case)
    print(p.paint("bold", "What is known at the start"))
    print("\n".join(f"  {line}" for line in _known_lines(initial_memory(base, case))))
    print()
    print(p.paint("bold", "The rules that fire"))
    for number in range(1, result.passes + 1):
        fired = [firing for firing in result.firings if firing.number == number]
        print(f"  pass {number}" + ("" if fired else ": no rule fires, so the work is done"))
        for firing in fired:
            new = " and ".join(p.paint("good", str(fact)) for fact in firing.new)
            print(f"    {firing.rule.name}: {new or 'nothing new'}")
    work = count(len(result.firings), "rule"), count(result.conditions_checked, "condition")
    print(f"\n  {work[0]} fired, {work[1]} checked")
    if goal is not None:
        print()
        print(p.paint("bold", f"How: {goal}"))
        print("\n".join(f"  {line}" for line in explain.how(goal, result.memory)))


def prove(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    goal = read_goal(args.fact, base)
    session = _session(args, base, p)
    proved = session.prove(goal)
    if args.trace:
        print(p.paint("bold", "The search"))
        print("\n".join(_trace_line(event, p) for event in session.events))
        print()
    if proved:
        print(p.paint("bold", f"Yes: {goal}"))
        print("\n".join(f"  {line}" for line in explain.how(goal, session.memory)))
    else:
        print(p.paint("bold", f"It does not follow: {goal}"))
        print("\n".join(f"  {line}" for line in explain.why_not(goal, base, session.memory)))
    print(f"\n  {_work(session)}")


def _session(args: argparse.Namespace, base: KnowledgeBase, p: Palette) -> Backward:
    """Backward chaining answered by the case of the arguments, or by the person at the terminal."""
    if args.case:
        return backward(base, load_case(args.case, base))
    return Backward(base, ask=Conversation(p).ask)


def _work(session: Backward) -> str:
    asked, tried = count(len(session.asked), "question"), count(session.rules_tried, "rule")
    return f"{asked} asked, {tried} tried"


def consult(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    attribute = args.goal.lower() if args.goal else base.goal
    if attribute is None:
        raise UsageError(f"{args.base} has no 'goal' line; say what to find out with --goal")
    if attribute not in base.attributes:
        raise UsageError(f"the base says nothing about '{attribute}'")
    session = _session(args, base, p)
    print(p.paint("bold", base.title or args.base))
    print(f"  I will try to find out: {attribute}.")
    if not args.case:
        print("  Answer with a number, or with 'unknown', 'why' or 'quit'.")
    print()
    found = session.find(attribute, every=args.all)
    if args.case:
        for name, value in session.asked.items():
            print(f"  {base.question_of[name].text} {p.paint('warm', value or UNKNOWN)}")
    print()
    if args.trace:
        print(p.paint("bold", "The search"))
        print("\n".join(_trace_line(event, p) for event in session.events))
        print()
    for fact in found:
        print(p.paint("bold", f"Conclusion: {fact}"))
        print("\n".join(f"  {line}" for line in explain.how(fact, session.memory)))
    if not found:
        print(p.paint("bold", f"I cannot tell: nothing that I know leads to the {attribute}."))
    after = forward(base, memory=session.memory)
    news = [fact for fact in after.memory if fact not in session.memory]
    if news:
        print()
        print(p.paint("bold", "It also follows"))
        print("\n".join(f"  {fact}: by rule {after.memory[fact].source.name}" for fact in news))
    size = f"{count(len(base.questions), 'question')} and {count(len(base.rules), 'rule')}"
    print(f"\n  {_work(session)}; the base has {size}")
    if not args.case:
        Conversation(p).talk(base, after.memory)


def compare(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    if base.goal is None:
        raise UsageError(f"{args.base} has no 'goal' line, so there is nothing to look for")
    cases = [(Path(path).stem, load_case(path, base)) for path in args.cases]
    goals = list(goals_of(base))
    rows, wrong = [], []
    for name, case in cases:
        ahead = forward(base, case)
        back = backward(base, case)
        found = back.find(base.goal)
        agree = sum(backward(base, case).prove(goal) == (goal in ahead.memory) for goal in goals)
        if agree != len(goals):
            wrong.append(f"{name}: the strategies disagree on {len(goals) - agree} goals")
        wrong += [f"{name}: expected {fact}" for fact in unmet(case, ahead)]
        answers = sum(fact.attribute in base.question_of for fact in case.facts)
        rows.append(
            (
                name,
                found[0].value if found else UNKNOWN,
                f"{agree} of {len(goals)}",
                answers,
                len(back.asked),
                len(ahead.firings),
                back.rules_tried,
            )
        )
    print(
        p.paint(
            "bold", f"{base.title or args.base}: {len(cases)} cases, looking for the {base.goal}"
        )
    )
    headers = ("case", base.goal, "agree", "answers given", "asked", "rules fired", "rules tried")
    print(table(headers, rows, "<<>>>>>", p))
    print()
    print("  agree: the facts of the base on which both strategies say the same, yes or no.")
    print(
        "  answers given, rules fired: forward chaining, which starts from all the answers of the case."
    )
    print(
        "  asked, rules tried: backward chaining, which stops at the first value that it establishes."
    )
    if wrong:
        raise UsageError("\n".join(wrong))


def drawing(args: argparse.Namespace, p: Palette) -> None:
    base = load_base(args.base)
    if args.case is None:
        print(draw.draw_base(base, args.format))
        return
    if args.fact is None:
        raise UsageError("say which fact to draw the reasoning of, after the case")
    goal = read_goal(args.fact, base)
    result = forward(base, load_case(args.case, base))
    if goal not in result.memory:
        raise UsageError(
            f"it does not follow from {args.case} that {goal}, so there is nothing to draw"
        )
    print(draw.draw_reasoning(goal, result.memory, args.format))


# The parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m expert",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("base", metavar="BASE", help="a knowledge base, a .rules file")
    common.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, run: Callable, text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text, parents=[common])
        command.set_defaults(run=run)
        return command

    c = add("consult", consult, "find out the goal of a base, asking for what is missing")
    c.add_argument("--case", metavar="CASE", help="take the answers from a case instead of asking")
    c.add_argument(
        "--goal", metavar="ATTRIBUTE", help="what to find out, instead of the goal of the base"
    )
    c.add_argument("--all", action="store_true", help="look for every value, not only the first")
    c.add_argument("--trace", action="store_true", help="show each step of backward chaining")

    c = add("forward", run_forward, "chain forwards from a case, and show every rule that fires")
    c.add_argument("case", metavar="CASE", help="a .case file")
    c.add_argument("--how", metavar="FACT", help="explain one of the conclusions")

    c = add("prove", prove, "chain backwards from one fact")
    c.add_argument("fact", metavar="FACT", help="what to prove, as in 'battery is flat'")
    c.add_argument("case", metavar="CASE", nargs="?", help="a .case file; without it you are asked")
    c.add_argument("--trace", action="store_true", help="show each step of backward chaining")

    c = add("compare", compare, "run both strategies on cases, and check that they agree")
    c.add_argument("cases", metavar="CASE", nargs="+", help="one or more .case files")

    add("check", check, "look for rules that never fire, circles and repetition")

    c = add("draw", drawing, "print a drawing of the rules, or of one line of reasoning")
    c.add_argument("case", metavar="CASE", nargs="?", help="draw the reasoning on this case")
    c.add_argument("fact", metavar="FACT", nargs="?", help="the conclusion to draw")
    c.add_argument("--format", choices=draw.FORMATS, default="mermaid", help="(mermaid)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    palette = Palette(wants_color(args.no_color, sys.stdout))
    try:
        args.run(args, palette)
    except UsageError as error:
        sys.stdout.flush()
        for line in str(error).splitlines():
            print(f"expert: {line}", file=sys.stderr)
        return 2
    except Leave:
        print("You leave, and the mystery stays.")
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    return 0
