"""python -m headline_search: the terminal interface of headline_search.cli."""

import io
import sys

try:
    from headline_search.cli import main
except ImportError as error:
    if (error.name or "").split(".")[0] not in ("ptindex", "retrieval"):
        raise
    print(
        "This work uses the packages of information-retrieval/inverted-index and "
        "information-retrieval/retrieval-models. Put both folders in PYTHONPATH, as the README shows, or run "
        "the command in the container with ./run.",
        file=sys.stderr,
    )
    sys.exit(3)

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8")  # also when Windows writes to a file
sys.exit(main())
