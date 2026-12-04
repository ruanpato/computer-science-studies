"""Captures turned into the file that the index reads."""

import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ptindex.collection import CollectionError, read_documents

from headline_search import collection
from headline_search.capture import Capture, Item

A, B = "O BERRANTE", "JORNAL DA POÇA"


def capture_of(name: str, *items: tuple[str, str]) -> Capture:
    found = [Item(*item) for item in items]
    return Capture(name, name[:10], found, [A, B], 0, [], True)


class Merging(unittest.TestCase):
    def test_a_headline_is_kept_once_for_each_site(self):
        """Capitals, the form of an accent and repeated lines do not make another headline; another site does."""
        day = capture_of(
            "2026-03-16",
            (A, "Pão é notícia"),
            (A, "PÃO É NOTÍCIA"),
            (A, "Pão é notícia"),
            (B, "Pão é notícia"),
            (A, "Pao e noticia"),
        )
        merged = collection.merge([day])
        self.assertEqual(merged.repeated, 2)
        self.assertEqual(
            [(h.site, h.text) for h in merged.headlines],
            [(A, "Pão é notícia"), (B, "Pão é notícia"), (A, "Pao e noticia")],
        )
        self.assertEqual({h.seen for h in merged.headlines}, {1})

    def test_a_headline_has_the_day_it_was_first_seen(self):
        """It is counted once for each capture that had it, whatever the order of the files is."""
        captures = [
            capture_of("2026-03-18", (A, "Um pato")),
            capture_of("2026-03-16-2000", (A, "Um pato"), (A, "Dois patos")),
            capture_of("2026-03-16-0800", (A, "Três patos")),
        ]
        found = {h.text: h for h in collection.merge(captures).headlines}
        one = found["Um pato"]
        self.assertEqual((one.date, one.seen), ("2026-03-16", 2))
        self.assertEqual(
            [(h.key, h.text) for h in found.values()],
            [
                ("20260316-001", "Três patos"),
                ("20260316-002", "Um pato"),
                ("20260316-003", "Dois patos"),
            ],
        )

    def test_a_new_capture_changes_no_key(self):
        """Adding a later day keeps the headlines that were there, with their keys."""
        days = [
            capture_of(
                f"2026-03-{day}", *((A, f"Pato {n}") for n in range(day - 12, day))
            )
            for day in range(16, 22)
        ]
        before: list[str] = []
        for count in range(1, len(days) + 1):
            headlines = collection.merge(days[:count]).headlines
            now = [h.key + h.text for h in headlines]
            self.assertEqual(now[: len(before)], before)
            before = now


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "headlines.csv"

    def test_a_headline_comes_back_as_it_was(self):
        """Signs that mean something in CSV or in HTML survive the file, here and in ptindex."""
        texts = [
            'O "maior" pato, diz dono',
            "Pato & filhos <b>crescem</b>",
            "Use &amp; no texto",
            "1 < 2 patos",
            "=SOMA(patos)",
        ]
        day = capture_of("2026-03-16", *((A, text) for text in texts))
        collection.write(collection.merge([day]).headlines, self.path)
        self.assertEqual([h.text for h in collection.read(self.path)], texts)
        self.assertEqual([d.statement for d in read_documents(self.path)], texts)

    def test_files_that_are_not_a_collection(self):
        """Each problem is said, instead of giving a strange index."""
        header = "KEY,ENUNCIADO,EXCERTO,DATE,SITE,SEEN\n"
        duck = "1,Pato,,2026-03-16,A,1\n"
        for text, message in (
            ("KEY,ENUNCIADO\n1,Pato\n", "no column EXCERTO"),
            ("KEY,ENUNCIADO,EXCERTO\n1,Pato,\n", "DATE, SITE, SEEN is missing"),
            (header, "no headlines"),
            (header + "1,Pato,,2026-03-16,A,muito\n", "SEEN is missing or wrong"),
            (header + "1,Pato,,16/03,A,1\n", "DATE is missing or wrong"),
            (header + duck + duck, "repeated key"),
        ):
            self.path.write_text(text, "utf-8")
            with (
                self.subTest(message),
                self.assertRaisesRegex(CollectionError, message),
            ):
                collection.read(self.path)


if __name__ == "__main__":
    unittest.main()
