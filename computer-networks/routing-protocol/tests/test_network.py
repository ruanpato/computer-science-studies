"""Runs networks of routers as processes on 127.0.0.1 and compares their tables with the cheapest paths.

PROGRAM names the router to test (default: sockets-and-routing). No test sleeps for a fixed time: each one waits until
the tables are right, or until a router says something, and LIMIT is only how long it waits before that is a failure.
"""

from __future__ import annotations

import json
import os
import pty
import random
import re
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORK / "scripts"))
from network import DEFAULT_LINKS, Network, read_links, shortest_paths  # noqa: E402

PROGRAM = WORK / os.environ.get("PROGRAM", "sockets-and-routing")
SUPPRESSIONS = WORK / "tests" / "helgrind.supp"
CHECKED = "checked" in PROGRAM.parts
LIMIT = 120.0
TOPOLOGIES = [DEFAULT_LINKS, *sorted((WORK / "topologies").glob("*.config"))]


class NetworkTest(unittest.TestCase):
    maxDiff = None

    def network(self, links: dict[tuple[int, int], int], **options) -> Network:
        """A network that is closed after the test, when every router has to end well.

        The timeout is long, so that a router that the machine leaves waiting is not taken for a dead one.
        """
        network = Network(links, **{"timeout_ms": 2000, "limit": LIMIT, "program": PROGRAM, **options})
        self.addCleanup(lambda: self.assertEqual(network.close(), []))
        return network

    def deliver(self, network: Network, origin: int, destination: int, text: str) -> list[int]:
        """Sends a message until it arrives, since UDP may lose it, and returns the path that it took."""
        deadline = time.monotonic() + LIMIT
        while True:
            network.wait_until_converged()
            path, result = network.send(origin, destination, text)
            if result == "delivered":
                return path
            self.assertLess(time.monotonic(), deadline, f"{path}: {result}")


class ConvergenceTest(NetworkTest):
    def test_every_topology(self) -> None:
        """The tables of every topology file become the cheapest paths that Dijkstra's algorithm finds."""
        for path in TOPOLOGIES:
            with self.subTest(topology=path.stem):
                network = self.network(read_links(path))
                self.assertEqual(len(network.wait_until_converged()), len(network.ids))

    def test_table_of_the_note(self) -> None:
        """The tables of links.config are the ones that the note works out by hand."""
        network = self.network(read_links(DEFAULT_LINKS))
        tables = network.wait_until_converged()
        self.assertEqual(tables[1], {1: (0, 0), 2: (10, 2), 3: (14, 2), 4: (12, 2), 5: (15, 2), 6: (20, 2)})
        self.assertEqual(tables[6], {1: (20, 5), 2: (10, 5), 3: (12, 4), 4: (10, 4), 5: (5, 5), 6: (0, 0)})

    def test_random_networks(self) -> None:
        """Three networks of nine routers with random links and costs converge, in pieces too when they have them."""
        choose = random.Random(89)
        for links_wanted in (9, 14, 25):
            pairs = [(a, b) for a in range(1, 10) for b in range(a + 1, 10)]
            links = {pair: choose.randint(1, 40) for pair in choose.sample(pairs, links_wanted)}
            with self.subTest(links=links):
                self.network(links).wait_until_converged()

    def test_a_router_stops_and_comes_back(self) -> None:
        """A router is killed, the others notice its silence and converge without it, and again when it returns."""
        for path, victim in ((DEFAULT_LINKS, 4), (WORK / "topologies" / "street-market.config", 5)):
            with self.subTest(topology=path.stem):
                network = self.network(read_links(path))
                network.wait_until_converged()
                network.stop(victim)
                for router, table in network.wait_until_converged().items():
                    self.assertIsNone(table[victim])
                    self.assertNotIn(victim, {route[1] for route in table.values() if route}, f"router {router}")
                reasons = {event["reason"] for event in network.events if event.get("state") == "lost"}
                self.assertEqual(reasons, {"no vector came in time"})
                network.start(victim)
                network.wait_until_converged()

    def test_two_routers_stop(self) -> None:
        """Without routers 2 and 3, router 1 is alone and the others still agree."""
        network = self.network(read_links(DEFAULT_LINKS))
        network.wait_until_converged()
        network.stop(2)
        network.stop(3)
        tables = network.wait_until_converged()
        self.assertEqual({to for to, route in tables[1].items() if route}, {1})
        self.assertEqual({to for to, route in tables[4].items() if route}, {4, 5, 6})

    def test_links_fail_and_change(self) -> None:
        """Links are cut, put back and change their cost, and the tables follow each time."""
        network = self.network(read_links(DEFAULT_LINKS))
        network.wait_until_converged()
        for change in [
            lambda: network.cut(2, 4),
            lambda: network.cut(1, 2),
            lambda: network.restore(2, 4),
            lambda: network.set_cost(4, 6, 1),
            lambda: network.set_cost(1, 3, 900),
            lambda: network.restore(1, 2),
            lambda: network.set_cost(1, 2, 1),
        ]:
            change()
            tables = network.wait_until_converged()
        self.assertEqual(tables[1][6], (4, 2))

    def test_beyond_infinity(self) -> None:
        """A path that costs 1000 or more is no path, even when every link works."""
        network = self.network({(1, 2): 600, (2, 3): 399, (3, 4): 1})
        tables = network.wait_until_converged()
        self.assertEqual(tables[1], {1: (0, 0), 2: (600, 2), 3: (999, 2), 4: None})

    def test_without_poisoned_reverse(self) -> None:
        """Without poisoned reverse the routers count to infinity, which is 1000, and then agree too."""
        network = self.network(read_links(WORK / "topologies" / "bakery-line.config"), poisoned_reverse=False)
        network.wait_until_converged()
        network.cut(1, 2)
        tables = network.wait_until_converged()
        self.assertTrue(all(tables[router][1] is None for router in range(2, 9)))


class MessageTest(NetworkTest):
    def test_every_pair(self) -> None:
        """A message from each router to each other one takes a cheapest path, hop by hop."""
        links = read_links(DEFAULT_LINKS)
        network = self.network(links, timeout_ms=30000)
        graph = network.graph()
        for origin in network.ids:
            costs = shortest_paths(graph, origin)
            for destination in network.ids:
                path = self.deliver(network, origin, destination, f"from {origin} to {destination}")
                self.assertEqual((path[0], path[-1]), (origin, destination))
                self.assertEqual(sum(graph[a][b] for a, b in zip(path, path[1:], strict=False)), costs[destination])

    def test_the_way_changes(self) -> None:
        """From 1 to 3 the way is 2 and 4; without router 4, it is the direct link, which costs one more."""
        network = self.network(read_links(DEFAULT_LINKS), timeout_ms=5000)
        self.assertEqual(self.deliver(network, 1, 3, "before"), [1, 2, 4, 3])
        network.stop(4)
        self.assertEqual(self.deliver(network, 1, 3, "after"), [1, 3])

    def test_any_text(self) -> None:
        """Quotes, backslashes, accents and emoji arrive as they were sent."""
        network = self.network(read_links(DEFAULT_LINKS), timeout_ms=30000)
        for text in ['she said "oi"', "back\\slash \\n \\u0041", "pão de queijo 🧀", '"},"payload":"x"', "  spaces  ."]:
            self.assertEqual(self.deliver(network, 1, 6, text), [1, 2, 5, 6])

    def test_no_path(self) -> None:
        """A message for a router that cannot be reached, or does not exist, or is too long, is dropped and told."""
        network = self.network({(1, 2): 1, (3, 4): 1}, timeout_ms=30000)
        network.wait_until_converged()
        self.assertEqual(network.send(1, 3, "hello?", LIMIT), ([1], "there is no path"))
        self.assertEqual(network.send(1, 9, "hello?", LIMIT), ([1], "there is no such router"))
        self.assertEqual(network.send(1, 2, "long " * 900, LIMIT), ([1], "it does not fit in a datagram"))


class NeighbourTest(NetworkTest):
    """One router, and a neighbour that is a socket of the test."""

    def setUp(self) -> None:
        self.start_router()

    def start_router(self, **options) -> None:
        """Starts router 1, linked to this test, which is router 2, and to router 4, which never speaks.

        The test does not speak again and again as a router does, so the timeout is longer than any test.
        """
        self.net = self.network({(1, 2): 5, (2, 3): 1, (1, 4): 7}, **{"start": False, "timeout_ms": 600000, **options})
        self.neighbour = self.net.sockets[2]
        self.neighbour.settimeout(LIMIT)
        self.router = ("127.0.0.1", self.net.ports[1])
        self.net.launch(1, self.net.sockets.pop(1))

    def send(self, payload: str, *, udp: socket.socket | None = None, **header: object) -> None:
        full = {"destination_router_id": "1", "origin_router_id": "2", "type": "MESSAGE_CONTROL", "time_to_live": 32}
        text = json.dumps({"header": {**full, **header}, "payload": payload})
        (udp or self.neighbour).sendto(text.encode(), self.router)

    def receive(self, kind: str = "MESSAGE_CONTROL") -> dict:
        while True:
            message = json.loads(self.neighbour.recv(512))
            if message["header"]["type"] == kind:
                return message

    def receive_vector(self, payload: str) -> None:
        """Waits for a vector that says this."""
        seen = []
        deadline = time.monotonic() + LIMIT
        while payload not in seen:
            self.assertLess(time.monotonic(), deadline, seen)
            seen.append(self.receive()["payload"])

    def test_vectors_on_the_wire(self) -> None:
        """The vector goes again and again without any change, and a route through the neighbour goes back as 1000."""
        for _ in range(4):
            message = self.receive()
            self.assertEqual(
                message,
                {
                    "header": {
                        "destination_router_id": "2",
                        "origin_router_id": "1",
                        "type": "MESSAGE_CONTROL",
                        "time_to_live": 32,
                    },
                    "payload": "1=0 2=1000 3=1000 4=1000",
                },
            )
        self.send("2=0 3=1")
        self.net.wait_for(lambda: self.net.tables[1][3] == (6, 2), "the route to 3")
        for _ in range(4):
            self.assertEqual(self.receive()["payload"], "1=0 2=1000 3=1000 4=1000")

    def test_without_poisoned_reverse(self) -> None:
        """Without poisoned reverse the neighbour hears its own routes back, with the cost of the link added."""
        self.start_router(poisoned_reverse=False)
        self.send("2=0 3=1")
        self.receive_vector("1=0 2=5 3=6 4=1000")

    def test_silence(self) -> None:
        """A neighbour that says nothing more is lost after the timeout, and its routes with it."""
        self.start_router(timeout_ms=2000)
        self.send("2=0 3=1")
        self.net.wait_for(lambda: self.net.tables[1][3] == (6, 2), "the route to 3")
        self.net.wait_for(lambda: self.net.tables[1][3] is None, "the loss of the route")
        events = [event for event in self.net.events if event["event"] == "neighbour"]
        self.assertEqual([event["state"] for event in events], ["up", "lost"])
        self.assertGreaterEqual(events[1]["time_ms"] - events[0]["time_ms"], 1999)

    def test_datagrams_that_are_ignored(self) -> None:
        """Strangers, broken datagrams and vectors in the name of others change nothing, and are counted."""
        self.send("2=0 3=1")
        self.net.wait_for(lambda: self.net.tables[1][3] == (6, 2), "the route to 3")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as stranger:
            self.send("2=0 3=0 4=0", udp=stranger)
            for datagram in [b"", b"oi", b"{}", b"\xff\xfe", b"a" * 2000]:
                self.neighbour.sendto(datagram, self.router)
            self.send("2=0 3=0 4=0", origin_router_id="4")
            self.send("2=0 3=0 4=0", origin_router_id="two")
            self.send("2=0 3=0 4=0", type="MESSAGE_COMMAND")
            self.send("quit", type="MESSAGE_COMMAND", origin_router_id="")
            self.send("2=0 3=-1")
            self.send("2=0 3=0 3=0")
        self.send("2=0 3=2")
        self.net.wait_for(lambda: self.net.tables[1][3] == (7, 2), "the vector after them")
        tables = [event["routes"]["4"] for event in self.net.events if event["event"] == "table"]
        self.assertEqual(set(tables), {None})
        self.assertEqual(self.net.close(), [])
        self.assertEqual(self.net.events[-1]["event"], "stopped")
        self.assertEqual(self.net.events[-1]["ignored"], 12)

    def test_time_to_live(self) -> None:
        """Each hop takes one from the time to live, and at zero the message stops."""
        self.send("2=0 3=1")
        self.net.wait_for(lambda: self.net.tables[1][3] == (6, 2), "the route to 3")
        data = {"type": "MESSAGE_DATA", "destination_router_id": "3"}
        self.send("one more", time_to_live=1, **data)
        message = self.receive("MESSAGE_DATA")
        self.assertEqual((message["header"]["time_to_live"], message["payload"]), (0, "one more"))
        self.assertEqual(message["header"]["origin_router_id"], "2")
        self.send("the end", time_to_live=0, **data)
        self.net.wait_for(
            lambda: [e for e in self.net.events if e.get("reason") == "its time to live ended"],
            "the end of the message",
        )


class CommandLineTest(NetworkTest):
    def run_router(self, *arguments: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(PROGRAM), *arguments],
            input=stdin,
            capture_output=True,
            text=True,
            timeout=LIMIT,
            check=False,
            cwd=WORK,
        )

    def run_script(self, name: str, *arguments: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(WORK / "scripts" / name), *arguments]
        return subprocess.run(command, input=stdin, capture_output=True, text=True, timeout=LIMIT, check=False)

    def test_mistakes(self) -> None:
        """A wrong command line or configuration ends the router with a reason."""
        with tempfile.TemporaryDirectory() as folder:
            routers = Path(folder) / "routers.config"
            routers.write_text("1 25001 127.0.0.1\n9 25009 127.0.0.1\n")
            cases = {
                (): (2, "Give the id of one router"),
                ("1", "2"): (2, "Give the id of one router"),
                ("one",): (2, "The router must be a number from 1 to 9999, not 'one'"),
                ("--interval", "0", "1"): (2, "--interval must be a number"),
                ("--interval", "500", "--timeout", "500", "1"): (2, "--timeout has to be longer"),
                ("--links", "no-such-file", "1"): (1, "Can't open no-such-file"),
                ("7",): (1, "Router 7 is not in the file of routers"),
                ("--routers", str(routers), "1"): (1, "Router 1 has a link with 2, which is not in the file"),
            }
            for arguments, (status, reason) in cases.items():
                with self.subTest(arguments=arguments):
                    result = self.run_router(*arguments)
                    self.assertEqual((result.returncode, result.stdout), (status, ""))
                    self.assertIn(reason, result.stderr)

    def test_port_in_use(self) -> None:
        """A router whose port is taken says so and ends."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as taken, tempfile.TemporaryDirectory() as folder:
            taken.bind(("127.0.0.1", 0))
            routers = Path(folder) / "routers.config"
            routers.write_text(f"1 {taken.getsockname()[1]} 127.0.0.1\n2 1 127.0.0.1\n")
            links = Path(folder) / "links.config"
            links.write_text("1 2 3\n")
            result = self.run_router("--routers", str(routers), "--links", str(links), "1")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Address already in use", result.stderr)

    def test_console(self) -> None:
        """The console of a router answers its commands, in text, and refuses what it does not know."""
        with tempfile.TemporaryDirectory() as folder:
            links = Path(folder) / "links.config"
            links.write_text("1 2 10\n")
            commands = (
                "help\nsend 1 oi\nsend 2 oi\nsend 99 oi\ncost 2 4\ncost 2 1000\ncut 3\ncut 2\nzap\n\ntable\nquit\n"
            )
            result = self.run_router(
                "--links", str(links), "--interval", "60000", "--timeout", "99999", "1", stdin=commands
            )
        self.assertEqual(result.returncode, 0)
        text = re.sub(r"\[ *[0-9.]+ s\] ", "", result.stdout)
        self.assertIn("  send ROUTER TEXT      send a message along the routes\n", text)
        self.assertIn('router 1: message from 1 to 1 arrived after 0 hops: "oi"\n', text)
        self.assertIn("router 1: message from 1 to 2 dropped: there is no path\n", text)
        self.assertIn("router 1: message from 1 to 99 dropped: there is no such router\n", text)
        self.assertIn(
            "router 1: the routing table\n   to   cost   next hop\n    1      0   itself\n    2      -   no path\n",
            text,
        )
        refused = re.findall(r"Can't do '(.*)'", result.stderr)
        self.assertEqual(refused, ["cost 2 1000", "cut 3", "zap"])

    def test_network_script(self) -> None:
        """The script of the network runs a session of commands and shows what each one did."""
        commands = (
            "send 1 3 oi\nstop 4\ntables\nsend 1 3 oi\nstop 4\nstart 4\ncut 1 9\ncost 1 2 x\nzap\nlinks\nmermaid\n"
        )
        result = self.run_script("network.py", "--timeout", "5000", stdin=commands)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        answers = result.stdout.split("network> ")[1:]
        self.assertEqual(answers[0], "send 1 3 oi\n1 -> 2 -> 4 -> 3: delivered, cost 14\n")
        self.assertRegex(answers[1], r"^stop 4\nthe routers agree again after [0-9.]+ s and [0-9]+ new tables\n$")
        self.assertIn("        4   stopped\n", answers[2])
        self.assertIn("        1         0  10 via 2  15 via 3  -  15 via 2  20 via 2\n", answers[2])
        self.assertEqual(answers[3], "send 1 3 oi\n1 -> 3: delivered, cost 15\n")
        self.assertEqual(answers[4], "stop 4\nerror: router 4 is stopped\n")
        self.assertEqual(answers[6], "cut 1 9\nerror: there is no link between 1 and 9\n")
        self.assertEqual(answers[7], "cost 1 2 x\nthe routers and the costs are numbers, such as: cut 1 2\n")
        self.assertEqual(answers[8], "zap\nthere is no command 'zap'; type help\n")
        self.assertIn("   4 - 6    cost 10\n", answers[9])
        self.assertIn("    R4((4)) ---|10| R6((6))\n", answers[10])

    def test_live_view(self) -> None:
        """The live view draws the tables on a terminal, takes a command and leaves with quit."""
        main, terminal = pty.openpty()
        process = subprocess.Popen(
            [sys.executable, str(WORK / "scripts" / "network.py"), "--live"],
            stdin=terminal,
            stdout=terminal,
            stderr=terminal,
            env={**os.environ, "TERM": "xterm", "LINES": "40", "COLUMNS": "120"},
        )
        os.close(terminal)
        output = b""

        def read() -> bytes:
            self.assertTrue(select.select([main], [], [], LIMIT)[0], output)
            return os.read(main, 65536)

        steps = [(b"the tables have the shortest paths", b"mermaid\n"), (b"graph LR", b"quit\n")]
        try:
            for wanted, typed in steps:
                while wanted not in output:
                    output += read()
                os.write(main, typed)
            # The screen has to go on being read until the program leaves it.
            with self.assertRaises(OSError):
                while read():
                    pass
        finally:
            os.close(main)
            status = process.wait(LIMIT)
        self.assertEqual(status, 0, output)

    def test_measurement(self) -> None:
        """The measurement prints a row with and one without poisoned reverse, which needs more tables."""
        result = self.run_script("convergence.py", str(WORK / "topologies" / "bakery-line.config"))
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        rows = [line.split() for line in result.stdout.splitlines() if line.startswith("bakery-line")]
        self.assertEqual([row[3] for row in rows], ["yes", "no"])
        self.assertTrue(all(len(row) == 10 for row in rows), rows)


@unittest.skipIf(CHECKED, "Valgrind does not run programs built with AddressSanitizer")
@unittest.skipIf(shutil.which("valgrind") is None, "valgrind is not installed")
class HelgrindTest(NetworkTest):
    def test_threads_without_races(self) -> None:
        """Helgrind finds no data race between the three threads of a router while messages and vectors come."""
        with tempfile.TemporaryDirectory() as folder:
            wrapper = Path(folder) / "router"
            helgrind = f'valgrind --quiet --tool=helgrind --error-exitcode=9 --suppressions="{SUPPRESSIONS}"'
            wrapper.write_text(f'#!/bin/sh\nexec {helgrind} "{PROGRAM}" "$@"\n')
            wrapper.chmod(0o755)
            network = self.network({(1, 2): 1, (2, 3): 1}, program=wrapper, timeout_ms=20000)
            for number in range(5):
                self.deliver(network, 1, 3, f"message {number}")
            network.cut(1, 2)
            network.wait_until_converged()
            self.assertEqual(network.close(), [])


if __name__ == "__main__":
    unittest.main()
