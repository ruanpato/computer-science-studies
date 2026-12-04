"""The command line: loads the graph files in Neo4j, asks about them in Cypher and compares with the C++ programs."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NoReturn

from graphdb import compare, samples, store, times
from graphdb.client import Neo4j
from graphdb.errors import StudyError
from graphdb.graph import Graph, label, read
from graphdb.view import Painter, table

ANSWER, NO_ANSWER, WRONG_USE = 0, 1, 2

DESCRIPTION = """\
Loads the graph files of the C++ programs in Neo4j, finds shortest paths, connected components and a centrality
in Cypher, and compares the answers with those of the C++ programs.
"""

EPILOG = """\
A graph gets a label from the name of its file, BreadRound for bread-round.graph, and stays in the database until
it is removed. `compare` and `times` use labels of their own and remove them in the end.

It ends with 0 when there is an answer, with 1 when there is none (no path, or a difference in a comparison) and
with 2 when the command, the file or the database is wrong. NEO4J_URL, NEO4J_USER and NEO4J_PASSWORD are for another
server than the one of compose.yaml.
"""


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise StudyError(f"{message}\nRun it with --help to see the commands.")


def parser() -> Parser:
    commands = Parser(
        prog="graphdb", description=DESCRIPTION, epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subcommands = commands.add_subparsers(dest="command", metavar="<command>", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = subcommands.add_parser(name, help=text, description=text)
        added.add_argument("--no-color", action="store_true", help="no colours; the NO_COLOR variable does the same")
        added.add_argument("--prefix", default="", metavar="<word>", help="a word in front of the label of the graph")
        return added

    def question(name: str, text: str) -> argparse.ArgumentParser:
        added = command(name, text)
        added.add_argument("file", help="the file of a graph that is loaded")
        added.add_argument("--cypher", action="store_true", help="also the query")
        added.add_argument("--plan", action="store_true", help="also the operators that the database chose")
        return added

    command("load", "load graph files in the database").add_argument("files", nargs="+", metavar="<file>")
    command("list", "the graphs that are in the database")
    removal = command("remove", "take graphs out of the database")
    removal.add_argument("files", nargs="*", metavar="<file>")
    removal.add_argument("--all", action="store_true", help="every graph of this program")
    path = question("path", "from a vertex to another, or to all: the fewest edges, and the lowest cost")
    path.add_argument("start", metavar="from")
    path.add_argument("end", metavar="to", nargs="?")
    question("components", "the connected components")
    question("closeness", "the vertices from the closest to the others to the farthest, by harmonic closeness")
    comparison = command("compare", "load graphs, compare every answer with the C++ programs and remove them")
    comparison.add_argument("files", nargs="*", metavar="<file>", help="without files, the samples of the C++ programs")
    timing = command("times", "how long the queries and the C++ program take as the graph grows")
    timing.add_argument("sizes", nargs="*", type=int, metavar="<vertices>", help="without sizes, 10, 20, 100 and 500")
    timing.add_argument(
        "--seed", type=int, default=133, metavar="<number>", help="of the random graphs; 133 without it"
    )
    return commands


class Program:
    def __init__(self, options: argparse.Namespace) -> None:
        self.options = options
        self.database = Neo4j()
        self.paint = Painter(options.no_color)

    def run(self) -> int:
        return getattr(self, "do_" + self.options.command)()

    def label(self, path: str | Path) -> str:
        return label(path, self.options.prefix)

    def do_load(self) -> int:
        for path in self.options.files:
            graph = read(path)
            store.load(self.database, graph, self.label(path))
            print(f"{self.label(path)}: {count(graph)}")
        return ANSWER

    def do_list(self) -> int:
        rows = [[row["label"], row["vertices"], row["edges"]] for row in store.loaded(self.database)]
        print(table(["label", "vertices", "edges"], rows, self.paint) if rows else "No graph is in the database.")
        return ANSWER

    def do_remove(self) -> int:
        if bool(self.options.files) == self.options.all:
            raise StudyError("remove needs the files of the graphs, or --all")
        loaded = [row["label"] for row in store.loaded(self.database)]
        labels = loaded if self.options.all else [self.label(path) for path in self.options.files]
        for name in labels:
            if name not in loaded:
                raise StudyError(f"{name} is not in the database")
            store.remove(self.database, name)
            print(f"{name}: removed")
        return ANSWER

    def ask(self, loaded: store.Loaded, name: str, **parameters: Any) -> list[dict[str, Any]]:
        """The rows of a query, after the query itself and its plan when the options want them."""
        if self.options.cypher:
            print(self.paint(store.query(name, loaded.label, loaded.directed), "cyan") + "\n")
        if self.options.plan:
            for depth, operator in loaded.plan(name, **parameters):
                print("  " * (depth + 1) + operator)
            print()
        return loaded.ask(name, **parameters)

    def do_path(self) -> int:
        graph = read(self.options.file)
        loaded = store.find(self.database, graph, self.label(self.options.file))
        start, end = self.options.start, self.options.end
        for name in (start, end):
            if name is not None and name not in graph.vertices:
                raise StudyError(f"the graph has no vertex {name}")
        return self.paths_from(loaded, start) if end is None else self.one_path(loaded, start, end)

    def paths_from(self, loaded: store.Loaded, start: str) -> int:
        hops = {row["to"]: row["edges"] for row in self.ask(loaded, "fewest-edges", **{"from": [start]})}
        rounds = self.ask(loaded, "cheapest-by-rounds", **{"from": start})
        print(
            table(
                ["to", "fewest edges", "lowest cost", "its last edge"],
                [
                    [
                        row["to"],
                        hops[row["to"]],
                        compare.ENDLESS if row["endless"] else row["cost"],
                        None if row["from"] is None else f"{row['from']} -> {row['to']}",
                    ]
                    for row in rounds
                ],
                self.paint,
            )
        )
        return ANSWER

    def one_path(self, loaded: store.Loaded, start: str, end: str) -> int:
        fewest = self.ask(loaded, "one-path", **{"from": start, "to": end})
        if not fewest:
            print(f"No path goes from {start} to {end}.")
            return NO_ANSWER
        vertices, weights = fewest[0]["vertices"], fewest[0]["weights"]
        print(f"Fewest edges: {' -> '.join(vertices)}\n  {len(weights)} edges, and the cost is {sum(weights)}")
        if self.options.cypher or self.options.plan:
            print()
        rows = {row["to"]: row for row in self.ask(loaded, "cheapest-by-rounds", **{"from": start})}
        if rows[end]["endless"]:
            print("Lowest cost: none, because a path can go around a negative cycle and cost less each time")
            return NO_ANSWER
        back = [end]
        while rows[back[-1]]["from"] is not None:
            back.append(rows[back[-1]]["from"])
        print(
            f"Lowest cost: {' -> '.join(reversed(back))}\n  {len(back) - 1} edges, and the cost is {rows[end]['cost']}"
        )
        return ANSWER

    def do_components(self) -> int:
        loaded = store.find(self.database, read(self.options.file), self.label(self.options.file))
        rows = self.ask(loaded, "components")
        lines = [[number + 1, len(row["vertices"]), ", ".join(row["vertices"])] for number, row in enumerate(rows)]
        print(table(["component", "size", "vertices"], lines, self.paint))
        return ANSWER

    def do_closeness(self) -> int:
        loaded = store.find(self.database, read(self.options.file), self.label(self.options.file))
        rows = self.ask(loaded, "closeness")
        lines = [[row["vertex"], float(row["closeness"]), row["edges"]] for row in rows]
        print(table(["vertex", "closeness", "edges"], lines, self.paint))
        return ANSWER

    def do_compare(self) -> int:
        rows: list[list[object]] = []
        problems: list[str] = []
        titles: list[str] = []
        for path in self.options.files or samples.sample_files():
            graph = read(path)
            name = label(path, f"{self.options.prefix} Compare")
            loaded = store.load(self.database, graph, name)
            try:
                results = compare.compare(graph, loaded)
            finally:
                store.remove(self.database, name)
            titles = ["graph", "vertices", "edges", *results]
            verdicts = {True: self.paint("same", "green"), False: self.paint("DIFFERENT", "red")}
            cells = [None if found is None else verdicts[not found] for found in results.values()]
            rows.append([Path(path).stem, len(graph.vertices), len(graph.edges), *cells])
            problems += [f"{path}: {line}" for found in results.values() for line in found or []]
        print(table(titles, rows, self.paint))
        if problems:
            print("\n" + "\n".join(problems))
            print(f"\n{len(problems)} differences between the database and the C++ programs.")
            return NO_ANSWER
        print(
            "\nThe database and the C++ programs give the same answers. A - is a question that the graph does not have."
        )
        return ANSWER

    def do_times(self) -> int:
        sizes = self.options.sizes or [10, 20, 100, 500]
        if min(sizes) < 1:
            raise StudyError("a graph needs at least one vertex")
        name = label("times", f"{self.options.prefix} Compare")
        rows = list(times.times(self.database, sizes, self.options.seed, name))
        titles = ["vertices", "edges", "C++ Dijkstra", "fewest edges", "cheapest, by rounds", "cheapest, by trying"]
        print(table(titles, rows, self.paint, digits=1))
        print("\nMilliseconds, the median of 5 runs, from one vertex to all the others. The C++ program starts, reads")
        print("the file and writes the paths in that time. The costs are the same in every column that has them.")
        return ANSWER


def count(graph: Graph) -> str:
    kind = "directed" if graph.directed else "undirected"
    return f"{len(graph.vertices)} vertices and {len(graph.edges)} edges, {kind}"


def main(arguments: Sequence[str]) -> int:
    try:
        return Program(parser().parse_args(list(arguments) or ["--help"])).run()
    except StudyError as error:
        print(f"error: {error}", file=sys.stderr)
        return WRONG_USE
