"""What happens to a rule that looks at the data again and again, and stops when it likes what it sees.

The same people see each variant in groups of `step`. After each group the rule looks at the counts, and either declares a
winner, and stops, or goes on. Three rules:

- the z test: |z| above the critical value of one look;
- the posterior: P(B > A) at least `sure`, or at most 1 - sure;
- the loss: the expected loss of the better variant is at most `care`.

Each one is measured in two worlds: one where the two rates are equal, and one where the rates are drawn from a Beta before
each run, which may be the prior of the analysis or another one.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from abtest.counts import UNIFORM
from abtest.tables import Table, table
from abtest.ztest import critical, z_scores
from beta_binomial.beta import Beta, predictive
from beta_binomial.special import binomial_pmf
from markov.compare import Comparison


@dataclass(frozen=True)
class Plan:
    """Twenty looks, one after every 50 people in each variant, unless somebody asks for others."""

    step: int = 50
    looks: int = 20
    alpha: float = 0.05
    sure: float = 0.975
    care: float = 0.005
    prior: Beta = UNIFORM

    def __post_init__(self) -> None:
        if self.step < 1 or self.looks < 1:
            raise ValueError(
                "the plan needs 1 or more people per group, and 1 or more looks"
            )
        if not 0.5 < self.sure < 1:
            raise ValueError(
                f"the posterior has to be between 0.5 and 1 sure, not {self.sure:g}"
            )
        if not 0 < self.care < 1:
            raise ValueError(f"the loss has to be between 0 and 1, not {self.care:g}")
        critical(self.alpha)

    @property
    def people(self) -> int:
        """How many see each variant when nobody stops."""
        return self.step * self.looks

    def sizes(self) -> list[int]:
        return [self.step * k for k in range(1, self.looks + 1)]


Rule = Callable[[Table, Plan], np.ndarray]


def by_z(one: Table, plan: Plan) -> np.ndarray:
    x = np.arange(len(one.better))
    z = z_scores(x[:, None], one.shown, x[None, :], one.shown)
    return np.abs(z) > critical(plan.alpha)


def by_posterior(one: Table, plan: Plan) -> np.ndarray:
    return np.maximum(one.better, 1 - one.better) >= plan.sure


def by_loss(one: Table, plan: Plan) -> np.ndarray:
    return np.minimum(one.loss_a, one.loss_b) <= plan.care


RULES: dict[str, Rule] = {
    "z test": by_z,
    "posterior": by_posterior,
    "loss": by_loss,
}


def label(name: str, plan: Plan) -> str:
    return {
        "z test": f"z test, p < {plan.alpha:g}",
        "posterior": f"posterior, {plan.sure:g} sure",
        "loss": f"expected loss <= {plan.care:g}",
    }[name]


def tables(plan: Plan, top: int | None = None) -> list[Table]:
    return [table(plan.prior, size, top) for size in plan.sizes()]


def far_enough(people: int, rate: float) -> int:
    """A count that B(people, rate) passes with a probability below 1e-12 (Chernoff), so that the tables can end there."""
    top = math.ceil(people * rate)
    while top < people:
        share = top / people
        distance = share * math.log(share / rate) if share > 0 else 0.0
        distance += (1 - share) * math.log((1 - share) / (1 - rate))
        if people * distance > 28:
            break
        top += 1
    return top


def exact_equal(
    plan: Plan, rate: float, rules: tuple[str, ...] = tuple(RULES)
) -> dict[str, np.ndarray]:
    """The share of the runs that declared a winner up to each look, when both rates are `rate`, without draws.

    The probability of every pair of counts that is still running is kept in a table. A new group spreads it along the rows
    and along the columns by a binomial, and what falls where the rule stops is taken out.
    """
    if not 0 < rate < 1:
        raise ValueError(f"the rate must be between 0 and 1, not {rate:g}")
    top = far_enough(plan.people, rate)
    chance = np.array([binomial_pmf(plan.step, k, rate) for k in range(plan.step + 1)])
    move = np.zeros((top + 1, top + 1))
    for k, p in enumerate(chance):
        if k <= top:
            move += np.diag(np.full(top + 1 - k, p), k)
    going = {name: np.zeros((top + 1, top + 1)) for name in rules}
    for mass in going.values():
        mass[0, 0] = 1.0
    stopped = {name: [] for name in rules}
    for size in plan.sizes():
        seen = table(plan.prior, size, top)
        edge = len(seen.better)
        for name in rules:
            mass = move.T @ going[name] @ move
            mass[:edge, :edge][RULES[name](seen, plan)] = 0.0
            going[name] = mass
            stopped[name].append(1 - mass.sum())
    return {name: np.array(values) for name, values in stopped.items()}


@dataclass(frozen=True)
class Runs:
    """What a rule did in each run: the look where it stopped, counted from 1, or 0 when it never did; whether it chose B;
    the probability that its choice is the better one, and the expected loss of the choice, as the posterior had them at
    that moment; whether the choice was right, and what it really lost."""

    looks: int
    stopped: np.ndarray
    chose_b: np.ndarray
    claimed: np.ndarray
    promised: np.ndarray
    right: np.ndarray
    lost: np.ndarray

    @property
    def declared(self) -> np.ndarray:
        return self.stopped > 0

    def by_look(self) -> np.ndarray:
        """The share of the runs that had stopped up to each look."""
        counts = np.bincount(self.stopped, minlength=self.looks + 1)[1:]
        return counts.cumsum() / len(self.stopped)

    def calibration(self, name: str) -> Comparison:
        """What was claimed at the stop, on average, beside the share of the choices that were right. The error is that of the
        average of right minus claimed."""
        right, claimed = self.right[self.declared], self.claimed[self.declared]
        return paired(name, claimed, right.astype(float))

    def promise(self, name: str) -> Comparison:
        """The same for the loss: what was promised beside what was lost."""
        return paired(name, self.promised[self.declared], self.lost[self.declared])


def paired(name: str, said: np.ndarray, happened: np.ndarray) -> Comparison:
    if len(said) < 2:
        raise ValueError("fewer than two runs declared a winner; use more runs")
    error = float(np.std(happened - said, ddof=1) / math.sqrt(len(said)))
    return Comparison(name, float(said.mean()), float(happened.mean()), error)


def simulate(
    plan: Plan, rates: np.ndarray, rng: np.random.Generator, seen: list[Table]
) -> dict[str, Runs]:
    """Every rule on the same runs. `rates` has two rows, A and B, with one pair of rates for each run."""
    runs = rates.shape[1]
    groups = rng.binomial(plan.step, rates[..., None], (2, runs, plan.looks))
    a, b = groups.cumsum(axis=2)
    if max(a.max(), b.max()) >= len(seen[-1].better):
        raise ValueError("the tables end before the counts do")
    result = {}
    for name, rule in RULES.items():
        stopped = np.zeros(runs, dtype=int)
        claimed, promised = np.zeros(runs), np.zeros(runs)
        chose_b = np.zeros(runs, dtype=bool)
        for k, one in enumerate(seen):
            x, y = a[:, k], b[:, k]
            now = (stopped == 0) & rule(one, plan)[x, y]
            better = one.better[x, y][now]
            chose_b[now] = better > 0.5
            claimed[now] = np.maximum(better, 1 - better)
            promised[now] = np.minimum(one.loss_a[x, y], one.loss_b[x, y])[now]
            stopped[now] = k + 1
        gain = rates[1] - rates[0]
        chosen = np.where(chose_b, gain, -gain)
        result[name] = Runs(
            plan.looks,
            stopped,
            chose_b,
            claimed,
            promised,
            chosen > 0,
            np.maximum(-chosen, 0.0),
        )
    return result


def equal_rates(rate: float, runs: int) -> np.ndarray:
    return np.full((2, runs), rate)


def drawn_rates(world: Beta, runs: int, rng: np.random.Generator) -> np.ndarray:
    return rng.beta(world.a, world.b, (2, runs))


def exact_drawn(plan: Plan, name: str) -> tuple[float, float]:
    """In the world where the rates are drawn from the prior of the analysis, without draws: the share of the runs that
    declare a winner, and the share of those where it is the better one.

    Nobody knows the rates, so the next group follows the posterior predictive, a Beta-Binomial that depends on the counts so
    far. A run that stops at a pair of counts is right with the probability that the posterior gives there, since in this
    world the posterior is the true distribution of the rates given the counts.
    """
    n = plan.people
    mass = np.zeros((n + 1, n + 1))
    mass[0, 0] = 1.0
    declared = right = 0.0
    for size in plan.sizes():
        before = size - plan.step
        move = np.zeros((n + 1, n + 1))
        for x in range(before + 1):
            now = Beta(plan.prior.a + x, plan.prior.b + before - x)
            move[x, x : x + plan.step + 1] = predictive(now, plan.step)
        mass = move.T @ mass @ move
        seen = table(plan.prior, size)
        corner = mass[: size + 1, : size + 1]
        stops = RULES[name](seen, plan)
        declared += corner[stops].sum()
        right += (corner * np.maximum(seen.better, 1 - seen.better))[stops].sum()
        corner[stops] = 0.0
    return float(declared), float(right / declared)
