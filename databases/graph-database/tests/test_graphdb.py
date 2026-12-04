"""Unit tests. They need the neo4j service, use labels that start with Test and leave the database as it was."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from graphdb import compare, samples, store
from graphdb.client import Neo4j
from graphdb.errors import StudyError
from graphdb.graph import Edge, Graph, label, parse, read

DATABASE = Neo4j()
LABEL = "TestGraph"
BREAD_ROUND = samples.GRAPHS / "shortest-paths" / "graphs" / "bread-round.graph"


def contents() -> dict[str, int]:
    """What is in the database that a test could leave behind or take away."""
    nodes = DATABASE.run("MATCH (v) RETURN count(v) AS count")[0]["count"]
    edges = DATABASE.run("MATCH ()-[e]->() RETURN count(e) AS count")[0]["count"]
    return {"nodes": nodes, "edges": edges, "constraints": len(DATABASE.run("SHOW CONSTRAINTS YIELD name"))}


class FilesTest(unittest.TestCase):
    def test_a_graph_is_read_with_its_loops_and_parallel_edges_in_the_order_of_the_file(self) -> None:
        graph = read(BREAD_ROUND)
        self.assertFalse(graph.directed)
        self.assertEqual(graph.vertices[:2], ("Bakery", "Square"))
        self.assertEqual(graph.vertices[-1], "Lighthouse")
        self.assertEqual(graph.edges[4], Edge(4, "Square", "Square", 1))
        self.assertEqual([edge.weight for edge in graph.edges if edge.end == "Castle"], [5, 9])

    def test_what_goes_to_the_programs_is_read_back_the_same(self) -> None:
        for path in samples.sample_files():
            with self.subTest(path.name):
                self.assertEqual(parse(read(path).text()), read(path))

    def test_a_wrong_file_is_explained(self) -> None:
        with self.assertRaisesRegex(StudyError, "nowhere.graph: cannot open the file"):
            read("nowhere.graph")

    def test_a_label_has_the_words_of_the_name_of_the_file(self) -> None:
        self.assertEqual(label("graphs/bread-round.graph"), "BreadRound")
        self.assertEqual(label("case_0_adjacency.in", "Test"), "TestCase0Adjacency")
        for name in ("7-up.graph", "---.graph", "study-graph.graph"):
            with self.subTest(name), self.assertRaises(StudyError):
                label(name)


class QueriesTest(unittest.TestCase):
    def test_a_query_takes_the_label_and_follows_undirected_edges_both_ways(self) -> None:
        directed = store.query("fewest-edges", "BreadRound", True)
        self.assertTrue(directed.startswith("MATCH path = ANY SHORTEST (start:BreadRound)-[:EDGE]->*(end:BreadRound)"))
        self.assertIn("(start:BreadRound)-[:EDGE]-*(end:BreadRound)", store.query("fewest-edges", "BreadRound", False))

    def test_the_nodes_of_every_graph_have_the_label_of_the_program_too(self) -> None:
        self.assertIn("(:StudyGraph:BreadRound {", store.query("load-vertices", "BreadRound", True))


class StoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.before = contents()

    def tearDown(self) -> None:
        store.remove(DATABASE, LABEL)
        self.assertEqual(contents(), self.before, "the database is not as it was")

    def test_a_loaded_graph_has_a_node_for_each_vertex_and_a_relationship_for_each_edge(self) -> None:
        graph = read(BREAD_ROUND)
        store.load(DATABASE, graph, LABEL)
        found = contents()
        self.assertEqual(found["nodes"] - self.before["nodes"], 8)
        self.assertEqual(found["edges"] - self.before["edges"], 12)
        self.assertIn({"label": LABEL, "vertices": 8, "edges": 12}, store.loaded(DATABASE))
        store.find(DATABASE, graph, LABEL)

    def test_loading_again_takes_the_place_of_the_graph(self) -> None:
        store.load(DATABASE, read(BREAD_ROUND), LABEL)
        store.load(DATABASE, Graph(True, ("a", "b"), (Edge(0, "a", "b", 3),)), LABEL)
        self.assertIn({"label": LABEL, "vertices": 2, "edges": 1}, store.loaded(DATABASE))

    def test_a_graph_that_is_not_loaded_or_changed_is_not_used(self) -> None:
        graph = read(BREAD_ROUND)
        with self.assertRaisesRegex(StudyError, "TestGraph is not in the database"):
            store.find(DATABASE, graph, LABEL)
        store.load(DATABASE, graph, LABEL)
        with self.assertRaisesRegex(StudyError, "is not the graph of the file"):
            store.find(DATABASE, graph.without_weights(), LABEL)

    def test_the_nodes_of_somebody_else_are_not_touched(self) -> None:
        DATABASE.run(f"CREATE (:{LABEL} {{name: 'not mine'}})")
        try:
            with self.assertRaisesRegex(
                StudyError, "1 nodes with the label TestGraph were not created by this program"
            ):
                store.load(DATABASE, read(BREAD_ROUND), LABEL)
            self.assertEqual(store.remove(DATABASE, LABEL), 0)
            self.assertEqual(contents()["nodes"], self.before["nodes"] + 1)
        finally:
            DATABASE.run(f"MATCH (v:{LABEL} {{name: 'not mine'}}) DELETE v")

    def test_a_load_that_fails_leaves_nothing_behind(self) -> None:
        with self.assertRaisesRegex(StudyError, "already exists"):
            store.load(DATABASE, Graph(True, ("twin", "twin"), ()), LABEL)
        self.assertEqual(contents(), self.before)

    def test_a_graph_can_have_no_edges_or_nothing_at_all(self) -> None:
        for graph in (Graph(True, (), ()), Graph(False, ("alone",), ())):
            with self.subTest(vertices=len(graph.vertices)):
                loaded = store.load(DATABASE, graph, LABEL)
                store.find(DATABASE, graph, LABEL)
                self.assertEqual(len(loaded.ask("components")), len(graph.vertices))


class AnswersTest(unittest.TestCase):
    def tearDown(self) -> None:
        store.remove(DATABASE, LABEL)

    def test_random_graphs_have_the_same_answers_in_the_database_and_in_the_programs(self) -> None:
        numbers = random.Random(133)
        asked = dict.fromkeys(
            ("fewest edges", "costs", "every path", "components", "closeness", "colouring", "flow"), 0
        )
        negative_cycles = 0
        for case in range(36):
            vertices = numbers.randint(1, 9)
            # A third of the graphs has negative weights, and most of those have a negative cycle.
            graph = samples.random_graph(
                numbers,
                vertices,
                numbers.randint(0, 2 * vertices),
                directed=case % 2 == 0,
                lowest=-2 if case % 3 == 0 else 0,
            )
            results = compare.compare(graph, store.load(DATABASE, graph, LABEL))
            for question, problems in results.items():
                self.assertFalse(problems, f"{question}: {problems}\n{graph.text()}")
                asked[question] += problems is not None
            negative_cycles += compare.ENDLESS in compare.matrix(graph).values()
        self.assertGreater(min(asked.values()), 5, asked)
        self.assertGreaterEqual(negative_cycles, 5)

    def test_a_comparison_finds_a_difference_in_each_question(self) -> None:
        # Two paths from a to d, and a component apart.
        edges = (("a", "b", 1), ("b", "d", 1), ("a", "c", 2), ("c", "d", 2), ("e", "f", 1))
        graph = Graph(True, tuple("abcdef"), tuple(Edge(i, *edge) for i, edge in enumerate(edges)))
        changes = {
            "SET e.weight = 9": {"costs", "every path"},
            "DELETE e": {"fewest edges", "costs", "every path", "closeness"},
        }
        for change, expected in changes.items():
            with self.subTest(change):
                loaded = store.load(DATABASE, graph, LABEL)
                self.assertFalse(any(compare.compare(graph, loaded).values()))
                DATABASE.run(f"MATCH (:{LABEL} {{name: 'a'}})-[e]->(:{LABEL} {{name: 'b'}}) {change}")
                results = compare.compare(graph, loaded)
                self.assertEqual({question for question, problems in results.items() if problems}, expected)
        loaded = store.load(DATABASE, graph, LABEL)
        DATABASE.run(
            f"MATCH (u:{LABEL} {{name: 'd'}}), (v:{LABEL} {{name: 'e'}}) CREATE (u)-[:EDGE {{weight: 1, number: 5}}]->(v)"
        )
        self.assertIn("component of e: a in the database, e in C++", compare.compare(graph, loaded)["components"])

    def test_a_wrong_colouring_and_a_wrong_flow_are_found(self) -> None:
        edges = (("s", "a", 2), ("a", "t", 1), ("s", "b", 1), ("b", "t", 2), ("a", "b", 1))
        graph = Graph(True, tuple("sabt"), tuple(Edge(i, *edge) for i, edge in enumerate(edges)))
        loaded = store.load(DATABASE, graph, LABEL)
        self.assertEqual(
            loaded.ask("same-colour", colours={"s": 1, "a": 2, "b": 2, "t": 1}), [{"from": "a", "to": "b"}]
        )

        def wrong(flow: list[int], value: int) -> list[str]:
            rows = loaded.ask("wrong-flow", flow=flow, source="s", sink="t", value=value)
            return [row["vertex"] for row in rows]

        ends = {"source": "s", "sink": "t"}
        self.assertEqual(wrong([2, 1, 1, 2, 1], 3), [])
        self.assertEqual(loaded.ask("augmenting-path", flow=[2, 1, 1, 2, 1], **ends), [])
        self.assertEqual(wrong([2, 2, 1, 1, 0], 3), ["a"], "an edge over its capacity")
        self.assertEqual(wrong([2, 1, 1, 1, 0], 3), ["a", "t"], "something stays in a")
        self.assertEqual(loaded.ask("augmenting-path", flow=[0] * 5, **ends)[0]["vertices"][0], "s")
        # The flow s -> a -> b -> t is 1, and the only way to more goes against the edge from a to b.
        graph = Graph(True, graph.vertices, tuple(Edge(e.number, e.start, e.end, 1) for e in graph.edges))
        loaded = store.load(DATABASE, graph, LABEL)
        found = loaded.ask("augmenting-path", flow=[1, 0, 0, 1, 1], **ends)
        self.assertEqual(found, [{"vertices": ["s", "b", "a", "t"]}])

    def test_the_last_edges_make_paths_that_cost_what_they_should(self) -> None:
        graph = read(BREAD_ROUND)
        loaded = store.load(DATABASE, graph, LABEL)
        rows = {row["to"]: row for row in loaded.ask("cheapest-by-rounds", **{"from": "Bakery"})}
        self.assertNotIn("Lighthouse", rows)
        joined = {(e.start, e.end, e.weight) for e in graph.edges} | {(e.end, e.start, e.weight) for e in graph.edges}
        for end, row in rows.items():
            if end != "Bakery":
                self.assertIn((row["from"], end, row["weight"]), joined)
                self.assertEqual(rows[row["from"]]["cost"] + row["weight"], row["cost"])

    def test_the_rounds_leave_nothing_on_the_vertices(self) -> None:
        loaded = store.load(DATABASE, read(BREAD_ROUND), LABEL)
        loaded.ask("cheapest-by-rounds", **{"from": "Bakery"})
        keys = DATABASE.run(f"MATCH (v:{LABEL}) UNWIND keys(v) AS key RETURN DISTINCT key ORDER BY key")
        self.assertEqual([row["key"] for row in keys], ["name", "number"])

    def test_the_largest_weights_of_the_programs_fit(self) -> None:
        weight = 2**61
        graph = Graph(True, ("a", "b", "c"), (Edge(0, "a", "b", weight), Edge(1, "b", "c", weight - 1)))
        rows = store.load(DATABASE, graph, LABEL).ask("cheapest-by-rounds", **{"from": "a"})
        self.assertEqual([row["cost"] for row in rows], [0, weight, 2 * weight - 1])

    def test_a_cost_that_does_not_fit_is_an_error_that_changes_nothing(self) -> None:
        weight = -(2**60)
        cycle = tuple(Edge(i, f"v{i}", f"v{(i + 1) % 3}", weight) for i in range(3))
        others = tuple(Edge(i + 3, f"v{i % 3}", f"w{i}", 0) for i in range(12))
        graph = Graph(True, ("v0", "v1", "v2", *(f"w{i}" for i in range(12))), cycle + others)
        loaded = store.load(DATABASE, graph, LABEL)
        with self.assertRaisesRegex(StudyError, "long overflow"):
            loaded.ask("cheapest-by-rounds", **{"from": "v0"})
        store.find(DATABASE, graph, LABEL)
        self.assertEqual(
            DATABASE.run(f"MATCH (v:{LABEL}) WHERE v.cost IS NOT NULL RETURN count(v) AS count"), [{"count": 0}]
        )

    def test_the_path_queries_use_a_search_of_the_database(self) -> None:
        # Which one depends on how many vertices the planner expects: ShortestPath or one of the StatefulShortestPath.
        loaded = store.load(DATABASE, read(BREAD_ROUND), LABEL)
        for name, start in (
            ("one-path", "Bakery"),
            ("fewest-edges", ["Bakery"]),
            ("components", ""),
            ("closeness", ""),
        ):
            operators = [operator for _, operator in loaded.plan(name, **{"from": start, "to": "Swamp"})]
            with self.subTest(name):
                self.assertTrue(any("ShortestPath" in operator for operator in operators), operators)
        tried = [operator for _, operator in loaded.plan("cheapest-by-trying", **{"from": "Bakery"})]
        self.assertFalse(any("ShortestPath" in operator for operator in tried), tried)


if __name__ == "__main__":
    unittest.main()
