"""The graph files that `compare` takes when no file is named, and random graphs."""

import random
from pathlib import Path

from graphdb.graph import Edge, Graph

GRAPHS = Path(__file__).resolve().parents[3] / "algorithms-and-data-structures" / "graphs"


def sample_files() -> list[Path]:
    """Every list of edges of the two programs, and one input of each of the programs that read matrices."""
    return [
        *sorted((GRAPHS / "shortest-paths" / "graphs").glob("*.graph")),
        *sorted((GRAPHS / "flow-and-colouring" / "graphs").glob("*.graph")),
        GRAPHS / "graph-search" / "tests" / "graph_search" / "two-components.in",
        GRAPHS / "minimum-spanning-tree" / "tests" / "minimum_spanning_tree" / "case_0_adjacency.in",
    ]


def random_graph(
    numbers: random.Random, vertices: int, edges: int, directed: bool, lowest: int = 0, highest: int = 9
) -> Graph:
    """A graph whose edges join any two vertices, so it can have loops, parallel edges and several components."""
    names = tuple(f"v{number}" for number in range(vertices))
    return Graph(
        directed,
        names,
        tuple(
            Edge(number, numbers.choice(names), numbers.choice(names), numbers.randint(lowest, highest))
            for number in range(edges)
        ),
    )
