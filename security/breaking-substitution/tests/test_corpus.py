"""What needs the Bosque corpus: its frequencies, and the success of the attack on passages never counted."""

import unittest

from breaker.corpus import CORPUS, FETCH, bosque, split
from breaker.measure import measure
from breaker.model import train, unicity_distance
from coding.substitution import LATIN


class Split(unittest.TestCase):
    def test_one_block_in_ten_is_held_out(self):
        training, held_out = split([str(i) for i in range(1020)])
        self.assertEqual(
            held_out,
            [str(i) for i in range(450, 500)] + [str(i) for i in range(950, 1000)],
        )
        self.assertEqual(len(training) + len(held_out), 1020)


@unittest.skipUnless(CORPUS.is_file(), f"the corpus was not fetched ({FETCH})")
class Bosque(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = bosque()
        cls.models = {
            spaces: train(cls.source.training, spaces) for spaces in (True, False)
        }

    def test_the_corpus_has_7018_sentences_and_a_tenth_is_held_out(self):
        training = len(self.source.training.splitlines())
        held_out = len(self.source.held_out.splitlines())
        self.assertEqual(training + held_out, 7018)
        self.assertEqual(held_out, 700)

    def test_a_e_and_o_lead_and_k_w_and_y_close(self):
        ordered = "".join(LATIN[i] for i in self.models[True].by_frequency())
        self.assertEqual(ordered[:3], "aeo")
        self.assertEqual(set(ordered[-3:]), set("kwy"))

    def test_long_held_out_passages_are_read(self):
        """Of 800 letters, 20 passages, each with its own key."""
        for model in self.models.values():
            (row,) = measure(model, self.source.held_out, (800,), trials=20)
            self.assertGreater(row.triples, 0.98)
            self.assertGreaterEqual(row.triples_read, 0.95)

    def test_the_estimate_of_the_unicity_distance_is_below_100_letters(self):
        self.assertTrue(40 < unicity_distance(self.models[False]) < 100)


if __name__ == "__main__":
    unittest.main()
