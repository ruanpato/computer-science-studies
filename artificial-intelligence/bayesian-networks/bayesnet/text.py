"""The text format of a network.

    # A comment.
    network umbrella
    about Nobody takes the umbrella on the right day.

    variable Rain: yes no
    variable Umbrella: taken forgotten

    table Rain
        0.3 0.7
    table Umbrella | Rain
        yes: 0.4 0.6
        no: 2/3 1/3

A `variable` line names the states. A `table` line names the variable and its parents, and one row follows for each
combination of states of the parents, in any order, with one probability for each state of the variable. A probability
is a decimal or a fraction. Every mistake is reported with its line.
"""

import itertools
import re
from pathlib import Path

import numpy as np

from bayesnet.network import Network, NetworkError, Variable, check_row

WORD = re.compile(r"[\w.+-]+")
KEYWORDS = ("network", "about", "variable", "table")


def parse_probability(text: str) -> float:
    """0.25, 1e-3 or 1/4."""
    above, _, below = text.partition("/")
    try:
        return float(above) / float(below) if below else float(text)
    except (ValueError, ZeroDivisionError):
        raise NetworkError(f"{text!r} is not a probability") from None


class Reader:
    def __init__(self, source: str) -> None:
        self.name, self.about = "", ""
        self.states: dict[str, tuple[str, ...]] = {}
        self.declared: dict[str, int] = {}
        self.parents: dict[str, tuple[str, ...]] = {}
        self.tables: dict[str, int] = {}
        self.rows: dict[str, dict[tuple[str, ...], list[float]]] = {}
        self.current = ""
        self.source = source

    def fail(self, line: int, message: str) -> NetworkError:
        return NetworkError(f"{self.source}, line {line}: {message}")

    def words(self, text: str, what: str) -> tuple[str, ...]:
        found = tuple(text.split())
        for word in found:
            if not WORD.fullmatch(word):
                raise NetworkError(
                    f"{word!r} is not a good name for {what}; use letters, digits and any of _ . + -"
                )
            if word in KEYWORDS:
                raise NetworkError(
                    f"{word!r} starts a line of the format and cannot name {what}"
                )
        return found

    def read_variable(self, text: str, line: int) -> None:
        head, colon, tail = text.partition(":")
        names = self.words(head, "a variable")
        if not colon or len(names) != 1:
            raise NetworkError("write 'variable Name: state state ...'")
        if names[0] in self.states:
            raise NetworkError(
                f"{names[0]} was already declared in line {self.declared[names[0]]}"
            )
        states = self.words(tail, "a state")
        if len(states) < 2 or len(set(states)) != len(states):
            raise NetworkError(f"{names[0]} needs two or more different states")
        self.states[names[0]] = states
        self.declared[names[0]] = line

    def read_table(self, text: str, line: int) -> None:
        head, bar, tail = text.partition("|")
        names = self.words(head, "a variable")
        parents = self.words(tail, "a variable")
        if len(names) != 1 or (bar and not parents):
            raise NetworkError("write 'table Name' or 'table Name | Parent Parent ...'")
        for name in (*names, *parents):
            if name not in self.states:
                raise NetworkError(
                    f"{name} is not declared above; the variables so far are {', '.join(self.states) or 'none'}"
                )
        if names[0] in self.tables:
            raise NetworkError(
                f"{names[0]} already has a table, in line {self.tables[names[0]]}"
            )
        if len(set(parents)) != len(parents):
            raise NetworkError(f"{names[0]} has the same parent twice")
        self.current = names[0]
        self.parents[self.current] = parents
        self.tables[self.current] = line
        self.rows[self.current] = {}

    def read_row(self, text: str) -> None:
        if not self.current:
            raise NetworkError(
                "expected a line that starts with network, about, variable or table"
            )
        name, parents = self.current, self.parents[self.current]
        head, colon, tail = text.rpartition(":")
        if parents and not colon:
            raise NetworkError(
                f"a row of {name} starts with a state of {', '.join(parents)} and a colon"
            )
        given = tuple(head.split())
        if len(given) != len(parents):
            raise NetworkError(
                f"a row of {name} needs {len(parents)} states before the colon, not {len(given)}"
            )
        for parent, state in zip(parents, given, strict=True):
            if state not in self.states[parent]:
                raise NetworkError(
                    f"{parent} has no state {state!r}; it has {', '.join(self.states[parent])}"
                )
        if given in self.rows[name]:
            raise NetworkError(
                f"the table of {name} already has the row '{' '.join(given)}'"
            )
        values = [parse_probability(word) for word in tail.split()]
        if len(values) != len(self.states[name]):
            raise NetworkError(
                f"a row of {name} needs {len(self.states[name])} probabilities, one for each of "
                f"{', '.join(self.states[name])}, not {len(values)}"
            )
        check_row(name, given, values)
        self.rows[name][given] = values

    def read(self, text: str) -> Network:
        line = 0
        try:
            for line, raw in enumerate(text.splitlines(), start=1):
                content = raw.partition("#")[0].strip()
                if not content:
                    continue
                keyword, _, rest = content.partition(" ")
                if keyword == "network":
                    self.name = rest.strip()
                elif keyword == "about":
                    self.about = f"{self.about} {rest.strip()}".strip()
                elif keyword == "variable":
                    self.read_variable(rest, line)
                elif keyword == "table":
                    self.read_table(rest, line)
                else:
                    self.read_row(content)
        except NetworkError as error:
            raise self.fail(line, str(error)) from None
        variables = [self.variable(name) for name in self.states]
        try:
            return Network(self.name or Path(self.source).stem, variables, self.about)
        except NetworkError as error:
            raise NetworkError(f"{self.source}: {error}") from None

    def variable(self, name: str) -> Variable:
        if name not in self.tables:
            raise self.fail(self.declared[name], f"{name} has no table")
        parents = self.parents[name]
        combinations = list(itertools.product(*(self.states[p] for p in parents)))
        for given in combinations:
            if given not in self.rows[name]:
                raise self.fail(
                    self.tables[name],
                    f"the table of {name} has no row '{' '.join(given)}'"
                    if given
                    else f"the table of {name} is empty",
                )
        shape = [len(self.states[one]) for one in (*parents, name)]
        values = [self.rows[name][given] for given in combinations]
        return Variable(
            name, self.states[name], parents, np.array(values).reshape(shape)
        )


def parse(text: str, source: str = "network") -> Network:
    return Reader(source).read(text)


def read_file(path: str | Path) -> Network:
    path = Path(path)
    try:
        return parse(path.read_text(encoding="utf-8"), path.name)
    except UnicodeDecodeError:
        raise NetworkError(f"{path.name} is not a UTF-8 text file") from None


def write_number(value: float) -> str:
    """The shortest decimal that reads back as the same number."""
    return f"{value:g}" if float(f"{value:g}") == value else repr(float(value))


def dump(network: Network) -> str:
    """The network in the text format. Reading it back gives the same tables, to the last bit."""
    lines = [f"network {network.name}"]
    if network.about:
        lines.append(f"about {network.about}")
    lines.append("")
    lines += [
        f"variable {one.name}: {' '.join(one.states)}" for one in network.variables
    ]
    for one in network.variables:
        lines += ["", f"table {one.name}" + " |" * bool(one.parents)]
        lines[-1] += "".join(f" {parent}" for parent in one.parents)
        states = [network[parent].states for parent in one.parents]
        for row in np.ndindex(one.table.shape[:-1]):
            given = " ".join(s[i] for s, i in zip(states, row, strict=True))
            numbers = " ".join(write_number(value) for value in one.table[row])
            lines.append(f"    {given}: {numbers}" if given else f"    {numbers}")
    return "\n".join(lines) + "\n"
