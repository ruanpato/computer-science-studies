"""python -m retrieval: the terminal interface of retrieval.cli."""

import io
import sys

try:
    from retrieval.cli import main
except ImportError as error:
    if (error.name or "").split(".")[0] != "ptindex":
        raise
    print(
        "This work ranks on the index of information-retrieval/inverted-index. Put that folder on the path, "
        "for example from this folder: PYTHONPATH=../inverted-index python -m retrieval, or run the command "
        "in the container with ./run.",
        file=sys.stderr,
    )
    sys.exit(3)

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8")  # also when Windows writes to a file
sys.exit(main())
