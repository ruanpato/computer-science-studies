#!/usr/bin/env python3
"""A scripted session with the routing protocol. Each step says what it shows, checks the result and ends the session
with an error when it is not the expected one."""

from __future__ import annotations

import os
import sys
import time

from network import DEFAULT_LINKS, PROGRAM, WORK, Network, NetworkError, Style, read_links, run_command

STYLE = Style(sys.stdout.isatty() and not os.environ.get("NO_COLOR"))
#: The time that a busy machine may take before a step is a failure.
LIMIT = 60.0


class Demo:
    def __init__(self) -> None:
        self.step = 0

    def title(self, text: str) -> None:
        self.step += 1
        print(f"\n{STYLE.bold}{self.step}. {text}{STYLE.reset}")

    @staticmethod
    def run(network: Network, command: str) -> None:
        print(f"  {STYLE.dim}network> {command}{STYLE.reset}")
        for line in run_command(network, command):
            print(f"  {line}")

    def send(self, network: Network, origin: int, destination: int, text: str, expected: list[int]) -> None:
        """Sends a message until it arrives, since UDP may lose one, and checks the way that it took."""
        print(f"  {STYLE.dim}network> send {origin} {destination} {text}{STYLE.reset}")
        deadline = time.monotonic() + LIMIT
        while True:
            path, result = network.send(origin, destination, text)
            if result == "delivered":
                break
            print(f"  {' -> '.join(map(str, path))}: {result}, so it goes again")
            if time.monotonic() > deadline:
                raise NetworkError(f"the message from {origin} to {destination} did not arrive")
            network.wait_until_converged()
        print(f"  {' -> '.join(map(str, path))}: delivered")
        self.expect(path == expected, f"the message should have gone through {expected}")

    @staticmethod
    def expect(condition: bool, otherwise: str) -> None:
        if not condition:
            raise NetworkError(otherwise)


def play(demo: Demo) -> None:
    links = read_links(DEFAULT_LINKS)
    # The timeout is long for localhost, so that a busy machine does not make a router look dead.
    with Network(links, interval_ms=100, timeout_ms=3000, limit=LIMIT) as network:
        demo.title("Six routers start, each one knowing only its own links")
        demo.run(network, "links")
        network.wait_until_converged()
        print("  after their vectors went around, each table has the cheapest paths that Dijkstra's algorithm finds:")
        demo.run(network, "tables")

        demo.title("A message goes from 1 to 6: each router only chooses the next one")
        demo.send(network, 1, 6, "the cheese bread is ready", [1, 2, 5, 6])

        demo.title("From 1 to 3 there is a direct link, of cost 15, and a cheaper way around, of cost 14")
        demo.send(network, 1, 3, "taking the long way", [1, 2, 4, 3])

        demo.title("Router 4 is killed. Nobody is told: its neighbours notice that it is silent")
        demo.run(network, "stop 4")
        lost = [event for event in network.events if event.get("state") == "lost" and event["neighbour"] == 4]
        for event in lost:
            print(f"  router {event['router']}: neighbour 4 is lost, {event['reason']}")
        demo.run(network, "tables")
        demo.send(network, 1, 3, "now the direct way is the only one", [1, 3])

        demo.title("Router 4 comes back with an empty table, and the old routes with it")
        demo.run(network, "start 4")
        demo.send(network, 1, 3, "the long way again", [1, 2, 4, 3])

        demo.title("Both links of router 1 are cut: a message to it has nowhere to go")
        network.cut(1, 2)
        network.cut(1, 3)
        network.wait_until_converged()
        path, result = network.send(6, 1, "anybody home?")
        print(f"  {' -> '.join(map(str, path))}: not delivered, {result}")
        demo.expect((path, result) == ([6], "there is no path"), "router 6 should have no path to 1")

    demo.title("The count to infinity: router 1 of a line of eight is cut off, without poisoned reverse and with it")
    line = read_links(WORK / "topologies" / "bakery-line.config")
    counts = {}
    for poisoned_reverse in (False, True):
        with Network(line, timeout_ms=3000, limit=LIMIT, poisoned_reverse=poisoned_reverse) as network:
            network.wait_until_converged()
            first = len(network.events)
            seconds, counts[poisoned_reverse] = network.measure(lambda: network.cut(1, 2))
            tables = [event for event in network.events[first:] if event["event"] == "table" and event["router"] == 2]
            costs = [str(route[0]) if (route := event["routes"]["1"]) else "no path" for event in tables]
        shown = costs if len(costs) < 12 else [*costs[:6], "...", *costs[-3:]]
        print(f"  {'with' if poisoned_reverse else 'without'} it: {counts[poisoned_reverse]} tables in {seconds:.3f} s")
        print(f"    the cost from 2 to 1, as router 2 saw it: {', '.join(shown)}")
    demo.expect(counts[True] * 10 < counts[False], "poisoned reverse should need far fewer tables")


def main() -> int:
    if not PROGRAM.exists():
        print(f"error: {PROGRAM.name} is not built; run make first", file=sys.stderr)
        return 1
    try:
        play(Demo())
    except NetworkError as error:
        print(f"  {STYLE.red}the step failed:{STYLE.reset} {error}")
        return 1
    print(f"\n{STYLE.bold}Every step gave the expected result.{STYLE.reset}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
