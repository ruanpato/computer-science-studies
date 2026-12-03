"""A page of the server party.test over HTTPS, in this computer, and clients that check who the server is.

The clients use the ssl module of Python, which is OpenSSL, with the test root as the only one that they trust. Nothing is
added to the roots of the system.
"""

import socket
import ssl
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import NamedTuple

from chain.certificate import Certificate

PAGE = "The party starts at eight. Bring ants.\n"
SECONDS = 60  # when something does not answer


class Page(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass


class Server(HTTPServer):
    """One connection at a time. A client that leaves during the handshake is nothing strange here."""

    def __init__(self, context: ssl.SSLContext) -> None:
        super().__init__(("127.0.0.1", 0), Page)  # any free port, and nobody from outside gets to it
        self.context = context

    def finish_request(self, request: socket.socket, client_address: tuple[str, int]) -> None:
        request.settimeout(SECONDS)
        try:
            with self.context.wrap_socket(request, server_side=True) as connection:
                super().finish_request(connection, client_address)
        except OSError:
            pass


@contextmanager
def serving(folder: Path, chain: str = "party-chain.crt") -> Iterator[int]:
    """A server with the key of the party and the certificates of a file. Gives its port."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(folder / chain, folder / "party.key")
    with Server(context) as server:
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join()


class Answer(NamedTuple):
    page: str | None
    refusal: str | None
    sent: list[Certificate]  # what the server sent, when the client did not refuse it


def visit(port: int, root: Path, host: str = "party.test") -> Answer:
    """Asks for the page as a client that trusts only the root in this file.

    Nobody has the name party.test, so the client connects to this computer and says which host it wants.
    """
    context = ssl.create_default_context(cafile=root)
    with socket.create_connection(("127.0.0.1", port), timeout=SECONDS) as plain:
        try:
            with context.wrap_socket(plain, server_hostname=host) as connection:
                sent = [Certificate(data) for data in connection.get_unverified_chain()]
                client = HTTPConnection(host, port)
                client.sock = connection
                client.request("GET", "/")
                return Answer(client.getresponse().read().decode(), None, sent)
        except ssl.SSLCertVerificationError as error:
            return Answer(None, error.verify_message, [])
