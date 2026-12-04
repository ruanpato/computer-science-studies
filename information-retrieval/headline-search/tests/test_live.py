"""The search while typing: keys in and screens out, and once in a terminal of the system."""

import os
import random
import re
import signal
import sys
import time
import unittest
from unittest import mock

from ptindex.terminal import Style
from support import WORK

from headline_search.cli import sample_engine
from headline_search.keyboard import decode, windows_keys
from headline_search.live import KEYS, Live

COLOURS = re.compile(r"\x1b\[[0-9;]*m")


class Typing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = sample_engine()

    def live(self, *keys: str, colours: bool = False) -> Live:
        live = Live(self.engine, Style(colours))
        for key in keys:
            self.assertTrue(live.key(key))
        return live

    def test_each_letter_gives_an_answer(self):
        """Three letters are enough for the capybaras, and the rest of the word finds the same headlines."""
        live = self.live(*"cap")
        self.assertIn("capivara, capivaras", live.status())
        counts = [live.answer.count]
        for key in "ivara":
            live.key(key)
            counts.append(live.answer.count)
        self.assertEqual(set(counts), {6})

    def test_enter_finishes_the_word(self):
        """The letters "para" may become "paraquedas", and Enter says that they do not; a new letter opens the
        word again."""
        live = self.live(*"para")
        self.assertIn("paraquedas", live.answer.completions)
        live.key("enter")
        self.assertIsNone(live.answer)
        self.assertIn("not indexed", live.status())
        live.key("q")
        self.assertEqual(live.answer.completions, ["paraquedas"])

    def test_the_finished_query_is_the_one_of_the_command(self):
        """After Enter the results are the ones of the command search, in the same order."""
        live = self.live(*"greve dos pasteleiros", "enter")
        expected = self.engine.search("greve dos pasteleiros", 50)
        self.assertEqual(live.answer, expected)

    def test_taking_back(self):
        """Backspace takes a letter, Ctrl-W a word and Ctrl-U everything, and none of them minds an empty line."""
        live = self.live(*"pato bravo ", "backspace", "backspace")
        self.assertEqual(live.text, "pato brav")
        live.key("ctrl-w")
        self.assertEqual(live.text, "pato ")
        live.key("ctrl-w")
        self.assertEqual(live.text, "")
        for key in ("backspace", "ctrl-w", "ctrl-u", "enter", "up", "down", "tab"):
            live.key(key)
        self.assertEqual((live.text, live.chosen, live.answer), ("", 0, None))
        self.assertIn("104 headlines", live.status())
        self.assertEqual(self.live(*"pato", "ctrl-u").text, "")

    def test_choosing_and_asking_why(self):
        """The arrows stop at both ends, a new letter goes back to the first, and the parts add up to the score."""
        live = self.live(*"capivara mul", "up")
        self.assertEqual(live.chosen, 0)
        for _ in range(60):
            live.key("down")
        self.assertEqual(live.chosen, len(live.answer.results) - 1)
        live.key("t")
        self.assertEqual(live.chosen, 0)
        live.key("tab")
        screen = "\n".join(live.screen(120, 24))
        parts = [float(x) for x in re.findall(r"here: ([0-9.]+)", screen)]
        self.assertAlmostEqual(sum(parts), live.answer.results[0].score, delta=0.002)
        self.assertIn("similar:", screen)

    def test_the_keys_that_leave(self):
        """Ctrl-C, Ctrl-D and Esc end the session, and an unknown key does nothing."""
        for key in ("ctrl-c", "ctrl-d", "escape"):
            self.assertFalse(Live(self.engine, Style(False)).key(key))
        self.assertEqual(self.live("f13", "\x07").text, "")

    def test_the_screen_never_goes_over_its_size(self):
        """After every key of a random session, in terminals from tiny to wide, with and without colours."""
        rng = random.Random(150)
        keys = [*"aeiougrcptlsãç ", "backspace", "up", "down", "down", "tab", "enter"]
        sizes = [(20, 2), (30, 6), (60, 10), (80, 24), (200, 60)]
        for colours in (False, True):
            live = self.live(colours=colours)
            for _ in range(400):
                live.key(rng.choice(keys))
                if rng.random() < 0.03:
                    live.key("ctrl-u")
                width, height = rng.choice(sizes)
                lines = [COLOURS.sub("", line) for line in live.screen(width, height)]
                self.assertLessEqual(len(lines), height)
                self.assertLessEqual(max(map(len, lines)), width)
                self.assertLessEqual(live.cursor(width), width)
                self.assertTrue(live.text.endswith(lines[0].removeprefix("search> ")))

    def test_the_chosen_result_is_always_in_sight(self):
        """In a low terminal the list moves with the arrow."""
        live = self.live(*"de")
        self.assertGreater(len(live.answer.results), 5)
        for _ in live.answer.results:
            lines = live.screen(80, 8)
            self.assertTrue(any(line.startswith(">") for line in lines))
            live.key("down")


class Keys(unittest.TestCase):
    def test_what_a_terminal_sends(self):
        """Letters, accents, control characters and arrows in both forms; unknown codes are dropped."""
        self.assertEqual(list(decode("pão\r")), ["p", "ã", "o", "enter"])
        self.assertEqual(list(decode("\x1b[A\x1bOB\x1b[1;5A")), ["up", "down", "up"])
        self.assertEqual(
            list(decode("a\x1b[3~b\x1b[200~c\x1bxd")), ["a", "b", "c", "d"]
        )
        self.assertEqual(
            list(decode("\x7f\x08\t\x15\x17\x03\x04\x1b")),
            [
                "backspace",
                "backspace",
                "tab",
                "ctrl-u",
                "ctrl-w",
                "ctrl-c",
                "ctrl-d",
                "escape",
            ],
        )
        self.assertEqual(list(decode("\x00\x01\x1b[")), [])

    def test_what_the_console_of_windows_sends(self):
        """An arrow comes in two halves, and the first one is the same character as the letter "à"."""
        sent = list("p\xe0H\xe0a\0P\r\x03")
        console = mock.Mock(
            getwch=lambda: sent.pop(0), kbhit=lambda: bool(sent) and sent[0] == "H"
        )
        with (
            mock.patch.dict(sys.modules, msvcrt=console),
            mock.patch("os.system"),
            windows_keys() as typed,
        ):
            found = [next(typed) for _ in range(7)]
        self.assertEqual(found, ["p", "up", "à", "a", "down", "enter", "ctrl-c"])


@unittest.skipUnless(os.name == "posix", "pseudo-terminals need a Unix system")
class Terminal(unittest.TestCase):
    def test_a_session_in_a_terminal(self):
        """The program is started in a pseudo-terminal, words are typed in pieces, and Ctrl-C leaves it."""
        import pty
        import select

        child, master = pty.fork()
        if child == 0:
            os.chdir(WORK)
            os.environ.update(TERM="xterm", COLUMNS="100", LINES="20", NO_COLOR="1")
            command = [sys.executable, "-m", "headline_search", "search", "--sample"]
            os.execv(sys.executable, command)
        seen = b""

        def wait_for(text: str) -> None:
            """Read until the text is on the screen. The limit is only for a program that hangs."""
            nonlocal seen
            limit = time.monotonic() + 120
            while text.encode() not in seen:
                shown = seen.decode("utf-8", "replace")
                self.assertLess(time.monotonic(), limit, shown)
                if select.select([master], [], [], 1)[0]:
                    seen += os.read(master, 65536)

        try:
            wait_for(KEYS)
            os.write(master, b"p\xc3")  # half of an accented letter
            os.write(master, b"\xa3o fran")
            wait_for("[Pão] [francês] mais caro")
            os.write(master, b"\t\x1b[B")
            wait_for("O BERRANTE, M-005")
            wait_for("JORNAL DA POÇA, M-090")
            os.write(master, b"\x03")
            wait_for("\x1b[?1049l")
        except BaseException:
            os.kill(child, signal.SIGKILL)
            os.waitpid(child, 0)
            raise
        _, status = os.waitpid(child, 0)
        os.close(master)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)


if __name__ == "__main__":
    unittest.main()
