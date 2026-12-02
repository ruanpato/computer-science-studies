"""What the draws say about themselves: autocorrelation, effective sample size, R-hat and the Monte Carlo error.

The functions take draws[chain, step] of one quantity. They never see the distribution, only the chains, so they can
show that something is wrong and never prove that everything is right.
"""

import math
from statistics import NormalDist

import numpy as np


def checked(draws: np.ndarray) -> np.ndarray:
    values = np.asarray(draws, dtype=float)
    if values.ndim != 2 or values.shape[1] < 4:
        raise ValueError("the diagnostics need one row per chain and at least 4 draws")
    return values


def autocovariance(draws: np.ndarray) -> np.ndarray:
    """The autocovariance of each chain at every lag, divided by the number of draws and not by the number of pairs.

    Multiplying the series by itself at every shift costs n^2; the Fourier transform does it in n log n. Zeros
    after the end keep the last draws from meeting the first ones.
    """
    values = checked(draws)
    n = values.shape[1]
    centred = values - values.mean(axis=1, keepdims=True)
    size = 2 ** math.ceil(math.log2(2 * n))
    spectrum = np.fft.rfft(centred, size)
    return np.fft.irfft(np.abs(spectrum) ** 2, size)[:, :n] / n


def autocorrelation(draws: np.ndarray, lags: int) -> np.ndarray:
    """The average over the chains of the autocorrelation at lags 0, 1, ..., `lags`."""
    covariance = autocovariance(draws)[:, : lags + 1]
    with np.errstate(invalid="ignore"):
        return (covariance / covariance[:, :1]).mean(axis=0)


def split(draws: np.ndarray) -> np.ndarray:
    """Each chain cut in two halves, so that a chain that drifts disagrees with itself. An odd draw is dropped from
    the middle."""
    values = checked(draws)
    half = values.shape[1] // 2
    return np.concatenate([values[:, :half], values[:, -half:]])


def between_and_within(chains: np.ndarray) -> tuple[float, float]:
    """(B / n, W): the variance of the means of the chains, and the average of the variances inside them."""
    return (
        float(chains.mean(axis=1).var(ddof=1)),
        float(chains.var(axis=1, ddof=1).mean()),
    )


def rhat(draws: np.ndarray) -> float:
    """R-hat with split chains: sqrt(((n - 1) / n W + B / n) / W).

    W is the variance inside the chains. The numerator also counts how far apart the chains are. When every chain
    saw the whole distribution both agree, and R-hat is close to 1.
    """
    halves = split(draws)
    n = halves.shape[1]
    between, within = between_and_within(halves)
    if within == 0:
        return 1.0 if between == 0 else math.inf
    return math.sqrt(((n - 1) / n * within + between) / within)


def rank_normal(draws: np.ndarray) -> np.ndarray:
    """Each draw replaced by the normal quantile of its rank among all the draws of all the chains; ties share theirs.

    The result has the same order and no heavy tails, so one extreme draw cannot hide what the rest says.
    """
    values = checked(draws)
    _, place, count = np.unique(values, return_inverse=True, return_counts=True)
    last = count.cumsum()
    ranks = last - (count - 1) / 2
    quantile = NormalDist().inv_cdf
    scores = [
        quantile((rank - 3 / 8) / (values.size + 1 / 4)) for rank in ranks.tolist()
    ]
    return np.array(scores)[place].reshape(values.shape)


def rank_rhat(draws: np.ndarray) -> float:
    """The larger R-hat of two: of the ranks, for chains in different places, and of the ranks of the distances to
    the median, for chains with different spreads."""
    values = checked(draws)
    folded = np.abs(values - np.median(values))
    return max(rhat(rank_normal(values)), rhat(rank_normal(folded)))


def effective_size(draws: np.ndarray) -> float:
    """How many independent draws would know the mean as well as these.

    The variance of the average of correlated draws is multiplied by t = 1 + 2 (rho_1 + rho_2 + ...), and the
    effective size is the number of draws over t. Far lags are noise, and adding them all would add only noise. In a
    reversible chain the sums of two consecutive rho are positive and shrink, so the sum stops at the first pair
    that is not positive and no pair may be larger than the one before. With several chains, rho also counts how far
    apart they are, so chains that disagree have a small effective size.
    """
    chains = split(draws)
    count, n = chains.shape
    between, within = between_and_within(chains)
    total = (n - 1) / n * within + between
    if total == 0:
        return float(draws.size)
    covariance = autocovariance(chains).mean(axis=0) * n / (n - 1)
    rho = 1 - (within - covariance) / total
    rho[0] = 1.0
    pairs = rho[: n // 2 * 2].reshape(-1, 2).sum(axis=1)
    negative = np.flatnonzero(pairs <= 0)
    if len(negative):
        pairs = pairs[: negative[0]]
    pairs = np.minimum.accumulate(pairs)
    time = 2 * pairs.sum() - 1
    # Chains that alternate can have more effective draws than draws, but not without limit.
    time = max(time, 1 / math.log10(count * n))
    return count * n / time


def standard_error(draws: np.ndarray) -> float:
    """The Monte Carlo standard error of the average of the draws: sd / sqrt(effective size)."""
    return float(np.std(draws, ddof=1)) / math.sqrt(effective_size(draws))
