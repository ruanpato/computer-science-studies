"""The samplers against exact answers. How close is close enough comes from the standard error of each sampler, which the
network itself gives, and from the number of samples. The limit is 4.5 of them, and every seed is fixed."""

import math
import unittest

import numpy as np
from helpers import question, random_network, random_question

from bayesnet import library, report, theory
from bayesnet.exact import ImpossibleEvidence, elimination, factors_of, joint_table
from bayesnet.factors import Factor
from bayesnet.network import Network, NetworkError, Variable
from bayesnet.report import LIMIT, compare, growth
from bayesnet.sampling import (
    METHODS,
    check_blocks,
    forward_samples,
    gibbs_sampling,
    gibbs_updates,
    log_conditional,
    pick,
    rejection,
    sample,
    weighting,
)
from markov.chain import classes
from markov.stationary import by_linear_solve
from mcmc.diagnostics import rhat
from mcmc.samplers import gibbs

BOTH = [("Upstairs", "Downstairs")]


def leaky_lamp(leak: float) -> Network:
    """The corridor lamp with a bad contact: it disobeys the switches with a small probability."""
    lamp = library.load("lamp")
    table = np.where(lamp["Lamp"].table == 1, 1 - leak, leak)
    return Network(
        "leaky",
        [
            Variable(
                v.name, v.states, v.parents, table if v.name == "Lamp" else v.table
            )
            for v in lamp.variables
        ],
    )


class AgainstTheExactAnswer(unittest.TestCase):
    def test_every_network_with_every_sampler(self) -> None:
        """The usual question of each network with 8,000 samples and three seeds. The lamp needs its switches together."""
        for name in library.QUESTIONS:
            network, query, evidence = question(name)
            blocks = BOTH if name == "lamp" else ()
            for seed in (1, 2, 3):
                _, verdicts = compare(
                    network, query, evidence, 8000, seed, blocks=blocks
                )
                for verdict in verdicts:
                    worst = verdict.distances.max()
                    where = f"{name}, {verdict.estimate.method}, seed {seed}"
                    self.assertLessEqual(worst, LIMIT, where)
                    known = name not in ("printer", "gossip")
                    if known or (
                        name == "printer" and verdict.estimate.method != "gibbs"
                    ):
                        self.assertTrue(verdict.from_theory, where)

    def test_random_networks(self) -> None:
        """Thirty networks without zeros and two observations in each: the three samplers find the three answers."""
        rng = np.random.default_rng(9)
        for seed in range(30):
            network = random_network(rng, 5)
            query, evidence = random_question(rng, network, 2)
            _, verdicts = compare(network, query, evidence, 4000, seed)
            for verdict in verdicts:
                self.assertTrue(verdict.agrees, (seed, verdict))

    def test_the_errors_are_the_ones_of_theory(self) -> None:
        """400 runs of each sampler. The average squared error over the variance of theory is 1, give or take
        sqrt(2 / 400), the spread of an average of 400 squared normals."""
        for name, counts in (("cat", (1000, 3000)), ("alarm", (1000, 3000))):
            results = growth(*question(name), counts, 400, 10)
            for one in results:
                if name == "alarm" and one.method != "gibbs":
                    continue  # two worlds in a thousand are too few for a normal error
                for measured, expected in zip(one.measured, one.expected, strict=True):
                    ratio = (measured / expected) ** 2
                    self.assertLess(abs(ratio - 1), LIMIT * math.sqrt(2 / 400))

    def test_the_draws_know_their_own_error(self) -> None:
        """Nobody has the exact answer outside of a test. The error estimated from the draws is within a fifth of the one
        that theory gives."""
        network, query, evidence = question("cat")
        for method in METHODS:
            rng = np.random.default_rng(11)
            one = sample(method, network, query, evidence, 50_000, rng)
            expected = theory.expected_error(method, network, query, evidence, 50_000)
            np.testing.assert_allclose(one.errors, expected, rtol=0.2)

    def test_how_many_worlds_are_kept(self) -> None:
        """Rejection sampling keeps a share P(evidence) of the worlds; likelihood weighting keeps all of them."""
        network, query, evidence = question("cat")
        share = elimination(network, query, evidence).evidence
        count = 250_000  # more than one batch
        one = rejection(network, query, evidence, count, np.random.default_rng(12))
        spread = math.sqrt(count * share * (1 - share))
        self.assertLess(abs(one.used - count * share), LIMIT * spread)
        other = weighting(network, query, evidence, count, np.random.default_rng(12))
        self.assertEqual((other.used, other.drawn), (count, count))
        self.assertLess(other.effective, count)


class Drawing(unittest.TestCase):
    def test_worlds_drawn_with_parents_first(self) -> None:
        """Without evidence, the shares of the 16 worlds of the lamp are the products of its tables, and the 8 that
        cannot happen never do."""
        lamp = library.load("lamp")
        worlds, weights = forward_samples(lamp, 100_000, np.random.default_rng(13), {})
        self.assertTrue((weights == 0).all())
        shares = np.zeros((2,) * 4)
        np.add.at(shares, tuple(worlds.T), 1 / len(worlds))
        exact = joint_table(lamp).table
        self.assertTrue((shares[exact == 0] == 0).all())
        errors = np.sqrt(exact * (1 - exact) / len(worlds))
        self.assertTrue((np.abs(shares - exact) <= LIMIT * errors).all())

    def test_the_weight_is_the_probability_of_the_evidence(self) -> None:
        """Each world carries P(evidence | its parents), and the weights average to P(evidence)."""
        network, query, evidence = question("cat")
        rng = np.random.default_rng(14)
        worlds, logs = forward_samples(network, 50_000, rng, evidence)
        for world, log in list(zip(worlds, logs, strict=True))[:200]:
            states = dict(zip(network.names, world, strict=True))
            weight = 1.0
            for name, state in evidence.items():
                row = tuple(states[parent] for parent in network[name].parents)
                weight *= network[name].table[(*row, state)]
            self.assertAlmostEqual(math.exp(log), weight, places=14)
        weights = np.exp(logs)
        error = weights.std() / math.sqrt(len(weights))
        share = elimination(network, query, evidence).evidence
        self.assertLess(abs(weights.mean() - share), LIMIT * error)

    def test_a_state_with_probability_zero_is_never_picked(self) -> None:
        """At the start, in the middle and at the end of a row."""
        row = np.array([0.0, 0.5, 0.0, 0.5, 0.0])
        drawn = pick(np.tile(row, (200_000, 1)), np.random.default_rng(15))
        self.assertEqual(sorted(set(drawn.tolist())), [1, 3])

    def test_the_same_seed_gives_the_same_answer(self) -> None:
        for method in METHODS:
            network, query, evidence = question("cat")
            runs = [
                sample(method, network, query, evidence, 800, np.random.default_rng(s))
                for s in (1, 1, 2)
            ]
            first, again, other = (one.probabilities for one in runs)
            np.testing.assert_array_equal(first, again)
            self.assertFalse((first == other).all())


class Gibbs(unittest.TestCase):
    def test_the_conditionals_come_from_the_blanket(self) -> None:
        """For every world of 20 random networks, and for one or two variables drawn together, the factors near the block
        give the same conditional as the whole joint table."""
        rng = np.random.default_rng(16)
        for k in range(20):
            network = random_network(rng, 5)
            block = [str(one) for one in rng.choice(network.names, 1 + k % 2, False)]
            joint = joint_table(network)
            others = [name for name in network.names if name not in block]
            table = joint.spread((*others, *block))
            table = table.reshape(*table.shape[: len(others)], -1)
            table = table / table.sum(axis=-1, keepdims=True)
            states = np.array(list(np.ndindex(joint.table.shape)), dtype=float)
            logs = [Factor(f.names, np.log(f.table)) for f in factors_of(network)]
            found = np.exp(log_conditional(logs, network.names, block, states))
            found /= found.sum(axis=1, keepdims=True)
            columns = [network.names.index(name) for name in others]
            expected = table[tuple(states[:, columns].astype(int).T)]
            np.testing.assert_allclose(found, expected, atol=1e-13)

    def test_a_round_keeps_the_posterior(self) -> None:
        """As a matrix over the worlds, one round of updates leaves the posterior as it is, and when every world can be
        reached it is the only distribution with that property."""
        rng = np.random.default_rng(17)
        several = 0
        for k in range(120):
            network = random_network(rng, 5, zeros=0.5 * (k % 2))
            query, evidence = random_question(rng, network, 1)
            try:
                known = theory.posterior(network, query, evidence)
            except ImpossibleEvidence:
                continue
            matrix = theory.gibbs_matrix(known, evidence)
            np.testing.assert_allclose(matrix.sum(axis=1), 1, atol=1e-12)
            np.testing.assert_allclose(
                known.probabilities @ matrix, known.probabilities, atol=1e-12
            )
            count = theory.islands(known, evidence).max() + 1
            self.assertEqual(count, len(classes(matrix)))
            several += count > 1
            if count == 1:
                np.testing.assert_allclose(
                    by_linear_solve(matrix), known.probabilities, atol=1e-10
                )
        self.assertGreater(several, 3)

    def test_the_lamp_has_two_islands(self) -> None:
        """With the lamp on, one switch alone can never move. Chains that start on both islands never agree, and R-hat is
        infinite. Drawing both switches together leaves one island."""
        lamp, query, evidence = question("lamp")
        known = theory.posterior(lamp, query, evidence)
        self.assertEqual(theory.islands(known, evidence).tolist(), [0, 1])
        self.assertEqual(theory.islands(known, evidence, BOTH).tolist(), [0, 0])
        self.assertTrue(np.isinf(theory.gibbs_error(lamp, query, evidence, 100)).all())
        _, (stuck,) = compare(lamp, query, evidence, 20_000, 1, ("gibbs",))
        self.assertEqual(stuck.estimate.rhat, math.inf)
        self.assertFalse(stuck.healthy)
        _, (free,) = compare(lamp, query, evidence, 20_000, 1, ("gibbs",), BOTH)
        self.assertTrue(free.healthy and free.agrees)

    def test_chains_on_one_island_look_perfect(self) -> None:
        """Ten chains that start in the same place never move, so R-hat is 1 and the answer is wrong: 1 instead of 7/9. The
        diagnostics only see the chains. The islands are found in the tables."""
        lamp, query, evidence = question("lamp")
        part = report.exact.relevant(lamp, query, evidence)
        start = np.tile([0, 1, 0], (10, 1))
        rng = np.random.default_rng(18)
        draws = gibbs(gibbs_updates(part, evidence), start, 500, rng).draws[..., 0]
        self.assertEqual(rhat((draws == 0).astype(float)), 1)
        self.assertEqual((draws == 0).mean(), 1)
        self.assertAlmostEqual(
            elimination(lamp, query, evidence).probabilities[0], 7 / 9, places=15
        )

    def test_nearly_stuck(self) -> None:
        """A bad contact joins the islands with a narrow bridge. The answer is right in the long run, and the long run is
        longer the narrower the bridge: the error grows as 1 / sqrt(leak)."""
        _, query, evidence = question("lamp")
        errors = [
            theory.gibbs_error(leaky_lamp(leak), query, evidence, 20_000)[0]
            for leak in (0.1, 0.001, 0.00001)
        ]
        self.assertAlmostEqual(errors[2] / errors[1], 10, places=0)
        self.assertGreater(errors[1], 5 * errors[0])
        blocked = theory.gibbs_error(leaky_lamp(0.001), query, evidence, 20_000, BOTH)
        self.assertLess(blocked[0], errors[0])
        _, (slow,) = compare(leaky_lamp(0.001), query, evidence, 20_000, 1, ("gibbs",))
        self.assertFalse(slow.healthy)
        _, (fine,) = compare(leaky_lamp(0.1), query, evidence, 20_000, 1, ("gibbs",))
        self.assertTrue(fine.healthy and fine.agrees)

    def test_blocks(self) -> None:
        """A block keeps its order, the others follow alone, and a block that makes no sense is refused."""
        lamp, _, evidence = question("lamp")
        self.assertEqual(check_blocks(lamp, evidence, BOTH), [*BOTH, ("Moth",)])
        cases = [
            ([("Lamp", "Moth")], "Lamp is observed"),
            ([("Moth", "Moth")], "one block only"),
            ([("Moth", "Cat")], "no variable 'Cat'"),
        ]
        for blocks, message in cases:
            with self.assertRaisesRegex(NetworkError, message):
                check_blocks(lamp, evidence, blocks)


class Evidence(unittest.TestCase):
    def test_evidence_that_cannot_happen(self) -> None:
        """Two samplers come back without an answer, and the third has nowhere to start. None of them can tell impossible from
        very rare, and their messages do not pretend to."""
        lamp = library.load("lamp")
        evidence = lamp.evidence({"Upstairs": "up", "Downstairs": "up", "Lamp": "on"})
        for method in ("rejection", "weighting"):
            rng = np.random.default_rng(19)
            one = sample(method, lamp, "Moth", evidence, 1000, rng)
            self.assertFalse(one.answered)
            self.assertTrue(np.isnan(one.probabilities).all())
        with self.assertRaisesRegex(NetworkError, "impossible or nearly so"):
            gibbs_sampling(lamp, "Moth", evidence, 1000, np.random.default_rng(19))
        with self.assertRaises(ImpossibleEvidence):
            theory.posterior(lamp, "Moth", evidence)

    def test_without_evidence(self) -> None:
        """The question is then a marginal, and each sampler answers it too."""
        cat = library.load("cat")
        _, verdicts = compare(cat, "Memo", {}, 20_000, 20)
        self.assertTrue(all(one.agrees for one in verdicts))

    def test_thousands_of_observations(self) -> None:
        """The weights of 2,000 walks are far below the smallest double. Their logarithms are compared, not they."""
        network = library.proportion(50, 2, 2, 2000)
        walks = {f"Walk{k:02}": k % 2 for k in range(1, 2001)}
        truth = elimination(network, "Rate", walks).probabilities
        one = weighting(network, "Rate", walks, 2000, np.random.default_rng(21))
        # Every world with the same rate has the same weight, truth / prior up to a constant.
        prior = network["Rate"].table
        squares = (np.eye(50) - truth) ** 2
        errors = np.sqrt((truth**2 / prior) @ squares / 2000)
        near = truth > 1e-100  # the squares of smaller ones round to 0
        gaps = np.abs(one.probabilities - truth)[near]
        self.assertGreater(near.sum(), 10)
        self.assertTrue((gaps <= LIMIT * errors[near]).all())

    def test_numbers_that_make_no_sense(self) -> None:
        network, query, evidence = question("cat")
        rng = np.random.default_rng(22)
        with self.assertRaisesRegex(NetworkError, "must be 1 or more, not 0"):
            rejection(network, query, evidence, 0, rng)
        with self.assertRaisesRegex(NetworkError, "needs 80 samples or more, not 79"):
            gibbs_sampling(network, query, evidence, 79, rng)
        with self.assertRaisesRegex(NetworkError, "2 or more chains, not 1"):
            gibbs_sampling(network, query, evidence, 100, rng, chains=1)
        with self.assertRaisesRegex(NetworkError, "no sampler 'guess'"):
            sample("guess", network, query, evidence, 100, rng)


if __name__ == "__main__":
    unittest.main()
