"""The attention maps: which positions an answer needs, how much a head takes from them, and the model without a head."""

import unittest

import torch
from support import small_model

from seqtasks.maps import (
    Head,
    accuracy_without_each,
    best_head,
    needed,
    shares,
    without,
)
from seqtasks.models import SMALL_SIZES, accuracy, build
from seqtasks.tasks import SMALL, TASKS


class NeededTest(unittest.TestCase):
    def test_the_symbols_at_the_positions_needed_decide_the_answer(self):
        for name, text in (("copy", "pato>pato."), ("reverse", "pato>otap.")):
            for row, places in needed(TASKS[name], 4):
                self.assertEqual([text[place] for place in places], [text[row + 1]])
        text = "738+845=3851."
        places = [[text[place] for place in some] for _, some in needed(TASKS["add"], 3)]  # fmt: skip
        self.assertEqual(places, [["8", "5"], ["3", "4"], ["7", "8"]])
        self.assertEqual([row for row, _ in needed(TASKS["add"], 3)], [7, 8, 9])


class CopyTest(unittest.TestCase):
    def test_the_map_of_the_copy_concentrates_on_the_letter_to_be_written(self):
        """A head that looked everywhere alike would give each letter less than 1 in 5 of what it takes."""
        task = SMALL["copy"]
        head, share = best_head(small_model("copy"), task, 5)
        self.assertGreater(share, 0.3)
        found = shares(small_model("copy"), task, 5)
        self.assertEqual(found.shape, (2, 4, 5))
        self.assertAlmostEqual(share, float(found.mean(axis=-1).max()), places=6)
        self.assertEqual(found[head.layer, head.head].mean(), found.mean(axis=-1).max())

    def test_every_letter_of_the_copy_has_a_head_that_looks_at_it(self):
        found = shares(small_model("copy"), SMALL["copy"], 5)
        self.assertGreater(float(found.max(axis=(0, 1)).min()), 0.3)

    def test_a_model_without_training_spreads_its_attention(self):
        task = SMALL["copy"]
        model = build(task, "learned", SMALL_SIZES["copy"])
        self.assertLess(best_head(model, task, 5)[1], 0.2)


class WithoutTest(unittest.TestCase):
    def test_a_head_that_is_off_changes_the_scores_and_leaves_the_model_as_it_was(self):
        model = small_model("copy")
        ids = torch.tensor([SMALL["copy"].encode("pato>")])
        before = model(ids)
        changed = without(model, Head(0, 1))
        self.assertFalse(torch.allclose(changed(ids), before))
        self.assertTrue(torch.equal(model(ids), before))

    def test_without_every_head_nothing_moves_between_positions(self):
        model = small_model("copy")
        for layer in range(2):
            for head in range(4):
                model = without(model, Head(layer, head))
        a, b = (torch.tensor([SMALL["copy"].encode(text)]) for text in ("pato>", "rosa>"))  # fmt: skip
        torch.testing.assert_close(model(a)[0, -1], model(b)[0, -1])

    def test_the_copy_is_lost_without_the_first_layer_and_each_head_has_a_number(self):
        """One head may be replaced by the others of its layer, and all of them may not."""
        task = SMALL["copy"]
        model = small_model("copy")
        found = accuracy_without_each(model, task, 5)
        self.assertEqual(len(found), 8)
        self.assertTrue(all(0 <= value <= 1 for value in found.values()))
        for head in range(4):
            model = without(model, Head(0, head))
        self.assertLess(accuracy(model, task, range(5, 6))[0], 0.2)


if __name__ == "__main__":
    unittest.main()
