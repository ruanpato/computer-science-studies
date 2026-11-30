"""Calls the two methods of the Hello resource, as Flask-RESTful does, and prints what they return."""

import sys

sys.path.insert(0, ".")

from resources.hello import Hello

for method in ("get", "post"):
    try:
        print(f"{method}: {getattr(Hello(), method)()}")
    except Exception as error:
        print(f"{method}: {type(error).__name__}: {error}")
