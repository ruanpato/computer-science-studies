"""Calls the two methods of the Hello resource, as Flask-RESTful does, and prints what they return."""

import sys

sys.path.insert(0, ".")

from resources.Hello import Hello  # noqa: E402 - the folder of the API is put on the path first

for method in ("get", "post"):
    try:
        print(f"{method}: {getattr(Hello(), method)()}")
    except Exception as error:  # noqa: BLE001 - the test reports whatever stops the call
        print(f"{method}: {type(error).__name__}: {error}")
