"""The readers: CoNLL-U with its contractions, and the sample text."""

import tempfile
import unittest
from pathlib import Path

from postag.corpus import TAGS, read_conllu, read_corpus, read_sample
from postag.data import load_sample


def row(index: str, form: str, tag: str) -> str:
    return "\t".join([index, form, "_", tag, *["_"] * 6]) + "\n"


CONLLU = [
    "# text = O pato nada na lagoa.\n",
    row("1", "O", "DET"),
    row("2", "pato", "NOUN"),
    row("3", "nada", "VERB"),
    row("4-5", "Na", "_"),
    row("4", "Em", "ADP"),
    row("5", "a", "DET"),
    row("5.1", "grande", "ADJ"),
    row("6", "lagoa", "NOUN"),
    row("7", ".", "PUNCT"),
    "\n",
    row("1", "Quá", "INTJ"),
]


class Conllu(unittest.TestCase):
    def test_words_and_tags_come_without_the_written_contraction(self) -> None:
        """Line 4-5 holds Na, which is not a word of its own; the empty node 5.1 is not a word either."""
        corpus = read_conllu(CONLLU)
        self.assertEqual(
            [word for word, _ in corpus.sentences[0]],
            ["O", "pato", "nada", "Em", "a", "lagoa", "."],
        )
        self.assertEqual(corpus.sentences[1], [("Quá", "INTJ")])
        self.assertEqual(corpus.tokens, 8)

    def test_the_contractions_are_counted_in_lower_case(self) -> None:
        self.assertEqual(read_conllu(CONLLU).splits, {"na": {("em", "a"): 1}})

    def test_a_broken_line_is_refused_with_its_number(self) -> None:
        with self.assertRaisesRegex(ValueError, "line 2: expected 10 columns"):
            read_conllu([row("1", "O", "DET"), "2 pato NOUN\n"])
        with self.assertRaisesRegex(ValueError, "line 1: 'DUCK' is not a universal"):
            read_conllu([row("1", "pato", "DUCK")])


class Sample(unittest.TestCase):
    def test_a_written_word_with_two_parts(self) -> None:
        corpus = read_sample(["# comment\n", "Na=Em/ADP+a/DET lagoa/NOUN\n"])
        self.assertEqual(
            corpus.sentences, [[("Em", "ADP"), ("a", "DET"), ("lagoa", "NOUN")]]
        )
        self.assertEqual(corpus.splits, {"na": {("em", "a"): 1}})

    def test_the_sample_has_45_sentences_to_learn_from_and_12_apart(self) -> None:
        parts = load_sample()
        self.assertEqual(len(parts.train.sentences), 45)
        self.assertEqual(len(parts.test.sentences), 12)
        for corpus in (parts.train, parts.test):
            for sentence in corpus.sentences:
                self.assertEqual(sentence[-1], (".", "PUNCT"))
                self.assertLessEqual({tag for _, tag in sentence}, set(TAGS))
        train = [tuple(s) for s in parts.train.sentences]
        self.assertFalse(set(train) & {tuple(s) for s in parts.test.sentences})

    def test_a_file_without_sentences_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "empty.txt")
            path.write_text("# nothing here\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no tagged sentence"):
                read_corpus(path)


if __name__ == "__main__":
    unittest.main()
