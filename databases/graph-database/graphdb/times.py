"""How long the queries and the C++ programs take as the graph grows."""

import random
import statistics
import tempfile
import time
from collections.abc import Callable, Iterator
from pathlib import Path

from graphdb.client import Neo4j
from graphdb.compare import ENDLESS, matrix
from graphdb.errors import StudyError
from graphdb.graph import Graph, program
from graphdb.samples import random_graph
from graphdb.store import load, remove

REPETITIONS = 5
# With three edges for each vertex, the paths of a graph of 20 vertices are already tens of thousands.
MOST_VERTICES_TO_TRY = 20


def median(action: Callable[[], object]) -> float:
    """The median time of an action, in milliseconds."""
    times = []
    for _ in range(REPETITIONS):
        start = time.perf_counter()
        action()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def measure(database: Neo4j, graph: Graph, label: str) -> list[float | None]:
    """The times of each way to go from the first vertex to all the others. The answers have to be the same."""
    start = {"from": graph.vertices[0]}
    costs = {end: cost for (begin, end), cost in matrix(graph).items() if begin == graph.vertices[0]}
    hops = {end: edges for (begin, end), edges in matrix(graph.without_weights()).items() if begin == graph.vertices[0]}
    loaded = load(database, graph, label)
    try:
        ways = {
            "fewest-edges": ("edges", hops, {"from": [start["from"]]}),
            "cheapest-by-rounds": ("cost", costs, start),
        }
        if len(graph.vertices) <= MOST_VERTICES_TO_TRY:
            ways["cheapest-by-trying"] = ("cost", costs, start)
        measured: dict[str, float] = {}
        for name, (column, expected, parameters) in ways.items():
            found = {
                row["to"]: ENDLESS if row.get("endless") else row[column] for row in loaded.ask(name, **parameters)
            }
            if found != expected:
                raise StudyError(
                    f"{name} and the C++ program do not agree on a graph of {len(graph.vertices)} vertices"
                )
            measured[name] = median(lambda name=name, parameters=parameters: loaded.ask(name, **parameters))
    finally:
        remove(database, label)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "the.graph"
        path.write_text(graph.text(), encoding="utf-8")
        in_cpp = median(lambda: program("shortest_paths", "path", path, graph.vertices[0]))
    return [in_cpp, measured["fewest-edges"], measured["cheapest-by-rounds"], measured.get("cheapest-by-trying")]


def times(database: Neo4j, sizes: list[int], seed: int, label: str) -> Iterator[list[object]]:
    """For each size, the vertices, the edges and the milliseconds: C++, fewest edges, by rounds and by trying."""
    numbers = random.Random(seed)
    for vertices in sizes:
        graph = random_graph(numbers, vertices, 3 * vertices, directed=True, lowest=1)
        yield [vertices, len(graph.edges), *measure(database, graph, label)]
