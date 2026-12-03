"""Reading the table and the archive of FLEURS and unpacking a model, on files made by the test."""

import io
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np

from recognition import audio, data
from recognition.siblings import wav

TABLE = "\n".join(
    "\t".join(row)
    for row in (
        ("12", "b.wav", "O pato saiu.", "o pato saiu", "o | p", "16000", "MALE"),
        ("12", "c.wav", "O pato saiu.", "o pato saiu", "o | p", "16000", "MALE"),
        ("7", "a.wav", "E voltou!", "e voltou", "e | v", "8000", "FEMALE"),
    )
)


class Fleurs(unittest.TestCase):
    def test_each_sentence_is_taken_once_in_the_order_of_the_table(self) -> None:
        self.assertEqual(
            data.parse_table(TABLE),
            [
                data.Recording(12, "b.wav", "O pato saiu."),
                data.Recording(7, "a.wav", "E voltou!"),
            ],
        )

    def test_the_archive_is_read_once_and_then_the_cache_answers(self) -> None:
        """The recordings come in the order asked for, not in that of the archive, also without the archive."""
        with tempfile.TemporaryDirectory() as folder:
            archive, cache = Path(folder) / "dev.tar.gz", Path(folder) / "cache"
            with tarfile.open(archive, "w:gz") as file:
                for name, value in (("a", 0.25), ("b", 0.5), ("c", 0.75)):
                    body = wav.encode(audio.RATE, np.full(1600, value))
                    info = tarfile.TarInfo(f"dev/{name}.wav")
                    info.size = len(body)
                    file.addfile(info, io.BytesIO(body))
            chosen = data.parse_table(TABLE)
            for path in (archive, Path(folder) / "gone"):
                found = data.load(chosen, path, cache)
                self.assertEqual([a.floats[0] for a in found], [0.5, 0.25])
            self.assertEqual(
                sorted(p.name for p in cache.iterdir()), ["a.wav", "b.wav"]
            )
            absent = [data.Recording(1, "z.wav", "")]
            with self.assertRaisesRegex(data.DataError, "no z.wav"):
                data.load(absent, archive, cache)


class Models(unittest.TestCase):
    def test_the_archive_of_vosk_is_unpacked_once(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            archive, target = Path(folder) / "model.zip", Path(folder) / "models"
            with zipfile.ZipFile(archive, "w") as file:
                file.writestr("tiny-model/conf/model.conf", "x")
            found = data.vosk_folder(archive, target)
            self.assertEqual(found, target / "tiny-model")
            (found / "conf" / "model.conf").write_text("changed", encoding="utf-8")
            data.vosk_folder(archive, target)
            kept = (found / "conf" / "model.conf").read_text(encoding="utf-8")
            self.assertEqual(kept, "changed")

    def test_a_missing_file_says_how_to_fetch_it(self) -> None:
        with self.assertRaisesRegex(
            data.DataError, r"fetch_dataset\.py no-such-dataset"
        ):
            data.require("no-such-dataset")


if __name__ == "__main__":
    unittest.main()
