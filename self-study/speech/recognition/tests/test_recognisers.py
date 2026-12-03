"""Vosk and Whisper themselves, on silence and on recordings of FLEURS; skipped without their files in data/."""

import unittest

import numpy as np

from recognition import audio, data, evaluate, recognisers

SENTENCES = 3


class RealModels(unittest.TestCase):
    loaded: dict[str, recognisers.Recogniser]

    @classmethod
    def setUpClass(cls) -> None:
        absent = data.missing(list(data.MODELS.values()))
        if absent:
            raise unittest.SkipTest(f"not in data/: {', '.join(absent)}")
        try:
            cls.loaded = {name: recognisers.load(name) for name in data.MODELS}
        except recognisers.MissingLibrary as error:
            raise unittest.SkipTest(str(error)) from error

    def test_silence_is_answered_in_the_common_format(self) -> None:
        """Every recogniser takes a second of zeros and gives a transcript with its times."""
        silence = audio.convert(np.zeros(audio.RATE), audio.RATE)
        for name, recogniser in self.loaded.items():
            with self.subTest(name=name):
                found = recogniser.transcribe(silence)
                self.assertEqual(found.recogniser, name)
                self.assertEqual(found.audio_seconds, 1.0)
                self.assertGreater(found.seconds, 0)
                self.assertGreater(recogniser.load_seconds, 0)

    def test_vosk_hears_nothing_in_silence(self) -> None:
        silence = audio.convert(np.zeros(3 * audio.RATE), audio.RATE)
        self.assertEqual(self.loaded[data.VOSK].transcribe(silence).text, "")

    def test_the_first_recordings_are_transcribed(self) -> None:
        """On three fixed recordings no transcript is empty, and most of the words are right."""
        absent = data.missing(data.RECORDINGS)
        if absent:
            self.skipTest(f"not in data/: {', '.join(absent)}")
        chosen = data.recordings(SENTENCES)
        results = evaluate.run(
            [r.text for r in chosen], data.load(chosen), list(self.loaded.values())
        )
        for run, scored in zip(results["runs"], evaluate.score(results), strict=True):
            with self.subTest(name=scored.recogniser):
                self.assertTrue(all(run["transcripts"]))
                self.assertLess(scored.total.rate, 0.5)

    def test_the_segments_follow_one_another_inside_the_recording(self) -> None:
        if data.missing(data.RECORDINGS):
            self.skipTest("the recordings are not in data/")
        heard = data.load(data.recordings(1))[0]
        for name, recogniser in self.loaded.items():
            with self.subTest(name=name):
                last = 0.0
                for segment in recogniser.transcribe(heard).segments:
                    self.assertLessEqual(last, segment.start)
                    self.assertLess(segment.start, segment.end)
                    last = segment.end
                self.assertLessEqual(last, heard.seconds + 1)

    def test_whisper_writes_the_same_text_again(self) -> None:
        """Vosk is not here: it adds random noise to the samples, and may change a word."""
        if data.missing(data.RECORDINGS):
            self.skipTest("the recordings are not in data/")
        heard = data.load(data.recordings(1))[0]
        for name in (data.WHISPER_TINY, data.WHISPER_BASE):
            with self.subTest(name=name):
                texts = {self.loaded[name].transcribe(heard).text for _ in range(2)}
                self.assertEqual(len(texts), 1)


if __name__ == "__main__":
    unittest.main()
