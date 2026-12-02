"""The model: what it accepts, what it refuses, and what it samples."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from hmm.model import Model, load_model, model_names


class Tables(unittest.TestCase):
    def test_the_three_models_of_the_work_load(self) -> None:
        self.assertEqual(model_names(), ["coffee", "dice", "weather"])
        for name in model_names():
            model = load_model(name)
            self.assertTrue(model.about)
            np.testing.assert_allclose(model.transition.sum(axis=1), 1)

    def test_wrong_tables_are_refused_with_the_reason(self) -> None:
        good = {
            "states": ("a", "b"),
            "symbols": ("x", "y"),
            "initial": [0.5, 0.5],
            "transition": [[0.5, 0.5], [0.1, 0.9]],
            "emission": [[0.5, 0.5], [1.0, 0.0]],
        }
        Model(**good)
        cases = [
            ({"initial": [0.5, 0.4]}, "initial do not add up to 1"),
            ({"initial": [1.5, -0.5]}, "not a probability"),
            ({"transition": [[0.5, 0.5]]}, "transition has shape"),
            ({"emission": [[0.5, 0.5], [float("nan"), 1.0]]}, "not a probability"),
            ({"emission": [[0.5, 0.5], ["one", 0]]}, "not a table of numbers"),
            ({"emission": [[0.5, 0.5], [1.0]]}, "not a table of numbers"),
            ({"states": ("a", "a")}, "state name is repeated"),
            ({"symbols": ()}, "at least one state and one symbol"),
        ]
        for change, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                Model(**{**good, **change})

    def test_an_unknown_symbol_is_refused_with_the_known_ones(self) -> None:
        with self.assertRaisesRegex(ValueError, "'meow'; it has nap, box, splash"):
            load_model("weather").encode(["nap", "meow"])
        with self.assertRaisesRegex(ValueError, "empty"):
            load_model("weather").encode([])

    def test_a_model_is_read_from_a_json_file(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "coin.json")
            fields = {"states": ["coin"], "symbols": ["heads", "tails"]}
            path.write_text(json.dumps(fields), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "needs the fields"):
                load_model(str(path))
            fields |= {"initial": [1], "transition": [[1]], "emission": [[0.5, 0.5]]}
            path.write_text(json.dumps(fields), encoding="utf-8")
            self.assertEqual(load_model(str(path)).symbols, ("heads", "tails"))
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not valid JSON"):
                load_model(str(path))
        with self.assertRaisesRegex(ValueError, "there is no model 'snow'"):
            load_model("snow")


class Samples(unittest.TestCase):
    def test_the_same_seed_gives_the_same_sequence(self) -> None:
        model = load_model("dice")
        first = model.sample(50, np.random.default_rng(1))
        second = model.sample(50, np.random.default_rng(1))
        np.testing.assert_array_equal(first, second)

    def test_the_frequencies_of_a_long_sample_follow_the_tables(self) -> None:
        """In 20,000 rolls each transition and each emission is within 0.02 of its probability."""
        model = load_model("dice")
        states, rolls = model.sample(20_000, np.random.default_rng(3))
        moves, emissions = np.zeros((2, 2)), np.zeros((2, 6))
        np.add.at(moves, (states[:-1], states[1:]), 1)
        np.add.at(emissions, (states, rolls), 1)
        moves /= moves.sum(axis=1, keepdims=True)
        emissions /= emissions.sum(axis=1, keepdims=True)
        np.testing.assert_allclose(moves, model.transition, atol=0.02)
        np.testing.assert_allclose(emissions, model.emission, atol=0.02)


if __name__ == "__main__":
    unittest.main()
