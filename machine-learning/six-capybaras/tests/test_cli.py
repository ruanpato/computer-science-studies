"""The terminal interface from end to end."""

import io
import unittest

from capybaras.cli import EXAMPLES, main


def run(*names: str) -> tuple[int, str]:
    out = io.StringIO()
    return main(list(names), out), out.getvalue()


class Terminal(unittest.TestCase):
    def test_without_a_name_every_example_is_shown(self) -> None:
        status, text = run()
        self.assertEqual(status, 0)
        for name in EXAMPLES:
            self.assertIn(f"== {name}: ", text)
        self.assertTrue(text.isascii())

    def test_one_example_by_its_name(self) -> None:
        """`run line` says that an hour of sun is worth one slice."""
        status, text = run("line")
        self.assertEqual(status, 0)
        self.assertIn("slices = 1.000 sun + 1.000", text)
        self.assertEqual(text.count("== "), 1)

    def test_an_unknown_name_is_refused_with_the_list(self) -> None:
        status, text = run("sharks")
        self.assertEqual(status, 2)
        self.assertIn("no example 'sharks'", text)
        self.assertIn("degrees", text)

    def test_the_demo_checks_what_it_shows(self) -> None:
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked: "), 8)
        self.assertNotIn("FAILED", text)


if __name__ == "__main__":
    unittest.main()
