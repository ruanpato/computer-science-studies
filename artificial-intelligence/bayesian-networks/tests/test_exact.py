"""Enumeration and variable elimination: the same answers as each other, as NumPy and as two other works."""

import sys
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from helpers import by_einsum, question, random_network, random_question

from bayesnet import library
from bayesnet.exact import (
    ORDERS,
    ImpossibleEvidence,
    elimination,
    elimination_order,
    enumeration,
    joint_table,
    largest_product,
)
from bayesnet.network import NetworkError
from bayesnet.report import gossip_question
from beta_binomial.beta import Beta, update

HMM = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(HMM / "self-study/bayesian-and-stochastic/hidden-markov-models"))


class Agreement(unittest.TestCase):
    def test_every_question_of_the_small_networks(self) -> None:
        """Each variable, given each state of each other one: enumeration, elimination in every order, and NumPy."""
        for name in ("alarm", "cat", "lamp"):
            network = library.load(name)
            for query, other in product(network.names, repeat=2):
                if query == other:
                    continue
                for state in range(network.size(other)):
                    evidence = {other: state}
                    weights = by_einsum(network, query, evidence)
                    slow = enumeration(network, query, evidence)
                    self.assertAlmostEqual(slow.evidence, weights.sum(), places=14)
                    for order in ORDERS:
                        fast = elimination(network, query, evidence, order)
                        np.testing.assert_allclose(
                            fast.probabilities, slow.probabilities, rtol=0, atol=1e-13
                        )
                        np.testing.assert_allclose(
                            fast.probabilities, weights / weights.sum(), rtol=0, atol=1e-13
                        )  # fmt: skip
                        self.assertAlmostEqual(fast.evidence, slow.evidence, places=14)

    def test_random_networks_with_zeros(self) -> None:
        """Two hundred networks with a quarter of zeros. Where NumPy finds that the evidence is impossible, both say so."""
        rng = np.random.default_rng(4)
        impossible = 0
        for k in range(200):
            network = random_network(rng, 8, zeros=0.25)
            query, evidence = random_question(rng, network, k % 5)
            weights = by_einsum(network, query, evidence)
            if weights.sum() == 0:
                impossible += 1
                for method in (enumeration, elimination):
                    with self.assertRaises(ImpossibleEvidence):
                        method(network, query, evidence)
                continue
            truth = weights / weights.sum()
            order = [n for n in rng.permutation(network.names) if n not in evidence]
            order.remove(query)
            for answer in (
                enumeration(network, query, evidence),
                elimination(network, query, evidence),
                elimination(network, query, evidence, order, prune=False),
            ):
                np.testing.assert_allclose(
                    answer.probabilities, truth, rtol=0, atol=1e-12
                )
                self.assertAlmostEqual(answer.evidence / weights.sum(), 1, places=10)
        self.assertGreater(impossible, 5)

    def test_the_larger_networks(self) -> None:
        """The printer, with every variable as the question, and the gossip, which enumeration refuses."""
        network, _, evidence = question("printer")
        for query in network.names:
            if query not in evidence:
                weights = by_einsum(network, query, evidence)
                for method in (enumeration, elimination):
                    answer = method(network, query, evidence)
                    np.testing.assert_allclose(
                        answer.probabilities, weights / weights.sum(), atol=1e-13
                    )
        network, query, evidence = gossip_question(21)
        weights = by_einsum(network, query, evidence)
        np.testing.assert_allclose(
            elimination(network, query, evidence).probabilities,
            weights / weights.sum(),
            atol=1e-13,
        )
        with self.assertRaisesRegex(NetworkError, "would visit 2,097,152 worlds"):
            enumeration(network, query, evidence)

    def test_the_alarm_in_fractions(self) -> None:
        """P(burglary | both call) with whole numbers only, from the 32 products of the tables."""
        alarm, query, evidence = question("alarm")
        totals = [Fraction(0), Fraction(0)]
        for burglary, earthquake, ringing in product((0, 1), repeat=3):
            term = Fraction(1)
            world = {"Burglary": burglary, "Earthquake": earthquake, "Alarm": ringing}
            world |= evidence
            for one in alarm.variables:
                row = tuple(world[parent] for parent in one.parents)
                term *= Fraction(str(one.table[(*row, world[one.name])]))
            totals[burglary] += term
        exact = totals[0] / sum(totals)
        self.assertAlmostEqual(float(exact), 0.2841718353643929, places=15)
        found = elimination(alarm, query, evidence)
        self.assertAlmostEqual(found.probabilities[0], float(exact), places=14)
        self.assertAlmostEqual(found.evidence, float(sum(totals)), places=15)


class Limits(unittest.TestCase):
    def test_many_observations_do_not_round_to_zero(self) -> None:
        """2,000 walks, half of them with a broken mug. Their probability is e^-1390, far below the smallest double, and
        its logarithm is the sum that one gets by hand, because the walks are independent given the rate."""
        network = library.proportion(50, 2, 2, 2000)
        walks = {f"Walk{k:02}": k % 2 for k in range(1, 2001)}
        answer = elimination(network, "Rate", walks)
        tables = network["Rate"].table, network["Walk01"].table
        logs = np.log(tables[0]) + 1000 * np.log(tables[1]).sum(axis=1)
        self.assertLess(answer.log_evidence, -1380)
        self.assertEqual(answer.evidence, 0)
        self.assertAlmostEqual(
            answer.log_evidence, float(np.logaddexp.reduce(logs)), places=9
        )
        self.assertAlmostEqual(float(answer.probabilities.sum()), 1, places=12)

    def test_an_order_that_is_too_expensive_is_refused(self) -> None:
        """Forty colleagues and the secret first: the size of the factor is known before anything is computed."""
        network, query, evidence = gossip_question(40)
        with self.assertRaisesRegex(NetworkError, "2,199,023,255,552 numbers"):
            elimination(network, query, evidence, "forward")
        self.assertEqual(elimination(network, query, evidence).largest, 4)

    def test_the_size_of_the_largest_product_is_predicted(self) -> None:
        """The plan without numbers and the real run agree, in every order, on 40 random networks."""
        rng = np.random.default_rng(5)
        for _ in range(40):
            network = random_network(rng, 9)
            query, evidence = random_question(rng, network, 2)
            for how in ORDERS:
                order = elimination_order(network, query, evidence, how)
                answer = elimination(network, query, evidence, order, prune=False)
                self.assertEqual(
                    answer.largest, largest_product(network, evidence, order)
                )

    def test_questions_that_make_no_sense(self) -> None:
        network = library.load("lamp")
        both = network.evidence({"Upstairs": "up", "Downstairs": "up", "Lamp": "on"})
        cases = [
            ("Moth", both, "Lamp=on cannot happen in lamp: its probability is 0"),
            ("Lamp", {"Lamp": 0}, "Lamp is the question and also part of the evidence"),
            ("Cat", {}, "has no variable 'Cat'; it has Upstairs, Downstairs"),
            ("Lamp", {"Moth": 2}, "Moth has no state number 2"),
        ]
        for query, evidence, message in cases:
            for method in (enumeration, elimination):
                with self.assertRaisesRegex(NetworkError, message):
                    method(network, query, evidence)
        with self.assertRaisesRegex(NetworkError, "name each of Upstairs, Downstairs"):
            elimination(network, "Lamp", {}, ["Upstairs"])

    def test_irrelevant_variables_change_nothing(self) -> None:
        """Ignoring what is below the question gives the same numbers with less work."""
        network, _, _ = question("cat")
        whole = elimination(network, "Mood", {}, prune=False)
        part = elimination(network, "Mood", {})
        np.testing.assert_allclose(whole.probabilities, part.probabilities, atol=1e-15)
        self.assertLess(part.multiplications, whole.multiplications)


class OtherWorks(unittest.TestCase):
    def test_the_beta_binomial_model(self) -> None:
        """A rate with 200 values and 20 walks of Sir Pounce: the mean and the variance of Beta(17, 13)."""
        network = library.proportion(200, 4, 6, 20)
        rates = np.array([float(state) for state in network["Rate"].states])
        walks = {f"Walk{k:02}": int(k > 13) for k in range(1, 21)}
        found = elimination(network, "Rate", walks).probabilities
        exact = update(Beta(4, 6), 13, 20)
        mean = found @ rates
        self.assertAlmostEqual(mean, exact.mean, places=9)
        self.assertAlmostEqual(found @ (rates - mean) ** 2, exact.variance, places=9)

    def test_a_hidden_markov_model(self) -> None:
        """Unrolled in time, the weather guessed from a cat is a network, and elimination finds the probabilities of the
        forward and backward algorithms."""
        from hmm.inference import posteriors
        from hmm.model import load_model

        model = load_model("weather")
        rng = np.random.default_rng(6)
        _, seen = model.sample(8, rng)
        tables = (model.initial, model.transition, model.emission)
        network = library.chain_of_states(model.states, model.symbols, *tables, 8)
        evidence = {f"Symbol{t}": int(code) for t, code in enumerate(seen, start=1)}
        likelihoods = model.likelihoods(seen)
        expected = posteriors(model.initial, model.transition, likelihoods)
        for t in range(8):
            found = elimination(network, f"State{t + 1}", evidence)
            np.testing.assert_allclose(
                found.probabilities, expected.gamma[t], atol=1e-13
            )


class Joint(unittest.TestCase):
    def test_the_worlds_add_up_to_one(self) -> None:
        """The product of the tables is a distribution, and each cell is the probability of its world."""
        for name in ("alarm", "cat", "lamp", "printer"):
            network = library.load(name)
            joint = joint_table(network)
            self.assertAlmostEqual(float(joint.table.sum()), 1, places=13)
            for cell in list(np.ndindex(joint.table.shape))[
                :: max(1, joint.table.size // 50)
            ]:
                world = dict(zip(network.names, cell, strict=True))
                self.assertAlmostEqual(
                    float(joint.table[cell]), network.probability(world), places=15
                )


if __name__ == "__main__":
    unittest.main()
