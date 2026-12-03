"""Reads X.509 certificates and verifies a chain of them, up to a root that the reader trusts. For study only.

- der: reads the bytes, where everything is a tag, a length and a content;
- certificate: the fields of a certificate and of a list of revoked certificates;
- signature: an RSA signature, with the power of mathematics-for-computing/discrete-mathematics;
- verify: the way from a certificate to a root, and everything that each step has to satisfy;
- cases: certificates that have to be refused or accepted, and what openssl says of each one;
- https: a server with the test certificate, and clients that check it;
- report, cli and demo: the terminal interface.

Everything uses the standard library. Only the scripts of openssl/ make keys and certificates, when they are asked to.
"""

import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
DISCRETE = WORK.parents[1] / "mathematics-for-computing/discrete-mathematics"

if str(DISCRETE) not in sys.path:
    sys.path.insert(0, str(DISCRETE))
