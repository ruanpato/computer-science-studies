import io
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import context  # noqa: F401
import numpy as np

from keyword_spotting import sets, speech, whistles
from keyword_spotting.clips import RATE, SILENCE, Clip, Task, speakers
from keyword_spotting.siblings import wav

WHISTLED = {"yes": "coffee", "no": "lights", "bed": "owl", "cat": "kettle"}


def write_archive(
    path: Path, people: range, part: str, rate: int = RATE, extra: str | None = None
) -> None:
    """A small archive with the layout of Speech Commands, in which the people whistle instead of speaking."""
    numbers = [f"{i:08x}" for i in range(2000)]
    chosen = [n for n in numbers if speech.official_part(f"{n}_nohash_0.wav") == part]
    files = {
        f"{word}/{chosen[person]}_nohash_{take}.wav": whistles.whistle(
            melody, person, take
        ).samples
        for word, melody in WHISTLED.items()
        for person in people
        for take in range(2)
    }
    files["_silence_/room_1.wav"] = whistles.quiet(1).samples
    files["_silence_/tap.wav"] = np.tile(whistles.quiet(2).samples, 5)
    if extra:
        files[extra] = np.zeros(RATE)
    with tarfile.open(path, "w:gz", compresslevel=1) as archive:
        for name, samples in files.items():
            data = wav.encode(rate, samples)
            member = tarfile.TarInfo(f"./{name}")
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
        archive.addfile(tarfile.TarInfo("./README.md"), io.BytesIO(b""))


class ArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        cls.train = cls.folder / "train.tar.gz"
        write_archive(cls.train, range(12), "validation")

    def test_words_speakers_and_noises_come_from_the_names(self):
        found = speech.read(self.train)
        self.assertEqual(len(found.clips), 4 * 12 * 2 + 1)
        self.assertEqual({c.word for c in found.clips}, {*WHISTLED, SILENCE})
        self.assertEqual(len(speakers(found.clips)), 12)
        self.assertEqual([n.shape[0] for n in found.noises], [5 * RATE])
        self.assertTrue(all(c.samples.shape == (RATE,) for c in found.clips))

    def test_a_limit_keeps_the_first_recordings_of_each_word(self):
        found = speech.read(self.train, limit=3)
        self.assertEqual(sum(c.word == "yes" for c in found.clips), 3)

    def test_a_strange_name_and_another_rate_are_refused(self):
        path = self.folder / "strange.tar.gz"
        write_archive(path, range(1), "test", extra="yes/someone.wav")
        with self.assertRaisesRegex(speech.DataError, "someone.wav"):
            speech.read(path)
        write_archive(path, range(1), "test", rate=8000)
        with self.assertRaisesRegex(speech.DataError, "8000 Hz"):
            speech.read(path)

    def test_the_sets_of_speech_share_nobody_and_come_from_the_seed(self):
        test = self.folder / "test.tar.gz"
        write_archive(test, range(12, 20), "test")
        paths = {speech.TRAIN: self.train, speech.TEST: test}
        with (
            mock.patch.object(speech, "require", paths.get),
            mock.patch.object(speech, "TASK", Task(("yes", "no"))),
        ):
            one, again = sets.speech_sets(), sets.speech_sets()
        self.assertEqual(len(speakers(one.train) | speakers(one.validation)), 12)
        self.assertEqual(len(speakers(one.test)), 8)
        names = [[c.name for c in s.train] for s in (one, again)]
        self.assertEqual(*names)
        self.assertTrue(any(c.word == SILENCE for c in one.train))

    def test_the_missing_archives_come_with_the_command_that_fetches_them(self):
        with (
            mock.patch.object(speech, "find", return_value=None),
            self.assertRaisesRegex(speech.DataError, "fetch_dataset.py speech"),
        ):
            speech.require(speech.TEST)


class PartTest(unittest.TestCase):
    def test_the_files_of_a_speaker_are_always_in_the_same_part(self):
        for number in range(200):
            files = [f"yes/{number:08x}_nohash_{k}.wav" for k in range(5)]
            self.assertEqual(len({speech.official_part(f) for f in files}), 1)

    def test_about_a_tenth_of_the_speakers_is_for_the_test(self):
        parts = [speech.official_part(f"{n:08x}_nohash_0.wav") for n in range(20_000)]
        for part, share in (("train", 0.8), ("validation", 0.1), ("test", 0.1)):
            self.assertAlmostEqual(parts.count(part) / len(parts), share, delta=0.01)

    def test_the_unknown_words_are_reduced_evenly(self):
        none = np.zeros(1)
        clips = [
            Clip(f"{word}/{i}", word, str(i), none)
            for word, count in {"yes": 10, "no": 14, "bed": 50, "cat": 30}.items()
            for i in range(count)
        ]
        kept = speech.fewer_unknown(clips, Task(("yes", "no")), 1)
        counts = [sum(c.word == w for c in kept) for w in ("yes", "no", "bed", "cat")]
        self.assertEqual(counts, [10, 14, 12, 12])


@unittest.skipIf(speech.missing(), f"not in data/: {', '.join(speech.missing())}")
class RealRecordingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sets = sets.speech_sets()

    def test_nobody_of_the_test_is_in_the_training_or_in_the_validation(self):
        learned = speakers(self.sets.train) | speakers(self.sets.validation)
        self.assertFalse(learned & speakers(self.sets.test))

    def test_every_recording_is_in_the_part_that_the_authors_gave_to_its_speaker(self):
        for clips, part in (
            (self.sets.train + self.sets.validation, "validation"),
            (self.sets.test, "test"),
        ):
            spoken = [c.name for c in clips if c.word != SILENCE]
            self.assertEqual({speech.official_part(name) for name in spoken}, {part})


if __name__ == "__main__":
    unittest.main()
