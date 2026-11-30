"""The special functions behind the Beta distribution, with the standard library only.

The regularized incomplete beta function I_x(a, b) is the cumulative distribution function of a Beta(a, b)
variable. It is computed from its continued fraction (DLMF 8.17.22), evaluated with the modified Lentz
method, and its inverse by bisection.
"""

from math import comb, exp, lgamma, log, log1p

TINY = 1e-300
EPSILON = 1e-15
MAX_TERMS = 10_000


def log_beta(a: float, b: float) -> float:
    """ln B(a, b) = ln Γ(a) + ln Γ(b) - ln Γ(a + b)."""
    return lgamma(a) + lgamma(b) - lgamma(a + b)


def _continued_fraction(x: float, a: float, b: float) -> float:
    """The continued fraction 1 / (1 + d1 / (1 + d2 / (1 + ...))) of I_x(a, b), by modified Lentz."""
    f, c, d = 1.0, 1.0, 0.0
    for i in range(MAX_TERMS):
        m = i // 2
        if i == 0:
            numerator = 1.0
        elif i % 2 == 0:
            numerator = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        else:
            numerator = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        d = 1.0 + numerator * d
        d = 1.0 / (d if abs(d) > TINY else TINY)
        c = 1.0 + numerator / c
        c = c if abs(c) > TINY else TINY
        f *= c * d
        if abs(1.0 - c * d) < EPSILON:
            return f - 1.0
    raise ArithmeticError(f"I_x(a, b) did not converge for x={x}, a={a}, b={b}")


def incomplete_beta(x: float, a: float, b: float) -> float:
    """The regularized incomplete beta function I_x(a, b), for a, b > 0 and x in [0, 1]."""
    if a <= 0 or b <= 0:
        raise ValueError(f"a and b must be positive, not a={a} and b={b}")
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    # The fraction converges fast below the mean, roughly; above it, I_x(a, b) = 1 - I_{1-x}(b, a).
    if x > (a + 1.0) / (a + b + 2.0):
        return 1.0 - incomplete_beta(1.0 - x, b, a)
    front = exp(a * log(x) + b * log1p(-x) - log_beta(a, b)) / a
    return front * _continued_fraction(x, a, b)


def inverse_incomplete_beta(q: float, a: float, b: float) -> float:
    """The x in [0, 1] with I_x(a, b) = q, by bisection until the interval cannot shrink further."""
    if not 0.0 <= q <= 1.0:
        raise ValueError(f"q must be in [0, 1], not {q}")
    if q == 0.0:
        return 0.0
    if q == 1.0:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(1100):
        middle = (low + high) / 2.0
        if middle in (low, high):
            break
        if incomplete_beta(middle, a, b) < q:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def binomial_pmf(n: int, k: int, p: float) -> float:
    """P(X = k) for X ~ B(n, p), the likelihood of k successes in n trials."""
    if not 0 <= k <= n:
        return 0.0
    if p in (0.0, 1.0):
        return 1.0 if k == (0 if p == 0.0 else n) else 0.0
    return exp(log(comb(n, k)) + k * log(p) + (n - k) * log1p(-p))
