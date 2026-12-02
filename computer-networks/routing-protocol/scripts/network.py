#!/usr/bin/env python3
"""Starts every router of a topology file as a process on 127.0.0.1, and talks to them.

    python3 scripts/network.py [LINKS]          read commands, such as "send 1 6 oi"; "help" lists them
    python3 scripts/network.py [LINKS] --live   the same, with the tables of every router always on the screen

The class Network can also be imported: the tests, the demonstration and the measurement use it. It knows the real
topology, which no router does, so it can say what the tables should be: shortest_paths() computes that with
Dijkstra's algorithm, apart from the routers.
"""

from __future__ import annotations

import argparse
import contextlib
import heapq
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

WORK = Path(__file__).resolve().parent.parent
PROGRAM = WORK / "sockets-and-routing"
DEFAULT_LINKS = WORK / "src" / "config" / "links.config"

#: The time to live of a message that has not moved yet: DEFAULT_TIME_TO_LIVE in src/headers/message.h.
TIME_TO_LIVE = 32

#: The cost that the routers take for "no path": INFINITY_COST in src/headers/link.h.
INFINITY = 1000

#: The cost and the next hop to a destination, or None when there is no path. A router reaches itself with (0, 0).
Route = tuple[int, int] | None
Table = dict[int, Route]
Graph = dict[int, dict[int, int]]


class NetworkError(Exception):
    """Something that a person can correct: a file, a command, a router that did not answer."""


def read_links(path: Path) -> dict[tuple[int, int], int]:
    """Reads "router_a router_b cost" lines. The routers check the file again, each one by itself."""
    links = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        raise NetworkError(f"cannot read {path}: {error.strerror}") from None
    for number, line in enumerate(lines, 1):
        fields = line.split("#")[0].split()
        if not fields:
            continue
        try:
            a, b, cost = map(int, fields)
        except ValueError:
            raise NetworkError(f"{path}:{number}: a link is written as: router_a router_b cost") from None
        links[(min(a, b), max(a, b))] = cost
    if not links:
        raise NetworkError(f"{path} has no links")
    return links


def shortest_paths(graph: Graph, source: int) -> dict[int, int]:
    """Dijkstra's algorithm: the cost of the cheapest path from the source to every router that it reaches."""
    costs: dict[int, int] = {}
    heap = [(0, source)]
    while heap:
        cost, router = heapq.heappop(heap)
        if router in costs:
            continue
        costs[router] = cost
        for neighbour, link in graph[router].items():
            if neighbour not in costs:
                heapq.heappush(heap, (cost + link, neighbour))
    return costs


class Router:
    """One router in a process of its own."""

    def __init__(self, network: Network, router_id: int, udp: socket.socket, options: list[str]) -> None:
        self.id = router_id
        command = [
            str(network.program),
            "--json",
            *("--links", str(network.links_file), "--routers", str(network.routers_file)),
            *("--socket", str(udp.fileno())),
            *options,
            str(router_id),
        ]
        self.process = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=[udp.fileno()]
        )
        self.readers = [
            threading.Thread(target=self.read_events, args=(network,), daemon=True),
            threading.Thread(target=self.read_errors, daemon=True),
        ]
        self.errors = ""
        for reader in self.readers:
            reader.start()

    def read_events(self, network: Network) -> None:
        assert self.process.stdout is not None
        for line in self.process.stdout:
            network.take_event(json.loads(line.decode("utf-8", "replace")))

    def read_errors(self) -> None:
        assert self.process.stderr is not None
        self.errors = self.process.stderr.read().decode("utf-8", "replace")

    def command(self, line: str) -> None:
        assert self.process.stdin is not None
        try:
            self.process.stdin.write(line.encode() + b"\n")
            self.process.stdin.flush()
        except OSError:
            raise NetworkError(f"router {self.id} ended by itself: {self.errors.strip()}") from None

    def finish(self, limit: float) -> int:
        """Waits for the process and for everything that it printed. Returns its exit status."""
        try:
            status = self.process.wait(limit)
        except subprocess.TimeoutExpired:
            self.process.kill()
            status = self.process.wait()
        for reader in self.readers:
            reader.join()
        for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
            assert stream is not None
            with contextlib.suppress(OSError):  # a command that the router did not live to read
                stream.close()
        return status


class Network:
    """The routers of a topology, and what each one printed.

    The methods that change the network return at once; wait_until_converged() waits for the routers to agree on it.
    """

    def __init__(
        self,
        links: dict[tuple[int, int], int],
        *,
        interval_ms: int = 100,
        timeout_ms: int = 500,
        poisoned_reverse: bool = True,
        limit: float = 60.0,
        program: Path = PROGRAM,
        start: bool = True,
    ) -> None:
        self.links = dict(links)
        self.program = program
        self.limit = limit
        self.cuts: set[tuple[int, int]] = set()
        self.ids = sorted({router for link in links for router in link})
        self.quiet = max(0.3, 3 * interval_ms / 1000)
        self.last_change = time.monotonic()
        self.options = ["--interval", str(interval_ms), "--timeout", str(timeout_ms)]
        if not poisoned_reverse:
            self.options.append("--no-poisoned-reverse")
        self.routers: dict[int, Router] = {}
        self.tables: dict[int, Table] = {}
        self.events: list[dict[str, Any]] = []
        self.changed = threading.Condition()
        self.folder = tempfile.TemporaryDirectory(prefix="routing-")
        self.links_file = Path(self.folder.name) / "links.config"
        self.routers_file = Path(self.folder.name) / "routers.config"
        # The system chooses the ports, and every socket is open before any router starts. The router gets its socket
        # already bound, so nobody can take the port in between.
        self.sockets = {router: self.bind(0) for router in self.ids}
        self.ports = {router: udp.getsockname()[1] for router, udp in self.sockets.items()}
        self.routers_file.write_text("".join(f"{router} {port} 127.0.0.1\n" for router, port in self.ports.items()))
        self.write_links()
        if start:
            self.start_all()

    def __enter__(self) -> Network:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    # -- The processes -------------------------------------------------------------------------------------------

    @staticmethod
    def bind(port: int) -> socket.socket:
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.bind(("127.0.0.1", port))
        return udp

    def write_links(self) -> None:
        """The file that a router reads when it starts: the costs of now, with the links that are cut."""
        self.links_file.write_text("".join(f"{a} {b} {cost}\n" for (a, b), cost in self.links.items()))

    def launch(self, router: int, udp: socket.socket) -> None:
        with self.changed:
            self.tables[router] = {other: (0, 0) if other == router else None for other in self.ids}
        with udp:
            self.routers[router] = Router(self, router, udp, self.options)

    def start_all(self) -> None:
        """Starts every router for the first time."""
        while self.sockets:
            self.launch(*self.sockets.popitem())

    def start(self, router: int) -> None:
        self.check_router(router)
        if router in self.routers:
            raise NetworkError(f"router {router} is running")
        self.launch(router, self.bind(self.ports[router]))
        for a, b in self.cuts:
            if router in (a, b):
                self.routers[router].command(f"cut {b if router == a else a}")

    def stop(self, router: int) -> None:
        """Kills the router, which has no time to warn its neighbours: they have to notice its silence."""
        running = self.running(router)
        running.process.kill()
        running.finish(self.limit)
        with self.changed:
            del self.routers[router]
            del self.tables[router]

    def close(self) -> list[tuple[int, int, str]]:
        """Stops every router. Returns the id, the exit status and the errors of the ones that did not end well."""
        for router in self.routers.values():
            assert router.process.stdin is not None
            with contextlib.suppress(OSError):
                router.process.stdin.close()  # the end of the input is the order to quit
        for udp in self.sockets.values():
            udp.close()
        bad = []
        for router in self.routers.values():
            status = router.finish(self.limit)
            if status != 0 or router.errors:
                bad.append((router.id, status, router.errors))
        self.routers.clear()
        self.folder.cleanup()
        return bad

    # -- The links -----------------------------------------------------------------------------------------------

    def check_router(self, router: int) -> None:
        if router not in self.ids:
            raise NetworkError(f"there is no router {router}: they are {', '.join(map(str, self.ids))}")

    def running(self, router: int) -> Router:
        self.check_router(router)
        if router not in self.routers:
            raise NetworkError(f"router {router} is stopped")
        return self.routers[router]

    def link(self, a: int, b: int) -> tuple[int, int]:
        key = (min(a, b), max(a, b))
        if key not in self.links:
            raise NetworkError(f"there is no link between {a} and {b}")
        return key

    def tell_both_ends(self, a: int, b: int, line: str) -> None:
        for router, neighbour in ((a, b), (b, a)):
            if router in self.routers:
                self.routers[router].command(line.format(neighbour))

    def cut(self, a: int, b: int) -> None:
        self.cuts.add(self.link(a, b))
        self.tell_both_ends(a, b, "cut {}")

    def restore(self, a: int, b: int) -> None:
        self.cuts.discard(self.link(a, b))
        self.tell_both_ends(a, b, "restore {}")

    def set_cost(self, a: int, b: int, cost: int) -> None:
        key = self.link(a, b)
        if not 1 <= cost <= 999:
            raise NetworkError("the cost of a link goes from 1 to 999")
        self.links[key] = cost
        self.write_links()
        self.tell_both_ends(a, b, "cost {} " + str(cost))

    # -- What should be --------------------------------------------------------------------------------------------

    def graph(self) -> Graph:
        """The network as it is now: the routers that run and the links that work."""
        graph: Graph = {router: {} for router in self.routers}
        for (a, b), cost in self.links.items():
            if a in graph and b in graph and (a, b) not in self.cuts:
                graph[a][b] = cost
                graph[b][a] = cost
        return graph

    def wrong_routes(self) -> list[str]:
        """The differences between the tables and the shortest paths. Two cheapest paths are both right.

        A path that costs INFINITY or more does not exist for the routers.
        """
        graph = self.graph()
        costs = {router: shortest_paths(graph, router) for router in graph}
        wrong = []
        for router in graph:
            for destination in self.ids:
                route = self.tables[router][destination]
                cost = costs[router].get(destination)
                if cost is None or cost >= INFINITY or route is None:
                    right = (cost is None or cost >= INFINITY) and route is None
                elif destination == router:
                    right = route == (0, 0)
                else:
                    hop = route[1]
                    right = route[0] == cost and hop in graph[router]
                    right = right and graph[router][hop] + costs[hop][destination] == cost
                if not right:
                    wrong.append(f"router {router} to {destination}: {route}, and the cheapest path costs {cost}")
        return wrong

    # -- What happens ----------------------------------------------------------------------------------------------

    def take_event(self, event: dict[str, Any]) -> None:
        with self.changed:
            if event["event"] == "table":
                routes = event["routes"].items()
                self.tables[event["router"]] = {int(to): tuple(route) if route else None for to, route in routes}
                self.last_change = time.monotonic()
            event["at"] = time.monotonic()
            self.events.append(event)
            self.changed.notify_all()

    def wait_for(self, condition: Callable[[], Any], what: str) -> Any:
        """Waits until the condition gives something true, looking at it after each event, and returns that."""
        with self.changed:
            if not self.changed.wait_for(condition, self.limit):
                raise NetworkError(f"{what} did not happen in {self.limit:.0f} s")
            return condition()

    def wait_until_converged(self) -> dict[int, Table]:
        """Waits until every table has the shortest paths of the network as it is now, and returns the tables.

        While the routers count to infinity, the tables may be right for a moment and change again. So they also have to
        stay as they are for some periods, in which every router hears its neighbours again.
        """
        deadline = time.monotonic() + self.limit
        with self.changed:
            while True:
                now = time.monotonic()
                wrong = self.wrong_routes()
                quiet = now - self.last_change
                if not wrong and quiet >= self.quiet:
                    return dict(self.tables)
                if now >= deadline:
                    reason = "\n  ".join(wrong or ["they are right, and go on changing"])
                    raise NetworkError(f"the tables did not converge in {self.limit:.0f} s:\n  {reason}")
                self.changed.wait(deadline - now if wrong else self.quiet - quiet)

    def measure(self, change: Callable[[], object]) -> tuple[float, int]:
        """Makes a change and waits for the tables. Returns the seconds and how many tables were printed."""
        with self.changed:
            first = len(self.events)
        start = time.monotonic()
        change()
        with self.changed:
            self.last_change = time.monotonic()
        self.wait_until_converged()
        with self.changed:
            tables = [event["at"] for event in self.events[first:] if event["event"] == "table"]
        return max(tables, default=start) - start, len(tables)

    def send(self, origin: int, destination: int, text: str, limit: float = 5.0) -> tuple[list[int], str]:
        """Sends a message and follows it. Returns the routers it went through and "delivered" or why it stopped.

        A message that no router says anything more about within the limit is "lost", as UDP may do.
        """
        if not text or "\n" in text or "\r" in text:
            raise NetworkError("a message has one line, with something in it")
        with self.changed:
            first = len(self.events)
        self.running(origin).command(f"send {destination} {text}")

        def follow() -> tuple[list[int], str, bool]:
            """The path so far. The routers print apart, so the time to live, and not the order, says who was first."""
            hops = {}
            end = None
            for event in self.events[first:]:
                about = (event.get("origin"), event.get("destination"), event.get("text"))
                if about != (origin, destination, text):
                    continue
                if event["event"] == "forwarded":
                    hops[event["time_to_live"]] = event["next_hop"]
                else:
                    end = event
            path = [origin, *(hops[time_to_live] for time_to_live in sorted(hops, reverse=True))]
            if end is None or len(hops) != TIME_TO_LIVE - end["time_to_live"]:
                return path, "lost on the way", False
            return path, "delivered" if end["event"] == "delivered" else end["reason"], True

        with self.changed:
            self.changed.wait_for(lambda: follow()[2], limit)
            return follow()[:2]


# -- The command line --------------------------------------------------------------------------------------------------

HELP = """\
  tables                 the routing table of every router
  send FROM TO TEXT      send a message and follow it
  stop ROUTER            kill a router; its neighbours notice its silence
  start ROUTER           start it again
  cut A B                cut the link between two routers
  restore A B            put it back
  cost A B COST          change the cost of a link
  links                  the links, their costs and which are cut
  mermaid                the topology as a Mermaid diagram
  help                   this text
  quit                   stop every router"""


class Style:
    def __init__(self, colors: bool) -> None:
        self.bold, self.dim, self.red, self.green, self.reset = (
            ("\033[1m", "\033[2m", "\033[31m", "\033[32m", "\033[0m") if colors else ("",) * 5
        )


def table_lines(network: Network) -> list[str]:
    """Every table, one row per router: the cost to each destination and the next hop."""

    def cell(row: int, column: int) -> str:
        route = network.tables[row][column]
        if row == column:
            return "0"
        return f"{route[0]} via {route[1]}" if route else "-"

    with network.changed:
        rows = [["from \\ to", *map(str, network.ids)]]
        for router in network.ids:
            if router in network.routers:
                rows.append([str(router), *(cell(router, destination) for destination in network.ids)])
            else:
                rows.append([str(router), "stopped", *[""] * (len(network.ids) - 1)])
    widths = [max(len(row[column]) for row in rows) for column in range(len(rows[0]))]
    return ["  ".join(text.rjust(width) for text, width in zip(row, widths, strict=True)).rstrip() for row in rows]


def link_lines(network: Network) -> list[str]:
    lines = []
    for (a, b), cost in sorted(network.links.items()):
        state = "cut" if (a, b) in network.cuts else ""
        stopped = [str(router) for router in (a, b) if router not in network.routers]
        if stopped:
            state = " and ".join(stopped) + " stopped"
        lines.append(f"{a:4} - {b:<4} cost {cost:<4} {state}".rstrip())
    return lines


def mermaid_lines(network: Network) -> list[str]:
    lines = ["graph LR"]
    for (a, b), cost in sorted(network.links.items()):
        line = "-.-" if (a, b) in network.cuts else "---"
        lines.append(f"    R{a}(({a})) {line}|{cost}| R{b}(({b}))")
    return lines


def run_command(network: Network, line: str) -> list[str]:
    """Runs one command and returns what to show."""
    name, *rest = line.split(maxsplit=3) if line.startswith("send ") else line.split()
    changes: dict[str, tuple[int, Callable[..., None]]] = {
        "stop": (1, network.stop),
        "start": (1, network.start),
        "cut": (2, network.cut),
        "restore": (2, network.restore),
        "cost": (3, network.set_cost),
    }
    try:
        if name in changes and len(rest) == changes[name][0]:
            numbers = [int(field) for field in rest]
            seconds, tables = network.measure(lambda: changes[name][1](*numbers))
            times = "1 new table" if tables == 1 else f"{tables} new tables"
            return [f"the routers agree again after {seconds:.3f} s and {times}"]
        if name == "send" and len(rest) == 3:
            path, result = network.send(int(rest[0]), int(rest[1]), rest[2])
            route = " -> ".join(map(str, path))
            if result != "delivered":
                return [f"{route}: not delivered, {result}"]
            cost = sum(network.links[network.link(a, b)] for a, b in zip(path, path[1:], strict=False))
            return [f"{route}: delivered, cost {cost}"]
    except ValueError:
        return ["the routers and the costs are numbers, such as: cut 1 2"]
    views = {"tables": table_lines, "links": link_lines, "mermaid": mermaid_lines}
    if name in views and not rest:
        return views[name](network)
    if name == "help":
        return HELP.splitlines()
    return [f"there is no command '{line}'; type help"]


def run_prompt(network: Network, style: Style) -> None:
    interactive = sys.stdin.isatty()
    print("\n".join(table_lines(network)))
    if interactive:
        print("Type a command, such as: send 1 6 oi. The command help lists them.")
    while True:
        print(f"{style.bold}network>{style.reset} ", end="", flush=True)
        line = sys.stdin.readline()
        if not interactive:
            print(line.rstrip("\n"))
        line = line.strip() if line else "quit"
        if line == "quit":
            if interactive:
                print()
            return
        if line:
            try:
                print("\n".join(run_command(network, line)))
            except NetworkError as error:
                print(f"{style.red}error:{style.reset} {error}")


def run_live(network: Network) -> None:
    """The tables always on the screen. A command runs in a thread, so that they go on changing under it."""
    import curses

    def describe(event: dict[str, Any]) -> str | None:
        router = event["router"]
        if event["event"] == "neighbour":
            return f"router {router}: neighbour {event['neighbour']} is {event['state']}, {event['reason']}"
        if event["event"] in ("forwarded", "delivered", "dropped"):
            end = f"passed on to {event['next_hop']}" if event["event"] == "forwarded" else event["event"]
            return f"router {router}: message from {event['origin']} to {event['destination']} {end}"
        return None

    def screen_loop(screen: curses.window) -> None:
        curses.curs_set(0)
        screen.timeout(100)
        typed = ""
        answer = ["Type a command, such as: stop 4. The command help lists them, and quit leaves."]
        worker: threading.Thread | None = None

        def work(line: str) -> None:
            try:
                answer[:] = run_command(network, line)
            except NetworkError as error:
                answer[:] = [f"error: {error}"]

        while True:
            with network.changed:
                wrong = len(network.wrong_routes())
                recent = [text for text in map(describe, network.events[-400:]) if text][-6:]
            state = "the tables have the shortest paths" if wrong == 0 else f"{wrong} routes are not right yet"
            busy = worker is not None and worker.is_alive()
            lines = [
                *table_lines(network),
                "",
                state,
                "",
                *recent,
                "",
                *answer,
                "",
                "> " + typed + ("..." if busy else "_"),
            ]
            screen.erase()
            height, width = screen.getmaxyx()
            # When the screen is short, the last lines are the ones that matter: the answer and what is typed.
            for row, text in enumerate(lines[-height:]):
                screen.addnstr(row, 0, text, width - 1)
            screen.refresh()
            key = screen.getch()
            if key in (curses.KEY_BACKSPACE, 8, 127):
                typed = typed[:-1]
            elif key in (10, 13) and not busy:
                line, typed = typed.strip(), ""
                if line == "quit":
                    return
                if line:
                    answer[:] = [f"running: {line}"]
                    worker = threading.Thread(target=work, args=(line,), daemon=True)
                    worker.start()
            elif 32 <= key < 127:
                typed += chr(key)

    curses.wrapper(screen_loop)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Starts every router of a topology as a process on 127.0.0.1 and talks to them.",
        epilog="Commands:\n" + HELP,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "links", nargs="?", type=Path, default=DEFAULT_LINKS, help="topology file: router_a router_b cost"
    )
    parser.add_argument("--interval", type=int, default=200, help="ms between two vectors (default %(default)s)")
    parser.add_argument("--timeout", type=int, default=1000, help="ms of silence for a failure (default %(default)s)")
    parser.add_argument("--no-poisoned-reverse", action="store_true", help="let the routers count to infinity")
    parser.add_argument("--live", action="store_true", help="keep the tables on the screen")
    parser.add_argument("--no-color", action="store_true", help="plain output (also NO_COLOR=1)")
    options = parser.parse_args()
    if not PROGRAM.exists():
        print(f"error: {PROGRAM.name} is not built; run make first", file=sys.stderr)
        return 1
    if options.live and not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("error: --live needs a terminal", file=sys.stderr)
        return 2
    style = Style(sys.stdout.isatty() and not options.no_color and not os.environ.get("NO_COLOR"))
    try:
        with Network(
            read_links(options.links),
            interval_ms=options.interval,
            timeout_ms=options.timeout,
            poisoned_reverse=not options.no_poisoned_reverse,
        ) as network:
            network.wait_until_converged()
            run_live(network) if options.live else run_prompt(network, style)
    except NetworkError as error:
        print(f"{style.red}error:{style.reset} {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
