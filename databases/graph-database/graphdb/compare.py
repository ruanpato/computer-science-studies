"""The same questions for the database and for the C++ programs. A difference is the only thing that is reported."""

import tempfile
from collections.abc import Iterable
from pathlib import Path

from graphdb.graph import Graph, program
from graphdb.store import Loaded

# The number of paths without a repeated vertex grows faster than any power of the number of vertices.
MOST_VERTICES_TO_TRY = 8

# The cost of a path that a negative cycle spoils, as the C++ program writes it.
ENDLESS = "-inf"
Costs = dict[tuple[str, str], int | str]


def ask_programs(graph: Graph, name: str, command: str, *arguments: str) -> str:
    """What a C++ program prints for a graph, which goes to it in a file."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "the.graph"
        path.write_text(graph.text(), encoding="utf-8")
        return program(name, command, path, *arguments)


def matrix(graph: Graph) -> Costs:
    """The cost between every pair of vertices that has a path, by the Floyd-Warshall algorithm in C++."""
    costs: Costs = {}
    for line in ask_programs(graph, "shortest_paths", "matrix", "--tsv").splitlines():
        start, end, cost = line.split("\t")
        costs[start, end] = cost if cost == ENDLESS else int(cost)
    return costs


def differences(what: str, database: dict, programs: dict) -> list[str]:
    """One line for each key whose values are not the same on the two sides."""
    keys = [*programs, *(key for key in database if key not in programs)]
    return [
        f"{what} {' -> '.join(key) if isinstance(key, tuple) else key}: "
        f"{database.get(key, 'nothing')} in the database, {programs.get(key, 'nothing')} in C++"
        for key in keys
        if database.get(key) != programs.get(key)
    ]


def components_of(vertices: Iterable[str], pairs: Iterable[tuple[str, str]]) -> dict[str, str]:
    """The first vertex of the component of each vertex, from the pairs that a path joins."""
    vertices = list(vertices)
    position = {vertex: number for number, vertex in enumerate(vertices)}
    first = {vertex: vertex for vertex in vertices}

    def find(vertex: str) -> str:
        while first[vertex] != vertex:
            first[vertex] = first[first[vertex]]
            vertex = first[vertex]
        return vertex

    for start, end in pairs:
        one, other = sorted((find(start), find(end)), key=position.__getitem__)
        first[other] = one
    return {vertex: find(vertex) for vertex in vertices}


def closeness_of(vertices: Iterable[str], edges_between: Costs) -> dict[str, float]:
    """The harmonic closeness of each vertex, from the number of edges of the shortest path between each pair."""
    closeness = dict.fromkeys(vertices, 0.0)
    for (start, end), edges in edges_between.items():
        if start != end:
            closeness[end] += 1 / int(edges)
    return closeness


def compare_fewest_edges(graph: Graph, loaded: Loaded, hops: Costs) -> list[str]:
    rows = loaded.ask("fewest-edges", **{"from": list(graph.vertices)})
    return differences("fewest edges", {(row["from"], row["to"]): row["edges"] for row in rows}, hops)


def compare_costs(graph: Graph, loaded: Loaded, costs: Costs) -> list[str]:
    found: Costs = {}
    for start in graph.vertices:
        for row in loaded.ask("cheapest-by-rounds", **{"from": start}):
            found[start, row["to"]] = ENDLESS if row["endless"] else row["cost"]
    return differences("cost", found, costs)


def compare_tried_paths(graph: Graph, loaded: Loaded, costs: Costs) -> list[str] | None:
    """None when there are too many paths, or a negative cycle: then the two sides answer different questions."""
    if len(graph.vertices) > MOST_VERTICES_TO_TRY or ENDLESS in costs.values():
        return None
    found = {
        (start, row["to"]): row["cost"]
        for start in graph.vertices
        for row in loaded.ask("cheapest-by-trying", **{"from": start})
    }
    return differences("cost by trying every path", found, costs)


def compare_components(graph: Graph, loaded: Loaded, costs: Costs) -> list[str]:
    found = {vertex: row["vertices"][0] for row in loaded.ask("components") for vertex in row["vertices"]}
    return differences("component of", found, components_of(graph.vertices, costs))


def compare_closeness(graph: Graph, loaded: Loaded, hops: Costs) -> list[str]:
    # Both sides add fractions in their own order, so the last digits can differ.
    found = {row["vertex"]: round(row["closeness"], 9) for row in loaded.ask("closeness")}
    expected = {vertex: round(value, 9) for vertex, value in closeness_of(graph.vertices, hops).items()}
    return differences("closeness of", found, expected)


def compare_colouring(graph: Graph, loaded: Loaded) -> list[str] | None:
    """None when the graph has a loop, and so no colouring."""
    if any(edge.start == edge.end for edge in graph.edges):
        return None
    lines = ask_programs(graph, "flow_and_colouring", "colour", "--algorithm", "dsatur", "--tsv").splitlines()
    colours = {name: int(colour) for name, colour in (line.split("\t") for line in lines)}
    return [
        f"the colouring of the C++ program gives the same colour to {row['from']} and {row['to']}"
        for row in loaded.ask("same-colour", colours=colours)
    ]


def compare_flow(graph: Graph, loaded: Loaded) -> list[str] | None:
    """The maximum flow from the first vertex to the last one; None when the graph is not a network for it."""
    if not graph.directed or len(graph.vertices) < 2 or any(edge.weight < 0 for edge in graph.edges):
        return None
    source, sink = graph.vertices[0], graph.vertices[-1]
    lines = ask_programs(graph, "flow_and_colouring", "flow", source, sink, "--tsv").splitlines()
    flow = [int(line.split("\t")[3]) for line in lines]
    value = sum(amount for edge, amount in zip(graph.edges, flow, strict=True) if edge.start == source) - sum(
        amount for edge, amount in zip(graph.edges, flow, strict=True) if edge.end == source
    )
    wrong = [
        f"the flow of the C++ program is wrong at {row['vertex']}: {row['enters']} enters, {row['leaves']} leaves, "
        f"and {row['broken']} edges carry what they cannot"
        for row in loaded.ask("wrong-flow", flow=flow, source=source, sink=sink, value=value)
    ]
    more = [
        f"the flow of the C++ program is not the maximum: more can go along {' -> '.join(row['vertices'])}"
        for row in loaded.ask("augmenting-path", flow=flow, source=source, sink=sink)
    ]
    return wrong + more


def compare(graph: Graph, loaded: Loaded) -> dict[str, list[str] | None]:
    """The differences of each question, or None for a question that the graph does not have."""
    costs = matrix(graph)
    hops = matrix(graph.without_weights())
    return {
        "fewest edges": compare_fewest_edges(graph, loaded, hops),
        "costs": compare_costs(graph, loaded, costs),
        "every path": compare_tried_paths(graph, loaded, costs),
        "components": compare_components(graph, loaded, costs),
        "closeness": compare_closeness(graph, loaded, hops),
        "colouring": compare_colouring(graph, loaded),
        "flow": compare_flow(graph, loaded),
    }
