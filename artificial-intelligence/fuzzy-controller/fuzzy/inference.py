"""Mamdani inference, step by step: fuzzify, evaluate, clip, aggregate and defuzzify.

`infer` follows one reading through every step and keeps the intermediate results. `Grid` does the same for
arrays of readings, which is what the surfaces and the simulations use. The output curve of both is sampled
at evenly spaced points of the output universe; `fuzzy.exact` has the same curve without sampling.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Real

import numpy as np

from fuzzy.model import Controller, Rule, evaluate

POINTS = 201
METHODS = {
    "centroid": "the centre of gravity of the curve",
    "bisector": "the line that splits the area in two halves",
    "mean-of-maxima": "the middle of the places where the curve is the highest",
    "smallest-of-maxima": "the first of those places",
    "largest-of-maxima": "the last of those places",
}


class NoRuleFires(Exception):
    """The curve is zero everywhere, and the controller does not say what to do then."""


def _step_weights(count: int) -> np.ndarray:
    """The weights of the trapezoidal rule, with the distance between the points as the unit."""
    weights = np.ones(count)
    weights[[0, -1]] = 0.5
    return weights


def defuzzify(ys: np.ndarray, curve: np.ndarray, method: str = "centroid") -> np.ndarray:
    """One number for each curve, in the last axis of `curve`; not a number where a curve is all zeros.

    ys are evenly spaced. The integrals use the trapezoidal rule.
    """
    curve = np.asarray(curve, dtype=float)
    top = curve.max(axis=-1)
    empty = top <= 0
    if method == "centroid":
        mass = curve * _step_weights(len(ys))
        with np.errstate(invalid="ignore", divide="ignore"):
            result = (mass @ ys) / mass.sum(axis=-1)
    elif method == "bisector":
        result = _bisector(ys, curve)
    elif method in METHODS:
        highest = curve >= top[..., None] - 1e-9
        first = ys[highest.argmax(axis=-1)]
        last = ys[len(ys) - 1 - highest[..., ::-1].argmax(axis=-1)]
        if method == "smallest-of-maxima":
            result = first
        elif method == "largest-of-maxima":
            result = last
        else:
            result = (highest @ ys) / highest.sum(axis=-1)
    else:
        raise ValueError(f"unknown method {method!r}; there is: {', '.join(METHODS)}")
    return np.where(empty, np.nan, result)


def _bisector(ys: np.ndarray, curve: np.ndarray) -> np.ndarray:
    """Where the area from the left reaches half of it, with a straight line inside the last step."""
    steps = (curve[..., 1:] + curve[..., :-1]) / 2
    area = np.concatenate([np.zeros((*steps.shape[:-1], 1)), steps.cumsum(axis=-1)], axis=-1)
    half = area[..., -1:] / 2
    right = np.clip((area < half).sum(axis=-1), 1, len(ys) - 1)
    after = np.take_along_axis(area, right[..., None], -1)[..., 0]
    before = np.take_along_axis(area, right[..., None] - 1, -1)[..., 0]
    with np.errstate(invalid="ignore", divide="ignore"):
        share = (half[..., 0] - before) / (after - before)
    return ys[right - 1] + share * (ys[1] - ys[0])


@dataclass(frozen=True)
class Firing:
    """A rule and the degree to which its condition holds."""

    rule: Rule
    strength: Real


@dataclass(frozen=True)
class Inference:
    """One reading through the five steps."""

    controller: Controller
    readings: dict[str, Real]  # what the sensors say
    used: dict[str, Real]  # the same, moved to the end of the universe when outside it
    degrees: dict[tuple[str, str], Real]
    firings: tuple[Firing, ...]
    heights: dict[
        str, Real
    ]  # each output set is clipped here: the strongest rule that concludes it
    ys: np.ndarray
    curve: np.ndarray
    output: float
    by_default: bool  # no rule fired, and `output` is the 'otherwise' of the controller


def _known(controller: Controller, readings: Mapping) -> None:
    names = [variable.name for variable in controller.inputs]
    unknown = [name for name in readings if name not in names]
    missing = [name for name in names if name not in readings]
    if unknown:
        raise ValueError(f"there is no input {unknown[0]!r}; there is: {', '.join(names)}")
    if missing:
        raise ValueError(f"there is no reading of {missing[0]!r}")


def infer(
    controller: Controller,
    readings: Mapping[str, Real],
    method: str = "centroid",
    points: int = POINTS,
) -> Inference:
    """Follows one reading to the output. Raises NoRuleFires, or ValueError for a reading that is not usable.

    With readings that are fractions, the degrees, the strengths and the heights are exact.
    """
    _known(controller, readings)
    for name, value in readings.items():
        if not math.isfinite(value):
            raise ValueError(f"the reading of {name} is {value}, which is not a finite number")
    used = {v.name: v.clamp(readings[v.name]) for v in controller.inputs}
    # 1. Fuzzify: the degree of each reading in each set.
    degrees = {
        (variable.name, item.name): item.degree(used[variable.name])
        for variable in controller.inputs
        for item in variable.sets
    }
    # 2. Evaluate the rules: 'and' is the smaller degree, 'or' the larger.
    firings = tuple(
        Firing(rule, evaluate(rule.condition, degrees, min, max)) for rule in controller.rules
    )
    # 3. Clip each output set at the strength of its rule; rules with the same set leave the strongest.
    heights = {item.name: 0 for item in controller.output.sets}
    for firing in firings:
        heights[firing.rule.output] = max(heights[firing.rule.output], firing.strength)
    # 4. Aggregate: the output curve is the highest of the clipped sets.
    ys = controller.output.grid(points)
    curve = np.zeros(points)
    for item in controller.output.sets:
        curve = np.maximum(curve, np.minimum(float(heights[item.name]), item.sample(ys)))
    # 5. Defuzzify. The heights say whether a rule fired: a narrow set may fall between two points.
    by_default = not any(heights.values())
    if by_default and controller.otherwise is None:
        values = ", ".join(f"{name} = {float(value):g}" for name, value in used.items())
        raise NoRuleFires(f"no rule fires for {values}, and there is no 'otherwise'")
    output = float(controller.otherwise if by_default else defuzzify(ys, curve, method))
    if math.isnan(output):
        raise ValueError(f"{points} points are too few: every output set falls between two of them")
    return Inference(
        controller, dict(readings), used, degrees, firings, heights, ys, curve, output, by_default
    )


class Grid:
    """The same controller over arrays of readings."""

    def __init__(self, controller: Controller, points: int = POINTS) -> None:
        self.controller = controller
        self.ys = controller.output.grid(points)
        self.samples = {item.name: item.sample(self.ys) for item in controller.output.sets}

    def curves(self, readings: Mapping[str, np.ndarray]) -> np.ndarray:
        """The output curve of each reading, in the last axis."""
        _known(self.controller, readings)
        arrays = dict(
            zip(readings, np.broadcast_arrays(*map(np.asarray, readings.values())), strict=True)
        )
        degrees = {
            (variable.name, item.name): item.sample(
                np.clip(arrays[variable.name], float(variable.low), float(variable.high))
            )
            for variable in self.controller.inputs
            for item in variable.sets
        }
        shape = next(iter(arrays.values())).shape
        curves = np.zeros((*shape, len(self.ys)))
        for rule in self.controller.rules:
            strength = evaluate(rule.condition, degrees, np.minimum, np.maximum)
            clipped = np.minimum(strength[..., None], self.samples[rule.output])
            np.maximum(curves, clipped, out=curves)
        return curves

    def outputs(self, readings: Mapping[str, np.ndarray], method: str = "centroid") -> np.ndarray:
        """The output of each reading; not a number where no rule fires and there is no 'otherwise'."""
        values = defuzzify(self.ys, self.curves(readings), method)
        if self.controller.otherwise is None:
            return values
        return np.where(np.isnan(values), float(self.controller.otherwise), values)
