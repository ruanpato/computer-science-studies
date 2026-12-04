"""Branch and bound: integer programs by the simplex method, one relaxation for each node of a tree."""

import heapq
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from fractions import Fraction

from lp import certificate
from lp.model import ZERO, Model, total
from lp.simplex import solve

NODES = 2000

Bounds = dict[str, tuple[Fraction | None, Fraction | None]]


@dataclass
class Node:
    """state is branched, whole, worse (it cannot beat the best point), infeasible, or open when the search stopped.

    multipliers are a proof of why the node is closed, and of the bound that its children begin with."""

    number: int
    parent: int | None
    rule: str  # such as x <= 3, the condition that made it
    bounds: Bounds
    state: str = "open"
    bound: Fraction | None = None  # of the objective as a maximum
    point: dict[str, Fraction] | None = None
    multipliers: Sequence[Fraction] = ()
    branch: str = ""
    children: list[int] = field(default_factory=list)
    solved: int = 0  # the order in which its relaxation was solved, or 0


@dataclass
class Search:
    """status is optimal, infeasible, unbounded or limit. With limit, point is the best one found, if there is one."""

    status: str
    model: Model  # with the bounds of the whole variables rounded
    nodes: list[Node]
    solved: int
    pivots: int
    point: dict[str, Fraction] | None = None
    value: Fraction | None = None
    bound: Fraction | None = (
        None  # no point is better than this; in the sense of the model
    )
    ray: dict[str, Fraction] | None = None
    best_at: int = 0  # the number of the node with the point


def rounded(model: Model) -> Model:
    """Moves the bounds of the whole variables to whole numbers, which takes no whole point away."""
    return replace(
        model,
        variables=[
            replace(
                one,
                lower=None if one.lower is None else Fraction(math.ceil(one.lower)),
                upper=None if one.upper is None else Fraction(math.floor(one.upper)),
            )
            if one.integer
            else one
            for one in model.variables
        ],
    )


def grain(model: Model) -> Fraction | None:
    """The objective of every whole point is a multiple of this number, when only whole variables are in it."""
    whole = {one.name for one in model.variables if one.integer}
    factors = [factor for name, factor in model.objective.items() if factor]
    if not factors or any(f and n not in whole for n, f in model.objective.items()):
        return None
    below = math.lcm(*(factor.denominator for factor in factors))
    return Fraction(math.gcd(*(int(factor * below) for factor in factors)), below)


def least_whole(bound: Fraction, step: Fraction | None) -> Fraction:
    """The largest value that a whole point can have below a bound."""
    return bound if step is None else math.floor(bound / step) * step


def most_divided(model: Model, point: Mapping[str, Fraction]) -> str | None:
    """The whole variable whose value is the farthest from a whole number, and the first of them when there is a tie."""
    best, name = ZERO, None
    for one in model.variables:
        if one.integer:
            part = point[one.name] % 1
            far = min(part, 1 - part)
            if far > best:
                best, name = far, one.name
    return name


def branch_and_bound(
    given: Model, nodes: int = NODES, rule: str = "bland", first: bool = False
) -> Search:
    """Takes the open node with the best bound each time. With first, any whole point is enough."""
    model = rounded(given)
    step = grain(model)
    box: Bounds = {
        one.name: (one.lower, one.upper) for one in model.variables if one.integer
    }
    tree = [Node(0, None, "", box)]
    queue: list[tuple[Fraction, int]] = [(ZERO, 0)]
    best: Fraction | None = None
    best_at = solved = pivots = 0

    while queue:
        place = queue[0][1]
        node = tree[place]
        if (
            best is not None
            and node.bound is not None
            and least_whole(node.bound, step) <= best
        ):
            # The proof of its parent is enough, and no relaxation is solved.
            heapq.heappop(queue)
            node.state = "worse"
            continue
        if solved == nodes or (first and best is not None):
            break
        heapq.heappop(queue)
        result = solve(model.with_bounds(node.bounds), rule)
        solved += 1
        node.solved = solved
        pivots += sum(result.pivots)
        if result.status == "cycling":
            raise ValueError(
                "the rule of the largest coefficient went round in circles; use bland"
            )
        if result.status == "unbounded":
            # Only the root can be: what its ray improves, the ray of a part of it would improve too.
            return without_end(
                given, model, nodes, rule, result.ray or {}, tree, solved, pivots
            )
        node.multipliers = result.multipliers
        if result.status == "infeasible":
            node.state, node.bound = "infeasible", None
            continue
        assert result.point is not None and result.value is not None
        node.bound, node.point = model.sign * result.value, result.point
        name = most_divided(model, result.point)
        if name is None:
            node.state = "whole"
            if best is None or node.bound > best:
                best, best_at = node.bound, place
            continue
        if best is not None and least_whole(node.bound, step) <= best:
            node.state = "worse"
            continue
        node.state, node.branch = "branched", name
        down = Fraction(math.floor(result.point[name]))
        lower, upper = node.bounds[name]
        for text, limits in (
            (f"{name} <= {down}", (lower, down)),
            (f"{name} >= {down + 1}", (down + 1, upper)),
        ):
            child = Node(
                len(tree),
                place,
                text,
                {**node.bounds, name: limits},
                bound=node.bound,
                multipliers=node.multipliers,
            )
            node.children.append(child.number)
            tree.append(child)
            heapq.heappush(queue, (-node.bound, child.number))

    found = tree[best_at].point if best is not None else None
    search = Search("optimal", model, tree, solved, pivots, found, best_at=best_at)
    if best is not None:
        search.value = search.bound = model.sign * best
    if queue:
        search.status = "limit"
        open_bounds = [tree[place].bound for _, place in queue]
        top = (
            None
            if None in open_bounds
            else max(b for b in open_bounds if b is not None)
        )
        if top is not None:
            search.bound = model.sign * (
                least_whole(top, step)
                if best is None
                else max(best, least_whole(top, step))
            )
    elif best is None:
        search.status = "infeasible"
    return search


def without_end(
    given: Model,
    model: Model,
    nodes: int,
    rule: str,
    ray: dict[str, Fraction],
    tree: list[Node],
    solved: int,
    pivots: int,
) -> Search:
    """The relaxation has no best point. With numbers that are fractions, the integer program has none either as soon as it has
    one whole point: the ray, made longer until it is whole, starts there. So the search is for any whole point."""
    anywhere = branch_and_bound(
        replace(model, objective={}), nodes - solved, rule, first=True
    )
    search = replace(
        anywhere,
        model=model,
        solved=solved + anywhere.solved,
        pivots=pivots + anywhere.pivots,
        value=None,
        bound=None,
    )
    if anywhere.point is not None:
        whole = [ray[one.name].denominator for one in model.variables if one.integer]
        longer = math.lcm(*whole)
        search.status = "unbounded"
        search.ray = {name: step * longer for name, step in ray.items()}
        search.value = given.value(anywhere.point)
    return search


def check(given: Model, search: Search) -> list[str]:
    """What is wrong with the answer, by the proofs of the nodes. It solves nothing: an empty list is a proof."""
    if search.status == "limit":
        return [] if search.point is None else given.broken(search.point)
    wrong = [] if search.point is None else given.broken(search.point)
    if search.status == "unbounded":
        ray = search.ray or {}
        if search.point is None or not certificate.endless(given.relaxed(), ray):
            wrong.append("the ray does not go on for ever")
        elif any(
            one.integer and ray[one.name].denominator != 1 for one in given.variables
        ):
            wrong.append("the ray leaves the whole points")
        return wrong
    model = rounded(given)
    step = grain(model)
    best = None
    if search.status == "optimal":
        if search.point is None or search.value != given.value(search.point):
            return [*wrong, "the value is not the one of the point"]
        best = model.sign * total(given.objective, search.point)

    def closed(node: Node, box: Bounds) -> None:
        """The box comes from the path to the node, and not from what the search wrote in it."""
        here = model.with_bounds(box)
        if node.children:
            name = node.branch
            cut = Fraction(math.floor((node.point or {}).get(name, ZERO)))
            lower, upper = box[name]
            down, up = node.children
            closed(search.nodes[down], {**box, name: (lower, cut)})
            closed(search.nodes[up], {**box, name: (cut + 1, upper)})
            return
        if certificate.proves_infeasible(here, node.multipliers):
            return
        most = certificate.bound(here, node.multipliers)
        if best is None or most is None or least_whole(most, step) > best:
            wrong.append(f"node {node.number} is closed without a proof")

    root: Bounds = {
        one.name: (one.lower, one.upper) for one in model.variables if one.integer
    }
    closed(search.nodes[0], root)
    return wrong
