"""The scenarios play to the end, and a wrong line says what is wrong."""

import unittest

from transactions.cli import FOLDER
from transactions.costs import measure_recovery
from transactions.scenario import ScenarioError, run_scenario


class ScenariosTest(unittest.TestCase):
    def test_each_scenario_plays_to_the_end(self):
        for path in sorted(FOLDER.glob("*.txt")):
            with self.subTest(path=str(path)):
                said: list[str] = []
                session = run_scenario(path.read_text(encoding="utf-8").splitlines(), said.append)
                self.assertTrue(session.engine is not None and said)

    def test_wrong_lines(self):
        for lines, message in [
            (["dance"], "line 1: this line is not understood"),
            (["set A"], "expected values such as"),
            (["T1 read A"], "T1 did not begin"),
            (["T1 begin", "T1 sing"], "line 2: a transaction can begin"),
            (["T1 begin", "T1 write A = B + 1"], "did not read B"),
            (["T1 begin", "T1 write A = 'x'", "T1 write A = A + 1"], "needs two numbers"),
            (["T1 begin", "T1 write A = 1 +"], "expected a value"),
            (["T1 begin", "set A=1"], "set goes before"),
            (["T1 begin", "buffer 1"], "buffer goes before"),
            (["break everything"], "the rules are"),
            (["recover"], "no crash to recover from"),
            (["crash", "T1 begin"], "needs to recover first"),
            (["crash", "crash"], "needs to recover first"),
            (["set A=1", "expect A=2"], "expected A = 2, and it is 1"),
            (["buffer 0"], "at least one block"),
        ]:
            with self.subTest(lines=lines), self.assertRaisesRegex(ScenarioError, message):
                run_scenario(lines)

    def test_more_checkpoints_make_a_shorter_recovery_and_more_blocks_written(self):
        costs = [measure_recovery(every, transactions=199) for every in (None, 100, 20, 5)]
        assert [cost.records_read for cost in costs] == sorted(
            (cost.records_read for cost in costs), reverse=True
        )
        self.assertTrue(
            [cost.blocks_before for cost in costs] == sorted(cost.blocks_before for cost in costs)
        )
        self.assertEqual(costs[0].records_read, 199 * 4 + 2)
