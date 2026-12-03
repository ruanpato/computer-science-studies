"""The sessions shown in the READMEs and in the concept note print what they show."""

import contextlib
import io
import re
import shlex
import unittest

from pipesim.catalog import REPOSITORY, WORK
from pipesim.cli import main

NOTES = REPOSITORY / "computer-organization/notes"
DOCUMENTS = [WORK / "README", NOTES / "pipelining"]
PROMPT = "$ python -m pipesim "


def sessions(document, ending):
    """The blocks of text that start with a command of the simulator."""
    text = document.with_name(document.name + ending).read_text(encoding="utf-8")
    blocks = re.findall(r"^```text\n(.*?)^```", text, re.MULTILINE | re.DOTALL)
    return [block for block in blocks if block.startswith(PROMPT)]


class Sessions(unittest.TestCase):
    def check(self, session):
        """A line with three dots stands for any number of lines of the real output."""
        command, _, shown = session.partition("\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(shlex.split(command.removeprefix(PROMPT)))
        pattern = "".join(
            r"(?:.*\n)*?" if line == "..." else re.escape(line) + r"\n"
            for line in shown.splitlines()
        )
        if not re.fullmatch(pattern, output.getvalue()):
            self.fail(f"the document shows\n{shown}\nand it prints\n{output.getvalue()}")

    def test_every_session_is_what_the_program_prints(self):
        for document in DOCUMENTS:
            found = sessions(document, ".md")
            self.assertGreater(len(found), 4, document)
            for session in found:
                with self.subTest(session=session.splitlines()[0]):
                    self.check(session)

    def test_the_two_languages_show_the_same_sessions(self):
        for document in DOCUMENTS:
            self.assertEqual(sessions(document, ".md"), sessions(document, ".pt-BR.md"))


if __name__ == "__main__":
    unittest.main()
