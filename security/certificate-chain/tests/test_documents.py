"""The sessions and the numbers of the README and of the concept note, in both languages."""

import re
import shlex
import unittest
from pathlib import Path

from authority import folder
from discrete.modular import power
from test_cli import run

from chain import WORK, cases, der
from chain.certificate import blocks

READMES = [WORK / "README.md", WORK / "README.pt-BR.md"]
NOTES = [WORK.parent / "notes" / f"certificates{end}.md" for end in ("", ".pt-BR")]


def sessions(path: Path) -> list[tuple[str, str]]:
    """Each command of the blocks of text that start with "$ ", and what it prints."""
    found = re.findall(r"^```text\n\$ ([^\n]*)\n(.*?)^```$", path.read_text("utf-8"), flags=re.MULTILINE | re.DOTALL)
    return [(command, output) for command, output in found]


def command_blocks(path: Path) -> list[str]:
    return re.findall(r"^```sh\n(openssl.*?|cat.*?)^```$", path.read_text("utf-8"), flags=re.MULTILINE | re.DOTALL)


class Documents(unittest.TestCase):
    def test_the_sessions(self) -> None:
        """Each command of the README prints what is under it."""
        for path in READMES:
            found = sessions(path)
            self.assertGreater(len(found), 1)
            for command, output in found:
                with self.subTest(path.name, command=command):
                    words = shlex.split(command.replace("build/pki", str(folder())))
                    self.assertEqual(words[:3], ["python", "-m", "chain"])
                    self.assertEqual(run(*words[3:], "--at", "2026-06-01")[1], output)

    def test_both_languages_show_the_same(self) -> None:
        """The sessions and the commands of the walk-through do not change with the language."""
        self.assertEqual(*map(sessions, READMES))
        self.assertEqual(*map(command_blocks, READMES))

    def test_the_walk_through_is_the_script(self) -> None:
        """Every option of the commands of the README is in make-chain.sh, for the same files."""
        script = re.sub(r"\s+", " ", (WORK / "openssl" / "make-chain.sh").read_text().replace("\\\n", " "))
        commands = [
            line for block in command_blocks(READMES[0]) for line in block.replace("\\\n", " ").splitlines() if line
        ]
        self.assertGreater(len(commands), 8)
        for command in commands:
            if "genpkey" in command or "verify" in command:
                continue  # the script makes the three keys in a loop, and the last command is for the reader
            words = shlex.split(command.replace("$PKI", "PKI").replace("openssl/extensions.cnf", "CONFIGURATION"))
            same = [
                line
                for line in re.split(
                    r" (?=openssl (?:req|x509) |cat )", script.replace("$CONFIGURATION", "CONFIGURATION")
                )
                if set(words) <= set(shlex.split(line.replace("$PKI", "PKI").split(" #")[0]))
            ]
            self.assertEqual(len(same), 1, command)

    def test_the_counts(self) -> None:
        """How many cases there are, and which ones are not the same for openssl."""
        different = [case.name for case in cases.CASES if case.openssl is not None]
        self.assertEqual((len(cases.CASES), len(different)), (30, 7))
        for path, both in zip(READMES, ("They agree in 23 of the 30", "Eles concordam em 23 dos 30"), strict=True):
            text = path.read_text("utf-8")
            self.assertIn(both, text)
            self.assertEqual(
                re.findall(r"^\| `([a-z0-9-]+)` \| (?:accepts|refuses|aceita|recusa) ", text, re.MULTILINE), different
            )

    def test_the_small_signature(self) -> None:
        """The table of the worked example, and the two names with one digest."""
        rows = []
        for message in ("party.test", "pasty.test"):
            digest = sum(message.encode())
            signature = power(digest, 2753, 3233)
            rows.append(f"| `{message}` | {digest} | {signature} | {power(signature, 17, 3233)} |\n")
        self.assertEqual(sum(b"patry.test"), sum(b"party.test"))
        for path in NOTES:
            self.assertIn("".join(rows), path.read_text("utf-8"))

    def test_the_bytes(self) -> None:
        """The bytes that the note shows are in the certificate."""
        data = blocks((folder() / "party.crt").read_bytes(), "CERTIFICATE")[0]
        self.assertIn(bytes.fromhex("3011 0603550403 0c0a") + b"party.test", data)
        self.assertEqual(der.Reader(data).take().header, 4)
        self.assertEqual(der.oid(der.Reader(bytes.fromhex("0605 2a 86f70d 01")).take()), "1.2.113549.1")


if __name__ == "__main__":
    unittest.main()
