"""The summaries of PyMC, saved by reference/run_pymc.py, beside the ones of the samplers of this work.

PyMC is not needed to read them. They were computed once, and the file says with which versions and settings.
"""

import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np

from markov.compare import LIMIT
from mcmc import diagnostics
from mcmc.models import load_model
from mcmc.report import Plan, sample

SAVED = Path(__file__).resolve().parents[1] / "reference" / "pymc.json"


def load_reference() -> dict:
    return json.loads(SAVED.read_text(encoding="utf-8"))


class Estimate(NamedTuple):
    value: float
    error: float


def estimates(draws: np.ndarray, exact_low: float, exact_high: float) -> dict:
    """Mean, standard deviation and both ends of the 95% interval, with their Monte Carlo standard errors.

    The error of a standard deviation is the one of the variance over twice the deviation. The error of a quantile is the
    one of the share of draws below it, over the density there, which is the slope of that share between two
    neighbouring quantiles.
    """
    mean, sd = float(draws.mean()), float(draws.std(ddof=1))
    squares = diagnostics.standard_error((draws - mean) ** 2)
    found = {
        "mean": Estimate(mean, diagnostics.standard_error(draws)),
        "sd": Estimate(sd, squares / (2 * sd)),
    }
    for name, q, place in (("low", 0.025, exact_low), ("high", 0.975, exact_high)):
        near = np.quantile(draws, (q - 0.01, q + 0.01))
        share = diagnostics.standard_error((draws <= place).astype(float))
        error = share * float(near[1] - near[0]) / 0.02
        found[name] = Estimate(float(np.quantile(draws, q)), error)
    return found


class Line(NamedTuple):
    """One number, three times: exact, from this work and from PyMC."""

    model: str
    quantity: str
    statistic: str
    exact: float
    ours: Estimate
    theirs: Estimate

    @property
    def distance(self) -> float:
        """How far apart the two samplers are, in standard errors of their difference."""
        error = math.hypot(self.ours.error, self.theirs.error)
        return abs(self.ours.value - self.theirs.value) / error

    @property
    def agrees(self) -> bool:
        return self.distance <= LIMIT


def against_pymc(reference: dict, seed: int = 2026) -> list[Line]:
    """Metropolis on every model that PyMC fitted, with 20,000 draws in each of four chains."""
    lines = []
    for name, quantities in reference["models"].items():
        model = load_model(name)
        run = sample(model, Plan(draws=20_000, seed=seed))
        values = model.natural(run.draws)
        for k, (quantity, theirs) in enumerate(quantities.items()):
            exact = model.exact[k]
            low, high = exact.interval()
            ours = estimates(values[..., k], low, high)
            answers = {"mean": exact.mean, "sd": exact.sd, "low": low, "high": high}
            errors = {
                "mean": theirs["standard_error"],
                "sd": theirs["error_of_sd"],
                "low": theirs["error_of_low"],
                "high": theirs["error_of_high"],
            }
            lines += [
                Line(
                    name,
                    quantity,
                    statistic,
                    answer,
                    ours[statistic],
                    Estimate(theirs[statistic], errors[statistic]),
                )
                for statistic, answer in answers.items()
            ]
    return lines
