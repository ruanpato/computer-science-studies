"""The sessions and the numbers of the README and of the concept note are the program's, in both languages."""

import re
import unittest
from math import comb, factorial

from helpers import ROOT, matches, run, sessions, world

from strips.ground import ground
from strips.search import solve

NOTES = ROOT.parent / "notes"
PAIRS = (
    (ROOT / "README.md", ROOT / "README.pt-BR.md", 7),
    (NOTES / "planning.md", NOTES / "planning.pt-BR.md", 4),
)
# The sessions that show a mistake on purpose, with their exit status. Any other has to end without one.
REFUSED = {
    "show tests/problems/broken.domain": 2,
    "validate worlds/blocks/sussman.problem tests/problems/greedy.plan": 1,
}


class Documents(unittest.TestCase):
    def test_every_session_is_what_the_program_prints(self):
        for english, _, count in PAIRS:
            found = sessions(english.read_text(encoding="utf-8"))
            self.assertEqual(len(found), count, english.name)
            for arguments, expected in found:
                with self.subTest(f"{english.name}: {arguments}"):
                    result = run(arguments)
                    self.assertEqual(result.returncode, REFUSED.get(arguments, 0), result.stderr)
                    self.assertEqual(bool(result.stderr), result.returncode == 2, result.stderr)
                    printed = (result.stdout + result.stderr).strip("\n").split("\n")
                    printed = [line.rstrip() for line in printed]
                    self.assertTrue(matches(expected, printed), "\n".join(printed))

    def test_both_languages_show_the_same_sessions(self):
        for english, portuguese, _ in PAIRS:
            one, two = (
                sessions(path.read_text(encoding="utf-8")) for path in (english, portuguese)
            )
            self.assertEqual(one, two, portuguese.name)

    def test_the_table_of_states_follows_its_formula(self):
        def towers(n: int) -> int:
            return sum(factorial(n) // factorial(k) * comb(n - 1, k - 1) for k in range(1, n + 1))

        for path in PAIRS[1][:2]:
            rows = re.findall(
                r"^\| (\d+) \| ([\d.,]+) \| ([\d.,]+) \|$", path.read_text("utf-8"), re.MULTILINE
            )
            numbers = [[int(re.sub("[.,]", "", cell)) for cell in row] for row in rows]
            self.assertEqual([n for n, _, _ in numbers], [3, 4, 5, 6, 7, 8, 10, 12])
            for n, standing, states in numbers:
                self.assertEqual((standing, states), (towers(n), towers(n) + n * towers(n - 1)))

    def test_the_numbers_of_actions_and_facts_of_the_blocks_world(self):
        for n, steps, facts in ((3, 24, 19), (8, 144, 89)):
            task = ground(world(f"blocks/turn-{n}"))
            self.assertEqual((len(task.steps), len(task.facts)), (steps, facts))
            self.assertEqual((steps, facts), (2 * n + 2 * n**2, n**2 + 3 * n + 1))

    def test_the_numbers_of_the_fair(self):
        task = ground(world("delivery/fair"))
        for method, expanded in (("breadth-first", 36714), ("relaxed-plan", 843)):
            outcome = solve(task, method)
            self.assertEqual((len(outcome.steps), outcome.expanded), (28, expanded))


if __name__ == "__main__":
    unittest.main()
