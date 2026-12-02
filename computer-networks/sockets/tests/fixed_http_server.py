"""An HTTP server on 127.0.0.1 whose responses are fixed, byte for byte, for the tests and the demonstration.

A request names a response by its path. The header "X-Piece-Size: N" asks for the response in pieces of N
bytes, each one in a send() of its own.

    python3 tests/fixed_http_server.py        prints "listening on 127.0.0.1:PORT (http)" and serves until SIGTERM
"""

from __future__ import annotations

import signal
import socket
import socketserver
import sys

MENU = b"capivara burger\nsuco de caju\npastel de vento, extra vento\n"

#: Complete responses.
RESPONSES: dict[str, bytes] = {
    "/": b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 58\r\n\r\n" + MENU,
    "/teapot": b"HTTP/1.1 418 I'm a teapot\r\nContent-Type: text/plain\r\nContent-Length: 41\r\n\r\n"
    b"The coffee of this house is made of tea.\n",
    "/chunked": b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nTransfer-Encoding: chunked\r\n\r\n"
    b"10\r\ncapivara burger\n\r\nD;flavour=caju\r\nsuco de caju\n\r\n"
    b"1d\r\npastel de vento, extra vento\n\r\n0\r\nX-Wind: extra\r\n\r\n",
    "/until-close": b"HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\n" + MENU,
    "/empty": b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n",
    "/no-content": b"HTTP/1.1 204 No Content\r\nX-Reason: the kitchen is closed\r\n\r\n",
    "/not-modified": b"HTTP/1.1 304 Not Modified\r\nContent-Length: 58\r\n\r\n",
    "/moved": b"HTTP/1.1 301 Moved Permanently\r\nLocation: /\r\nContent-Length: 0\r\n\r\n",
    "/no-reason": b"HTTP/1.1 200 \r\nContent-Length: 3\r\n\r\noi\n",
    "/same-length-twice": b"HTTP/1.1 200 OK\r\nContent-Length: 3\r\nContent-Length: 3\r\n\r\noi\n",
    "/spaces-around-values": b"HTTP/1.1 200 OK\r\nX-Capybara: \t  calm \t\r\ncontent-LENGTH:3\r\n\r\noi\n",
    "/every-byte": b"HTTP/1.1 200 OK\r\nContent-Length: 256\r\n\r\n" + bytes(range(256)),
    "/large": b"HTTP/1.1 200 OK\r\nContent-Length: 300000\r\n\r\n" + bytes(i * i % 251 for i in range(300000)),
    "/continue-first": b"HTTP/1.1 100 Continue\r\n\r\nHTTP/1.1 200 OK\r\nContent-Length: 3\r\n\r\noi\n",
}

#: Complete too, but http.client takes any 1xx response other than 100 for the final one.
HINTS_FIRST = b"HTTP/1.1 103 Early Hints\r\nLink: </menu.css>\r\n\r\nHTTP/1.1 200 OK\r\nContent-Length: 3\r\n\r\noi\n"

#: Responses that break the protocol, and what the client has to say about each one.
BROKEN: dict[str, tuple[bytes, str]] = {
    "/nothing": (b"", "before the end of the headers"),
    "/half-a-header": (b"HTTP/1.1 200 OK\r\nContent-Le", "before the end of the headers"),
    "/not-http": (b"220 capivara.example ESMTP\r\n\r\n", "not the status line"),
    "/short-body": (b"HTTP/1.1 200 OK\r\nContent-Length: 58\r\n\r\ncapivara", "8 of the 58 bytes"),
    "/lengths-disagree": (
        b"HTTP/1.1 200 OK\r\nContent-Length: 3\r\nContent-Length: 4\r\n\r\noi!\n",
        "two Content-Length headers disagree",
    ),
    "/negative-length": (b"HTTP/1.1 200 OK\r\nContent-Length: -1\r\n\r\n", "Content-Length is not a number"),
    "/huge-length": (
        b"HTTP/1.1 200 OK\r\nContent-Length: 9" + b"9" * 40 + b"\r\n\r\n",
        "Content-Length is not a number",
    ),
    "/no-last-chunk": (
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n2\r\noi\r\n",
        "before the last chunk, after 2 bytes",
    ),
    "/bad-chunk-size": (
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\npastel\r\noi\r\n0\r\n\r\n",
        "size of a chunk is not a hexadecimal number",
    ),
    "/long-chunk": (
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n2\r\noi!\r\n0\r\n\r\n",
        "a chunk is longer than its size says",
    ),
    "/gzip": (
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: gzip, chunked\r\n\r\n0\r\n\r\n",
        "transfer coding 'gzip, chunked' is not known",
    ),
    "/endless-headers": (
        b"HTTP/1.1 200 OK\r\n" + b"X-Pastel: vento\r\n" * 8000 + b"\r\n",
        "headers are larger than 65536 bytes",
    ),
}

#: A path that the server takes and never answers.
SILENT = "/silent"

NOT_FOUND = (
    b"HTTP/1.1 404 Not Found\r\nContent-Type: text/plain\r\nContent-Length: 26\r\n\r\nno such dish on the menu.\n"
)


def response_for(path: str) -> bytes:
    if path == "/hints-first":
        return HINTS_FIRST
    if path in BROKEN:
        return BROKEN[path][0]
    return RESPONSES.get(path, NOT_FOUND)


class Handler(socketserver.BaseRequestHandler):
    server: FixedServer

    def handle(self) -> None:
        self.request.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        request = b""
        while b"\r\n\r\n" not in request:
            piece = self.request.recv(4096)
            if not piece:
                return
            request += piece
        self.server.requests.append(request)
        lines = request.decode("latin-1").split("\r\n")
        path = lines[0].split(" ")[1]
        if path == SILENT:
            self.request.recv(1)  # returns when the client gives up and closes
            return
        response = response_for(path)
        size = next((int(line.split(":")[1]) for line in lines if line.startswith("X-Piece-Size:")), len(response))
        try:
            for start in range(0, len(response), max(size, 1)):
                self.request.sendall(response[start : start + size])
        except OSError:
            pass  # the client found a mistake in the response and closed before the end


class FixedServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), Handler)
        self.requests: list[bytes] = []
        self.port: int = self.server_address[1]


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    with FixedServer() as server:
        print(f"listening on 127.0.0.1:{server.port} (http)", flush=True)
        server.serve_forever()
