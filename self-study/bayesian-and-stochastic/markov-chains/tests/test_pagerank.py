"""PageRank against exact fractions, against the whole matrix and against a surfer."""

import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

from markov.pagerank import (
    Graph,
    graph_names,
    load_graph,
    make_graph,
    pagerank,
    surfer,
    teleport_to,
)
from markov.stationary import by_linear_solve, frequencies, frequency_errors


def exact_pagerank(graph: Graph, damping: Fraction) -> list[Fraction]:
    """PageRank with fractions: Gauss-Jordan on x = d (x P) + (1 - d) / n, written from the definition and not from
    the code under test."""
    n = len(graph)
    links = {
        (int(i), int(j)) for i, j in zip(graph.sources, graph.targets, strict=True)
    }
    out = [sum((i, j) in links for j in range(n)) for i in range(n)]
    rows = []
    for j in range(n):
        row = []
        for i in range(n):
            move = Fraction((i, j) in links, out[i]) if out[i] else Fraction(1, n)
            row.append((i == j) - damping * move)
        rows.append([*row, (1 - damping) / n])
    for k in range(n):
        pivot = next(r for r in range(k, n) if rows[r][k])
        rows[k], rows[pivot] = rows[pivot], rows[k]
        rows[k] = [value / rows[k][k] for value in rows[k]]
        for r in range(n):
            if r != k:
                factor = rows[r][k]
                rows[r] = [
                    a - factor * b for a, b in zip(rows[r], rows[k], strict=True)
                ]
    return [row[-1] for row in rows]


def random_graph(rng: np.random.Generator) -> Graph:
    """2 to 8 pages, some of them without links."""
    n = int(rng.integers(2, 9))
    links = rng.random((n, n)) < 0.3
    names = [f"p{i}" for i in range(n)]
    return make_graph(
        [(names[i], [names[j] for j in np.flatnonzero(links[i])]) for i in range(n)]
    )


class Ranks(unittest.TestCase):
    def test_three_pages_by_hand(self) -> None:
        """a and c link to b, and b links to both. By symmetry a = c = x; with damping 1/2,
        x = 1/6 + (1 - 2x) / 4 gives x = 5/18, and b keeps 8/18."""
        graph = make_graph([("a", ["b"]), ("b", ["a", "c"]), ("c", ["b"])])
        expected = [Fraction(5, 18), Fraction(8, 18), Fraction(5, 18)]
        self.assertEqual(exact_pagerank(graph, Fraction(1, 2)), expected)
        scores = pagerank(graph, 0.5).scores
        np.testing.assert_allclose(scores, [float(x) for x in expected], atol=1e-12)

    def test_random_graphs_against_exact_fractions(self) -> None:
        """200 graphs, with pages without links, links to themselves and several damping factors, to 1e-11."""
        rng = np.random.default_rng(9)
        for _ in range(200):
            graph = random_graph(rng)
            damping = Fraction(int(rng.integers(0, 20)), 20)
            exact = np.array([float(x) for x in exact_pagerank(graph, damping)])
            scores = pagerank(graph, float(damping), tolerance=1e-13).scores
            np.testing.assert_allclose(scores, exact, atol=1e-11)

    def test_the_sum_stays_one_and_changes_shrink_by_the_damping(self) -> None:
        """Every iteration is a contraction by the damping factor, which bounds how many are needed."""
        for name in graph_names():
            ranking = pagerank(load_graph(name), 0.85)
            self.assertAlmostEqual(ranking.scores.sum(), 1.0, places=12)
            changes = np.array(ranking.changes)
            self.assertTrue((changes[1:] <= 0.85 * changes[:-1] + 1e-15).all())

    def test_without_links_every_page_is_equal(self) -> None:
        graph = make_graph([("a", []), ("b", []), ("c", [])])
        np.testing.assert_allclose(pagerank(graph).scores, 1 / 3)

    def test_a_trap_takes_everything_without_teleport(self) -> None:
        """With damping 1 the surfer never leaves the two pages of the club; 0.85 leaves something to the others."""
        trap = load_graph("trap")
        members = [trap.index("club"), trap.index("members")]
        self.assertAlmostEqual(pagerank(trap, 1.0).scores[members].sum(), 1.0, places=9)
        self.assertLess(pagerank(trap, 0.85).scores[members].sum(), 0.8)

    def test_teleporting_to_one_page_ranks_from_its_point_of_view(self) -> None:
        """The answer is still the stationary distribution, and a page that the start never reaches gets 0."""
        graph = load_graph("brejo")
        jump = teleport_to(graph, ["B-05"])
        scores = pagerank(graph, 0.85, jump).scores
        whole = by_linear_solve(surfer(graph, 0.85, jump).transition)
        np.testing.assert_allclose(scores, whole, atol=1e-11)
        reached = {graph.pages[i] for i in np.flatnonzero(scores)}
        self.assertEqual(reached, {"B-05", "B-07"})

    def test_a_surfer_spends_the_time_that_pagerank_says(self) -> None:
        """100,000 clicks with a fixed seed, within 4.5 standard errors on every page of both graphs."""
        for name in graph_names():
            graph = load_graph(name)
            chain = surfer(graph)
            scores = pagerank(graph).scores
            path = chain.simulate(100_000, np.random.default_rng(2026), 0)
            errors = frequency_errors(chain.transition, scores, 100_000)
            gaps = np.abs(frequencies(path, len(graph)) - scores)
            self.assertTrue((gaps <= 4.5 * errors).all(), name)


class Files(unittest.TestCase):
    def read(self, text: str) -> Graph:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "graph.txt"
            path.write_text(text, encoding="utf-8")
            return load_graph(str(path))

    def test_repeated_links_count_once_and_linked_pages_exist(self) -> None:
        graph = self.read("# a comment\na: b b c  # another\n\nc: a\n")
        self.assertEqual(graph.pages, ("a", "c", "b"))
        self.assertEqual(graph.out_links.tolist(), [2, 1, 0])

    def test_wrong_files_say_where(self) -> None:
        for text, message in (
            ("a b\n", "line 1 of"),
            ("a: b\na: c\n", "the page a appears twice"),
            ("# nothing\n", "no pages"),
        ):
            with self.assertRaisesRegex(ValueError, message):
                self.read(text)

    def test_a_wrong_damping_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "between 0 and 1, not 2"):
            pagerank(load_graph("trap"), 2.0)


if __name__ == "__main__":
    unittest.main()
