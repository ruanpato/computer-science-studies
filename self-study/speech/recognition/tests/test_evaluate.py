"""Running and scoring with recognisers that recite a script, and with the invented comparison."""

import json
import math
import unittest

import numpy as np

from recognition import audio, data, evaluate, normalise
from recognition.recognisers import Segment, Transcript

INVENTED = data.WORK / "samples" / "invented.json"


class Reciter:
    """A recogniser that answers from a list, each time slower than the last."""

    threads = 1
    load_seconds = 0.25

    def __init__(self, name: str, lines: list[str]) -> None:
        self.name = name
        self.lines = lines
        self.calls = 0

    def transcribe(self, heard: audio.Audio) -> Transcript:
        text = self.lines[int(heard.samples[0])]
        self.calls += 1
        segments = (Segment(0.0, heard.seconds, text),) if text else ()
        return Transcript(self.name, segments, heard.seconds, 0.1 * self.calls)


def sound(number: int, seconds: float = 1.0) -> audio.Audio:
    """One second whose first sample says which line to recite."""
    samples = np.zeros(int(seconds * audio.RATE), dtype=np.int16)
    samples[0] = number
    return audio.Audio(samples)


class Running(unittest.TestCase):
    def test_the_transcripts_and_the_times_are_kept_in_order(self) -> None:
        """The time of a recording is the median of its rounds: 0.1, 0.3 and 0.5 s give 0.3 s."""
        reciter = Reciter("reciter", ["um pato", ""])
        results = evaluate.run(
            ["Um pato.", "Dois patos."], [sound(0), sound(1, 2)], [reciter], repeat=3
        )
        found = results["runs"][0]
        self.assertEqual(found["transcripts"], ["um pato", ""])
        np.testing.assert_allclose(found["seconds"], [0.3, 0.4])
        seconds, factor = evaluate.speed(found, results["audio_seconds"])
        self.assertAlmostEqual(seconds, 0.7)
        self.assertAlmostEqual(factor, 0.7 / 3)
        self.assertEqual(found["load_seconds"], 0.25)
        self.assertEqual(evaluate.rounds(results), [[0.5, 0.5, 0.5]])

    def test_results_survive_a_file(self) -> None:
        """What `run` gives is plain JSON, and scores the same after being written and read."""
        results = evaluate.run(["Um pato."], [sound(0)], [Reciter("r", ["um gato"])])
        again = json.loads(json.dumps(results))
        self.assertEqual(evaluate.score(again), evaluate.score(results))
        self.assertEqual(evaluate.score(again)[0].total.rate, 0.5)


class Scoring(unittest.TestCase):
    def setUp(self) -> None:
        self.results = json.loads(INVENTED.read_text(encoding="utf-8"))

    def test_both_sides_are_normalised(self) -> None:
        """Counted by hand: the scribe has only the 8 words it made up, over 68 reference words."""
        parrot, scribe = evaluate.score(self.results)
        self.assertEqual(scribe.total.reference, 68)
        self.assertEqual((scribe.total.insertions, scribe.total.errors), (8, 8))
        self.assertEqual(parrot.total.errors, 9)

    def test_the_interval_holds_the_rate_and_repeats(self) -> None:
        for scored in evaluate.score(self.results):
            low, high = evaluate.interval(scored)
            self.assertLessEqual(low, scored.total.rate)
            self.assertGreaterEqual(high, scored.total.rate)
            self.assertEqual((low, high), evaluate.interval(scored))

    def test_equal_sentences_have_no_spread(self) -> None:
        """When every sentence has one error in four words, every draw has a rate of 25%."""
        results = evaluate.run(
            ["a b c d"] * 10, [sound(0)] * 10, [Reciter("r", ["a b c x"])]
        )
        self.assertEqual(evaluate.interval(evaluate.score(results)[0]), (0.25, 0.25))

    def test_a_recogniser_does_not_differ_from_itself(self) -> None:
        parrot, scribe = evaluate.score(self.results)
        self.assertEqual(evaluate.difference(parrot, parrot), (0.0, 0.0, 0.0))
        gap, low, high = evaluate.difference(parrot, scribe)
        self.assertAlmostEqual(gap, parrot.total.rate - scribe.total.rate)
        self.assertLessEqual(low, gap)
        self.assertGreaterEqual(high, gap)

    def test_the_interval_is_as_wide_as_the_theory_says(self) -> None:
        """With 400 sentences of one word, half of them wrong, the rate has a standard error of 2.5 points."""
        source = np.random.default_rng(1)
        wrong = source.permutation([0, 1] * 200)
        results = evaluate.run(
            ["sim"] * 400,
            [sound(int(w)) for w in wrong],
            [Reciter("r", ["sim", "não"])],
        )
        low, high = evaluate.interval(evaluate.score(results)[0])
        self.assertAlmostEqual((high - low) / 2, 1.96 * math.sqrt(0.25 / 400), 2)

    def test_the_substitutions_are_counted(self) -> None:
        self.assertEqual(
            evaluate.score(self.results)[0].substitutions()["avô", "avó"], 1
        )

    def test_the_level_changes_only_the_spelling(self) -> None:
        """More normalisation never adds an error to the invented transcripts."""
        for k in range(2):
            rates = [
                evaluate.score(self.results, level)[k].total.rate
                for level in normalise.LEVELS
            ]
            self.assertEqual(rates, sorted(rates, reverse=True))


if __name__ == "__main__":
    unittest.main()
