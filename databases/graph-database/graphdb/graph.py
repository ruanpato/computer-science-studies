"""A graph as the C++ programs read it, and the label that it has in the database."""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from graphdb.errors import StudyError

PROGRAMS = Path(__file__).resolve().parent.parent / "build"


@dataclass(frozen=True)
class Edge:
    number: int
    start: str
    end: str
    weight: int


@dataclass(frozen=True)
class Graph:
    """Vertices and edges are numbered from 0 in the order of the file."""

    directed: bool
    vertices: tuple[str, ...]
    edges: tuple[Edge, ...]

    def text(self) -> str:
        """The graph as a list of edges, which the C++ programs read."""
        lines = ["directed" if self.directed else "undirected"]
        lines += [f"vertex {name}" for name in self.vertices]
        lines += [f"edge {edge.start} {edge.end} {edge.weight}" for edge in self.edges]
        return "\n".join(lines) + "\n"

    def without_weights(self) -> "Graph":
        """The same graph where every edge weighs 1, so the cost of a path is its number of edges."""
        edges = tuple(Edge(edge.number, edge.start, edge.end, 1) for edge in self.edges)
        return Graph(self.directed, self.vertices, edges)


def program(name: str, *arguments: str | Path) -> str:
    """What one of the C++ programs prints."""
    path = PROGRAMS / name
    if not path.exists():
        raise StudyError(f"{path} does not exist; build it with make")
    ended = subprocess.run([path, *arguments], check=False, capture_output=True, text=True, encoding="utf-8")
    if ended.returncode == 2:
        raise StudyError(ended.stderr.splitlines()[0].removeprefix("error: "))
    return ended.stdout


def parse(text: str) -> Graph:
    """The output of `shortest_paths convert`, where every vertex has a line before the edges."""
    kind, *lines = text.splitlines()
    vertices: list[str] = []
    edges: list[Edge] = []
    for line in lines:
        match line.split(" "):
            case ["vertex", name]:
                vertices.append(name)
            case ["edge", start, end, weight]:
                edges.append(Edge(len(edges), start, end, int(weight)))
    return Graph(kind == "directed", tuple(vertices), tuple(edges))


def read(path: str | Path) -> Graph:
    """Any graph file of the area: a list of edges, or an adjacency or incidence matrix. The C++ program reads it."""
    return parse(program("shortest_paths", "convert", str(path)))


def label(path: str | Path, prefix: str = "") -> str:
    """The label of the graph of a file, from its name: BreadRound for graphs/bread-round.graph."""
    words = re.findall("[A-Za-z0-9]+", prefix + " " + Path(path).stem)
    name = "".join(word[0].upper() + word[1:] for word in words)
    if not re.match("[A-Z]", name):
        raise StudyError(f"{path}: the name of the file has to start with a letter from a to z to become a label")
    if name == "StudyGraph":
        raise StudyError(f"{path}: the label StudyGraph is the one of every graph of this program; choose a --prefix")
    return name
