"""python -m regression: the terminal interface of regression.cli."""

import sys

try:
    from regression.cli import main
except ImportError as error:
    if (error.name or "").split(".")[0] != "linear_algebra":
        raise
    print(
        "This work solves its systems with the linear algebra of mathematics-for-computing/linear-algebra. "
        "Put that folder on the path, for example from this folder: "
        "PYTHONPATH=../../../mathematics-for-computing/linear-algebra python -m regression, "
        "or run the command in the container with ./run.",
        file=sys.stderr,
    )
    sys.exit(3)

sys.exit(main())
