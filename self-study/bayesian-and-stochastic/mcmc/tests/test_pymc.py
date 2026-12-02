"""The comparison with PyMC on the same models, and with ArviZ on the same draws.

Neither library is in the image. reference/run_pymc.py ran once and saved their numbers in reference/pymc.json, and its
first lines say how to run it again.
"""

import math
import unittest

from mcmc.models import load_model
from mcmc.reference import LIMIT, against_pymc, load_reference
from mcmc.report import Plan, health, sample

REFERENCE = load_reference()


class Posteriors(unittest.TestCase):
    def test_both_give_the_same_posteriors(self) -> None:
        """Mean, standard deviation and both ends of the 95% interval of the seven quantities of four models: Metropolis
        of this work and NUTS of PyMC are within 4.5 standard errors of their difference."""
        lines = against_pymc(REFERENCE)
        self.assertEqual(len(lines), 28)
        for one in lines:
            self.assertTrue(one.agrees, f"{one.distance:.2f}: {one}")

    def test_pymc_agrees_with_the_exact_answers(self) -> None:
        """The models written in PyMC are the same ones: its means and intervals are near the closed forms and the
        quadrature too, within 4.5 of its own errors."""
        for name, quantities in REFERENCE["models"].items():
            for exact, theirs in zip(
                load_model(name).exact, quantities.values(), strict=True
            ):
                low, high = exact.interval()
                for value, answer, error in (
                    (theirs["mean"], exact.mean, theirs["standard_error"]),
                    (theirs["sd"], exact.sd, theirs["error_of_sd"]),
                    (theirs["low"], low, theirs["error_of_low"]),
                    (theirs["high"], high, theirs["error_of_high"]),
                ):
                    self.assertLess(abs(value - answer), LIMIT * error, name)
                self.assertLess(theirs["rank_rhat"], 1.01)


class Diagnostics(unittest.TestCase):
    def test_arviz_says_the_same_about_the_same_draws(self) -> None:
        """Seven runs of this work, the one with chains that never meet included. Both R-hats agree to nine digits, and the
        effective sizes to 0.2%, because ArviZ ends the sum of the autocorrelations a little differently."""
        for saved in REFERENCE["diagnostics"]:
            model = load_model(saved["model"])
            run = sample(model, Plan(saved["sampler"], scale=saved["scale"]))
            found = {one.name: one for one in health(model, run)}[saved["quantity"]]
            for ours, theirs, tolerance in (
                (found.rhat, saved["rhat"], 1e-9),
                (found.rank_rhat, saved["rank_rhat"], 1e-9),
                (found.effective, saved["effective"], 0.002),
            ):
                self.assertTrue(math.isclose(ours, theirs, rel_tol=tolerance), saved)


if __name__ == "__main__":
    unittest.main()
