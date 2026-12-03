"""A STRIPS planner with forward search, on the search algorithms of artificial-intelligence/search-and-games."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH = ROOT.parent / "search-and-games"

if not (SEARCH / "searchgames" / "search.py").is_file():
    raise ImportError(
        f"the planner uses the search algorithms of {SEARCH}, which is not there; "
        "run it inside a full copy of the repository"
    )
if str(SEARCH) not in sys.path:
    sys.path.append(str(SEARCH))
