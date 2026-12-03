"""The sessions of the README and of the concept note are what the program prints, in both languages."""

import unittest

from helpers import ROOT, matches, run, sessions

NOTES = ROOT.parent / "notes"
PAIRS = (
    (ROOT / "README.md", ROOT / "README.pt-BR.md", 8),
    (NOTES / "fuzzy-control.md", NOTES / "fuzzy-control.pt-BR.md", 3),
)


class Documents(unittest.TestCase):
    def test_every_session_is_what_the_program_prints(self):
        for english, _, count in PAIRS:
            found = sessions(english.read_text(encoding="utf-8"))
            self.assertEqual(len(found), count, english.name)
            for arguments, expected in found:
                with self.subTest(f"{english.name}: {arguments}"):
                    result = run(arguments)
                    printed = (result.stdout + result.stderr).strip("\n").split("\n")
                    printed = [line.rstrip() for line in printed]
                    self.assertTrue(matches(expected, printed), "\n".join(printed))

    def test_both_languages_show_the_same_sessions(self):
        for english, portuguese, _ in PAIRS:
            one, two = (
                sessions(path.read_text(encoding="utf-8")) for path in (english, portuguese)
            )
            self.assertEqual(one, two, portuguese.name)


if __name__ == "__main__":
    unittest.main()
