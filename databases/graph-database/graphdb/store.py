"""The graphs in the database: loading, removing and asking.

Neo4j Community has one database for everything, so each graph has a label of its own. Its nodes have the label StudyGraph
too, and only nodes with both are ever removed.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from graphdb.client import Neo4j
from graphdb.errors import StudyError
from graphdb.graph import Graph

QUERIES = Path(__file__).resolve().parent.parent / "queries"
CONSTRAINT = "study_graph_"


def query(name: str, label: str, directed: bool) -> str:
    """A query of the folder queries/, for one graph.

    The files are written for a directed graph with the label Graph. An undirected one has the same relationships, and a
    pattern without arrowheads follows them both ways.
    """
    text = (QUERIES / f"{name}.cypher").read_text(encoding="utf-8")
    code = "".join(line for line in text.splitlines(keepends=True) if not line.startswith("//"))
    code = code.replace(":Graph", f":{label}")
    return (code if directed else code.replace("]->", "]-")).rstrip()


@dataclass(frozen=True)
class Loaded:
    """A graph that is in the database."""

    database: Neo4j
    label: str
    directed: bool

    def ask(self, name: str, **parameters: Any) -> list[dict[str, Any]]:
        return self.database.run(query(name, self.label, self.directed), **parameters)

    def plan(self, name: str, **parameters: Any) -> list[tuple[int, str]]:
        return self.database.plan(query(name, self.label, self.directed), **parameters)


def load(database: Neo4j, graph: Graph, label: str) -> Loaded:
    """Puts a graph in the database, in the place of the one that was there with the same label."""
    others = database.run(f"MATCH (v:{label}) WHERE NOT v:StudyGraph RETURN count(v) AS nodes")[0]["nodes"]
    if others:
        raise StudyError(f"{others} nodes with the label {label} were not created by this program; choose a --prefix")
    remove(database, label)
    # The constraint comes with an index, which finds the ends of each edge by name.
    database.run(f"CREATE CONSTRAINT {CONSTRAINT}{label} FOR (v:{label}) REQUIRE v.name IS UNIQUE")
    try:
        vertices = [{"number": number, "name": name} for number, name in enumerate(graph.vertices)]
        database.run(query("load-vertices", label, True), vertices=vertices)
        edges = [
            {"number": edge.number, "from": edge.start, "to": edge.end, "weight": edge.weight} for edge in graph.edges
        ]
        database.run(query("load-edges", label, True), edges=edges)
    except BaseException:
        remove(database, label)
        raise
    return Loaded(database, label, graph.directed)


def find(database: Neo4j, graph: Graph, label: str) -> Loaded:
    """The graph that was loaded before, which has to be the one of the file."""
    if label not in {row["label"] for row in loaded(database)}:
        raise StudyError(f"{label} is not in the database; load its file first")
    vertices = database.run(f"MATCH (v:{label}) RETURN v.name AS name ORDER BY v.number")
    edges = database.run(
        f"MATCH (u:{label})-[e:EDGE]->(v:{label}) "
        "RETURN u.name AS start, v.name AS end, e.weight AS weight ORDER BY e.number"
    )
    if [row["name"] for row in vertices] != list(graph.vertices) or [
        (row["start"], row["end"], row["weight"]) for row in edges
    ] != [(edge.start, edge.end, edge.weight) for edge in graph.edges]:
        raise StudyError(f"{label} in the database is not the graph of the file; load the file again")
    return Loaded(database, label, graph.directed)


def remove(database: Neo4j, label: str) -> int:
    """Takes a graph and its constraint out of the database, and says how many vertices it had."""
    removed = database.run(
        f"MATCH (v:StudyGraph:{label}) WITH collect(v) AS vertices "
        "FOREACH (v IN vertices | DETACH DELETE v) RETURN size(vertices) AS vertices"
    )
    database.run(f"DROP CONSTRAINT {CONSTRAINT}{label} IF EXISTS")
    return removed[0]["vertices"]


def loaded(database: Neo4j) -> list[dict[str, Any]]:
    """The label of each graph of this program in the database, with its numbers of vertices and edges.

    A graph without vertices is there too, by its constraint.
    """
    constraints = database.run("SHOW CONSTRAINTS YIELD name, labelsOrTypes RETURN name, labelsOrTypes[0] AS label")
    labels = sorted(row["label"] for row in constraints if row["name"].startswith(CONSTRAINT))
    return [
        {"label": label}
        | database.run(
            f"RETURN COUNT {{ (:{label}) }} AS vertices, COUNT {{ (:{label})-[:EDGE]->(:{label}) }} AS edges"
        )[0]
        for label in labels
    ]
