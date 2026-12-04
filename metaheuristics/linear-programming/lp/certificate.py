"""Proofs that do not trust the search: each one uses only the program as it was written and some numbers.

Take a multiplier y for each constraint, with y >= 0 for <= and y <= 0 for >=. For every feasible x, and for the objective
c as a maximum,

    c x = y (A x) + (c - y A) x  <=  y b + the most that (c - y A) x can be between the bounds of x.

The right side is a bound that holds for every feasible point, whatever the multipliers are."""

from collections.abc import Mapping, Sequence
from fractions import Fraction

from lp.model import ZERO, Model, total
from lp.simplex import Result


def empty(model: Model) -> bool:
    """Whether some variable has its upper bound below its lower bound."""
    return any(
        one.lower is not None and one.upper is not None and one.lower > one.upper
        for one in model.variables
    )


def bound(
    model: Model, multipliers: Sequence[Fraction], objective: bool = True
) -> Fraction | None:
    """What these multipliers prove about the objective as a maximum, or about 0 x; None when they prove nothing."""
    rest = {
        name: model.sign * model.objective.get(name, ZERO) if objective else ZERO
        for name in model.names
    }
    most = ZERO
    for row, y in zip(model.constraints, multipliers, strict=True):
        if (row.relation == "<=" and y < 0) or (row.relation == ">=" and y > 0):
            return None
        most += y * row.right
        for name, factor in row.terms.items():
            rest[name] -= y * factor
    for one in model.variables:
        left = rest[one.name]
        if left:
            edge = one.upper if left > 0 else one.lower
            if edge is None:
                return None
            most += left * edge
    return most


def proves_infeasible(model: Model, multipliers: Sequence[Fraction]) -> bool:
    """With the objective 0, a bound below 0 says that no x exists, because 0 x is 0."""
    if empty(model):
        return True
    found = bound(model, multipliers, objective=False)
    return found is not None and found < 0


def endless(model: Model, ray: Mapping[str, Fraction]) -> bool:
    """Whether a feasible point can move along the ray for ever, and the objective improves on the way."""
    for one in model.variables:
        step = ray[one.name]
        if (step < 0 and one.lower is not None) or (step > 0 and one.upper is not None):
            return False
    for row in model.constraints:
        step = total(row.terms, ray)
        if (step > 0 and row.relation != ">=") or (step < 0 and row.relation != "<="):
            return False
    return model.sign * total(model.objective, ray) > 0


def check(model: Model, result: Result) -> list[str]:
    """What is wrong with an answer for the program without whole numbers. An empty list is a proof."""
    linear = model.relaxed()
    if result.status == "infeasible":
        if proves_infeasible(linear, result.multipliers):
            return []
        return ["the multipliers do not prove that there is no feasible point"]
    if result.status not in ("optimal", "unbounded") or result.point is None:
        return [f"there is no proof for the answer {result.status}"]
    wrong = linear.broken(result.point)
    if result.status == "unbounded":
        if result.ray is None or not endless(linear, result.ray):
            wrong.append("the ray does not go on for ever")
        return wrong
    if result.value != linear.value(result.point):
        wrong.append("the value is not the one of the point")
    best = bound(linear, result.multipliers)
    if best is None or best != model.sign * linear.value(result.point):
        wrong.append("the multipliers do not prove that nothing is better")
    return wrong
