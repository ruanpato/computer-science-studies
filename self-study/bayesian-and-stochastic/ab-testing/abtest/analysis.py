"""Everything that is said about two variants, from their counts and a prior."""

from dataclasses import dataclass

import numpy as np

from abtest import posterior, ztest
from abtest.counts import Counts
from abtest.looks import Plan
from beta_binomial.beta import Beta

LEVEL = 0.95


@dataclass(frozen=True)
class Analysis:
    """`better` is P(B > A), and the losses are those of keeping A and of keeping B."""

    counts: tuple[Counts, Counts]
    plan: Plan
    posteriors: tuple[Beta, Beta]
    better: float
    losses: tuple[float, float]
    test: ztest.ZTest

    def verdicts(self) -> dict[str, str]:
        """What each rule of abtest.looks says after one look at these counts: A, B, or nobody."""
        loss_a, loss_b = self.losses
        winner = "B" if self.better > 0.5 else "A"
        sure = max(self.better, 1 - self.better) >= self.plan.sure
        rejects = abs(self.test.z) > ztest.critical(self.plan.alpha)
        cheap = min(loss_a, loss_b) <= self.plan.care
        return {
            "z test": ("B" if self.test.z > 0 else "A") if rejects else "nobody",
            "posterior": winner if sure else "nobody",
            "loss": ("A" if loss_a < loss_b else "B") if cheap else "nobody",
        }

    def difference(self) -> posterior.Difference:
        return posterior.Difference(*self.posteriors)

    def credible(self) -> tuple[float, float]:
        return self.difference().interval(LEVEL)

    def confidence(self) -> tuple[float, float]:
        return ztest.difference_interval(*self.counts, LEVEL)

    def by_draws(self, draws: int, seed: int) -> posterior.Estimate:
        rng = np.random.default_rng(seed)
        return posterior.by_draws(*self.posteriors, draws, rng)


def analyse(A: Counts, B: Counts, plan: Plan | None = None) -> Analysis:
    plan = plan or Plan()
    posteriors = A.posterior(plan.prior), B.posterior(plan.prior)
    return Analysis(
        (A, B),
        plan,
        posteriors,
        posterior.by_quadrature(*posteriors),
        posterior.expected_losses(*posteriors),
        ztest.z_test(A, B),
    )
