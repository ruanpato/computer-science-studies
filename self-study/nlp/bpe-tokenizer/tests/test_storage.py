"""The text format of the merges."""

import tempfile
import unittest
from pathlib import Path

from bpe.corpus import load_sample
from bpe.pieces import count_pieces
from bpe.storage import FormatError, dumps, escape, load, loads, save, unescape
from bpe.tokenizer import Tokenizer
from bpe.train import train

SMALL = Tokenizer(train(count_pieces(["papa pata pato"]), 10))
WRITTEN = "bpe 1\nspecial <|endoftext|>\nmerges 3\np a\n\\s pa\n\\spa t\n"


class Escapes(unittest.TestCase):
    def test_what_is_written(self) -> None:
        for token, written in (
            (" pão".encode(), r"\spão"),
            (b"\xc3", r"\xc3"),
            (b"a\xa3", r"a\xa3"),
            (b"\\s\n", r"\\s\n"),
            (b"\r\t\x00", r"\x0d\x09\x00"),
            ("\u00a0".encode(), r"\xc2\xa0"),
            ("🦆".encode(), "🦆"),
        ):
            self.assertEqual(escape(token), written)
            self.assertEqual(unescape(written), token)

    def test_every_pair_of_bytes_comes_back(self) -> None:
        for left in range(256):
            for right in range(256):
                token = bytes([left, right])
                written = escape(token)
                self.assertEqual(unescape(written), token)
                self.assertFalse(set(written) & set(" \n\r"))

    def test_unknown_escapes_are_refused(self) -> None:
        for written in ("\\", r"\t", r"\x", r"\xc", r"\xzz", r"\xC3"):
            with self.assertRaises(FormatError):
                unescape(written)


class Files(unittest.TestCase):
    def test_the_file_of_the_small_case(self) -> None:
        self.assertEqual(dumps(SMALL), WRITTEN)
        self.assertEqual(loads(WRITTEN).merges, SMALL.merges)

    def test_a_learned_tokenizer_is_the_same_after_saving(self) -> None:
        """The sample text learns tokens with a space, accents, whole emoji and parts of them."""
        tokenizer = Tokenizer(
            train(count_pieces(load_sample().train), 10_000),
            ("<fim>", "dois pontos: \n"),
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new" / "sample.bpe"
            save(tokenizer, path)
            again = load(path)
            self.assertNotIn(b"\r", path.read_bytes())
        self.assertEqual(again.tokens, tokenizer.tokens)
        self.assertEqual(again.special, tokenizer.special)
        text = "\n".join(load_sample().test)
        self.assertEqual(again.encode(text), tokenizer.encode(text))

    def test_without_merges_or_special_tokens(self) -> None:
        self.assertEqual(dumps(Tokenizer([], ())), "bpe 1\nmerges 0\n")
        self.assertEqual(loads("bpe 1\nmerges 0\n").size, 256)

    def test_damaged_files_are_refused_with_the_reason(self) -> None:
        for text, reason in (
            ("", "first line"),
            ("bpe 2\nmerges 0\n", "first line"),
            ("bpe 1\n", "must be 'merges'"),
            ("bpe 1\nmerges x\n", "must be 'merges'"),
            (WRITTEN[:-1], "cut short"),
            (WRITTEN.replace("\\spa t\n", ""), "there are 2 merges, not the 3"),
            (WRITTEN.replace("p a", "pa"), "two tokens"),
            (WRITTEN.replace("p a", "p at"), "'at' is not a token yet"),
            (WRITTEN.replace("\\spa t", "p a"), "already exists"),
            (WRITTEN.replace("<|endoftext|>", r"\xc3"), "line 2"),
        ):
            with self.subTest(text), self.assertRaisesRegex(FormatError, reason):
                loads(text)

    def test_a_file_that_is_not_utf8_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "latin1.bpe"
            path.write_bytes(b"bpe 1\nmerges 1\n\xe3 o\n")
            with self.assertRaisesRegex(FormatError, "not UTF-8"):
                load(path)


if __name__ == "__main__":
    unittest.main()
