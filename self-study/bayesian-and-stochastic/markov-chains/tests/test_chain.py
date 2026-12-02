"""Chains: what is accepted, trajectories, classes and periods."""

import json
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

from markov.chain import (
    Chain,
    chain_names,
    classes,
    concentrated,
    load_chain,
    mermaid,
    period,
)

WORK = Path(__file__).resolve().parents[1]


def random_chain(rng: np.random.Generator, arrows: float = 0.4) -> Chain:
    """2 to 6 states with some arrows missing; every state keeps at least one."""
    n = int(rng.integers(2, 7))
    present = rng.random((n, n)) < arrows
    present[np.arange(n), rng.integers(n, size=n)] = True
    table = np.where(present, rng.random((n, n)) + 0.05, 0.0)
    return Chain(
        tuple(f"s{i}" for i in range(n)), table / table.sum(axis=1, keepdims=True)
    )


class Definition(unittest.TestCase):
    def test_wrong_tables_are_refused(self) -> None:
        cases = [
            (("a", "b"), [[0.5, 0.5], [0.5, 0.6]], "the row of b adds up to 1.1"),
            (("a", "b"), [[1.5, -0.5], [0.5, 0.5]], "not a probability"),
            (("a", "b"), [[1.0, 0.0]], "need (2, 2)"),
            (("a", "a"), [[1.0, 0.0], [0.0, 1.0]], "repeated"),
            (("a",), [["x"]], "not a table of numbers"),
            (("a",), [[math.nan]], "not a probability"),
            ((), [], "at least one state"),
        ]
        for states, table, message in cases:
            with self.assertRaises(ValueError) as caught:
                Chain(states, table)
            self.assertIn(message, str(caught.exception))

    def test_a_chain_is_read_from_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "coin.json"
            path.write_text(
                json.dumps({"states": ["h", "t"], "transition": [[0.5, 0.5]] * 2})
            )
            self.assertEqual(load_chain(str(path)).states, ("h", "t"))
            path.write_text('{"states": ["h"]}')
            with self.assertRaisesRegex(ValueError, "needs the fields"):
                load_chain(str(path))
            path.write_text("no")
            with self.assertRaisesRegex(ValueError, "not valid JSON"):
                load_chain(str(path))

    def test_the_weather_is_the_hidden_chain_of_the_other_work(self) -> None:
        """The same transitions as models/weather.json of the hidden Markov models."""
        path = WORK.parent / "hidden-markov-models" / "models" / "weather.json"
        model = json.loads(path.read_text(encoding="utf-8"))
        chain = load_chain("weather")
        self.assertEqual(list(chain.states), model["states"])
        np.testing.assert_array_equal(chain.transition, model["transition"])

    def test_the_diagram_has_every_arrow(self) -> None:
        self.assertEqual(
            mermaid(load_chain("weather")).splitlines(),
            [
                "flowchart LR",
                "    s0((sunny))",
                "    s1((rainy))",
                "    s0 -->|0.8| s0",
                "    s0 -->|0.2| s1",
                "    s1 -->|0.4| s0",
                "    s1 -->|0.6| s1",
            ],
        )


class Trajectories(unittest.TestCase):
    def test_the_same_seed_gives_the_same_trajectory(self) -> None:
        cat = load_chain("cat")
        one, two = (cat.simulate(500, np.random.default_rng(7), 0) for _ in range(2))
        np.testing.assert_array_equal(one, two)
        self.assertEqual(len(one), 501)

    def test_no_trajectory_uses_an_impossible_move(self) -> None:
        rng = np.random.default_rng(1)
        for _ in range(60):
            chain = random_chain(rng)
            path = chain.simulate(300, rng, 0)
            self.assertTrue((chain.transition[path[:-1], path[1:]] > 0).all())

    def test_the_moves_have_the_frequencies_of_the_rows(self) -> None:
        """200,000 steps of the cat: every move is within 4.5 standard errors of its probability."""
        cat = load_chain("cat")
        path = cat.simulate(200_000, np.random.default_rng(2), 0)
        for i, row in enumerate(cat.transition):
            following = path[1:][path[:-1] == i]
            shares = np.bincount(following, minlength=4) / len(following)
            errors = np.sqrt(row * (1 - row) / len(following))
            self.assertTrue((np.abs(shares - row) <= 4.5 * errors).all())

    def test_the_distribution_after_some_steps_is_the_sum_over_the_paths(self) -> None:
        """Three steps by enumerating the 4^3 paths, against the power of the matrix."""
        cat = load_chain("cat")
        p = cat.transition
        total = np.zeros(4)
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    total[c] += p[0, a] * p[a, b] * p[b, c]
        np.testing.assert_allclose(cat.after(3, concentrated(4, 0)), total)


class Structure(unittest.TestCase):
    def test_classes_and_periods_against_the_powers_of_the_matrix(self) -> None:
        """300 random chains: j is reached from i when some power up to n has an arrow there, and the period is the
        divisor of the lengths of the loops that those powers show."""
        rng = np.random.default_rng(3)
        for _ in range(300):
            chain = random_chain(rng, arrows=0.15)
            n = len(chain)
            arrows = (chain.transition > 0).astype(int)
            powers = [np.eye(n, dtype=int)]
            for _ in range(3 * n * n):
                powers.append(((powers[-1] @ arrows) > 0).astype(int))
            reach = np.maximum.reduce(powers[: n + 1]) > 0
            found = classes(chain.transition)
            self.assertEqual(sorted(i for m, _ in found for i in m), list(range(n)))
            for members, closed in found:
                first = members[0]
                same = np.flatnonzero(reach[first] & reach[:, first]).tolist()
                self.assertEqual(members, same)
                self.assertEqual(closed, bool(reach[first].sum() == len(members)))
                loops = [k for k in range(1, len(powers)) if powers[k][first, first]]
                self.assertEqual(period(chain.transition, members), math.gcd(*loops))

    def test_the_chains_of_the_folder(self) -> None:
        self.assertEqual(chain_names(), ["cat", "elevator", "paperwork", "weather"])
        elevator = load_chain("elevator").transition
        self.assertEqual(classes(elevator), [([0, 1, 2, 3], True)])
        self.assertEqual(period(elevator, [0, 1, 2, 3]), 2)
        closed = [m for m, c in classes(load_chain("paperwork").transition) if c]
        self.assertEqual(closed, [[4], [5]])


if __name__ == "__main__":
    unittest.main()
