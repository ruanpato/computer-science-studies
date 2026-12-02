"""The results on the Bosque treebank, which are run only when its three files have been fetched."""

import unittest

from postag.data import FETCH, available, load_treebank
from postag.evaluate import evaluate
from postag.tagger import HmmTagger, MostFrequentTag, Settings


@unittest.skipUnless(available(), f"the corpus was not fetched: {FETCH}")
class Treebank(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.parts = load_treebank()

    def test_the_three_parts_have_the_sizes_of_the_release(self) -> None:
        sizes = [(len(c.sentences), c.tokens) for c in self.parts[1:]]
        self.assertEqual(sizes, [(7018, 171776), (1172, 28447), (1167, 27604)])

    def test_the_accuracies_of_the_readme_come_out_again(self) -> None:
        """On the test part: the most frequent tag, then one and two tags of context, each one better."""
        train, test = self.parts.train.sentences, self.parts.test.sentences
        expected = [
            (MostFrequentTag(train), 0.8627, 0.2782),
            (HmmTagger(train, Settings(order=2)), 0.9455, 0.8657),
            (HmmTagger(train, Settings(order=3)), 0.9494, 0.8878),
        ]
        previous = 0.0
        for tagger, accuracy, unknown in expected:
            report = evaluate(tagger, test)
            self.assertAlmostEqual(report.accuracy, accuracy, places=4)
            self.assertAlmostEqual(report.unknown_accuracy, unknown, places=4)
            self.assertGreater(report.accuracy, previous)
            previous = report.accuracy


if __name__ == "__main__":
    unittest.main()
