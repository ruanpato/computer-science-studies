"""The examples: right answers, the same seed giving the same data, and tests that the training never sees."""

import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from seqtasks.tasks import (
    IGNORED,
    SMALL,
    TASKS,
    batches,
    for_testing,
    sample,
    targets_of,
)


def generator(seed: int = 0) -> torch.Generator:
    return torch.Generator().manual_seed(seed)


class AnswersTest(unittest.TestCase):
    def test_the_answers_are_those_of_python(self):
        for task in TASKS.values():
            for length in range(task.train[0], task.longer + 1):
                for row in sample(task, length, 50, generator(), testing=False):
                    with self.subTest(task=task.name, length=length):
                        text = task.decode(row.tolist())
                        self.assertEqual(text[-1], ".")
                        if task.name == "add":
                            question, answer = text[:-1].split("=")
                            a, b = question.split("+")
                            self.assertEqual((len(a), len(b)), (length, length))
                            self.assertEqual(len(answer), length + 1)
                            self.assertEqual(int(answer[::-1]), int(a) + int(b))
                        else:
                            word, answer = text[:-1].split(">")
                            step = 1 if task.name == "copy" else -1
                            self.assertEqual(answer, word[::step])
                            self.assertEqual(len(word), length)

    def test_a_carry_that_crosses_the_whole_number(self):
        inputs = torch.tensor([[[9, 9, 9], [0, 0, 1]]])
        self.assertEqual(
            TASKS["add"].decode(TASKS["add"].solve(inputs)[0].tolist()), "999+001=0001."
        )

    def test_the_context_is_that_of_the_longest_example(self):
        for task in (*TASKS.values(), *SMALL.values()):
            rows = sample(task, task.longer, 1, generator(), testing=True)
            self.assertEqual(rows.shape[1], task.context + 1)


class SplitTest(unittest.TestCase):
    def test_no_test_example_is_in_the_training(self):
        """Every example of the shortest length, where the two parts could meet most easily."""
        for task in TASKS.values():
            length = task.train[0]
            train, test = (
                {tuple(row) for row in sample(task, length, 3000, generator(), testing).tolist()}
                for testing in (False, True)
            )  # fmt: skip
            self.assertFalse(train & test)
            self.assertGreater(len(test), 5)

    def test_about_one_input_in_eight_is_for_the_tests(self):
        for task in TASKS.values():
            for length in range(task.train[0] + 1, task.longer + 1):
                drawn = torch.randint(
                    task.letters, (20_000, task.inputs, length), generator=generator()
                )
                share = for_testing(drawn).float().mean().item()
                self.assertAlmostEqual(share, 1 / 8, delta=0.02)


class BatchTest(unittest.TestCase):
    def test_only_the_answer_has_targets(self):
        task = TASKS["copy"]
        row = torch.tensor([task.encode("abc>abc.")])
        ids, targets = targets_of(task, row)
        self.assertEqual(task.decode(ids[0].tolist()), "abc>abc")
        self.assertEqual(targets[0, :3].tolist(), [IGNORED] * 3)
        self.assertEqual(task.decode(targets[0, 3:].tolist()), "abc.")

    def test_a_batch_has_every_length_and_the_seed_decides_it(self):
        for task in TASKS.values():
            draw = batches(task, 64)
            (ids, targets), again, other = (draw(generator(seed)) for seed in (3, 3, 4))
            self.assertTrue(
                torch.equal(ids, again[0]) and torch.equal(targets, again[1])
            )
            self.assertFalse(torch.equal(ids, other[0]))
            self.assertEqual(len(ids), 64)
            answers = (targets != IGNORED).sum(dim=1).unique().tolist()
            shortest, longest = task.train
            more = 2 if task.name == "add" else 1
            self.assertEqual(answers, [n + more for n in range(shortest, longest + 1)])


if __name__ == "__main__":
    unittest.main()
