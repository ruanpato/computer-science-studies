"""Imports each module of the API and prints whether it loads, or the error that stops it."""

import importlib
import sys

sys.path.insert(0, ".")

MODULES = [
    "config",
    "model",
    "app",
    "resources.hello",
    "resources.helpers.database",
    "resources.helpers.person_helper",
    "resources.models.person",
]

for name in MODULES:
    try:
        importlib.import_module(name)
        print(f"{name}: loads")
    except SyntaxError as error:
        print(f"{name}: SyntaxError: {error.msg}")
    except Exception as error:  # noqa: BLE001 - the test reports whatever stops the import
        print(f"{name}: {type(error).__name__}: {error}")
