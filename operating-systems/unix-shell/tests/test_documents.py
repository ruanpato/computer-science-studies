"""Runs the sessions shown in the README and in the concept note, in both languages, and compares what they print.

A block of text is a session when it starts with "$ ", the prompt of sh, or with "conch:", the prompt of the shell at a
terminal, where ^C and ^Z in the output are the keys to press.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pantry import PATIENCE, clean_environment

WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORK))
from terminal import INTERRUPT, PROMPT, STOP, Terminal  # noqa: E402

__unittest = True

DOCUMENTS = [
    *(WORK / name for name in ("README.md", "README.pt-BR.md")),
    *(WORK.parent / "notes" / f"processes-and-descriptors{end}.md" for end in ("", ".pt-BR")),
]


def sessions(document: Path) -> list[str]:
    blocks = re.findall(r"^```text\n(.*?)^```$", document.read_text(), flags=re.MULTILINE | re.DOTALL)
    return [block for block in blocks if block.startswith(("$ ", "conch:"))]


def by_process(output: str) -> str:
    """The lines of a trace with those of each process together: between processes, any order is right."""
    lines = output.splitlines()
    if not all(line.startswith("[") for line in lines):
        return output
    ends = sorted(line for line in lines if "waitpid" in line)
    return "\n".join(sorted((line for line in lines if line not in ends), key=lambda line: line.split("]")[0]) + ends)


class Documents(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        name = tempfile.TemporaryDirectory()
        self.addCleanup(name.cleanup)
        self.folder = Path(name.name) / "party"
        shutil.copytree(WORK / "samples", self.folder / "samples")
        shutil.copy(WORK / "samples" / "guests.txt", self.folder)
        (self.folder / "build").symlink_to(WORK / "build")

    def test_every_session(self) -> None:
        """Each session of the documents prints what they show."""
        for document in DOCUMENTS:
            found = sessions(document)
            self.assertGreater(len(found), 0, document)
            for session in found:
                with self.subTest(document.name, session=session.partition("\n")[0]):
                    if session.startswith("$ "):
                        self.run_in_sh(session)
                    else:
                        self.run_at_the_terminal(session)

    def test_both_languages_show_the_same_sessions(self) -> None:
        """The English and the Portuguese documents have the same sessions, in the same order."""
        for english, portuguese in (DOCUMENTS[:2], DOCUMENTS[2:]):
            self.assertEqual(sessions(english), sessions(portuguese))

    def run_in_sh(self, session: str) -> None:
        for step in re.split(r"^\$ ", session, flags=re.MULTILINE)[1:]:
            command, _, expected = step.partition("\n")
            result = subprocess.run(
                ["/bin/sh", "-c", command],
                cwd=self.folder,
                env=clean_environment(),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=PATIENCE,
            )
            self.assertEqual(by_process(expected), by_process(result.stdout))

    def run_at_the_terminal(self, session: str) -> None:
        command = [str(WORK / "build" / "conch"), "--no-color"]
        prompts = re.compile("^" + PROMPT.removesuffix("$") + "(.*)\n", flags=re.MULTILINE)
        steps = list(prompts.finditer(session))
        with Terminal(command, str(self.folder), clean_environment()) as terminal:
            shown = terminal.read_until(PROMPT)[0]
            for step, after in zip(steps, [*steps[1:], None], strict=True):
                terminal.press(step[2] + "\n")
                shown += step[2] + "\n"
                for part in re.split(r"(\^[CZ])", session[step.end() : after.start() if after else None])[:-1]:
                    if part in ("^C", "^Z"):
                        terminal.press(INTERRUPT if part == "^C" else STOP)
                        shown += part
                    else:
                        shown += terminal.read_until("^" + re.escape(part.replace("\n", "\r\n")))[0]
                shown += terminal.read_until(f"(?s).*?{PROMPT}")[0]
        shown = re.sub(r"^(\[\d+\]) \d+$", r"\1 1234", shown.replace("\r\n", "\n"), flags=re.MULTILINE)
        self.assertEqual(session, shown.replace(str(self.folder), "/tmp/party")[: -len("conch:party$ ")])


if __name__ == "__main__":
    unittest.main()
