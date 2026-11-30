"""Builds the application as run.py does and sends GET and POST to /api/Hello with the test client of Flask."""

import sys

sys.path.insert(0, ".")

from run import create_app

client = create_app("config").test_client()
for method in ("get", "post"):
    response = getattr(client, method)("/api/Hello")
    print(
        f"{method.upper()} /api/Hello: {response.status_code} {response.get_json(silent=True)}"
    )
