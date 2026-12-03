"""The commands from end to end, on the authority of the tests."""

import io
import os
import re
import subprocess
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from authority import folder, issue

from chain import WORK, cases, cli, https


def run(*arguments: str | Path) -> tuple[int, str]:
    """Runs a command with the folder of the tests in the place of build/pki."""
    out = io.StringIO()
    with mock.patch.object(cases, "FOLDER", folder()):
        status = cli.main([str(argument) for argument in arguments], out)
    return status, out.getvalue()


class Commands(unittest.TestCase):
    def test_verify(self) -> None:
        """The status is 0 for a certificate that is accepted, 1 for one that is not, and 2 for a file that is not one."""
        root, chain = folder() / "root.crt", folder() / "party-chain.crt"
        status, text = run("verify", chain, "--root", root, "--host", "party.test", "--at", "2026-06-01")
        self.assertEqual((status, text.splitlines()[-1]), (0, "Accepted."))
        status, text = run("verify", chain, "--root", root, "--at", "2040-01-01")
        self.assertEqual((status, text.splitlines()[-1]), (1, "Refused: expired."))
        lists = ("--list", folder() / "kitchen.crl", "--list", folder() / "root.crl")
        revoked = ("verify", folder() / "revoked.crt", "--untrusted", folder() / "kitchen.crt", "--root", root)
        self.assertEqual(run(*revoked, "--at", "2026-06-01")[0], 0)
        self.assertEqual(run(*revoked, "--at", "2026-06-01", *lists)[0], 1)
        status, text = run("verify", folder() / "party.csr", "--root", root)
        self.assertEqual(status, 2)
        self.assertIn("there is no CERTIFICATE in this file", text)
        self.assertEqual(run("verify", "nobody.crt", "--root", root)[0], 2)

    def test_show(self) -> None:
        """show has the fields of every certificate, and of a list."""
        status, text = run("show", folder() / "party-chain.crt")
        self.assertEqual((status, text.count("Certificate of ")), (0, 2))
        self.assertRegex(text, r"subjectAltName +party\.test, \*\.party\.test, 127\.0\.0\.1")
        self.assertRegex(run("show", folder() / "kitchen.crl")[1], r"revoked +[0-9a-f]+\n")
        self.assertRegex(run("show", folder() / "unknown.crt")[1], r"2\.999\.1 +not known here")

    def test_der(self) -> None:
        """der has one line for each element, and the first one is the whole file."""
        status, text = run("der", folder() / "party.crt")
        self.assertEqual(status, 0)
        self.assertRegex(text.splitlines()[1], r"^0 +4 +\d+ +SEQUENCE$")
        self.assertIn("2026", run("show", folder() / "party.crt")[1])

    def test_signature(self) -> None:
        """The power of a signature is the block only with the key of the issuer, and only if nothing was changed."""
        kitchen = folder() / "kitchen.crt"
        status, text = run("signature", folder() / "party.crt", kitchen)
        self.assertEqual(status, 0)
        self.assertEqual(len(re.findall(r"0001 ff \(202 times\) 00 3031", text)), 2)
        self.assertEqual(run("signature", folder() / "tampered.crt", kitchen)[0], 1)
        self.assertEqual(run("signature", folder() / "party.crt", folder() / "root.crt")[0], 1)
        self.assertIn("sha1", run("signature", folder() / "sha1.crt", kitchen)[1])

    def test_cases(self) -> None:
        """The table goes well, and is the one that the tests of the verdicts check."""
        status, text = run("cases")
        self.assertEqual(status, 0, text)
        self.assertIn(f"of the {len(cases.CASES)} cases", text)

    def test_https(self) -> None:
        """Clients get the page only with the right root and the right name, and chain accepts what the server sent."""
        status, text = run("https")
        self.assertEqual(status, 0, text)
        self.assertEqual((text.count("reads: "), text.count("leaves: ")), (1, 2))

    def test_an_expired_server(self) -> None:
        """A client does not read the page of a server whose certificate expired."""
        dates = datetime(2026, 1, 1), datetime(2026, 2, 1)
        names = "subjectAltName=DNS:late.test\nauthorityKeyIdentifier=keyid\n"
        issue("late", "/CN=late.test", "party", "kitchen", "kitchen", dates, names)
        text = "".join((folder() / f"{name}.crt").read_text() for name in ("late", "kitchen"))
        (folder() / "late-chain.crt").write_text(text)
        with https.serving(folder(), "late-chain.crt") as port:
            answer = https.visit(port, folder() / "root.crt", "late.test")
        self.assertEqual((answer.page, answer.refusal), (None, "certificate has expired"))

    def test_colours(self) -> None:
        """There are colours only at a terminal, and --no-color and NO_COLOR turn them off."""

        class Screen(io.StringIO):
            def isatty(self) -> bool:
                return True

        def coloured(*options: str, **variables: str) -> bool:
            screen = Screen()
            with mock.patch.dict(os.environ, variables):
                cli.main([*options, "show", str(folder() / "party.crt")], screen)
            return "\033" in screen.getvalue()

        self.assertTrue(coloured(NO_COLOR=""))
        self.assertFalse(coloured(NO_COLOR="1"))
        self.assertFalse(coloured("--no-color", NO_COLOR=""))

    def test_the_demo(self) -> None:
        """The demo plays to its end from another process, makes its own authority and leaves nothing behind."""
        result = subprocess.run(
            [sys.executable, "-m", "chain", "demo"], check=False, cwd=WORK, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.count("== Scene "), result.stdout.count("checked: "))

    def test_making_again(self) -> None:
        """Certificates that the scripts of today would make are kept."""
        self.assertTrue(cases.is_made(folder()))
        self.assertFalse(cases.is_made(folder() / "nothing"))
        self.assertEqual(run("make"), (0, ""))


class Secrets(unittest.TestCase):
    def test_no_key_is_in_the_work(self) -> None:
        """Keys and certificates exist only in build/, which Git ignores, and in temporary folders."""
        for path in WORK.rglob("*"):
            inside = path.relative_to(WORK).parts
            if path.is_file() and inside[0] not in ("build", ".ruff_cache") and "__pycache__" not in inside:
                self.assertNotRegex(path.read_bytes(), rb"-----BEGIN [A-Z ]+-----\s+[A-Za-z0-9+/]{16}", path)
                self.assertNotIn(path.suffix, (".key", ".crt", ".csr", ".crl", ".pem"))


if __name__ == "__main__":
    unittest.main()
