"""The search: the gains, the climbs, and the share of letters that the attack decrypts correctly."""

import unittest

import numpy as np

from breaker.attack import (
    FIRST,
    SECOND,
    NothingToAttack,
    Triples,
    attack,
    candidate_of,
    climb,
    frequency_candidate,
    key_of,
    pair_gains,
    pair_score,
    random_candidate,
)
from breaker.corpus import pocket
from breaker.letters import count_ngrams, to_numbers
from breaker.measure import letters_right, measure, passage, plain_words
from breaker.model import train
from coding.substitution import LATIN, Key, in_groups, prepare

SOURCE = pocket()
MODELS = {spaces: train(SOURCE.training, spaces) for spaces in (True, False)}
REPORT = prepare(SOURCE.held_out, accents="strip")


def exchanged(p: np.ndarray, i: int, j: int) -> np.ndarray:
    q = p.copy()
    q[[i, j]] = q[[j, i]]
    return q


class Search(unittest.TestCase):
    def setUp(self):
        self.source = np.random.default_rng(1977)

    def test_the_gain_of_each_exchange_is_the_difference_of_the_scores(self):
        for spaces, model in MODELS.items():
            numbers = to_numbers(Key.generate(1).encrypt(REPORT[:500]), spaces)
            counts = count_ngrams(numbers, 2, model.symbols)
            triples = Triples.of(numbers, model.symbols)
            for _ in range(5):
                p = random_candidate(self.source, model.symbols)
                others = [
                    exchanged(p, i, j) for i, j in zip(FIRST, SECOND, strict=True)
                ]
                before = pair_score(counts, model.pairs, p)
                np.testing.assert_allclose(
                    pair_gains(counts, model.pairs, p),
                    [pair_score(counts, model.pairs, q) - before for q in others],
                    atol=1e-8,
                )
                before = triples.score(model.triples, p)
                np.testing.assert_allclose(
                    triples.gains(model.triples, p),
                    [triples.score(model.triples, q) - before for q in others],
                    atol=1e-8,
                )

    def test_the_gains_hold_for_any_counts_and_table(self):
        for _ in range(50):
            counts = self.source.integers(0, 9, (27, 27))
            table = self.source.normal(size=(27, 27))
            p = random_candidate(self.source, 27)
            gains = pair_gains(counts, table, p)
            k = int(self.source.integers(len(FIRST)))
            after = pair_score(counts, table, exchanged(p, FIRST[k], SECOND[k]))
            self.assertAlmostEqual(gains[k], after - pair_score(counts, table, p))

    def test_a_climb_ends_where_no_exchange_improves(self):
        model = MODELS[True]
        counts = count_ngrams(to_numbers(Key.generate(2).encrypt(REPORT), True), 2, 27)
        for _ in range(10):
            path = climb(
                random_candidate(self.source, 27),
                lambda p: pair_gains(counts, model.pairs, p),
            )
            scores = [pair_score(counts, model.pairs, move.p) for move in path]
            self.assertEqual(scores, sorted(scores))
            end = path[-1].p
            self.assertLess(pair_gains(counts, model.pairs, end).max(), 1e-6)
            self.assertEqual(sorted(end), list(range(27)))
            self.assertEqual(end[26], 26)

    def test_a_key_and_its_candidate_are_two_forms_of_the_same_thing(self):
        for seed in range(50):
            key = Key.generate(seed)
            self.assertEqual(key_of(candidate_of(key, 27)), key)
            numbers = to_numbers(key.encrypt(LATIN), False)
            self.assertEqual(candidate_of(key)[numbers].tolist(), list(range(26)))

    def test_the_first_guess_matches_the_frequencies_in_order(self):
        model = MODELS[False]
        by_frequency = [LATIN[i] for i in model.by_frequency()]
        text = "".join(letter * (30 - i) for i, letter in enumerate(by_frequency))
        key = Key.generate(3)
        p = frequency_candidate(to_numbers(key.encrypt(text), False), model)
        self.assertEqual(key_of(p), key)

    def test_the_scores_of_the_steps_are_the_scores_of_their_keys(self):
        model = MODELS[True]
        cipher = Key.generate(4).encrypt(REPORT[:400])
        numbers = to_numbers(cipher, True)
        counts, triples = count_ngrams(numbers, 2, 27), Triples.of(numbers, 27)
        result = attack(cipher, model, restarts=5)
        self.assertEqual(result.climb[-1].key, result.key)
        self.assertEqual({step.unit for step in result.climb}, {"pair", "triple"})
        for step in result.climb:
            p = candidate_of(step.key, 27)
            if step.unit == "pair":
                expected = pair_score(counts, model.pairs, p) / counts.sum()
            else:
                expected = triples.score(model.triples, p) / triples.count.sum()
            self.assertAlmostEqual(step.score, expected)


class Edges(unittest.TestCase):
    def test_a_ciphertext_without_a_pair_is_refused(self):
        for cipher in ("", "7!", "x", "ããã"):
            with self.assertRaises(NothingToAttack):
                attack(cipher, MODELS[False])
        with self.assertRaises(NothingToAttack):
            attack("", MODELS[True])

    def test_two_letters_give_a_whole_key(self):
        result = attack("xy", MODELS[False])
        self.assertEqual(sorted(result.key.letters), sorted(LATIN))
        self.assertEqual(result.unseen, LATIN.replace("x", "").replace("y", ""))
        self.assertEqual(result.unit, "pair")

    def test_the_same_seed_gives_the_same_result(self):
        cipher = Key.generate(5).encrypt(REPORT[:150])
        one, two = (attack(cipher, MODELS[True], seed=8) for _ in range(2))
        self.assertEqual((one.key, one.pair_scores), (two.key, two.pair_scores))

    def test_more_restarts_never_give_a_worse_pair_score(self):
        cipher = Key.generate(6).encrypt(REPORT[:150])
        scores = [
            attack(cipher, MODELS[False], restarts=n, triples=False).score
            for n in (0, 5, 20, 60)
        ]
        self.assertEqual(scores, sorted(scores))

    def test_accents_that_were_kept_do_not_stop_the_attack(self):
        key = Key.generate(7)
        cipher = key.encrypt(SOURCE.held_out)
        found = attack(cipher, MODELS[True]).key.decrypt(cipher)
        self.assertGreater(letters_right(found, SOURCE.held_out), 0.97)


class Success(unittest.TestCase):
    """Thresholds with the pocket text as the model; test_corpus.py has those of the corpus."""

    def test_the_report_is_read_with_20_random_keys_with_and_without_spaces(self):
        letters = prepare(REPORT, others="drop")
        for seed in range(20):
            key = Key.generate(seed)
            cipher, telegram = key.encrypt(REPORT), in_groups(key.encrypt(letters))
            found = attack(cipher, MODELS[True], seed=seed).key.decrypt(cipher)
            self.assertGreater(letters_right(found, REPORT), 0.97)
            found = attack(telegram, MODELS[False], seed=seed).key.decrypt(telegram)
            found = "".join(found.split())
            self.assertGreater(letters_right(found, letters), 0.97)

    def test_the_first_guess_alone_does_not_read_it(self):
        cipher = Key.generate(9).encrypt(REPORT)
        guess = attack(cipher, MODELS[True], restarts=0).first.decrypt(cipher)
        self.assertLess(letters_right(guess, REPORT), 0.7)

    def test_longer_ciphertexts_are_easier(self):
        for spaces, model in MODELS.items():
            rows = list(measure(model, SOURCE.held_out, (60, 800), trials=10))
            self.assertGreater(rows[1].pairs, 0.95)
            self.assertGreater(rows[1].triples, 0.95)
            self.assertGreater(rows[1].triples, rows[0].triples + 0.1, spaces)

    def test_a_passage_has_exactly_the_letters_asked(self):
        words = plain_words("A garça, às 7h, não viu nada!")
        self.assertEqual(words, ["a", "garca", "as", "h", "nao", "viu", "nada"])
        source = np.random.default_rng(0)
        for letters in (1, 7, 50):
            text = passage(words, letters, source)
            self.assertEqual(len(text.replace(" ", "")), letters)

    def test_the_share_of_letters_ignores_what_is_not_a_letter(self):
        self.assertEqual(letters_right("Pxo, 7", "pao, 7"), 2 / 3)


if __name__ == "__main__":
    unittest.main()
