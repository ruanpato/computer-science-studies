"""Run a sampler on a model and set its draws beside the exact answer."""

import time
from dataclasses import dataclass

import numpy as np

from markov.compare import Comparison
from mcmc import diagnostics
from mcmc.models import Model
from mcmc.samplers import Run, gibbs, hamiltonian, metropolis, tuned

SAMPLERS = ("metropolis", "gibbs", "hmc")
TARGETS = {1: 0.44, 2: 0.35}  # shares of accepted proposals that the tuning aims at


@dataclass(frozen=True)
class Plan:
    """How to run a sampler. With a scale, the proposal has that size from the start and nothing is tuned."""

    sampler: str = "metropolis"
    chains: int = 4
    draws: int = 5000
    warmup: int = 1000
    scale: float | None = None
    seed: int = 2026


def sample(model: Model, plan: Plan) -> Run:
    if plan.sampler not in SAMPLERS:
        raise ValueError(
            f"there is no sampler {plan.sampler!r}; use {', '.join(SAMPLERS)}"
        )
    rng = np.random.default_rng(plan.seed)
    start = model.start(plan.chains, rng)
    if plan.sampler == "gibbs":
        if plan.scale is not None:
            raise ValueError("Gibbs sampling has no scale to set")
        return gibbs(model.updates(), start, plan.draws, rng, plan.warmup)

    def block(state: np.ndarray, draws: int, scale: float) -> Run:
        if plan.sampler == "metropolis":
            return metropolis(
                model.log_density, state, draws, scale, rng, units=model.widths
            )
        return hamiltonian(
            model.log_density,
            model.gradient,
            state,
            draws,
            scale,
            rng,
            units=model.widths,
        )

    if plan.scale is not None:
        # A target that cannot be missed keeps the scale as it is: the exponent of the tuning is always 0.
        whole = block(start, plan.warmup + plan.draws, plan.scale)
        return Run(
            whole.draws[:, plan.warmup :],
            whole.acceptance,
            whole.scale,
            whole.evaluations,
        )
    target = 0.8 if plan.sampler == "hmc" else TARGETS[len(model.coordinates)]
    first = 0.2 if plan.sampler == "hmc" else 1.0
    return tuned(block, start, plan.draws, plan.warmup, first, target)


def comparisons(model: Model, run: Run) -> list[Comparison]:
    """Mean, variance and both ends of the 95% interval of each quantity, with Monte Carlo standard errors.

    Each one is the average of some function of the draws: the value itself, its squared distance to the exact mean, and
    whether it is below an exact quantile. The standard error of an average takes the effective size of that function.
    """
    found = []
    values = model.natural(run.draws)
    for k, (name, exact) in enumerate(zip(model.quantities, model.exact, strict=True)):
        draws = values[..., k]
        functions = [
            (f"mean of {name}", exact.mean, draws),
            (f"variance of {name}", exact.sd**2, (draws - exact.mean) ** 2),
        ]
        for q in (0.025, 0.975):
            below = (draws <= exact.quantile(q)).astype(float)
            functions.append((f"{name} below its {100 * q:g}%", q, below))
        for label, expected, chosen in functions:
            error = diagnostics.standard_error(chosen) if chosen.std() else 0.0
            found.append(Comparison(label, expected, float(chosen.mean()), error))
    return found


@dataclass(frozen=True)
class Health:
    """The diagnostics of one quantity."""

    name: str
    effective: float
    rhat: float
    rank_rhat: float
    lag_one: float

    @property
    def good(self) -> bool:
        """The usual advice: every R-hat below 1.01 and at least 400 effective draws."""
        return max(self.rhat, self.rank_rhat) < 1.01 and self.effective >= 400


def health(model: Model, run: Run) -> list[Health]:
    values = model.natural(run.draws)
    return [
        Health(
            name,
            diagnostics.effective_size(values[..., k]),
            diagnostics.rhat(values[..., k]),
            diagnostics.rank_rhat(values[..., k]),
            float(diagnostics.autocorrelation(values[..., k], 1)[1]),
        )
        for k, name in enumerate(model.quantities)
    ]


@dataclass(frozen=True)
class Race:
    sampler: str
    run: Run
    effective: float  # of the quantity that did worst
    rhat: float
    seconds: float

    @property
    def per_thousand(self) -> float:
        """Effective draws for each 1,000 evaluations of a density, a gradient or a conditional, over all the chains."""
        return 1000 * self.effective / (self.run.evaluations * self.run.chains)


def race(model: Model, plan: Plan) -> list[Race]:
    """Every sampler that the model allows, with the same number of draws."""
    results = []
    for name in SAMPLERS:
        started = time.perf_counter()
        try:
            run = sample(
                model,
                Plan(name, plan.chains, plan.draws, plan.warmup, None, plan.seed),
            )
        except ValueError:
            if name != "gibbs":
                raise
            continue
        seconds = time.perf_counter() - started
        found = health(model, run)
        results.append(
            Race(
                name,
                run,
                min(one.effective for one in found),
                max(max(one.rhat, one.rank_rhat) for one in found),
                seconds,
            )
        )
    return results
