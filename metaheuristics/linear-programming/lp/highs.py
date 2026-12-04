"""The same programs in HiGHS, through SciPy, in floating point."""

import math
from dataclasses import dataclass

import numpy as np
from scipy import optimize

from lp.branch import rounded
from lp.certificate import empty
from lp.model import Model

STATUS = {0: "optimal", 1: "limit", 2: "infeasible", 3: "unbounded"}
NODES, SECONDS = 20_000, 20


@dataclass(frozen=True)
class Answer:
    status: str
    value: float = math.nan
    point: dict[str, float] | None = None
    multipliers: list[float] | None = (
        None  # of the constraints, for the objective as a maximum; for linear programs
    )


def solve(model: Model, integer: bool) -> Answer:
    """Uses milp when integer is true, and linprog, which also gives the multipliers, when it is not.

    Two answers of HiGHS are not taken as they come. Its presolve can call a program infeasible that is unbounded, so that
    answer is asked again without it. And a whole variable can come back as its bound when the bound is a fraction, so the
    bounds are rounded before."""
    if integer:
        model = rounded(model)
    if empty(model):
        return Answer("infeasible")  # SciPy refuses these bounds
    ask = whole if integer else linear
    first = ask(model, True)
    if first.status in ("optimal", "unbounded", "limit"):
        return first
    second = ask(model, False)
    return second if second.status in STATUS.values() else first


def arrays(model: Model) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str]]:
    """What to minimise, the matrix, the right sides and the relations."""
    names = model.names
    costs = np.array([-model.sign * float(model.objective.get(n, 0)) for n in names])
    matrix = np.array(
        [[float(row.terms.get(n, 0)) for n in names] for row in model.constraints]
    )
    right = np.array([float(row.right) for row in model.constraints])
    relations = [row.relation for row in model.constraints]
    return costs, matrix.reshape(len(relations), len(names)), right, relations


def linear(model: Model, presolve: bool) -> Answer:
    costs, matrix, right, relations = arrays(model)
    equal = np.array([r == "=" for r in relations], dtype=bool)
    turn = np.array([-1.0 if r == ">=" else 1.0 for r in relations])
    found = optimize.linprog(
        costs,
        A_ub=(matrix * turn[:, None])[~equal],
        b_ub=(right * turn)[~equal],
        A_eq=matrix[equal],
        b_eq=right[equal],
        bounds=[(number(v.lower), number(v.upper)) for v in model.variables],
        method="highs",
        options={"presolve": presolve},
    )
    if found.status != 0:
        return Answer(STATUS.get(found.status, "unknown"))
    multipliers = np.zeros(len(relations))
    multipliers[~equal] = -found.ineqlin.marginals * turn[~equal]
    multipliers[equal] = -found.eqlin.marginals
    return Answer("optimal", *solution(model, found), [float(y) for y in multipliers])


def whole(model: Model, presolve: bool) -> Answer:
    costs, matrix, right, relations = arrays(model)
    rows = optimize.LinearConstraint(
        matrix,
        np.where([r == "<=" for r in relations], -np.inf, right),
        np.where([r == ">=" for r in relations], np.inf, right),
    )
    found = optimize.milp(
        costs,
        integrality=[int(v.integer) for v in model.variables],
        bounds=optimize.Bounds(
            [-math.inf if v.lower is None else float(v.lower) for v in model.variables],
            [math.inf if v.upper is None else float(v.upper) for v in model.variables],
        ),
        constraints=rows if relations else (),
        options={
            "presolve": presolve,
            "mip_rel_gap": 0,
            "node_limit": NODES,
            "time_limit": SECONDS,
        },
    )
    if found.status != 0:
        return Answer(STATUS.get(found.status, "unknown"))
    return Answer("optimal", *solution(model, found))


def number(bound: object) -> float | None:
    return None if bound is None else float(bound)  # type: ignore[arg-type]


def solution(
    model: Model, found: optimize.OptimizeResult
) -> tuple[float, dict[str, float]]:
    point = {n: float(v) for n, v in zip(model.names, found.x, strict=True)}
    return 0.0 - model.sign * float(found.fun), point
