"""The pictures of the towers show the state, and a held block is over the right place."""

import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from helpers import WORLDS, run, world

from strips.ground import ground
from strips.model import Fact
from strips.search import solve
from strips.validate import validate
from strips.view import film, has_towers, moving, strip, towers


class Pictures(unittest.TestCase):
    def setUp(self):
        self.problem = world("blocks/sussman")
        steps = solve(ground(self.problem)).steps
        plan = [Fact(step.schema.name, step.arguments) for step in steps]
        self.states = validate(self.problem, plan).states

    def test_the_towers_of_a_state_stand_on_their_lowest_blocks(self):
        self.assertEqual(towers(self.states[0]), {"a": ["a", "c"], "b": ["b"]})
        self.assertEqual(towers(self.states[-1]), {"c": ["c", "b", "a"]})

    def test_every_block_of_every_state_is_in_its_picture_once(self):
        for picture in film(self.problem, self.states):
            for name in self.problem.objects:
                self.assertEqual(sum(line.count(name) for line in picture), 1)
            self.assertEqual(len(set(map(len, picture))), 1)

    def test_a_held_block_is_over_the_place_that_it_left_and_then_over_its_new_one(self):
        self.assertEqual(film(self.problem, self.states)[1][0].rstrip(), "<c>")
        frames = moving(self.problem, self.states)
        self.assertEqual(
            len(frames), 7 + 3
        )  # Seven states, and one more before each of three drops.
        hand = [lines[0].rstrip() for step, lines in frames if step == 2]
        self.assertEqual(hand, ["        <c>", ""])

    def test_pictures_go_to_the_next_row_when_the_page_is_full(self):
        pictures = film(self.problem, self.states)
        captions = [str(i) for i in range(len(pictures))]
        for width in (20, 60, 120):
            text = strip(pictures, captions, width)
            self.assertLessEqual(max(map(len, text.splitlines())), width)
            self.assertEqual(text.count("-----------"), len(pictures))

    def test_a_block_that_never_leaves_the_hand_is_drawn_without_a_tower(self):
        state = frozenset({Fact("holding", ("a",))})
        problem = replace(self.problem, objects=("a",), start=tuple(state), goal=tuple(state))
        self.assertEqual(film(problem, [state]), [["<a>", "---"]])
        self.assertEqual(moving(problem, [state]), [(0, ["<a>", "---"])])

    def test_every_command_that_draws_takes_a_start_without_a_tower(self):
        with tempfile.TemporaryDirectory() as folder:
            shutil.copy(WORLDS / "blocks" / "blocks.domain", folder)
            path = Path(folder) / "hand.problem"
            for goal in ("on-table(a)", "holding(a)"):
                path.write_text(
                    f"problem hand\ndomain blocks\nobjects a\nstart holding(a)\ngoal {goal}\n",
                    encoding="utf-8",
                )
                for command in ("show", "plan --draw", "animate"):
                    with self.subTest(f"{command}, {goal}"):
                        result = run(f"{command} {path}")
                        self.assertEqual((result.returncode, result.stderr), (0, ""))
                        self.assertIn("<a>", result.stdout)

    def test_only_worlds_with_towers_are_drawn(self):
        self.assertTrue(has_towers(self.problem.domain))
        self.assertFalse(has_towers(world("sofa/film-night").domain))


if __name__ == "__main__":
    unittest.main()
