import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import context
import numpy as np

from keyword_spotting import cli, inputs, speech, whistles
from keyword_spotting.clips import RATE
from keyword_spotting.siblings import wav


def run(*arguments: str) -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.object(sys, "stderr", io.StringIO()):
        status = cli.main(list(arguments), out)
    return status, out.getvalue()


class CommandTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.model = str(cls.folder / "model.json")
        cls.status, cls.text = run(
            "train", "whistles", "--epochs", "12", "--out", cls.model
        )

    def path(self, name: str) -> str:
        return str(self.folder / name)

    def test_training_says_how_good_the_model_is_and_saves_it(self):
        self.assertEqual(self.status, 0)
        self.assertIn("24 people that the training never heard", self.text)
        self.assertIn("always answering the most frequent class", self.text)
        status, text = run("evaluate", "--model", self.model, "--stream", "20")
        self.assertEqual(status, 0)
        self.assertIn("commands among other words, in 0.7 minutes", text)

    def test_a_wav_file_at_16000_or_48000_hz_is_classified(self):
        for rate, channels in ((RATE, 1), (48000, 2)):
            sound = whistles.melody(whistles.COMMANDS["coffee"])
            grid = np.arange(0, sound.shape[0], RATE / rate)
            samples = np.interp(grid, np.arange(sound.shape[0]), sound) * 0.4
            path = self.path(f"{rate}.wav")
            wav.write(path, rate, np.stack([samples] * channels, axis=1))
            status, text = run("classify", path, "--model", self.model, "--json")
            self.assertEqual(status, 0)
            (answer,) = json.loads(text)
            self.assertEqual(answer["answer"], "coffee")
            self.assertAlmostEqual(sum(answer["probabilities"].values()), 1, delta=1e-3)

    def test_the_remarks_say_what_was_found_and_changed(self):
        path = self.path("phone.wav")
        wav.write(path, 8000, np.zeros((2 * 8000, 2)))
        _, text = run("classify", path, "--model", self.model)
        for part in (
            "8000 Hz, 16 bits, 2 channels, 2.00 s",
            "converted from 8000 Hz to 16000 Hz",
            "nothing above 4000 Hz",
            "every sample is zero",
            "its loudest second was taken",
        ):
            self.assertIn(part, text)

    def test_what_is_not_a_recording_is_refused_with_advice(self):
        bad = {
            "letter.wav": (b"Dear Bip-Bop, coffee, please.", "ffmpeg"),
            "empty.wav": (wav.encode(RATE, np.zeros(0)), "no samples"),
            "click.wav": (wav.encode(RATE, np.ones(800) / 2), "at least 100 ms"),
        }
        for name, (data, advice) in bad.items():
            Path(self.path(name)).write_bytes(data)
            status, text = run("classify", self.path(name), "--model", self.model)
            self.assertEqual(status, 2)
            self.assertIn(advice, text)
            self.assertIn(name, text)
        for text, advice in {
            "nowhere.wav": "no such file",
            "whistle:opera": "the whistles are coffee",
            "whistle:owl:x": "not the number",
        }.items():
            status, answer = run("classify", text, "--model", self.model)
            self.assertEqual(status, 2)
            self.assertIn(advice, answer)

    def test_a_recording_and_the_standard_input_are_listened_to(self):
        path = self.path("kitchen.wav")
        words = [f"whistle:{w}:47" for w in ("lights", "coffee")]
        self.assertEqual(run("save", *words, "--pause", "1", "--out", path)[0], 0)
        status, text = run("listen", path, "--model", self.model, "--all")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("%"), 31)
        raw = wav.encode(RATE, wav.read(path).mono())[44:] + b"\0" * 2 * RATE
        command = [sys.executable, "-m", "keyword_spotting", "listen", "-"]
        done = subprocess.run(
            [*command, "--model", self.model],
            input=raw,
            capture_output=True,
            cwd=context.WORK,
            env={**os.environ, "NO_COLOR": "1"},
            timeout=300,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr.decode())
        answer = done.stdout.decode()
        self.assertIn("listening to standard input", answer)
        self.assertIn("in 4.0 s", answer)

    def test_whistles_choose_the_model_of_whistles(self):
        with mock.patch.object(cli, "BUILD", self.folder):
            for source in ("speech", "whistles"):
                Path(self.path(f"{source}.json")).write_text("{}", encoding="utf-8")
            whistled = cli.model_path(None, ["whistle:coffee", "whistle:owl"])
            mixed = cli.model_path(None, ["whistle:coffee", "kitchen.wav"])
        self.assertEqual((whistled.stem, mixed.stem), ("whistles", "speech"))

    def test_too_little_to_listen_to_is_an_error(self):
        with mock.patch.object(sys, "stdin", mock.Mock(buffer=io.BytesIO(b"\0\0\0"))):
            status, text = run("listen", "-", "--model", self.model)
        self.assertEqual(status, 2)
        self.assertIn("at least one second", text)

    def test_the_list_says_what_is_missing(self):
        with mock.patch.object(speech, "find", return_value=None):
            status, text = run("list")
            self.assertEqual(run("train", "speech")[0], 2)
        self.assertEqual(status, 0)
        self.assertIn("not fetched", text)
        self.assertIn("tools/fetch_dataset.py", text)

    def test_a_long_input_is_cut_to_its_loudest_second(self):
        sound = inputs.Sound("x", np.r_[np.zeros(RATE), np.ones(RATE)].astype("f4"))
        samples, remark = inputs.one_second(sound)
        self.assertEqual(float(samples.sum()), RATE)
        self.assertIn("2.00 s", remark)


class DemoTest(unittest.TestCase):
    def test_the_demonstration_plays_to_the_end_without_the_recordings(self):
        with mock.patch.object(speech, "find", return_value=None):
            status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertIn("All 6 scenes that ran passed; 1 skipped.", text)


if __name__ == "__main__":
    unittest.main()
