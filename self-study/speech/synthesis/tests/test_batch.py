"""The folders that the scripts write and the check of each file, with a voice that whistles and the real ones."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from fakes import TEXTS, Whistle, tone

from synthesis import batch, check, data, engines
from synthesis.engines import Speech


class Checks(unittest.TestCase):
    def test_speech_like_sound_passes(self):
        self.assertTrue(check.inspect(tone(1.5), TEXTS[0]).ok)

    def test_silence_is_refused(self):
        found = check.inspect(Speech(np.zeros(16_000), 16_000), TEXTS[0])
        self.assertFalse(found.ok)
        self.assertIn("above", found.problems[0])

    def test_a_length_that_does_not_fit_the_text_is_refused(self):
        """A tenth of a second cannot hold a sentence, and a minute is too much for it."""
        for seconds in (0.1, 60.0):
            found = check.inspect(tone(seconds), TEXTS[0])
            self.assertIn("letters", found.problems[-1])

    def test_an_empty_or_broken_file_is_refused(self):
        for samples in (np.zeros(0), np.full(16_000, np.nan)):
            self.assertFalse(check.inspect(Speech(samples, 16_000), TEXTS[0]).ok)

    def test_a_clipped_sound_is_refused(self):
        """A sine three times too loud, cut at full scale, is flat most of the time."""
        loud = tone(1.5, level=3.0)
        found = check.inspect(Speech(np.clip(loud.samples, -1, 1), loud.rate), TEXTS[0])
        self.assertIn("full scale", found.problems[0])

    def test_the_level_is_that_of_the_sound(self):
        """A sine of amplitude 0.3 has a mean power of 0.045, which is -13.5 dB."""
        self.assertAlmostEqual(check.inspect(tone(1.5), TEXTS[0]).level, -13.47, 1)


class Folders(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_what_is_written_is_read_back(self):
        batch.write(Whistle(), TEXTS, self.folder / "whistle", repeat=3)
        run, heard = batch.read(self.folder / "whistle")
        self.assertEqual((run["sentences"], run["repeat"]), (TEXTS, 3))
        self.assertEqual(len(run["seconds"]), 2)
        for speech, text in zip(heard, TEXTS, strict=True):
            expected = Whistle().synthesise(text)
            self.assertEqual(speech.rate, expected.rate)
            np.testing.assert_allclose(speech.samples, expected.samples, atol=1e-4)

    def test_a_folder_without_a_run_says_what_to_do(self):
        with self.assertRaisesRegex(data.DataError, "run its script first"):
            batch.read(self.folder)

    def test_mp3_files_become_wav(self):
        """What gTTS saves is MP3; the comparison reads it as any other voice."""
        try:
            import soundfile
        except ImportError:
            self.skipTest("soundfile is not installed")
        speech = tone(1.5, rate=24_000)
        soundfile.write(self.folder / "01.mp3", speech.samples, speech.rate)
        (self.folder / batch.RUN).write_text(
            json.dumps({"sentences": TEXTS[:1]}), encoding="utf-8"
        )
        _, (heard,) = batch.read(self.folder)
        self.assertEqual(heard.rate, 24_000)
        self.assertAlmostEqual(heard.seconds, 1.5, delta=0.1)
        self.assertTrue((self.folder / "01.wav").is_file())


class Voices(unittest.TestCase):
    """The real voices, when the packages and the models are there."""

    def voice(self, name: str) -> engines.Engine:
        try:
            return engines.load(name)
        except (data.DataError, engines.MissingEngine) as error:
            self.skipTest(str(error))

    def check_voice(self, name: str) -> None:
        voice = self.voice(name)
        for text in data.sentences()[:3]:
            found = check.inspect(voice.synthesise(text), text)
            self.assertTrue(found.ok, f"{text} {found.problems}")

    def test_bip_bop(self):
        self.check_voice("bip-bop")

    def test_piper(self):
        self.check_voice("piper")

    def test_coqui(self):
        self.check_voice("coqui-onnx")

    def test_pyttsx3(self):
        self.check_voice("pyttsx3")

    def test_an_unknown_voice_lists_the_known_ones(self):
        with self.assertRaisesRegex(data.DataError, "bip-bop, pyttsx3"):
            engines.load("dona-zuleica")


class Letters(unittest.TestCase):
    """What the model of Coqui receives."""

    TABLE = engines.read_tokens("<BLNK> 0\n  1\na 2\nb 3\nd 4\no 5\ni 6\ns 7\n")

    def test_the_space_is_a_symbol(self):
        self.assertEqual(self.TABLE[" "], 1)

    def test_blanks_stand_between_the_letters(self):
        self.assertEqual(
            engines.letters("Ab a", self.TABLE), [0, 2, 0, 3, 0, 1, 0, 2, 0]
        )

    def test_numbers_become_words_and_unknown_characters_are_skipped(self):
        self.assertEqual(
            engines.letters("2%", self.TABLE)[:8],
            engines.letters("dois", self.TABLE)[:8],
        )
        self.assertEqual(engines.letters("a~", self.TABLE), [0, 2, 0])


# The sizes of two sentences of pyttsx3, with each buffer of eSpeak NG delivered late by the given seconds.
LATE = """
import sys, time
from pyttsx3.drivers import espeak
from synthesis import engines
receive = espeak.EspeakDriver._onSynth
def late(self, *buffer):
    time.sleep(float(sys.argv[1]))
    return receive(self, *buffer)
espeak.EspeakDriver._onSynth = late
voice = engines.load("pyttsx3")
print(*[voice.synthesise(text).samples.size for text in ("O pato pediu um café.", "Faltou luz.")])
"""


class SystemVoices(unittest.TestCase):
    def test_the_file_is_complete_when_espeak_is_slow(self):
        """pyttsx3 may return before eSpeak NG ends, and the file would be missing or cut."""
        try:
            engines.load("pyttsx3")
            from pyttsx3.drivers import espeak  # noqa: F401
        except (engines.MissingEngine, ImportError, RuntimeError) as error:
            self.skipTest(str(error))
        found = [
            subprocess.run(
                [sys.executable, "-c", LATE, delay],
                cwd=Path(__file__).resolve().parents[1],
                check=False,
                capture_output=True,
                text=True,
            )
            for delay in ("0", "0.03")
        ]
        self.assertEqual([one.returncode for one in found], [0, 0], found[1].stderr)
        self.assertEqual(found[0].stdout, found[1].stdout)

    def test_the_ways_to_say_brazilian_portuguese(self):
        """The drivers of pyttsx3 name the language in three places."""

        class Voice:
            def __init__(self, languages, identifier, name):
                self.languages, self.id, self.name = languages, identifier, name

        yes = (
            Voice(["pt-br"], "roa/pt-BR", "Portuguese (Brazil)"),
            Voice([b"\x05pt-br"], "x", "x"),
            Voice([], "TTS_MS_PT-BR_MARIA", "Microsoft Maria - Portuguese(Brazil)"),
            Voice(["pt_BR"], "com.apple.voice", "Luciana"),
        )
        no = (Voice(["pt-pt"], "roa/pt", "Portuguese (Portugal)"), Voice(None, "", ""))
        self.assertTrue(all(engines.speaks_portuguese(v) for v in yes))
        self.assertFalse(any(engines.speaks_portuguese(v) for v in no))


if __name__ == "__main__":
    unittest.main()
