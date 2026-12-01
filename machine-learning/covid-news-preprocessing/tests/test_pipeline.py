"""The five steps on hand-written texts with known tokens and lemmas, and the files they are written to."""

import json
import tempfile
import unittest
from pathlib import Path

from newsprep.collection import read
from newsprep.lexicon import Lemmatizer, read_sample
from newsprep.output import (
    FORMAT,
    Source,
    process_collection,
    read_documents,
    read_manifest,
    read_vocabulary,
)
from newsprep.paths import SAMPLE_COLLECTION, SAMPLE_LEXICON
from newsprep.pipeline import STEPS, Pipeline, Vocabulary

SOURCE = Source("sample", "capybara-courier.csv", "0" * 64, "sample", "1" * 64)


def pipeline() -> Pipeline:
    return Pipeline(Lemmatizer(read_sample(SAMPLE_LEXICON)))


class Steps(unittest.TestCase):
    def test_each_step_of_a_sentence(self) -> None:
        trace = pipeline().trace("The WHO said 3 ducks weren't wearing masks!")
        self.assertEqual(
            trace.steps(),
            {
                "tokens": [
                    "The",
                    "WHO",
                    "said",
                    "3",
                    "ducks",
                    "were",
                    "n't",
                    "wearing",
                    "masks",
                    "!",
                ],
                "lower case": [
                    "the",
                    "who",
                    "said",
                    "3",
                    "ducks",
                    "were",
                    "n't",
                    "wearing",
                    "masks",
                    "!",
                ],
                "words": [
                    "the",
                    "who",
                    "said",
                    "ducks",
                    "were",
                    "n't",
                    "wearing",
                    "masks",
                ],
                "no stopwords": ["who", "said", "ducks", "wearing", "masks"],
                "lemmas": ["who", "say", "duck", "wear", "mask"],
            },
        )

    def test_a_pronoun_goes_but_the_acronym_stays(self) -> None:
        self.assertEqual(
            pipeline().process("Who thanked us? The US thanked WHO."),
            ["thank", "us", "thank", "who"],
        )

    def test_a_lemma_that_is_a_stopword_is_dropped(self) -> None:
        # "were" is a stopword already; with no stopword at the start, "be" is removed after lemmatising.
        lemmatizer = Lemmatizer(read_sample(SAMPLE_LEXICON))
        self.assertEqual(lemmatizer.lemma("were"), "be")
        no_list = Pipeline(lemmatizer, frozenset({"be"}))
        self.assertEqual(no_list.process("ducks were here"), ["duck", "here"])

    def test_numbers_urls_and_handles_never_reach_the_lemmas(self) -> None:
        self.assertEqual(
            pipeline().process(
                "Visit @CapyLibrary at www.capy.example or books@example.org: 2 books, 50%."
            ),
            ["visit", "book"],
        )

    def test_an_empty_field_gives_no_lemmas(self) -> None:
        self.assertEqual(pipeline().trace("").steps(), {step: [] for step in STEPS})

    def test_steps_never_add_tokens(self) -> None:
        vocabulary = Vocabulary()
        p = pipeline()
        for article in read(SAMPLE_COLLECTION):
            for text in (article.title, article.description, article.text):
                vocabulary.add(p.trace(text))
        tokens = [n for _, n, _ in vocabulary.rows()]
        self.assertEqual(tokens, sorted(tokens, reverse=True))


class Files(unittest.TestCase):
    """The processed sample on disk, as the topic extraction will read it."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.folder = tempfile.TemporaryDirectory()
        cls.out = Path(cls.folder.name) / "out"
        cls.report = process_collection(
            read(SAMPLE_COLLECTION), pipeline(), cls.out, SOURCE
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.folder.cleanup()

    def test_one_line_per_article_kept_with_the_documented_keys(self) -> None:
        documents = list(read_documents(self.out))
        self.assertEqual([d["id"] for d in documents], [0, 1, 2, 3, 4, 7])
        self.assertEqual(
            list(documents[0]),
            ["id", "row", "date", "url", "title", "description", "text"],
        )
        self.assertEqual(
            documents[0]["description"], ["mayor", "ask", "resident", "soak", "home"]
        )

    def test_the_manifest_records_the_source_the_drops_and_the_steps(self) -> None:
        manifest = read_manifest(self.out)
        self.assertEqual(manifest["format"], FORMAT)
        self.assertEqual(manifest["source"]["rows"], 8)
        self.assertEqual(manifest["documents"], 6)
        self.assertEqual(manifest["dropped"], {"malformed_rows": [6], "duplicates": 1})
        self.assertEqual([row["step"] for row in manifest["vocabulary"]], list(STEPS))
        self.assertTrue(manifest["stopwords"]["same_as_default"])

    def test_the_vocabulary_adds_up_to_the_lemmas_of_the_documents(self) -> None:
        documents = list(read_documents(self.out))
        total = sum(
            len(d[field])
            for d in documents
            for field in ("title", "description", "text")
        )
        rows = read_vocabulary(self.out)
        self.assertEqual(sum(count for _, _, count in rows), total)
        self.assertEqual(rows[0][:1], ("capybara",))
        counts = [count for _, _, count in rows]
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertTrue(all(docs <= 6 for _, docs, _ in rows))

    def test_the_same_input_gives_the_same_bytes(self) -> None:
        again = Path(self.folder.name) / "again"
        process_collection(read(SAMPLE_COLLECTION), pipeline(), again, SOURCE)
        for name in ("documents.jsonl", "vocabulary.tsv", "manifest.json"):
            self.assertEqual(
                (self.out / name).read_bytes(), (again / name).read_bytes(), name
            )

    def test_lines_end_with_a_bare_line_feed(self) -> None:
        self.assertNotIn(b"\r", (self.out / "documents.jsonl").read_bytes())

    def test_another_format_is_refused(self) -> None:
        other = Path(self.folder.name) / "other"
        other.mkdir()
        (other / "manifest.json").write_text(
            json.dumps({"format": "ducks/9"}), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "not 'newsprep/1'"):
            read_manifest(other)


if __name__ == "__main__":
    unittest.main()
