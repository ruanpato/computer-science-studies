import unittest

import context  # noqa: F401
import numpy as np

from keyword_spotting import model, sets, whistles
from keyword_spotting.cli import fit_spotter
from keyword_spotting.clips import RATE, Task
from keyword_spotting.stream import Rule, Score, chunks, listen, score


class FakeSpotter:
    """Sure of the command whose number is the largest sample of the window, or of silence when that is 0."""

    task = Task(("one", "two"))

    def probabilities(self, samples):
        found = np.zeros(4)
        loudest = int(samples.max())
        found[loudest - 1 if loudest else 3] = 1.0
        return found


class ListenTest(unittest.TestCase):
    def test_the_pieces_may_have_any_size(self):
        samples = np.zeros(4 * RATE)
        samples[2 * RATE] = 1
        whole = list(listen(FakeSpotter(), [samples]))
        cuts = np.sort(np.random.default_rng(2).integers(0, samples.shape[0], 30))
        parts = list(listen(FakeSpotter(), np.split(samples, cuts)))
        self.assertEqual(len(whole), 31)
        self.assertEqual([m.time for m in whole], [m.time for m in parts])
        self.assertEqual([m.command for m in whole], [m.command for m in parts])
        self.assertEqual([m.command for m in whole if m.command], ["one"])

    def test_a_command_that_lasts_is_announced_again_only_after_the_rest(self):
        moments = listen(FakeSpotter(), [np.full(4 * RATE, 2.0)], Rule(rest=1.45))
        times = [m.time for m in moments if m.command]
        np.testing.assert_allclose(times, [0.7, 2.2])

    def test_the_average_must_reach_the_threshold(self):
        samples = np.zeros(3 * RATE)
        samples[0] = 1  # only in the first window
        moments = listen(FakeSpotter(), [samples])
        self.assertFalse([m for m in moments if m.command])

    def test_less_than_a_second_gives_nothing(self):
        self.assertEqual(list(listen(FakeSpotter(), [np.zeros(RATE - 1)])), [])

    def test_the_commands_of_a_noisy_minute_are_heard_in_time(self):
        spotter, _, _ = fit_spotter(sets.whistle_sets(), model.Settings(epochs=15), 2)
        rng = np.random.default_rng(6)
        words = list(whistles.COMMANDS) * 4 + list(whistles.OTHERS) * 2
        parts, said = [np.zeros(RATE)], []
        for i, word in enumerate(rng.permutation(words)):
            start = sum(p.shape[0] for p in parts) / RATE
            if word in whistles.COMMANDS:
                said.append((start + 0.5, str(word)))
            parts += [whistles.whistle(word, 60 + i).samples, np.zeros(RATE)]
        sound = np.concatenate(parts)
        sound = sound + rng.normal(0, 0.003, sound.shape[0])
        moments = listen(spotter, chunks(sound), delay=0.0)
        result = score(said, [(m.time, m.command) for m in moments if m.command])
        self.assertEqual(result.right + result.wrong + result.missed, 16)
        self.assertGreaterEqual(result.right, 11)


class ScoreTest(unittest.TestCase):
    def test_right_wrong_missed_and_invented(self):
        said = [(1.0, "one"), (3.0, "two"), (5.0, "one"), (7.0, "two")]
        announced = [(1.2, "one"), (3.1, "one"), (6.0, "one"), (7.5, "two")]
        self.assertEqual(score(said, announced), Score(2, 1, 1, 1))

    def test_one_announcement_answers_only_one_command(self):
        said = [(1.0, "one"), (1.5, "one")]
        self.assertEqual(score(said, [(1.2, "one")]), Score(1, 0, 1, 0))


if __name__ == "__main__":
    unittest.main()
