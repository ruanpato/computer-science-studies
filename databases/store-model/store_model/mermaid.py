"""Reads the entity-relationship diagrams that a Markdown file draws with Mermaid.

It knows the part of the notation that the diagrams of this work use, and refuses a line that it does not know.
"""

import re
from dataclasses import dataclass, field

MANY = "many"

# How many rows take part, as (at least, at most). The symbol that touches the entity is the maximum.
LEFT_ENDS = {"|o": (0, 1), "||": (1, 1), "}o": (0, MANY), "}|": (1, MANY)}
RIGHT_ENDS = {"o|": (0, 1), "||": (1, 1), "o{": (0, MANY), "|{": (1, MANY)}

RELATIONSHIP = re.compile(r'(\w+) (\|o|\|\||}o|}\|)--(o\||\|\||o{|\|{) (\w+) : "([^"]+)"')
ATTRIBUTE = re.compile(r"([A-Z]+(?:\(\d+\))?) (\w+)((?: (?:PK|FK|UK)(?:, (?:PK|FK|UK))*)?)")


@dataclass(frozen=True)
class Attribute:
    name: str
    type: str
    marks: frozenset[str] = frozenset()


@dataclass(frozen=True, order=True)
class Relationship:
    """One row of `one` goes with `one_end` rows of `other`, and the other way round."""

    one: str
    one_end: tuple
    other: str
    other_end: tuple
    label: str = field(default="", compare=False)


@dataclass
class Diagram:
    entities: dict[str, list[Attribute]]
    relationships: list[Relationship]


class DiagramError(Exception):
    pass


def read_diagrams(markdown: str) -> list[Diagram]:
    """Every erDiagram of a Markdown text, in order."""
    blocks = re.findall(r"^```mermaid\n(.*?)^```", markdown, re.MULTILINE | re.DOTALL)
    return [read_diagram(block) for block in blocks if block.split()[0] == "erDiagram"]


def read_diagram(text: str) -> Diagram:
    diagram = Diagram({}, [])
    inside = None
    for number, raw in enumerate(text.splitlines()[1:], start=2):
        line = raw.strip()
        if not line or line.startswith("%%"):
            continue
        if inside is not None:
            if line == "}":
                inside = None
            elif match := ATTRIBUTE.fullmatch(line):
                marks = frozenset(re.findall(r"\w+", match[3]))
                diagram.entities[inside].append(Attribute(match[2], match[1], marks))
            else:
                raise DiagramError(f"line {number} is not an attribute: {line}")
        elif match := re.fullmatch(r"(\w+) {", line):
            inside = match[1]
            diagram.entities[inside] = []
        elif match := RELATIONSHIP.fullmatch(line):
            diagram.relationships.append(
                Relationship(
                    match[1], LEFT_ENDS[match[2]], match[4], RIGHT_ENDS[match[3]], match[5]
                )
            )
        else:
            raise DiagramError(f"line {number} is not an entity or a relationship: {line}")
    return diagram
