"""The text format of the programs: one line for each constraint, in the order that a person writes them."""

import re
from fractions import Fraction
from pathlib import Path

from lp.model import ZERO, Constraint, Model, Variable

SECTIONS = {
    "maximise": "maximise",
    "maximize": "maximise",
    "minimise": "minimise",
    "minimize": "minimise",
    "subject to": "constraints",
    "bounds": "bounds",
    "integer": "integer",
    "binary": "binary",
}
MOST, LONGEST = 200, 30  # variables or constraints, and characters of a number

NAME = r"[A-Za-z_][A-Za-z0-9_]*"
NUMBER = r"\d+(?:\.\d+|/\d+)?"
TERM = re.compile(rf"\s*([+-])?\s*(?:({NUMBER})\s*\*?\s*)?({NAME})?\s*")
RELATION = re.compile(r"<=|>=|=")


class Wrong(ValueError):
    """Something in the text of a program that cannot be read, with its line."""


def number(text: str, line: int) -> Fraction:
    text = text.strip()
    if not re.fullmatch(rf"[+-]?\s*{NUMBER}", text):
        raise Wrong(
            f"line {line}: {text or 'nothing'} is not a number such as 4, -2.5 or 7/3"
        )
    if len(text) > LONGEST:
        raise Wrong(f"line {line}: a number has {LONGEST} characters at most")
    try:
        return Fraction(text.replace(" ", ""))
    except ZeroDivisionError:
        raise Wrong(f"line {line}: {text} divides by zero") from None


def expression(text: str, line: int) -> dict[str, Fraction]:
    """2 x - 3/2 y + z, where a variable that appears twice is added up."""
    terms: dict[str, Fraction] = {}
    at = 0
    while at < len(text):
        found = TERM.match(text, at)
        assert found
        sign, factor, name = found.groups()
        if name is None:
            if factor == "0" and not text[found.end() :].strip() and not terms:
                return {}  # a lone 0 is the empty sum
            rest = text[at:].strip()
            raise Wrong(f"line {line}: expected a term such as 3 x or - y at '{rest}'")
        if terms and sign is None:
            raise Wrong(f"line {line}: there is no + or - before {name}")
        size = number(factor, line) if factor else Fraction(1)
        terms[name] = terms.get(name, ZERO) + (-size if sign == "-" else size)
        at = found.end()
    if not terms:
        raise Wrong(f"line {line}: there is no expression here")
    return terms


def named(text: str, line: int, otherwise: str) -> tuple[str, str]:
    if ":" not in text:
        return otherwise, text
    name, rest = text.split(":", 1)
    if not re.fullmatch(NAME, name.strip()):
        raise Wrong(
            f"line {line}: {name.strip() or 'nothing'} is not a name; use letters, digits and _"
        )
    return name.strip(), rest


def bounds(text: str, line: int, known: dict[str, list]) -> None:
    """x <= 4, x >= -1, x = 2, -1 <= x <= 4 or x free."""
    words = text.split()
    if len(words) == 2 and words[1] == "free":
        variable(words[0], line, known)[:] = [None, None]
        return
    parts = RELATION.split(text)
    signs = RELATION.findall(text)
    if len(signs) == 2 and signs == ["<=", "<="]:
        known_name = variable(parts[1].strip(), line, known)
        known_name[:] = [number(parts[0], line), number(parts[2], line)]
        return
    if len(signs) != 1:
        raise Wrong(f"line {line}: a bound is such as x <= 4, -1 <= x <= 4 or x free")
    place = variable(parts[0].strip(), line, known)
    edge = number(parts[1], line)
    if signs[0] != ">=":
        place[1] = edge
    if signs[0] != "<=":
        place[0] = edge


def variable(name: str, line: int, known: dict[str, list]) -> list:
    if name not in known:
        raise Wrong(
            f"line {line}: {name or 'nothing'} is in no constraint and not in the objective"
        )
    return known[name]


def read(text: str, name: str) -> Model:
    section = ""
    goal, objective, maximise = "", {}, None
    rows: list[Constraint] = []
    known: dict[str, list] = {}
    whole: set[str] = set()
    for line, raw in enumerate(text.splitlines(), start=1):
        content = raw.split("#", 1)[0].strip()
        if not content:
            continue
        heading = SECTIONS.get(" ".join(content.lower().split()))
        if heading in ("maximise", "minimise"):
            if maximise is not None:
                raise Wrong(
                    f"line {line}: there is one objective, and it was already given"
                )
            maximise, section = heading == "maximise", "objective"
        elif heading:
            section = heading
        elif section == "objective":
            if goal:
                raise Wrong(
                    f"line {line}: the objective is one line; is 'subject to' missing?"
                )
            goal, rest = named(content, line, "objective")
            objective = expression(rest, line)
            for one in objective:
                known.setdefault(one, [ZERO, None])
        elif section == "constraints":
            title, rest = named(content, line, f"row{len(rows) + 1}")
            if title in [row.name for row in rows]:
                raise Wrong(
                    f"line {line}: there are two constraints with the name {title}"
                )
            parts, signs = RELATION.split(rest), RELATION.findall(rest)
            if len(signs) != 1:
                raise Wrong(f"line {line}: a constraint has one of <=, >= and =")
            terms = expression(parts[0], line)
            for one in terms:
                known.setdefault(one, [ZERO, None])
            rows.append(Constraint(title, terms, signs[0], number(parts[1], line)))
        elif section == "bounds":
            bounds(content, line, known)
        elif section in ("integer", "binary"):
            for one in content.replace(",", " ").split():
                place = variable(one, line, known)
                whole.add(one)
                if section == "binary":
                    place[:] = [ZERO, Fraction(1)]
        else:
            raise Wrong(f"line {line}: the first section is 'maximise' or 'minimise'")
    if maximise is None or not goal:
        raise Wrong(
            "there is no objective: write 'maximise' or 'minimise' and a line such as 5 x + 4 y"
        )
    if len(known) > MOST or len(rows) > MOST:
        raise Wrong(f"a program has {MOST} variables and {MOST} constraints at most")
    variables = [
        Variable(one, lower, upper, one in whole)
        for one, (lower, upper) in known.items()
    ]
    return Model(name, maximise, objective, variables, rows, goal)


def load(path: Path) -> Model:
    return read(path.read_text(encoding="utf-8"), path.stem)
