"""The examples of the concept note, in both languages, are what the program computes."""

import re
import unittest

from newsprep.lexicon import Lemmatizer, read_sample, read_wordnet
from newsprep.paths import SAMPLE_LEXICON, WORDNET, WORK, available
from newsprep.pipeline import STEPS, Pipeline

NOTES = [
    WORK.parent / "notes" / "text-preprocessing.md",
    WORK.parent / "notes" / "text-preprocessing.pt-BR.md",
]


def worked_example(note: str) -> tuple[str, dict[str, list[str]]]:
    """The original sentence and the tokens of each step, from the lines "<step>  <tokens>" of the note."""
    original = re.search(r"^original\s{2,}(.+)$", note, re.MULTILINE)
    assert original is not None
    steps = {}
    for step in STEPS:
        line = re.search(rf"^{step}\s{{2,}}(.+)$", note, re.MULTILINE)
        assert line is not None, step
        steps[step] = line.group(1).split()
    return original.group(1), steps


def porter_rows(note: str) -> list[tuple[str, str, str]]:
    rows = re.findall(r"^\| (\w+) \| (\w+) \| (\w+) \|$", note, re.MULTILINE)
    return [row for row in rows if row[0] not in ("Word", "Palavra")]


class WorkedExample(unittest.TestCase):
    def test_the_steps_of_the_sentence_with_the_sample_lexicon(self) -> None:
        pipeline = Pipeline(Lemmatizer(read_sample(SAMPLE_LEXICON)))
        for path in NOTES:
            original, steps = worked_example(path.read_text(encoding="utf-8"))
            self.assertEqual(pipeline.trace(original).steps(), steps, path.name)

    @unittest.skipUnless(
        available(WORDNET), f"WordNet 3.0 has not been fetched: {WORDNET.fetch}"
    )
    def test_the_same_lemmas_with_wordnet(self) -> None:
        pipeline = Pipeline(Lemmatizer(read_wordnet()))
        original, steps = worked_example(NOTES[0].read_text(encoding="utf-8"))
        self.assertEqual(pipeline.process(original), steps["lemmas"])

    @unittest.skipUnless(
        available(WORDNET), f"WordNet 3.0 has not been fetched: {WORDNET.fetch}"
    )
    def test_the_table_of_porter_stems_and_lemmas(self) -> None:
        from nltk.stem import PorterStemmer

        stemmer, lemmatizer = PorterStemmer(), Lemmatizer(read_wordnet())
        for path in NOTES:
            rows = porter_rows(path.read_text(encoding="utf-8"))
            self.assertEqual(len(rows), 5, path.name)
            for word, stem, lemma in rows:
                self.assertEqual(
                    (stemmer.stem(word), lemmatizer.lemma(word)), (stem, lemma), word
                )

    @unittest.skipUnless(
        available(WORDNET), f"WordNet 3.0 has not been fetched: {WORDNET.fetch}"
    )
    def test_the_candidates_of_the_morphy_examples(self) -> None:
        lemmatizer = Lemmatizer(read_wordnet())
        found = {
            word: sorted(
                (c.pos, c.lemma, c.tagged) for c in lemmatizer.decide(word).candidates
            )
            for word in ("leaves", "axes", "testing")
        }
        self.assertEqual(
            found,
            {
                "leaves": [("n", "leaf", 1), ("n", "leave", 2), ("v", "leave", 14)],
                "axes": [
                    ("n", "ax", 1),
                    ("n", "axis", 1),
                    ("v", "ax", 0),
                    ("v", "axe", 0),
                ],
                "testing": [("n", "testing", 3), ("v", "test", 3)],
            },
        )
        self.assertEqual(lemmatizer.lemma("better"), "good")


if __name__ == "__main__":
    unittest.main()
