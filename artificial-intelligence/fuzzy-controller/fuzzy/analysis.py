"""Measurements on the control surface: where the output goes against the rules, and the error of sampling."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Real

import numpy as np

from fuzzy import exact
from fuzzy.inference import Grid, Inference, infer
from fuzzy.model import Controller


def axis(controller: Controller, name: str, steps: int) -> np.ndarray:
    variable = controller.by_name[name]
    return np.linspace(float(variable.low), float(variable.high), steps)


def surface(
    grid: Grid, steps: Mapping[str, int], method: str = "centroid"
) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """The output over evenly spaced readings of every input, one axis of the array for each input."""
    axes = {v.name: axis(grid.controller, v.name, steps[v.name]) for v in grid.controller.inputs}
    names = list(axes)
    values = np.empty([len(axes[name]) for name in names])
    # One slice at a time: the curves take a number for each point of the output universe.
    for i, first in enumerate(axes[names[0]]):
        rest = np.meshgrid(*(axes[name] for name in names[1:]), indexing="ij")
        shape = rest[0].shape if rest else (1,)
        readings = {names[0]: np.full(shape, first), **dict(zip(names[1:], rest, strict=True))}
        outputs = grid.outputs(readings, method)
        values[i] = outputs if rest else outputs[0]
    return axes, values


@dataclass(frozen=True)
class Move:
    """The largest fall or rise of the output while one input grows and the others stay."""

    size: float
    at: dict[str, float]  # the readings where it starts
    until: float  # the value of the input that grows where it ends
    before: float
    after: float


def largest_fall(axes: Mapping[str, np.ndarray], values: np.ndarray, name: str) -> Move:
    """How far the output falls below a value it had already reached, as the input `name` grows."""
    names = list(axes)
    along = names.index(name)
    reached = np.fmax.accumulate(values, axis=along)
    falls = np.where(np.isnan(values), 0, reached - values)
    end = np.unravel_index(int(falls.argmax()), falls.shape)
    line = values[tuple(slice(None) if i == along else k for i, k in enumerate(end))]
    start = int(np.nanargmax(line[: end[along] + 1]))
    at = {
        other: float(axes[other][start if i == along else end[i]]) for i, other in enumerate(names)
    }
    return Move(
        float(falls[end]), at, float(axes[name][end[along]]), float(line[start]), float(values[end])
    )


def largest_rise(axes: Mapping[str, np.ndarray], values: np.ndarray, name: str) -> Move:
    """How far the output rises above a value it had already reached, as the input `name` grows."""
    fall = largest_fall(axes, -values, name)
    return Move(fall.size, fall.at, fall.until, -fall.before, -fall.after)


def exact_centroid(result: Inference) -> Real | None:
    return exact.centroid(exact.pieces(result.controller.output, result.heights))


def plain_sum(result: Inference) -> float:
    """The centroid as a ratio of two plain sums over the same points, without half weights at the ends."""
    return float((result.curve @ result.ys) / result.curve.sum())


def sampling_errors(result: Inference, points: tuple[int, ...]) -> list[tuple[int, float, float]]:
    """For each number of points, the error of the trapezoidal rule and of the plain sums."""
    true = float(exact_centroid(result))
    rows = []
    for count in points:
        sampled = infer(result.controller, result.used, points=count)
        rows.append((count, sampled.output - true, plain_sum(sampled) - true))
    return rows
