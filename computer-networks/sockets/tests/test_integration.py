"""Runs the servers and the clients as processes on 127.0.0.1 and checks what they exchange.

BUILD names the folder of the programs (default: build). No test sleeps for a fixed time: each one waits for a
line, for bytes or for the end of a process, and LIMIT is only how long it waits before it calls that a failure.
"""

from __future__ import annotations

import http.client
import os
import random
import selectors
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fixed_http_server import BROKEN, RESPONSES, SILENT, FixedServer  # noqa: E402

WORK = Path(__file__).resolve().parent.parent
BUILD = WORK / os.environ.get("BUILD", "build")
DESIGNS = ["poll", "processes", "threads"]
LIMIT = 120.0
LIMIT_MS = str(int(LIMIT * 1000))
LARGEST_PAYLOAD = 65503


class Server:
    """A server of this work in a process of its own, with the lines that it prints."""

    def __init__(self, program: str, *options: str, wrapper: list[str] | None = None) -> None:
        command = [*(wrapper or []), str(BUILD / program), *options]
        self.process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.lines: list[str] = []
        self.pending = b""
        self.end: tuple[int, str] | None = None
        first = self.wait_for("listening on 127.0.0.1:")
        self.port = int(first.split(":")[1].split()[0])

    def wait_for(self, start: str) -> str:
        """Reads what the server prints until a line starts with the text."""
        assert self.process.stdout is not None
        deadline = time.monotonic() + LIMIT
        with selectors.DefaultSelector() as selector:
            selector.register(self.process.stdout, selectors.EVENT_READ)
            while True:
                while b"\n" in self.pending:
                    line, self.pending = self.pending.split(b"\n", 1)
                    self.lines.append(line.decode())
                    if self.lines[-1].startswith(start):
                        return self.lines[-1]
                if not selector.select(max(0.0, deadline - time.monotonic())):
                    raise AssertionError(f"no line '{start}' in {LIMIT} s; the server printed {self.lines}")
                data = os.read(self.process.stdout.fileno(), 65536)
                if not data:
                    raise AssertionError(f"the server ended; it printed {self.lines}, {self.process.communicate()}")
                self.pending += data

    def stop(self) -> tuple[int, str]:
        """Asks the server to stop and returns its exit status and what it wrote to the standard error."""
        if self.end is not None:
            return self.end
        self.process.send_signal(signal.SIGTERM)
        try:
            output, errors = self.process.communicate(timeout=LIMIT)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.communicate()
            raise AssertionError("the server did not stop after SIGTERM") from None
        self.lines += (self.pending + output).decode().splitlines()
        self.end = self.process.returncode, errors.decode()
        return self.end


def run(program: str, *arguments: str, stdin: bytes = b"") -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [str(BUILD / program), *arguments], input=stdin, capture_output=True, timeout=LIMIT, check=False
    )


def connect(port: int) -> socket.socket:
    return socket.create_connection(("127.0.0.1", port), timeout=LIMIT)


def receive_exactly(connection: socket.socket, length: int) -> bytes:
    data = b""
    while len(data) < length:
        piece = connection.recv(length - len(data))
        if not piece:
            break
        data += piece
    return data


class WorkTest(unittest.TestCase):
    """Starts servers that are stopped, and checked for a clean end, after the test."""

    maxDiff = None

    def setUp(self) -> None:
        self.random = random.Random(self.id())

    def start(self, program: str, *options: str) -> Server:
        server = Server(program, *options)
        self.addCleanup(self.check_clean_end, server)
        return server

    def check_clean_end(self, server: Server) -> None:
        status, errors = server.stop()
        self.assertEqual((status, errors), (0, ""))
        self.assertTrue(server.lines[-1].startswith("stopped after "), server.lines[-1])

    def assertRan(self, result: subprocess.CompletedProcess[bytes], output: bytes) -> None:
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        # Not assertEqual: the difference between two megabytes of random bytes is not worth printing.
        self.assertTrue(result.stdout == output, f"{len(result.stdout)} bytes came back, {len(output)} were expected")

    def assertFailed(self, result: subprocess.CompletedProcess[bytes], status: int, reason: str) -> None:
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertIn(reason, result.stderr.decode())


class TcpEchoTest(WorkTest):
    def each_design(self, *options: str):
        for design in DESIGNS:
            with self.subTest(design=design):
                yield self.start("tcp_echo_server", "--design", design, *options)

    def test_random_payloads(self) -> None:
        """Random bytes of many sizes come back equal, through every design of the server."""
        for server in self.each_design():
            for size in [0, 1, 2, 4095, 4096, 4097, 70000, 1 << 20]:
                payload = self.random.randbytes(size)
                self.assertRan(run("tcp_echo_client", str(server.port), stdin=payload), payload)

    def test_more_than_the_buffers_hold(self) -> None:
        """A client that sends 16 MiB does not stop half way, because it reads while it sends."""
        payload = self.random.randbytes(1 << 24)
        for server in self.each_design():
            result = run("tcp_echo_client", "--timeout", LIMIT_MS, str(server.port), stdin=payload)
            self.assertRan(result, payload)

    def test_messages(self) -> None:
        """Each message of the command line comes back on a line of its own."""
        for server in self.each_design():
            result = run("tcp_echo_client", str(server.port), "oi", "", "two words", "água de coco")
            self.assertRan(result, "oi\n\ntwo words\nágua de coco\n".encode())

    def test_a_silent_client_does_not_hold_the_others(self) -> None:
        """Eight clients are connected; the last one gets its echo while the first seven say nothing."""
        for server in self.each_design():
            clients = [connect(server.port) for _ in range(8)]
            for number, client in reversed(list(enumerate(clients))):
                message = f"client {number}".encode()
                client.sendall(message)
                self.assertEqual(receive_exactly(client, len(message)), message)
            for client in clients:
                client.close()

    def test_clients_at_the_same_time(self) -> None:
        """Twelve clients send different bytes at the same time and each one gets its own back."""
        for server in self.each_design():
            payloads = [self.random.randbytes(200000 + i) for i in range(12)]
            results: list[subprocess.CompletedProcess[bytes] | None] = [None] * len(payloads)

            def client(i: int, port: int = server.port) -> None:
                results[i] = run("tcp_echo_client", "--timeout", LIMIT_MS, str(port), stdin=payloads[i])

            threads = [threading.Thread(target=client, args=(i,)) for i in range(len(payloads))]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            for payload, result in zip(payloads, results, strict=True):
                assert result is not None
                self.assertRan(result, payload)

    def test_more_clients_than_places(self) -> None:
        """The server has 128 places: client 129 waits in the queue and is served when another one leaves."""
        for server in self.each_design():
            clients = [connect(server.port) for _ in range(129)]
            for client in clients:
                client.sendall(b"oi")
            for client in clients[:128]:
                self.assertEqual(receive_exactly(client, 2), b"oi")
            server.wait_for("client 128:")
            clients[5].close()
            self.assertEqual(receive_exactly(clients[128], 2), b"oi")
            for client in clients:
                client.close()

    def test_a_client_that_disappears(self) -> None:
        """A client that resets its connection in the middle of an echo does not disturb the next one."""
        for server in self.each_design():
            client = connect(server.port)
            client.sendall(b"goodbye" * 1000)
            client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            client.close()  # with a linger time of zero, close() sends RST
            self.assertRan(run("tcp_echo_client", str(server.port), "still there?"), b"still there?\n")

    def test_stops_with_clients_connected(self) -> None:
        """SIGTERM stops the server even when a client is connected, and the client sees the end."""
        for design in DESIGNS:
            with self.subTest(design=design):
                server = Server("tcp_echo_server", "--design", design)
                client = connect(server.port)
                client.sendall(b"oi")
                self.assertEqual(receive_exactly(client, 2), b"oi")
                self.check_clean_end(server)
                self.assertEqual(client.recv(1), b"")
                client.close()

    def test_bytes_have_no_borders(self) -> None:
        """A server that takes 5 bytes at a time still returns all 12: the rest waits for the next recv()."""
        for server in self.each_design("--buffer", "5", "--trace"):
            self.assertRan(run("tcp_echo_client", str(server.port), "agua de coco"), b"agua de coco\n")
            server.wait_for("client 1: closed after 12 bytes")
            received = [int(line.split()[4]) for line in server.lines if "recv() gave" in line]
            self.assertEqual(sum(received), 12)
            self.assertLessEqual(max(received), 5)

    def test_server_that_is_not_there(self) -> None:
        """A port where nobody listens is refused at once, with a hint."""
        with socket.socket() as reserved:
            reserved.bind(("127.0.0.1", 0))  # taken, and not listening
            result = run("tcp_echo_client", str(reserved.getsockname()[1]), "oi")
        self.assertFailed(result, 1, "Connection refused. Is the server running")

    def test_server_that_is_silent_or_leaves(self) -> None:
        """The client gives up on a server that never answers, and notices one that closes before the end."""
        with socket.create_server(("127.0.0.1", 0)) as listener:
            port = str(listener.getsockname()[1])
            result = run("tcp_echo_client", "--timeout", "50", port, "oi")
            self.assertFailed(result, 1, "silent for 50 ms")
            result = run("tcp_echo_client", "--timeout", "50", port, stdin=b"oi")
            self.assertFailed(result, 1, "silent for 50 ms")
            for arguments, stdin in [(["oi!"], b""), ([], b"oi!")]:
                client = threading.Thread(
                    target=lambda a=arguments, s=stdin: results.append(
                        run("tcp_echo_client", "--timeout", LIMIT_MS, port, *a, stdin=s)
                    )
                )
                results: list[subprocess.CompletedProcess[bytes]] = []
                client.start()
                listener.settimeout(LIMIT)
                while True:  # the two clients that gave up are still in the queue
                    connection, _ = listener.accept()
                    if receive_exactly(connection, 3) == b"oi!":
                        break
                    connection.close()
                connection.sendall(b"oi")
                connection.close()
                client.join()
                self.assertFailed(results[0], 1, "closed the connection before the whole echo came")


class UdpEchoTest(WorkTest):
    #: Enough tries for a machine so busy that a server on localhost takes seconds to answer.
    PATIENT = ["--timeout", "2000", "--tries", "60"]

    def test_random_payloads(self) -> None:
        """Random bytes come back equal in datagrams of every size, up to the largest one that IPv4 allows."""
        server = self.start("udp_echo_server")
        for size in [1, 2, 1023, 1024, 1025, 9000, LARGEST_PAYLOAD]:
            payload = self.random.randbytes(size)
            result = run("udp_echo_client", *self.PATIENT, "--size", str(size), str(server.port), stdin=payload)
            self.assertRan(result, payload)
        payload = self.random.randbytes(200000)
        self.assertRan(run("udp_echo_client", *self.PATIENT, str(server.port), stdin=payload), payload)

    def test_messages(self) -> None:
        """Each message is one datagram, an empty one too."""
        server = self.start("udp_echo_server", "--trace")
        result = run("udp_echo_client", *self.PATIENT, str(server.port), "oi", "", "água de coco")
        self.assertRan(result, "oi\n\nágua de coco\n".encode())

    def test_clients_at_the_same_time(self) -> None:
        """Six clients share one socket of the server and each one gets its own bytes back."""
        server = self.start("udp_echo_server")
        payloads = [self.random.randbytes(50000 + i) for i in range(6)]
        clients = [
            subprocess.Popen(
                [str(BUILD / "udp_echo_client"), *self.PATIENT, str(server.port)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
            )
            for _ in payloads
        ]
        writers = []
        for client, payload in zip(clients, payloads, strict=True):
            writers.append(threading.Thread(target=self.write_and_close, args=(client.stdin, payload)))
            writers[-1].start()
        for client, payload in zip(clients, payloads, strict=True):
            assert client.stdout is not None
            self.assertTrue(client.stdout.read() == payload)
            client.stdout.close()
            self.assertEqual(client.wait(LIMIT), 0)
        for writer in writers:
            writer.join()

    @staticmethod
    def write_and_close(stream, payload: bytes) -> None:
        stream.write(payload)
        stream.close()

    def test_lost_datagrams_are_sent_again(self) -> None:
        """The server ignores every third datagram and every echo still comes, because the client tries again."""
        server = self.start("udp_echo_server", "--drop", "3")
        payload = self.random.randbytes(20 * 1000)
        result = run(
            "udp_echo_client", "--timeout", "200", "--tries", "300", "--size", "1000", str(server.port), stdin=payload
        )
        self.assertRan(result, payload)
        self.check_clean_end(server)
        self.assertNotIn(" 0 dropped", server.lines[-1])

    def test_silent_server(self) -> None:
        """Nobody answers: the client sends the same datagram as many times as it was told, then gives up."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as silent:
            silent.bind(("127.0.0.1", 0))
            silent.settimeout(LIMIT)
            start = time.monotonic()
            result = run("udp_echo_client", "--timeout", "60", "--tries", "4", str(silent.getsockname()[1]), "oi")
            self.assertGreaterEqual(time.monotonic() - start, 0.2)
            self.assertFailed(result, 1, "no echo of datagram 1 after 4 tries of 60 ms")
            datagrams = [silent.recv(100) for _ in range(4)]
            self.assertEqual(datagrams, [b"\0\0\0\1oi"] * 4)
            silent.setblocking(False)
            self.assertRaises(BlockingIOError, silent.recv, 100)

    def test_late_replies_are_ignored(self) -> None:
        """A server repeats the echo before: the client tells it by its number and waits for the right one."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as late:
            late.bind(("127.0.0.1", 0))
            late.settimeout(LIMIT)

            def serve() -> None:
                previous = b"x"
                for _ in range(3):
                    datagram, client = late.recvfrom(100)
                    for reply in (previous, b"", datagram):
                        late.sendto(reply, client)
                    previous = datagram

            thread = threading.Thread(target=serve)
            thread.start()
            arguments = ["--timeout", LIMIT_MS, "--trace", str(late.getsockname()[1])]
            result = run("udp_echo_client", *arguments, "one", "two", "three")
            thread.join()
        self.assertEqual((result.returncode, result.stdout), (0, b"one\ntwo\nthree\n"))
        self.assertIn(b"3 datagrams sent, 0 of them again, 6 replies ignored", result.stderr)

    def test_what_does_not_fit_is_lost(self) -> None:
        """A server that takes 9 bytes of each datagram loses the rest, which TCP would have kept."""
        server = self.start("udp_echo_server", "--buffer", "9", "--trace")
        result = run("udp_echo_client", *self.PATIENT, str(server.port), "agua de coco")
        self.assertFailed(result, 1, "the echo of datagram 1 has 5 bytes and 12 were sent")
        self.assertIn("the rest did not fit", server.wait_for("datagram 1 from"))

    def test_server_that_is_not_there(self) -> None:
        """A closed port answers with an ICMP error, which the client reports without waiting for the limit."""
        # Port 1 is below the ones that the system hands out, so the socket of the client cannot get it.
        result = run("udp_echo_client", "--timeout", LIMIT_MS, "1", "oi")
        self.assertFailed(result, 1, "no program is using that UDP port")


class HttpClientTest(WorkTest):
    server: FixedServer

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = FixedServer()
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def get(self, path: str, *options: str) -> subprocess.CompletedProcess[bytes]:
        return run("http_client", "--timeout", LIMIT_MS, *options, f"http://127.0.0.1:{self.server.port}{path}")

    def test_same_as_http_client_of_python(self) -> None:
        """Every fixed response is read as Python's http.client reads it, whatever the size of the pieces."""
        for path in [*RESPONSES, "/missing"]:
            connection = http.client.HTTPConnection("127.0.0.1", self.server.port, timeout=LIMIT)
            connection.request("GET", path)
            expected = connection.getresponse()
            body = expected.read()
            connection.close()
            version = "HTTP/1.1" if expected.version == 11 else "HTTP/1.0"
            lines = [f"{version} {expected.status} {expected.reason}"]
            lines += [f"{name}: {value.strip()}" for name, value in expected.getheaders()]
            head = "\n".join(lines).encode("latin-1") + b"\n\n"
            for options in [[], ["--header", "X-Piece-Size: 1", "--buffer", "3"], ["--header", "X-Piece-Size: 777"]]:
                if path == "/large" and "X-Piece-Size: 1" in options:
                    continue  # 300,000 send() calls show nothing that /every-byte does not
                with self.subTest(path=path, options=options):
                    self.assertRan(self.get(path, "--body", *options), body)
                    newline = b"" if body.endswith(b"\n") or not body else b"\n"
                    self.assertRan(self.get(path, *options), head + body + newline)

    def test_interim_responses(self) -> None:
        """103 Early Hints comes before the response and is not taken for it."""
        self.assertRan(self.get("/hints-first"), b"HTTP/1.1 200 OK\nContent-Length: 3\n\noi\n")

    def test_broken_responses(self) -> None:
        """A response that breaks the protocol is refused with the reason, and nothing of it is printed."""
        for path, (_, reason) in BROKEN.items():
            with self.subTest(path=path):
                result = self.get(path)
                self.assertFailed(result, 1, reason)
                self.assertEqual(result.stdout, b"")

    def test_silent_server(self) -> None:
        """A server that takes the request and never answers does not hold the client for ever."""
        self.assertFailed(self.get(SILENT, "--timeout", "50"), 1, "silent for 50 ms")

    def test_the_request(self) -> None:
        """The server gets the request line, the Host header and the added header, and nothing after them."""
        self.server.requests.clear()
        self.assertEqual(self.get("/menu?day=friday#top", "--header", "X-Hungry: very").returncode, 0)
        self.assertEqual(
            self.server.requests,
            [
                b"GET /menu?day=friday HTTP/1.1\r\n"
                b"Host: 127.0.0.1:%d\r\n"
                b"User-Agent: sockets-http-client\r\n"
                b"Accept: */*\r\n"
                b"Connection: close\r\n"
                b"X-Hungry: very\r\n\r\n" % self.server.port
            ],
        )

    def test_trace(self) -> None:
        """--trace writes the request and how the body ended to the standard error, apart from the body."""
        result = self.get("/chunked", "--trace", "--body")
        self.assertEqual(result.stdout, b"capivara burger\nsuco de caju\npastel de vento, extra vento\n")
        self.assertIn(b"> GET /chunked HTTP/1.1\n", result.stderr)
        self.assertIn(b"* body: 58 bytes, in 3 chunks\n", result.stderr)

    def test_host_names(self) -> None:
        """localhost is looked up, and an address that does not exist is reported."""
        result = run("http_client", "--body", f"http://localhost:{self.server.port}/no-reason")
        self.assertRan(result, b"oi\n")
        result = run("http_client", "http://capivara.invalid/")
        self.assertFailed(result, 1, "cannot connect to capivara.invalid port 80")


class CommandLineTest(WorkTest):
    def test_mistakes(self) -> None:
        """A wrong command line ends with status 2, says what is wrong and how to get help."""
        cases = {
            ("tcp_echo_server", "--design", "fibers"): "there is no design 'fibers'",
            ("tcp_echo_server", "--port", "70000"): "--port must be a number from 0 to 65535",
            ("tcp_echo_server", "--buffer", "0"): "--buffer must be",
            ("tcp_echo_server", "9000"): "'9000' is not expected",
            ("tcp_echo_client",): "the port of the server is missing",
            ("tcp_echo_client", "nine"): "the port must be a number",
            ("udp_echo_server", "--drop", "-1"): "--drop must be",
            ("udp_echo_client", "--tries", "2x", "9000"): "--tries must be",
            ("udp_echo_client",): "the port of the server is missing",
            ("http_client",): "give one URL",
            ("http_client", "https://capivara.example/"): "https needs TLS",
            ("http_client", "--header", "oi", "http://capivara.example/"): "--header takes 'Name: value'",
            ("http_client", "--pastel"): "the command line has a mistake",
            ("echo_benchmark",): "give the port",
        }
        for command, reason in cases.items():
            with self.subTest(command=command):
                result = run(*command)
                self.assertFailed(result, 2, reason)
                self.assertIn(f"Run {command[0]} --help", result.stderr.decode())

    def test_help(self) -> None:
        """--help describes each program and ends with status 0."""
        for program in ["tcp_echo_server", "tcp_echo_client", "udp_echo_server", "udp_echo_client"]:
            result = run(program, "--help")
            self.assertEqual((result.returncode, result.stderr), (0, b""))
            self.assertTrue(result.stdout.startswith(f"Usage: {program} [options]".encode()))

    def test_port_in_use(self) -> None:
        """A server on a port that is taken says so and what to try."""
        server = self.start("tcp_echo_server")
        result = run("tcp_echo_server", "--port", str(server.port))
        self.assertFailed(result, 1, f"cannot listen on port {server.port}: Address already in use. Try another")

    def test_benchmark(self) -> None:
        """The benchmark runs against both servers and prints a row of seven numbers."""
        for program, option in [("tcp_echo_server", []), ("udp_echo_server", ["--udp"])]:
            server = self.start(program)
            result = run(
                "echo_benchmark", *option, "--clients", "3", "--round-trips", "50", "--size", "100", str(server.port)
            )
            self.assertEqual((result.returncode, result.stderr), (0, b""))
            self.assertEqual([float(number) for number in result.stdout.split()][:2], [3, 100])
            self.assertEqual(len(result.stdout.split()), 7)


@unittest.skipIf(BUILD.name == "checked", "Valgrind does not run programs built with AddressSanitizer")
@unittest.skipIf(shutil.which("valgrind") is None, "valgrind is not installed")
class HelgrindTest(WorkTest):
    def test_threads_without_races(self) -> None:
        """Helgrind finds no data race in the design with threads while twelve clients come and go."""
        wrapper = ["valgrind", "--tool=helgrind", "--error-exitcode=9", "--quiet"]
        server = Server("tcp_echo_server", "--design", "threads", wrapper=wrapper)
        for _ in range(3):
            clients = [connect(server.port) for _ in range(4)]
            for client in clients:
                client.sendall(b"oi" * 3000)
            for client in clients:
                self.assertEqual(receive_exactly(client, 6000), b"oi" * 3000)
                client.close()
        self.check_clean_end(server)


if __name__ == "__main__":
    unittest.main()
