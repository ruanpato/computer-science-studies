"""Invented data made from a seed, and the datasets of the classifiers work."""

from dataclasses import dataclass

import numpy as np

from validation import neighbours  # noqa: F401  (puts classifiers on the path)

from classifiers.data import breast_cancer, sourdough, stratified_split  # isort: skip

__all__ = [
    "ROOSTER_NOISE",
    "Omens",
    "breast_cancer",
    "clock",
    "crow_times",
    "omens",
    "rooster",
    "rooster_risk",
    "rooster_truth",
    "sourdough",
    "stratified_split",
]

ROOSTER_NOISE = 3.0  # the standard deviation of the sound meter, in dB


def rooster_truth(x: np.ndarray) -> np.ndarray:
    """How loud Maestro Percival, the rooster of Vila Sossego, crows, in dB, with x from -1 (4:00) to 1 (8:00)."""
    x = np.asarray(x, dtype=float).ravel()
    return 72.0 + 10.0 * np.sin(3.5 * x) + 4.0 * x


def clock(x: float) -> str:
    """The time of day of x: -1 is 4:00 and 1 is 8:00."""
    minutes = round((6.0 + 2.0 * x) * 60)
    return f"{minutes // 60}:{minutes % 60:02d}"


def crow_times(u: np.ndarray) -> np.ndarray:
    """The time before which Percival gives the share u of his crows: x = -cos(pi u).

    He crows most on waking and when breakfast is late, so the times crowd at both ends. That also suits
    polynomials: with times spread evenly, a high degree swings wildly near the ends of the data.
    """
    return -np.cos(np.pi * np.asarray(u))


def rooster(n: int = 40, seed: int = 2026) -> tuple[np.ndarray, np.ndarray]:
    """n crows at random times between 4:00 and 8:00, measured with a cheap sound meter."""
    rng = np.random.default_rng(seed)
    x = crow_times(rng.random(n))
    return x[:, np.newaxis], rooster_truth(x) + rng.normal(0.0, ROOSTER_NOISE, n)


def rooster_risk(predict) -> float:
    """The expected squared error of predict(x) on a new crow: the mean of (predict - f)^2 over the times of
    a typical morning, plus the noise. Only invented data allows it."""
    x = crow_times((np.arange(400) + 0.5) / 400)
    return float(np.mean((predict(x) - rooster_truth(x)) ** 2) + ROOSTER_NOISE**2)


@dataclass(frozen=True)
class Omens:
    X: np.ndarray
    y: np.ndarray


def omens(n: int = 60, d: int = 2000, seed: int = 13) -> Omens:
    """The omens Madame Zuleika writes down for each baker of the pie contest, and who won a ribbon.

    The omens (the flight of a wasp, the shape of the tea leaves and so on) are d independent standard
    normal numbers, and a fair coin gives each ribbon: there is nothing to learn, and no model can be right
    more than half of the time on new bakers. Exactly half of the n bakers win.
    """
    if n % 2:
        raise ValueError(f"the number of bakers must be even, not {n}")
    rng = np.random.default_rng(seed)
    return Omens(
        rng.standard_normal((n, d)), rng.permutation(np.repeat([0, 1], n // 2))
    )
