import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import context
import numpy as np

try:
    from sklearn import metrics
except ImportError:
    metrics = None

from keyword_spotting import evaluate, model, sets, whistles
from keyword_spotting.cli import fit_spotter
from keyword_spotting.clips import LENGTH, NOBODY, Clip
from keyword_spotting.mfccs import Recipe
from keyword_spotting.siblings import Style, neuralnet

SETTINGS = model.Settings(epochs=15)


class SpotterTest(unittest.TestCase):
    """The whole way on whistles, from the sound to the decision."""

    @classmethod
    def setUpClass(cls):
        cls.sets = sets.whistle_sets()
        cls.spotter, cls.curve, cls.ready = fit_spotter(cls.sets, SETTINGS, 0)

    def test_it_understands_neighbours_that_it_never_heard(self):
        labels = self.sets.task.labels(self.sets.test)
        accuracy = np.mean(self.spotter.predict(self.sets.test) == labels)
        baseline = evaluate.majority(self.sets.task.labels(self.sets.train), labels)
        self.assertAlmostEqual(baseline, 4 / 9)
        self.assertGreater(accuracy, 0.85)

    def test_the_same_seed_gives_the_same_answers(self):
        again, _, _ = fit_spotter(self.sets, SETTINGS, 0)
        other, _, _ = fit_spotter(self.sets, replace(SETTINGS, seed=2), 0)
        held = model.flat(self.ready.validation)
        first, same, different = (
            s.network.forward(held) for s in (self.spotter, again, other)
        )
        np.testing.assert_allclose(first, same, atol=1e-9)
        self.assertGreater(np.abs(first - different).max(), 1e-3)

    def test_the_network_kept_is_the_one_of_the_best_epoch(self):
        found = neuralnet.accuracy(
            self.spotter.network,
            model.flat(self.ready.validation),
            self.ready.validation_labels,
        )
        self.assertEqual(found, max(self.curve.accuracies))
        self.assertEqual(found, self.curve.accuracies[self.curve.best - 1])

    def test_a_saved_spotter_answers_the_same(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a" / "model.json"
            self.spotter.save(path)
            back = model.Spotter.load(path)
        samples = whistles.whistle("music", 40).samples
        np.testing.assert_allclose(
            back.probabilities(samples), self.spotter.probabilities(samples), rtol=1e-9
        )
        self.assertEqual((back.task, back.recipe), (whistles.TASK, self.spotter.recipe))

    def test_the_probabilities_add_up_to_1_for_any_length(self):
        for count in (2000, LENGTH, 3 * LENGTH):
            found = self.spotter.probabilities(np.random.default_rng(1).random(count))
            self.assertAlmostEqual(float(found.sum()), 1.0)

    def test_a_file_that_is_not_a_model_says_what_to_do(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.json"
            with self.assertRaisesRegex(model.ModelError, "Train one first"):
                model.Spotter.load(path)
            for content in ("not json", "{}", "[]"):
                path.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(model.ModelError, "Train it again"):
                    model.Spotter.load(path)


@unittest.skipIf(context.torch is None, "PyTorch is not here")
class TorchTest(unittest.TestCase):
    def test_the_network_from_scratch_learns_as_its_twin_in_pytorch(self):
        from keyword_spotting import convnet

        ready = sets.prepare(sets.whistle_sets((8, 2, 2), 1), Recipe())
        network = neuralnet.Network([663, 16, 6], hidden="relu", output="softmax")
        before = network.weights[0].copy()
        probability, weight = convnet.train_twins(
            network, ready.train, ready.train_labels, model.Settings(epochs=3)
        )
        self.assertGreater(np.abs(network.weights[0] - before).max(), 1e-3)
        self.assertLess(probability, 1e-8)
        self.assertLess(weight, 1e-8)

    def test_the_comparison_runs_from_start_to_end(self):
        from keyword_spotting import experiments

        chosen = sets.whistle_sets((12, 4, 8), 1)
        results = experiments.run(chosen, replace(SETTINGS, epochs=8), 1, 1)
        rows = results["rows"]
        self.assertEqual([r["copies"] for r in rows], [0, 0, 1, 1])
        plain, _, robust, _ = (experiments.mean(r, "noise at 0 dB") for r in rows)
        self.assertGreater(robust, plain)
        text = "\n".join(experiments.report(results, Style(False)))
        self.assertIn("convolutional, 1 changed copies", text)


class EvaluateTest(unittest.TestCase):
    @unittest.skipIf(metrics is None, "scikit-learn is not here")
    def test_the_matrix_and_the_rates_are_those_of_scikit_learn(self):
        rng = np.random.default_rng(8)
        real = rng.integers(0, 5, 400)
        said = np.where(rng.random(400) < 0.6, real, rng.integers(0, 5, 400))
        matrix = evaluate.confusion(real, said, 5)
        np.testing.assert_array_equal(matrix, metrics.confusion_matrix(real, said))
        self.assertAlmostEqual(
            evaluate.accuracy(matrix), metrics.accuracy_score(real, said)
        )
        recall, precision = zip(*evaluate.per_class(matrix), strict=True)
        np.testing.assert_allclose(
            recall, metrics.recall_score(real, said, average=None)
        )
        np.testing.assert_allclose(
            precision, metrics.precision_score(real, said, average=None)
        )

    def test_the_most_frequent_class_is_taken_from_the_training(self):
        train, test = np.array([1, 1, 0]), np.array([0, 0, 0, 1])
        self.assertEqual(evaluate.majority(train, test), 0.25)

    def test_people_who_are_all_right_or_all_wrong_give_a_wider_interval(self):
        none = np.zeros(1)
        clips = [
            Clip(f"{p}/{k}", "a", str(p), none) for p in range(40) for k in range(10)
        ]
        alone = [Clip(f"{i}", "a", NOBODY, none) for i in range(400)]
        correct = np.repeat(np.arange(40) % 4 > 0, 10)
        low, high = evaluate.speaker_interval(clips, correct)
        narrow_low, narrow_high = evaluate.speaker_interval(alone, correct)
        self.assertLess(low, narrow_low)
        self.assertGreater(high, narrow_high)
        self.assertEqual(evaluate.speaker_interval(clips, np.full(400, True)), (1, 1))

    def test_the_words_of_unknown_say_what_they_are_taken_for(self):
        clips = [
            Clip(str(i), word, "x", np.zeros(1))
            for i, word in enumerate(["bed", "bed", "cat"])
        ]
        real, said = np.array([2, 2, 2]), np.array([2, 0, 2])
        rows = evaluate.by_word(clips, real, said, 2)
        self.assertEqual(rows, [("bed", 2, 1, 0), ("cat", 1, 0, None)])


if __name__ == "__main__":
    unittest.main()
