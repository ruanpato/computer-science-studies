"""Three samplers: random-walk Metropolis-Hastings, Gibbs and Hamiltonian Monte Carlo.

All of them draw from a distribution whose density is known only up to a constant, by running a Markov chain that has
it as its stationary distribution. Several chains run side by side: a state is an array with one row per chain, and a
log density takes all the rows and gives one number for each.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

import numpy as np

LogDensity = Callable[[np.ndarray], np.ndarray]
Gradient = Callable[[np.ndarray], np.ndarray]
Update = Callable[[np.ndarray, np.random.Generator], None]


@dataclass(frozen=True)
class Run:
    """draws[chain, step, parameter], without the warm-up."""

    draws: np.ndarray
    acceptance: float  # the share of proposals that were accepted; 1 for Gibbs
    scale: float  # the size of the proposal, or of the step of HMC; 0 for Gibbs
    evaluations: int  # evaluations of the density and of its gradient, per chain, warm-up included

    @property
    def chains(self) -> int:
        return self.draws.shape[0]


def as_states(start: np.ndarray) -> np.ndarray:
    state = np.array(start, dtype=float)
    if state.ndim != 2:
        raise ValueError(
            "the start must have one row per chain and one column each parameter"
        )
    return state


def metropolis(
    log_density: LogDensity,
    start: np.ndarray,
    draws: int,
    scale: float,
    rng: np.random.Generator,
    units: np.ndarray | float = 1.0,
    multiplicative: bool = False,
    correct: bool = True,
) -> Run:
    """Metropolis-Hastings with a normal random walk of the given scale, in the given unit for each coordinate.

    Propose y near x, and accept it with probability min(1, p(y) q(y, x) / (p(x) q(x, y))), where q(x, y) is the
    density of proposing y from x. Otherwise stay, and count x once more. Only the ratio of the densities matters,
    so their constant is never needed.

    A normal step is as likely from x to y as back, and q cancels. With multiplicative=True the steps are normal in
    ln x, for positive parameters. Then q(y, x) / q(x, y) = y / x, the Hastings correction, which correct=False omits
    to show what goes wrong.
    """
    if scale <= 0:
        raise ValueError(f"the scale must be above 0, not {scale:g}")
    state = as_states(start)
    chains, size = state.shape
    level = log_density(state)
    if not np.isfinite(level).all():
        raise ValueError("a chain starts where the density is zero")
    kept = np.empty((chains, draws, size))
    accepted = 0
    for step in range(draws):
        jump = scale * units * rng.standard_normal((chains, size))
        proposal = state * np.exp(jump) if multiplicative else state + jump
        proposed = log_density(proposal)
        ratio = proposed - level
        if multiplicative and correct:
            ratio = ratio + jump.sum(axis=1)
        accept = np.log1p(-rng.random(chains)) < ratio
        state[accept] = proposal[accept]
        level[accept] = proposed[accept]
        accepted += int(accept.sum())
        kept[:, step] = state
    return Run(kept, accepted / (chains * draws), scale, draws + 1)


def gibbs(
    updates: Sequence[Update],
    start: np.ndarray,
    draws: int,
    rng: np.random.Generator,
    warmup: int = 0,
) -> Run:
    """Gibbs sampling: one update after the other, each one drawing some coordinates given all the others.

    An update receives the states, one row per chain, and writes new values in its own columns. It must draw them from
    their conditional distribution given the rest of the row. Nothing is ever rejected. Any model with conditionals
    that one knows how to draw from fits here, discrete ones included; see `categorical`.
    """
    state = as_states(start)
    kept = np.empty((state.shape[0], draws, state.shape[1]))
    for step in range(-warmup, draws):
        for update in updates:
            update(state, rng)
        if step >= 0:
            kept[:, step] = state
    return Run(kept, 1.0, 0.0, (draws + warmup) * len(updates))


def categorical(log_weights: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """One value per row, with probability proportional to the exponential of its column.

    It is what a Gibbs update of a discrete variable needs: put each value of the variable in the joint
    probability, with everything else fixed, and draw from the results. The constant cancels, and so does every factor
    that does not mention the variable.
    """
    top = log_weights.max(axis=1, keepdims=True)
    ends = np.exp(log_weights - top).cumsum(axis=1)
    draws = rng.random(len(ends))[:, None] * ends[:, -1:]
    return (ends <= draws).sum(axis=1)


def table_updates(joint: np.ndarray) -> list[Update]:
    """The Gibbs updates of a small joint probability table, one axis per variable: for checks on discrete models."""
    with np.errstate(divide="ignore"):
        log_joint = np.log(joint)

    def update_of(axis: int) -> Update:
        moved = np.moveaxis(log_joint, axis, -1)

        def update(state: np.ndarray, rng: np.random.Generator) -> None:
            others = np.delete(state, axis, axis=1).astype(int)
            state[:, axis] = categorical(moved[tuple(others.T)], rng)

        return update

    return [update_of(axis) for axis in range(joint.ndim)]


def hamiltonian(
    log_density: LogDensity,
    gradient: Gradient,
    start: np.ndarray,
    draws: int,
    scale: float,
    rng: np.random.Generator,
    leaps: int = 10,
    units: np.ndarray | float = 1.0,
) -> Run:
    """Hamiltonian Monte Carlo: give the state a random push and let it slide over the density.

    The state is a place x and the push is a momentum m, normal with variance 1. The energy is -ln p(x) + m^2 / 2, and the
    leapfrog follows the motion that keeps it: half a step of momentum, a step of place, half a step of momentum. It
    gains or loses a little energy, and accepting with probability min(1, e^(energy lost)) corrects that exactly. The
    size of the steps varies by a tenth either way, so that no trajectory closes on itself every time. The motion
    happens in the given units: a place is x / units, and the slope there is units times the gradient.
    """
    if scale <= 0:
        raise ValueError(f"the scale must be above 0, not {scale:g}")
    if leaps < 1:
        raise ValueError(f"a trajectory needs at least 1 leap, not {leaps}")
    state = as_states(start)
    chains, size = state.shape
    level = log_density(state)
    if not np.isfinite(level).all():
        raise ValueError("a chain starts where the density is zero")
    slope = units * gradient(state)
    kept = np.empty((chains, draws, size))
    accepted = 0
    for step in range(draws):
        push = rng.standard_normal((chains, size))
        size_now = scale * (0.9 + 0.2 * rng.random((chains, 1)))
        place, force = state.copy(), slope
        with np.errstate(over="ignore", invalid="ignore"):
            momentum = push + size_now / 2 * force
            for leap in range(leaps):
                place = place + size_now * units * momentum
                force = units * gradient(place)
                momentum = momentum + size_now * force * (
                    0.5 if leap == leaps - 1 else 1
                )
            proposed = log_density(place)
            ratio = (
                proposed
                - level
                + ((push**2).sum(axis=1) - (momentum**2).sum(axis=1)) / 2
            )
        accept = np.log1p(-rng.random(chains)) < np.nan_to_num(ratio, nan=-np.inf)
        state[accept] = place[accept]
        level[accept] = proposed[accept]
        slope = np.where(accept[:, None], force, slope)
        accepted += int(accept.sum())
        kept[:, step] = state
    return Run(kept, accepted / (chains * draws), scale, 1 + draws * (leaps + 1))


def tuned(
    sample: Callable[[np.ndarray, int, float], Run],
    start: np.ndarray,
    draws: int,
    warmup: int,
    scale: float,
    target: float,
) -> Run:
    """Find the scale during the warm-up, and then fix it and draw.

    The warm-up runs in blocks. After each one the scale grows when more proposals than the target were accepted,
    and shrinks when fewer were, by less and less. The chain adapts to its own past meanwhile, so it is not a Markov
    chain, and its draws are thrown away. `sample` runs a block from some states with a scale.
    """
    blocks = max(1, warmup // 50)
    state, spent = np.array(start, dtype=float), 0
    for block in range(blocks if warmup else 0):
        size = warmup // blocks + (block < warmup % blocks)
        run = sample(state, size, scale)
        state, spent = run.draws[:, -1].copy(), spent + run.evaluations
        scale *= float(np.exp(3 * (run.acceptance - target) / np.sqrt(1 + block / 2)))
    run = sample(state, draws, scale)
    return replace(run, evaluations=run.evaluations + spent)
