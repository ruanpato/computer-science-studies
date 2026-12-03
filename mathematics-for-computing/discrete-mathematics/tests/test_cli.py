"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import unittest
from pathlib import Path
from unittest import mock

from discrete import cli, induction, recurrences
from discrete.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_counting(self) -> None:
        """The six pairs of four snacks, one by one, and ten rows of Pascal's triangle."""
        self.assert_prints("count.txt", "count")
        self.assert_prints("pascal.txt", "pascal")

    def test_recurrences(self) -> None:
        """The two Stirling triangles, and the hats that all go to the wrong heads."""
        self.assert_prints("stirling-first.txt", "stirling", "first")
        self.assert_prints("stirling-second.txt", "stirling", "second")
        self.assert_prints("derangements.txt", "recurrence", "derangements")

    def test_identities(self) -> None:
        """An identity for small n, and a guess that fails at the sixth."""
        self.assert_prints("cassini.txt", "check", "cassini")
        self.assert_prints("chords.txt", "check", "chords")

    def test_modular_arithmetic(self) -> None:
        """The rows of Euclid's algorithm, a power bit by bit, and an inverse."""
        self.assert_prints("gcd.txt", "gcd")
        self.assert_prints("power.txt", "power")
        self.assert_prints("inverse.txt", "inverse")

    def test_rsa(self) -> None:
        """The key of the textbook case of security/rsa, from the two primes to the message that comes back."""
        self.assert_prints("rsa.txt", "rsa")

    def test_random_keys(self) -> None:
        """A seed gives the same key again, and without one each run has its own. The message always comes back."""
        seeded = run("rsa", "--random", "--seed", "7")
        self.assertEqual(seeded, run("rsa", "--random", "--seed", "7"))
        texts = {run("rsa", "--random", "--bits", "20")[1] for _ in range(3)}
        self.assertEqual(len(texts), 3)
        for text in [seeded[1], *texts]:
            self.assertTrue(text.endswith("The message came back, both ways.\n"))
        for bits in ("4", "24"):
            status, _ = run("rsa", "--random", "--bits", bits)
            self.assertEqual(status, 0)

    def test_every_other_command(self) -> None:
        """The other choices of each command run, and say what they should."""
        cases = [
            (("count", "--way", "arrangements"), "12 listed, and the formula says 12."),
            (("count", "--way", "multisets"), "10 listed, and the formula says 10."),
            (("count", "a", "b", "--take", "3"), "0 listed, and the formula says 0."),
            (("count", "a", "--take", "0"), "1 listed, and the formula says 1."),
            (("pascal", "--rows", "1"), "  0  1  = 1"),
            (("stirling", "second", "--rows", "26"), "26 |"),
            (("gcd", "0", "0"), "gcd(0, 0) = 0"),
            (("gcd", "46", "240"), "gcd(46, 240) = 2 = 47 * 46 - 9 * 240"),
            (("power", "5", "0", "1"), "5^0 = 0 modulo 1, with 0 products"),
            (("inverse", "-3", "7"), "The inverse of -3 modulo 7 is 2"),
            (("rsa", "--p", "5", "--q", "11", "--message", "9"), "9^3 = 14 modulo 55"),
            (("rsa", "--e", "7", "--message", "0"), "0^7 = 0 modulo 3,233"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 0, argv)
            self.assertIn(text, printed)
        for name in recurrences.RECURRENCES:
            status, printed = run("recurrence", name, "--terms", "100")
            self.assertIn("The same in all the 100 terms.", printed)
        for name, identity in induction.IDENTITIES.items():
            status, printed = run("check", name, "--up-to", "5")
            self.assertEqual(status, 0)
            self.assertIn("this proves nothing about the next one", printed)
            ending = "is in the note.\n" if identity.true else "n shows it.\n"
            self.assertTrue(printed.endswith(ending))

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Impossible numbers each exit with 2 and say what is possible."""
        cases = [
            (["count", "--take", "-1"], "--take goes from 0 up, not -1."),
            (
                ["count", *"abcdefgh", "--way", "arrangements", "--take", "4"],
                "there are 1,680 ways, and the listing stops at 1,000.",
            ),
            (["pascal", "--rows", "31"], "--rows goes from 1 to 30, not 31."),
            (["recurrence", "--terms", "0"], "--terms goes from 1 to 100, not 0."),
            (["check", "--up-to", "41"], "--up-to goes from 1 to 40, not 41."),
            (["gcd", "-4", "6"], "is for numbers from 0 up."),
            (["power", "2", "-1", "7"], "needs an exponent from 0 up"),
            (["power", "2", str(2**64), "7"], "goes up to 64 bits"),
            (["inverse", "6", "15"], "6 has no inverse modulo 15: 3 divides both."),
            (["rsa", "--p", "61"], "--p and --q come together."),
            (["rsa", "--p", "15", "--q", "11"], "p has to be an odd prime"),
            (["rsa", "--p", str(2**40 + 1), "--q", "3"], "up to 40 bits"),
            (["rsa", "--message", "4000"], "goes from 0 to 3232, not 4000."),
            (["rsa", "--random", "--e", "3"], "so it takes no --p"),
            (["rsa", "--random", "--bits", "25"], "--bits goes from 4 to 24, not 25."),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(text, printed)

    def test_colours(self) -> None:
        """A terminal gets colours; --no-color and NO_COLOR turn them off, and a file gets none."""

        def painted(*argv: str, **variables: str) -> bool:
            out = Screen()
            with mock.patch.dict("os.environ", variables):
                main([*argv, "gcd"], out)
            return "\033[" in out.getvalue()

        with mock.patch.dict("os.environ"):
            cli.os.environ.pop("NO_COLOR", None)
            self.assertTrue(painted())
            self.assertFalse(painted("--no-color"))
            self.assertFalse(painted(NO_COLOR="1"))
            out = io.StringIO()
            main(["gcd"], out)
            self.assertNotIn("\033[", out.getvalue())

    def test_the_demo(self) -> None:
        """Eight scenes play without input, and each one checks what it says."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked: "), 8)
        self.assertTrue(text.endswith("All 8 scenes passed.\n"))

    def test_the_demo_stops_at_a_failure(self) -> None:
        """A scene whose check fails ends the demo with exit status 1."""
        with mock.patch("discrete.counting.factorial", return_value=3):
            status, text = run("demo")
        self.assertEqual(status, 1)
        self.assertIn("FAILED: ", text)
        self.assertNotIn("Scene 2", text)


if __name__ == "__main__":
    unittest.main()
