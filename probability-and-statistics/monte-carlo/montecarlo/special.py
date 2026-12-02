"""The standard normal and the Student t: density, distribution function and quantile.

The normal comes from the error function of the standard library. The t comes from the incomplete beta function, which the
work on the Beta-Binomial model computes from its continued fraction.
"""

import math

import numpy as np

from beta_binomial.special import incomplete_beta, inverse_incomplete_beta

ROOT_2 = math.sqrt(2)


def check_probability(q: float) -> None:
    if not 0 < q < 1:
        raise ValueError(f"a probability between 0 and 1 is needed, not {q:g}")


def normal_pdf(z: np.ndarray | float) -> np.ndarray:
    return np.exp(-(np.asarray(z) ** 2) / 2) / math.sqrt(2 * math.pi)


def normal_cdf(z: np.ndarray | float) -> np.ndarray:
    """P(Z <= z) = erfc(-z / sqrt 2) / 2, which keeps its digits in the left tail."""
    values = np.asarray(z, dtype=float)
    flat = [math.erfc(-one / ROOT_2) / 2 for one in values.ravel().tolist()]
    return np.array(flat).reshape(values.shape)


def normal_quantile(q: float) -> float:
    """The z with P(Z <= z) = q, by Newton's method on the logarithm of P(Z <= z).

    The quantile of a q above 1/2 is the one of 1 - q with the other sign, so it only searches to the left of 0. There
    P(Z <= -x) is at most e^(-x^2 / 2) / 2, so the solution is not to the left of -sqrt(-2 ln 2q). The search starts there.
    The logarithm bends downwards, and Newton's steps then go up to the solution without passing it.
    """
    check_probability(q)
    if q > 0.5:
        return -normal_quantile(1 - q)
    z = -math.sqrt(max(0.0, -2 * math.log(2 * q)))
    for _ in range(100):
        tail = math.erfc(-z / ROOT_2) / 2
        step = math.log(tail / q) * tail / float(normal_pdf(z))
        z -= step
        if abs(step) < 1e-15 * max(1.0, abs(z)):
            break
    return z


def t_pdf(t: np.ndarray | float, freedom: float) -> np.ndarray:
    """The density of the Student t with so many degrees of freedom."""
    front = math.lgamma((freedom + 1) / 2) - math.lgamma(freedom / 2)
    front -= math.log(freedom * math.pi) / 2
    return np.exp(front - (freedom + 1) / 2 * np.log1p(np.asarray(t) ** 2 / freedom))


def t_two_sided(t: float, freedom: float) -> float:
    """P(|T| >= |t|) = I_x(freedom / 2, 1 / 2) with x = freedom / (freedom + t^2)."""
    if freedom <= 0:
        raise ValueError(f"the degrees of freedom must be above 0, not {freedom:g}")
    return incomplete_beta(freedom / (freedom + t * t), freedom / 2, 0.5)


def t_cdf(t: float, freedom: float) -> float:
    tail = t_two_sided(t, freedom) / 2
    return tail if t < 0 else 1 - tail


def t_quantile(q: float, freedom: float) -> float:
    """The t with P(T <= t) = q."""
    check_probability(q)
    if q == 0.5:
        return 0.0
    if q > 0.5:
        return -t_quantile(1 - q, freedom)
    x = inverse_incomplete_beta(2 * q, freedom / 2, 0.5)
    return -math.sqrt(freedom * (1 - x) / x)
