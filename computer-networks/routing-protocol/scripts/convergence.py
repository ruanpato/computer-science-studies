#!/usr/bin/env python3
"""Measures how long the tables take to converge in each topology, with and without poisoned reverse.

    python3 scripts/convergence.py [LINKS...]        default: links.config and the files of topologies/

Three changes are measured: the start of every router, the cut of the links of one router, which is told to both ends
at once, and the stop of that router, which the others only notice when it has been silent for the timeout. The
number is of the tables that the routers print, one for each change of a routing table.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from network import DEFAULT_LINKS, PROGRAM, WORK, Network, NetworkError, read_links

INTERVAL_MS = 100
TIMEOUT_MS = 500


def measure(path: Path, poisoned_reverse: bool) -> str:
    links = read_links(path)
    with Network(
        links, interval_ms=INTERVAL_MS, timeout_ms=TIMEOUT_MS, poisoned_reverse=poisoned_reverse, start=False
    ) as network:
        results = [network.measure(network.start_all)]
        victim = network.ids[0]
        mine = [link for link in links if victim in link]
        results.append(network.measure(lambda: [network.cut(*link) for link in mine]))
        network.measure(lambda: [network.restore(*link) for link in mine])
        results.append(network.measure(lambda: network.stop(victim)))
        row = f"{path.stem:<14} {len(network.ids):>7} {len(links):>5}  {'yes' if poisoned_reverse else 'no':<8}"
        return row + "".join(f" {seconds * 1000:>8.0f} {tables:>6}" for seconds, tables in results)


def main() -> int:
    parser = argparse.ArgumentParser(description="Measures how long the routing tables take to converge.")
    parser.add_argument("links", nargs="*", type=Path, help="topology files (default: links.config and topologies/)")
    paths = parser.parse_args().links or [DEFAULT_LINKS, *sorted((WORK / "topologies").glob("*.config"))]
    if not PROGRAM.exists():
        print(f"error: {PROGRAM.name} is not built; run make first", file=sys.stderr)
        return 1
    print(f"a vector every {INTERVAL_MS} ms; a neighbour that is silent for {TIMEOUT_MS} ms is lost\n")
    print(f"{'':<14} {'':>7} {'':>5}  {'poisoned':<8} {'start':>15} {'links of 1 cut':>15} {'router 1 stops':>15}")
    print(f"{'topology':<14} {'routers':>7} {'links':>5}  {'reverse':<8}" + f" {'ms':>8} {'tables':>6}" * 3)
    try:
        for path in paths:
            for poisoned_reverse in (True, False):
                print(measure(path, poisoned_reverse), flush=True)
    except NetworkError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
