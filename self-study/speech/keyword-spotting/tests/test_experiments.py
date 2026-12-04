import unittest
from unittest import mock

import context  # noqa: F401

from keyword_spotting import experiments, model, sets, whistles
from keyword_spotting.cli import fit_spotter
from keyword_spotting.clips import SILENCE

SETTINGS = model.Settings(hidden=(32,), epochs=12)


class NewWordsTest(unittest.TestCase):
    def test_each_unknown_word_is_judged_by_a_network_that_never_heard_it(self):
        chosen = sets.whistle_sets((12, 4, 8), 1)
        unknown = [c for c in chosen.test if c.word in whistles.OTHERS]
        trained = []

        def prepare(part, *rest):
            trained.append({c.word for c in (*part.train, *part.validation)})
            return sets.prepare(part, *rest)

        with mock.patch.object(experiments, "prepare", prepare):
            found = experiments.new_words(chosen, SETTINGS, changed=1, folds=4)
        everything = {*whistles.COMMANDS, *whistles.OTHERS, SILENCE}
        self.assertEqual(trained[0], everything)
        removed = [everything - words for words in trained[1:]]
        self.assertEqual(sorted(w for g in removed for w in g), sorted(whistles.OTHERS))
        self.assertEqual([len(group) for group in removed], [1] * 4)
        self.assertEqual((found.clips, found.taught), (len(unknown), 4))
        self.assertGreater(found.heard, found.unheard)


class StreetTest(unittest.TestCase):
    def test_every_command_of_a_long_sound_is_right_wrong_or_missed(self):
        chosen = sets.whistle_sets()
        spotter, _, _ = fit_spotter(chosen, SETTINGS, 1)
        score, minutes = experiments.street(spotter, chosen, 10_000)
        words = [c.word for c in chosen.test if c.word != SILENCE]
        commands = sum(word in whistles.COMMANDS for word in words)
        self.assertEqual(score.right + score.wrong + score.missed, commands)
        self.assertGreater(score.right, commands / 2)
        self.assertAlmostEqual(minutes, (2 * len(words) + 1) / 60)


if __name__ == "__main__":
    unittest.main()
