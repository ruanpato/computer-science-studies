"""Unit tests of the trace reader."""

import io
import unittest

from cachesim import TraceEntry, TraceError, parse_trace, write_trace
from cachesim.trace import parse_line


class ParseTest(unittest.TestCase):
    def test_reads_the_lines_rars_trace_writes(self):
        self.assertEqual(parse_line("I 0x00400000 4", 1), TraceEntry("I", 0x400000, 4, 1))
        self.assertEqual(parse_line("W 0x7fffeffc 4", 2), TraceEntry("W", 0x7FFFEFFC, 4, 2))

    def test_size_is_optional_and_kind_and_address_are_flexible(self):
        self.assertEqual(parse_line("r 4096"), TraceEntry("R", 4096, 4))
        self.assertEqual(parse_line("w 0x10 1  # one byte"), TraceEntry("W", 16, 1))

    def test_skips_blank_lines_and_comments(self):
        entries = parse_trace(["# a comment", "", "   ", "R 0x10 # the crackers", "W 0x20 2"])
        self.assertEqual(
            [(e.kind, e.address, e.size, e.line) for e in entries],
            [("R", 0x10, 4, 4), ("W", 0x20, 2, 5)],
        )

    def test_says_which_line_is_wrong(self):
        cases = {
            "X 0x10": "unknown access kind",
            "R": "expected",
            "R 0x10 4 extra": "expected",
            "R banana": "cannot read the address",
            "R 0x10 0": "positive number",
            "R -16": "negative",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaises(TraceError) as caught:
                parse_trace(["R 0x0", text])
            self.assertIn("line 2", str(caught.exception))
            self.assertIn(message, str(caught.exception))

    def test_writes_what_it_reads(self):
        entries = [TraceEntry("I", 0x400000, 4), TraceEntry("W", 0x10010000, 1)]
        out = io.StringIO()
        write_trace(entries, out)
        self.assertEqual(out.getvalue(), "I 0x00400000 4\nW 0x10010000 1\n")
        self.assertEqual(
            [(e.kind, e.address, e.size) for e in parse_trace(out.getvalue().split("\n"))],
            [(e.kind, e.address, e.size) for e in entries],
        )


if __name__ == "__main__":
    unittest.main()
