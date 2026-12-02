"""Posteriors to sample from, each with an exact answer.

A model lives in coordinates x that may take any real value, so that a sampler never steps outside. A probability
becomes its logit and a variance its logarithm, and the density gets the factor of the change of variable. The
quantities of the report, such as the probability itself, are functions of x.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from beta_binomial.beta import Beta, update
from mcmc.exact import Marginal, marginal
from mcmc.samplers import Update


def log_sigmoid(x: np.ndarray) -> np.ndarray:
    """ln(1 / (1 + e^-x)), without overflow on either side."""
    return -np.logaddexp(0, -x)


def sigmoid(x: np.ndarray) -> np.ndarray:
    return np.exp(log_sigmoid(x))


class Model:
    """What the samplers and the report need to know."""

    name: str
    about: str
    coordinates: tuple[str, ...]
    quantities: tuple[str, ...]
    centre: (
        np.ndarray
    )  # a place near the middle and rough widths, for the start and for the steps
    widths: np.ndarray

    def log_density(self, x: np.ndarray) -> np.ndarray:
        """The logarithm of the density at each row of x, up to a constant."""
        raise NotImplementedError

    def gradient(self, x: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def updates(self) -> list[Update]:
        """The updates of Gibbs sampling, when the conditionals are known."""
        raise ValueError(f"the model {self.name} has no Gibbs sampler: {self.no_gibbs}")

    no_gibbs = "its conditionals are not distributions to draw from directly"

    def natural(self, draws: np.ndarray) -> np.ndarray:
        """The quantities of the report; the last axis has the coordinates before and the quantities after."""
        return draws

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        raise NotImplementedError

    def start(self, chains: int, rng: np.random.Generator) -> np.ndarray:
        """Starting points three times as spread as the posterior, so that chains that agree had to travel."""
        return self.centre + 3 * self.widths * rng.standard_normal(
            (chains, len(self.widths))
        )


class Mugs(Model):
    """The conjugate model of the beta-binomial work: the answer is known, so the sampler can be marked."""

    name = "mugs"
    about = (
        "Sir Pounce breaks a mug on some of his walks. He was thought to do it in 4 of 10, and did it in 13 of 20: "
        "the posterior of the share is Beta(17, 13)."
    )
    coordinates = ("logit p",)
    quantities = ("p",)
    no_gibbs = "with one parameter, its only conditional is the posterior itself"

    def __init__(
        self, prior: tuple[float, float] = (4, 6), broken: int = 13, walks: int = 20
    ) -> None:
        self.prior, self.broken, self.walks = Beta(*prior), broken, walks
        self.posterior = update(self.prior, broken, walks)
        a, b = self.posterior.a, self.posterior.b
        self.centre = np.array([np.log(a / b)])
        self.widths = np.array([np.sqrt(1 / a + 1 / b)])

    def log_density(self, x: np.ndarray) -> np.ndarray:
        """Prior times likelihood, and not the posterior: the sampler is not told the answer. The last two terms are
        ln p (1 - p), the factor of the change from p to its logit."""
        yes, no = log_sigmoid(x[:, 0]), log_sigmoid(-x[:, 0])
        prior = (self.prior.a - 1) * yes + (self.prior.b - 1) * no
        likelihood = self.broken * yes + (self.walks - self.broken) * no
        return prior + likelihood + yes + no

    def gradient(self, x: np.ndarray) -> np.ndarray:
        total = self.prior.a + self.prior.b + self.walks
        return self.prior.a + self.broken - total * sigmoid(x)

    def natural(self, draws: np.ndarray) -> np.ndarray:
        return sigmoid(draws)

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        grid = np.linspace(0, 1, 4001)[1:-1]
        a, b = self.posterior.a, self.posterior.b
        found = marginal(grid, (a - 1) * np.log(grid) + (b - 1) * np.log1p(-grid))
        return (
            Marginal(
                self.posterior.mean,
                self.posterior.sd,
                found.grid,
                found.density,
                found.cumulative,
            ),
        )


class Pastel(Model):
    """A normal with unknown mean and variance, and its conjugate prior.

    The prior is mean | variance ~ N(m, variance / k) and variance ~ inverse gamma(a, b).
    """

    name = "pastel"
    about = (
        "The fair of Brejo sells a pastel of 120 grams, they say. Twelve were weighed, and both the mean weight and the "
        "variance from one pastel to the next are unknown."
    )
    coordinates = ("mean", "ln variance")
    quantities = ("mean", "variance")
    weights = (118, 124, 109, 131, 97, 122, 115, 127, 103, 120, 112, 126)

    def __init__(
        self, m: float = 120, k: float = 1, a: float = 2, b: float = 200
    ) -> None:
        y = np.array(self.weights, dtype=float)
        n, average = len(y), y.mean()
        self.y = y
        self.prior = (m, k, a, b)
        self.k = k + n
        self.m = float((k * m + n * average) / self.k)
        self.a = a + n / 2
        shift = k * n * (average - m) ** 2 / (2 * self.k)
        self.b = float(b + ((y - average) ** 2).sum() / 2 + shift)
        self.centre = np.array([average, np.log(y.var(ddof=1))])
        self.widths = np.array([y.std(ddof=1) / np.sqrt(n), np.sqrt(2 / (n - 1))])

    def squares(self, mean: np.ndarray) -> np.ndarray:
        """b plus half the squares around a mean, the ones of the prior included."""
        m, k, _, b = self.prior
        around = ((self.y - mean[:, None]) ** 2).sum(axis=1)
        return b + (around + k * (mean - m) ** 2) / 2

    def log_density(self, x: np.ndarray) -> np.ndarray:
        """Normal likelihood, normal prior of the mean, inverse gamma prior of the variance, and the factor of
        the change from the variance to its logarithm, which is the variance."""
        _, _, a, _ = self.prior
        power = (len(self.y) + 1) / 2 + a
        with np.errstate(over="ignore"):
            return -power * x[:, 1] - self.squares(x[:, 0]) * np.exp(-x[:, 1])

    def gradient(self, x: np.ndarray) -> np.ndarray:
        m, k, a, _ = self.prior
        precision = np.exp(-x[:, 1])
        pull = (self.y - x[:, :1]).sum(axis=1) + k * (m - x[:, 0])
        power = (len(self.y) + 1) / 2 + a
        return np.stack(
            [pull * precision, -power + self.squares(x[:, 0]) * precision], axis=1
        )

    def updates(self) -> list[Update]:
        """mean | variance ~ N(m', variance / k'), and variance | mean ~ inverse gamma(a + (n + 1) / 2, squares)."""

        def mean(state: np.ndarray, rng: np.random.Generator) -> None:
            spread = np.sqrt(np.exp(state[:, 1]) / self.k)
            state[:, 0] = self.m + spread * rng.standard_normal(len(state))

        def variance(state: np.ndarray, rng: np.random.Generator) -> None:
            _, _, a, _ = self.prior
            shape = a + (len(self.y) + 1) / 2
            draws = rng.standard_gamma(shape, len(state))
            state[:, 1] = np.log(self.squares(state[:, 0]) / draws)

        return [mean, variance]

    def natural(self, draws: np.ndarray) -> np.ndarray:
        return np.stack([draws[..., 0], np.exp(draws[..., 1])], axis=-1)

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        """The mean has a Student t distribution with 2a' degrees of freedom, and the variance an inverse gamma."""
        spread = np.sqrt(self.b / (self.a * self.k))
        grid = self.m + spread * np.linspace(-40, 40, 40_001)
        t = (grid - self.m) ** 2 / spread**2 / (2 * self.a)
        mean = marginal(grid, -(self.a + 1 / 2) * np.log1p(t))
        logs = np.linspace(np.log(self.b) - 6, np.log(self.b) + 6, 40_001)
        # The logarithm of the variance is the coordinate of the grid, so its density has the extra factor.
        on_log = marginal(logs, -self.a * logs - self.b * np.exp(-logs))
        values = np.exp(logs)
        expected = self.b / (self.a - 1)
        variance = Marginal(
            expected,
            expected / np.sqrt(self.a - 2),
            values,
            on_log.density / values,
            on_log.cumulative,
        )
        return (
            Marginal(
                self.m,
                float(np.sqrt(self.b / (self.k * (self.a - 1)))),
                mean.grid,
                mean.density,
                mean.cumulative,
            ),
            variance,
        )


class Shelf(Model):
    """A logistic regression with two coefficients. Its posterior has no closed form."""

    name = "shelf"
    about = (
        "How far from the edge is a mug safe from Sir Pounce? Mugs stood at six distances, eight at each one, and the "
        "logit of the chance of a broken mug is a + b z, with z the distance in tens of centimetres from 15."
    )
    coordinates = ("a", "b")
    quantities = ("a", "b")
    distances = (2, 5, 10, 15, 20, 30)
    mugs = 8
    broken = (8, 7, 5, 3, 1, 0)
    prior_sd = 2.5

    centre = np.array([-0.6, -2.7])
    widths = np.array([0.5, 0.6])

    def __init__(self) -> None:
        self.z = (np.array(self.distances, dtype=float) - 15) / 10
        self.yes = np.array(self.broken, dtype=float)

    def log_density(self, x: np.ndarray) -> np.ndarray:
        line = x[:, :1] + x[:, 1:] * self.z
        likelihood = self.yes * log_sigmoid(line)
        likelihood = likelihood + (self.mugs - self.yes) * log_sigmoid(-line)
        prior = -(x**2).sum(axis=1) / (2 * self.prior_sd**2)
        return likelihood.sum(axis=1) + prior

    def gradient(self, x: np.ndarray) -> np.ndarray:
        missing = self.yes - self.mugs * sigmoid(x[:, :1] + x[:, 1:] * self.z)
        slopes = np.stack([missing.sum(axis=1), missing @ self.z], axis=1)
        return slopes - x / self.prior_sd**2

    def grids(self, points: int = 401) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """A rectangle that holds the posterior, and its log density at every point."""
        a = np.linspace(-5, 4, points)
        b = np.linspace(-10, 3, points)
        places = np.stack(np.meshgrid(a, b, indexing="ij"), axis=-1).reshape(-1, 2)
        return a, b, self.log_density(places).reshape(points, points)

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        """With two parameters, a grid over the plane is enough: add up one coordinate and the other is left."""
        a, b, level = self.grids()
        density = np.exp(level - level.max())
        with np.errstate(divide="ignore"):
            logs = [np.log(density.sum(axis=axis)) for axis in (1, 0)]
        return marginal(a, logs[0]), marginal(b, logs[1])


class Ridge(Model):
    """Two normal coordinates with correlation rho, where theory says how slowly each sampler moves."""

    name = "ridge"
    about = (
        "Two standard normals with a correlation of 0.95: a narrow ridge along the diagonal. A step along one axis "
        "soon falls off it, so the samplers that move that way advance slowly."
    )
    coordinates = ("x", "y")
    quantities = ("x", "y")
    centre = np.zeros(2)
    widths = np.ones(2)

    def __init__(self, rho: float = 0.95) -> None:
        self.rho = rho

    def log_density(self, x: np.ndarray) -> np.ndarray:
        form = x[:, 0] ** 2 - 2 * self.rho * x[:, 0] * x[:, 1] + x[:, 1] ** 2
        return -form / (2 * (1 - self.rho**2))

    def gradient(self, x: np.ndarray) -> np.ndarray:
        return -(x - self.rho * x[:, ::-1]) / (1 - self.rho**2)

    def updates(self) -> list[Update]:
        """x | y ~ N(rho y, 1 - rho^2) and the other way round. The x of each sweep is rho^2 times the last one plus
        noise, so its autocorrelation at lag k is rho^(2k)."""

        def update_of(axis: int) -> Update:
            def draw(state: np.ndarray, rng: np.random.Generator) -> None:
                noise = np.sqrt(1 - self.rho**2) * rng.standard_normal(len(state))
                state[:, axis] = self.rho * state[:, 1 - axis] + noise

            return draw

        return [update_of(0), update_of(1)]

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        grid = np.linspace(-9, 9, 4001)
        normal = marginal(grid, -(grid**2) / 2)
        return normal, normal


class Hills(Model):
    """Two separate hills, where a chain with small steps never learns that the other one exists."""

    name = "hills"
    about = (
        "Half of the time a normal around -6 and half of the time another around 6, with a valley between them that "
        "small steps never cross."
    )
    coordinates = ("x",)
    quantities = ("x",)
    centre = np.zeros(1)
    widths = np.array([3.0])

    def log_density(self, x: np.ndarray) -> np.ndarray:
        return np.logaddexp(-((x[:, 0] - 6) ** 2) / 2, -((x[:, 0] + 6) ** 2) / 2)

    def gradient(self, x: np.ndarray) -> np.ndarray:
        return 6 * np.tanh(6 * x) - x

    @cached_property
    def exact(self) -> tuple[Marginal, ...]:
        grid = np.linspace(-15, 15, 6001)
        return (marginal(grid, self.log_density(grid[:, None])),)


MODELS: dict[str, Callable[[], Model]] = {
    model.name: model for model in (Mugs, Pastel, Shelf, Ridge, Hills)
}


def load_model(name: str) -> Model:
    if name not in MODELS:
        raise ValueError(f"there is no model {name!r}; use {', '.join(MODELS)}")
    return MODELS[name]()


@dataclass(frozen=True)
class Surface:
    """The density of a model of two coordinates on a rectangle, for the map of the terminal and for the charts."""

    x: np.ndarray
    y: np.ndarray
    density: np.ndarray  # density[row of y, column of x], with 1 at the top of the hill


def surface(model: Model, columns: int, rows: int, reach: float = 3.5) -> Surface:
    if len(model.coordinates) != 2:
        raise ValueError(
            f"the map needs two coordinates, and {model.name} has one; use pastel, shelf or ridge"
        )
    x, y = (
        np.linspace(middle - reach * width, middle + reach * width, count)
        for middle, width, count in zip(
            model.centre, model.widths, (columns, rows), strict=True
        )
    )
    places = np.stack(np.meshgrid(x, y), axis=-1).reshape(-1, 2)
    level = model.log_density(places).reshape(rows, columns)
    return Surface(x, y, np.exp(level - level.max()))
