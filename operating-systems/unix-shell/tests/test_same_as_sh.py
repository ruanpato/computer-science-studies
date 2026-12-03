"""The same lines in conch and in the sh of the image: same output, errors, status and files."""

import difflib
import random
import unittest
from pathlib import Path

from pantry import CONCH, SH, run

CASES = Path(__file__).parent / "same-as-sh.txt"
SAMPLES = Path(__file__).parent.parent / "samples"
HOW = ("argument", "file", "input")
HUGE = "x" * 200_000  # in the place of HUGE in a case: one argument may have up to 131,072 bytes on Linux
__unittest = True  # a failure shows the case, and not the lines of this file


def read_cases() -> list[tuple[str, str]]:
    """The cases of the file: a line that starts with "# " and a capital, "$", "&" or ">" says what the next show."""
    cases: list[tuple[str, str]] = []
    for block in CASES.read_text().split("\n\n# "):
        what, _, lines = block.removeprefix("# ").partition("\n")
        cases.append((what, lines.rstrip("\n") + "\n"))
    return cases


def compare(test: unittest.TestCase, lines: str, how: str) -> None:
    expected, found = (run(shell, lines.replace("HUGE", HUGE), how) for shell in (SH, CONCH))
    # The processes of a pipeline complain in any order.
    for result in (expected, found):
        result.errors = "".join(sorted(result.errors.splitlines(keepends=True)))
    if expected != found:
        pair = (str(result).splitlines(keepends=True) for result in (expected, found))
        test.fail(f"\n{lines}\n{''.join(difflib.unified_diff(*pair, 'sh', 'conch'))}")


class SameAsSh(unittest.TestCase):
    def test_every_case_of_the_file(self) -> None:
        """Each case of same-as-sh.txt does the same in both shells, as an argument, a file and the input."""
        for what, lines in read_cases():
            for how in HOW:
                if how == "argument" and "HUGE" in lines:
                    continue  # sh itself would not start
                with self.subTest(what, how=how):
                    compare(self, lines, how)

    def test_the_sample(self) -> None:
        """The script of samples/ does the same in both shells, and ends well."""
        lines = f"cp '{SAMPLES}/guests.txt' .\n" + (SAMPLES / "party.sh").read_text()
        for how in HOW:
            with self.subTest(how=how):
                compare(self, lines, how)
                self.assertEqual(run(CONCH, lines, how).status, 0)

    def test_random_lines(self) -> None:
        """300 lines made from the grammar do the same in both shells."""
        for seed in range(300):
            with self.subTest(seed=seed):
                compare(self, RandomLines(seed).program(), "file")


class RandomLines:
    """Makes command lines from a seed.

    Every command reads all its input and writes little, so that no writer is ended by a pipe that closed before
    or after it wrote, which would depend on who runs first. For the same reason, a pipeline never reads a file that
    it writes, and the errors go to a file only outside pipelines.
    """

    words = (
        "bean",
        "'a  b'",
        '"c d"',
        '"$GREEN"',
        "$GREEN",
        "${GREEN}s",
        "$NOTHING",
        '""',
        "\\$",
        "x\\ y",
        "$?",
        "'#'",
    )
    filters = ("cat", "sort", "tr a-z A-Z", "wc -c", "sort -r", "cat - soup.txt", "grep e", "tail -n 2")

    def __init__(self, seed: int) -> None:
        self.random = random.Random(seed)

    def source(self) -> str:
        some = " ".join(self.random.choices(self.words, k=self.random.randint(0, 4)))
        return self.random.choice(
            (f"printf '<%s>\\n' {some}", "cat soup.txt", "cat < soup.txt", "cat old", "ls kitchen")
        )

    def pipeline(self) -> str:
        if self.random.random() < 0.3:
            return self.random.choice(
                (
                    "true",
                    "false",
                    "sh -c 'exit 3'",
                    "missing-command",
                    "cat missing.txt 2> errors",
                    "cd kitchen",
                    "cd ..",
                    "export GREEN='p e a'",
                    "unset GREEN",
                    "> new",
                    "cat < missing.txt",
                    "true > nowhere/x",
                )
            )
        stages = [self.source()] + self.random.choices(self.filters, k=self.random.randint(0, 3))
        end = self.random.choice(("", "", f" {self.random.choice(('>', '>>', '1>'))} new{self.random.randint(1, 2)}"))
        return self.random.choice((" | ", "|", " |\n")).join(stages) + end

    def program(self) -> str:
        text = "export GREEN=pea; echo old news > old\n"
        for _ in range(self.random.randint(1, 5)):
            text += self.pipeline()
            for _ in range(self.random.randint(0, 3)):
                text += self.random.choice((" && ", " || ", "; ", " &&\n", "\n")) + self.pipeline()
            text += self.random.choice(("\n", "; echo $?\n", " & wait\n", " & wait $!; echo $?\n", " # note\n"))
        return text


if __name__ == "__main__":
    unittest.main()
