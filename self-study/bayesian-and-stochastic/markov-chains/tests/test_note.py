"""Every number of the worked examples of the concept note self-study/notes/markov-chains.md, in both languages."""

import math
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

from markov import cli, poisson, ruin, walks
from markov.absorbing import absorption
from markov.chain import concentrated, load_chain, mermaid, period
from markov.pagerank import load_graph, make_graph, pagerank
from markov.search import gazette_index, search
from markov.stationary import balance_gap, by_linear_solve, frequency_errors

NOTES = Path(__file__).resolve().parents[3] / "notes"
ENGLISH = (NOTES / "markov-chains.md").read_text(encoding="utf-8")
PORTUGUESE = (NOTES / "markov-chains.pt-BR.md").read_text(encoding="utf-8")


class Note(unittest.TestCase):
    def assert_says(self, *numbers: str) -> None:
        """The English note has each number, and the Portuguese one has it with a comma, in or out of a formula."""
        for number in numbers:
            self.assertIn(number, ENGLISH)
            plain, formula = number.replace(".", ","), number.replace(".", "{,}")
            self.assertTrue(plain in PORTUGUESE or formula in PORTUGUESE, number)

    def test_the_weather(self) -> None:
        weather = load_chain("weather")
        sun = [weather.after(t, concentrated(2, 0))[0] for t in range(11)]
        np.testing.assert_allclose(sun[:4], [1, 0.8, 0.72, 0.688])
        np.testing.assert_allclose(sun, [2 / 3 + 0.4**t / 3 for t in range(11)])
        self.assertEqual(f"{sun[10] - 2 / 3:.6f}", "0.000035")
        pi = by_linear_solve(weather.transition)
        np.testing.assert_allclose(pi, [2 / 3, 1 / 3])
        error = frequency_errors(weather.transition, pi, 100_000)[0]
        self.assertAlmostEqual(error, math.sqrt(7 / 3 * 2 / 9 / 100_000))
        self.assertEqual(f"{error:.5f}", "0.00228")
        self.assertEqual(round(100_000 * pi[0] * 0.2), 13_333)
        self.assert_says("0.688", "0.000035", "0.00228")

    def test_the_diagrams_are_the_ones_of_the_program(self) -> None:
        for name in ("weather", "elevator"):
            self.assertIn(mermaid(load_chain(name)), ENGLISH)

    def test_the_elevator_and_the_cat(self) -> None:
        elevator = load_chain("elevator").transition
        self.assertEqual(period(elevator, range(4)), 2)
        pi = by_linear_solve(elevator)
        np.testing.assert_allclose(pi, np.array([1, 2, 2, 1]) / 6)
        self.assertLess(balance_gap(elevator, pi), 1e-15)
        cat = load_chain("cat").transition
        self.assertGreater(cat[2, 3], 0)
        self.assertEqual(cat[3, 2], 0)

    def test_pagerank_of_three_pages(self) -> None:
        graph = make_graph([("a", ["b"]), ("b", ["a", "c"]), ("c", ["b"])])
        a, b = Fraction(1, 3), Fraction(1, 3)
        rounds = []
        for count in (1, 2, 3):
            a, b = Fraction(1, 6) + b / 4, Fraction(1, 6) + a
            scores = pagerank(graph, 0.5, limit=count).scores
            np.testing.assert_allclose(scores, [float(a), float(b), float(a)])
            rounds += [f"{float(a):.4f}", f"{float(b):.4f}"]
        self.assertEqual(
            rounds, ["0.2500", "0.5000", "0.2917", "0.4167", "0.2708", "0.4583"]
        )
        self.assert_says(*rounds, f"{5 / 18:.4f}", f"{8 / 18:.4f}")
        self.assertEqual(math.ceil(math.log(1e-12) / math.log(0.85)), 171)

    def test_the_search(self) -> None:
        graph = load_graph("brejo")
        scores = pagerank(graph).scores
        hits = search(gazette_index(), graph, scores, "capivaras no lago", 1.0)
        self.assertEqual([hit.act for hit in hits[:2]], ["B-01", "B-11"])
        for hit in hits[:2]:
            self.assert_says(f"{hit.bm25:.3f}", f"{hit.pagerank:.4f}")
            self.assert_says(f"{hit.link_score:.3f}", f"{hit.score:.3f}")
        self.assertEqual(max(scores), scores[graph.index("B-01")])

    def test_the_gambler(self) -> None:
        game = absorption(ruin.ruin_chain(0.5, 4))
        visits = [[1.5, 1, 0.5], [1, 2, 1], [0.5, 1, 1.5]]
        np.testing.assert_allclose(game.visits, visits)
        np.testing.assert_allclose(game.steps, [3, 4, 3])
        np.testing.assert_allclose(game.ends[:, 0], [0.75, 0.5, 0.25])
        self.assertAlmostEqual(ruin.ruin_probability(0.5, 3, 10), 0.7)
        self.assertEqual(ruin.expected_bets(0.5, 3, 10), 21)
        self.assertAlmostEqual(ruin.ruin_probability(0.5, 8, 20), 0.6)
        self.assert_says(
            f"{ruin.ruin_probability(0.47, 8, 20):.4f}",
            f"{ruin.expected_bets(0.47, 8, 20):.1f}",
        )
        self.assertAlmostEqual(ruin.ruin_probability(0.5, 1, 3), 2 / 3)
        self.assertEqual(ruin.expected_bets(0.5, 1, 3), 2)

    def test_the_form(self) -> None:
        form = absorption(load_chain("paperwork"))
        self.assertAlmostEqual(form.ends[0, 0], 36 / 61)
        self.assertAlmostEqual(form.steps[0], 250 / 61)

    def test_the_returns(self) -> None:
        line = walks.origin_probabilities(1, 3)
        np.testing.assert_allclose(line, [1, 1 / 2, 3 / 8, 5 / 16])
        first = walks.first_return_probabilities(line)
        np.testing.assert_allclose(first[1:], [1 / 2, 1 / 8, 1 / 16])
        for dimension in (1, 2, 3):
            at_origin = walks.origin_probabilities(dimension, 500)
            back = walks.first_return_probabilities(at_origin).sum()
            self.assert_says(f"{back:.4f}")
        self.assert_says("1.5164", "0.3405")  # checked in test_walks with Gammas
        self.assertEqual(f"{1 - 1 / 1.5164:.4f}", "0.3405")

    def test_the_capybaras(self) -> None:
        pmf = poisson.poisson_pmf(4.0, 10)
        self.assertEqual(f"{pmf[0]:.4f}", "0.0183")
        self.assertEqual((f"{pmf[3]:.4f}", f"{pmf[4]:.4f}"), ("0.1954", "0.1954"))
        self.assertEqual(sorted(np.argsort(pmf)[-2:]), [3, 4])
        self.assert_says("0.0183", "0.1954")

    def test_the_tolerance(self) -> None:
        """A normal value is more than 4.5 standard deviations away about 7 times in a million."""
        self.assertEqual(cli.Comparison("", 0, 4.5, 1).agrees, True)
        self.assertEqual(round(math.erfc(4.5 / math.sqrt(2)) * 1e6), 7)


if __name__ == "__main__":
    unittest.main()
