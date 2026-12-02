"""Conditional independence read from the arrows alone (d-separation).

Information travels along the arrows in both directions. At each variable of a trail there are three cases:

    chain      A -> M -> B    open, unless M is observed
    fork       A <- M -> B    open, unless M is observed
    collider   A -> M <- B    closed, unless M or something that comes from M is observed

Two variables are d-separated by the evidence when every trail between them is closed somewhere, and then they are
independent given the evidence, whatever the numbers in the tables are.
"""

from collections.abc import Collection
from itertools import pairwise

from bayesnet.network import Network

Trail = list[str]


def connected(network: Network, start: str, given: Collection[str]) -> dict[str, Trail]:
    """Every variable with an open trail from `start`, and one shortest such trail for each.

    The search goes through pairs (variable, direction). It matters where one comes from: arriving from a child, every
    neighbour is open unless the variable is observed. Arriving from a parent, the children are open unless it is
    observed, and the other parents are open when it, or something below it, is. Every arrow is crossed at most once
    in each direction, so the search is linear in the size of the network.
    """
    network[start]
    for name in given:
        network[name]
    opens = network.ancestors(given)  # where a collider is open
    children = {name: network.children(name) for name in network.names}
    found: dict[str, Trail] = {}
    waiting: list[tuple[str, str, Trail]] = [(start, "up", [start])]
    seen: set[tuple[str, str]] = set()
    for (
        name,
        direction,
        trail,
    ) in waiting:  # it grows as it is read: first in, first out
        if (name, direction) in seen:
            continue
        seen.add((name, direction))
        if name not in given and name != start:
            found.setdefault(name, trail)
        parents = network[name].parents
        if direction == "up" and name not in given:
            waiting += [(p, "up", [*trail, p]) for p in parents]
            waiting += [(c, "down", [*trail, c]) for c in children[name]]
        if direction == "down":
            if name not in given:
                waiting += [(c, "down", [*trail, c]) for c in children[name]]
            if name in opens:
                waiting += [(p, "up", [*trail, p]) for p in parents]
    return found


def separated(network: Network, one: str, other: str, given: Collection[str]) -> bool:
    """Whether the arrows alone guarantee that two variables are independent given the observed ones."""
    network[other]
    return other not in connected(network, one, given)


def trails(network: Network, start: str, end: str, limit: int = 1000) -> list[Trail]:
    """Every trail between two variables that does not repeat one, ignoring the direction of the arrows."""
    near = {
        name: (*network[name].parents, *network.children(name))
        for name in network.names
    }
    found: list[Trail] = []
    waiting = [[start]]
    while waiting and len(found) < limit:
        trail = waiting.pop(0)
        if trail[-1] == end:
            found.append(trail)
            continue
        waiting += [[*trail, name] for name in near[trail[-1]] if name not in trail]
    return found


def closed_by(network: Network, trail: Trail, given: Collection[str]) -> str:
    """Why a trail is closed, or an empty string when it is open: the definition, one variable at a time."""
    opens = network.ancestors(given)
    for before, name, after in zip(trail, trail[1:], trail[2:], strict=False):
        parents = network[name].parents
        if before in parents and after in parents:
            if name not in opens:
                return f"{name} is a collider, and neither it nor anything below it is observed"
        elif name in given:
            return f"{name} is observed"
    return ""


def draw(network: Network, trail: Trail) -> str:
    """A trail with its arrows: Burglary -> Alarm <- Earthquake."""
    text = trail[0]
    for before, name in pairwise(trail):
        text += f" {'->' if before in network[name].parents else '<-'} {name}"
    return text
