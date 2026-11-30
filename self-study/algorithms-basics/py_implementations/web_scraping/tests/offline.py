"""Runs a program of this folder with requests.get answered by the pages of tests/pages/, without the network.

    python tests/offline.py <program> [arguments...]

A request for https://host/path reads tests/pages/host_path.html; a page that is not there stops the program
with FileNotFoundError, so a test never reaches the network.
"""

import pathlib
import runpy
import sys

import requests

PAGES = pathlib.Path(__file__).parent / "pages"


class RecordedPage:
    """The part of a response that the programs read."""

    def __init__(self, text: str) -> None:
        self.text = text


def recorded_get(url: str, *args: object, **kwargs: object) -> RecordedPage:
    name = url.split("//", 1)[1].strip("/").replace("/", "_") + ".html"
    return RecordedPage((PAGES / name).read_text(encoding="utf-8"))


requests.get = recorded_get
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
