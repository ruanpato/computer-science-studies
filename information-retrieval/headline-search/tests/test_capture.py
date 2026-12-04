"""The output of the scraper read back, with everything that is in it and is not a headline."""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import needs_scraper

from headline_search import capture, paths
from headline_search.capture import CaptureError, Item, parse

RULE = "_" * 110 + " "


def page(*sites: tuple[str, list[str]], before: str = "Choose\n-> " + RULE) -> str:
    """The text that headlines.py prints, with its colours, its spaces and its empty lines."""
    lines = [before, ""]
    for site, headlines in sites:
        title = f"{'HEADLINES: ' + site:^110}"
        lines += ["\x1b[31m", f"{title}\x1b[m", RULE, ""]
        lines += [f"-> {headline}" for headline in headlines]
        lines += [RULE, ""]
    return "\n".join(lines) + "\n"


class Reading(unittest.TestCase):
    def test_the_headlines_of_each_site_in_order(self):
        """Colours, rules and empty headlines go away, and each headline knows its site."""
        text = page(
            ("O BERRANTE", ["Um pato", "", "Dois patos"]),
            ("JORNAL DA POÇA", ["Três patos"]),
        )
        found = parse(text, "2026-03-16")
        self.assertEqual(
            found.items,
            [
                Item("O BERRANTE", "Um pato"),
                Item("O BERRANTE", "Dois patos"),
                Item("JORNAL DA POÇA", "Três patos"),
            ],
        )
        self.assertEqual((found.blank, found.unknown, found.complete), (1, [], True))

    def test_the_help_is_not_news(self):
        """The choices that the scraper lists before the first site also start with an arrow."""
        text = "Choose\n-> Type:\n-> 'br' to only pt-br news\n-> 'us' to only en-us news\nChoose\n-> br"
        found = parse(page(("O BERRANTE", ["Um pato"]), before=text), "2026-03-16")
        self.assertEqual([item.headline for item in found.items], ["Um pato"])

    def test_a_site_without_headlines_is_still_there(self):
        """A site whose page changed is reported with nothing, instead of going missing."""
        found = parse(
            page(("O BERRANTE", []), ("JORNAL DA POÇA", ["Um pato"])), "2026-03-16"
        )
        self.assertEqual(found.sites, ["O BERRANTE", "JORNAL DA POÇA"])
        self.assertEqual(len(found.items), 1)

    def test_characters_that_a_terminal_obeys_are_removed(self):
        """A headline cannot colour, move or clear the terminal that shows it."""
        text = page(("O BERRANTE", ["Pato \x1b[2J\x1b[31mvermelho\x07\x9b \t nada"]))
        found = parse(text, "2026-03-16")
        self.assertEqual(found.items[0].headline, "Pato vermelho nada")

    def test_only_a_line_feed_ends_a_line(self):
        """Unicode has other characters that end a line for Python, and a headline may have them."""
        found = parse(
            page(("O BERRANTE", ["Um pato\x85só", "Outro\x0bpato"])), "2026-03-16"
        )
        self.assertEqual(
            [item.headline for item in found.items], ["Um pato só", "Outro pato"]
        )

    def test_headlines_that_look_like_something_else(self):
        """An arrow, a rule or the word of the title inside a headline change nothing."""
        texts = ["-> seta", "HEADLINES: PATO", "_" * 30]
        found = parse(page(("O BERRANTE", texts)), "2026-03-16")
        self.assertEqual([item.headline for item in found.items], texts)

    def test_lines_that_are_not_understood_and_a_cut_file(self):
        """A line that the scraper does not print is reported with its number, and so is a missing end."""
        text = page(("O BERRANTE", ["Um pato"])).rstrip("\n _") + "\nWarning: patos\n"
        found = parse(text, "2026-03-16")
        self.assertEqual(found.unknown, [text.count("\n")])
        self.assertFalse(found.complete)

    def test_a_file_that_is_not_a_capture(self):
        """Any other text is refused, and so is a name without a date."""
        with self.assertRaisesRegex(CaptureError, "not the output of the scraper"):
            parse("Um pato\n-> Outro pato\n", "2026-03-16")
        for name in ("patos", "2026-02-30", "2026-3-1", "2026-03-16b", ""):
            with self.subTest(name), self.assertRaisesRegex(CaptureError, "date"):
                parse(page(("O BERRANTE", ["Um pato"])), name)
        for name in ("2026-03-16", "2026-03-16-0730", "2026-03-16T0730"):
            self.assertEqual(capture.date_of(name), "2026-03-16")

    def test_the_encodings_of_windows(self):
        """PowerShell 5.1 writes UTF-16 with ">", and some programs put a mark before UTF-8."""
        text = page(("JORNAL DA POÇA", ["Pão é notícia"])).replace("\n", "\r\n")
        expected = [Item("JORNAL DA POÇA", "Pão é notícia")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "2026-03-16.txt"
            for encoding in ("utf-8", "utf-8-sig", "utf-16"):
                path.write_bytes(text.encode(encoding))
                with self.subTest(encoding):
                    self.assertEqual(capture.read(path).items, expected)
            path.write_bytes(text.encode("cp1252"))
            with self.assertRaisesRegex(CaptureError, "UTF-8"):
                capture.read(path)


class Collecting(unittest.TestCase):
    @needs_scraper
    def test_the_scraper_itself_on_its_recorded_pages(self):
        """What headlines.py prints today is what this work reads: five headlines and an empty one."""
        found = parse(capture.run_scraper(recorded=True), "2026-03-16")
        self.assertEqual(found.sites, ["BBC PORTUGUESE", "G1.GLOBO"])
        self.assertEqual((len(found.items), found.blank, found.unknown), (5, 1, []))
        self.assertTrue(found.complete)
        self.assertIn("pão de queijo", found.items[1].headline)

    def test_a_scraper_that_fails_leaves_no_capture(self):
        """The last line of its error is shown, with what collect needs."""
        with tempfile.TemporaryDirectory() as folder:
            program = Path(folder) / "headlines.py"
            program.write_text("raise OSError('no duck')", "utf-8")
            with (
                mock.patch.object(paths, "SCRAPER", Path(folder)),
                self.assertRaisesRegex(
                    CaptureError, "(?s)OSError: no duck.*needs the network"
                ),
            ):
                capture.run_scraper()

    def test_a_capture_is_never_replaced(self):
        """Two captures with the same name keep the first one."""
        with tempfile.TemporaryDirectory() as folder:
            path = capture.save("first", Path(folder), "2026-03-16")
            with self.assertRaisesRegex(CaptureError, "already there"):
                capture.save("second", Path(folder), "2026-03-16")
            self.assertEqual(path.read_text("utf-8"), "first")


if __name__ == "__main__":
    unittest.main()
