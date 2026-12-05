"""The models of the small tasks, trained once for all the tests."""

import sys
from functools import cache
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

from seqtasks.models import SMALL_SIZES, Model, trained
from seqtasks.tasks import SMALL


@cache
def small_model(name: str, kind: str = "learned") -> Model:
    return trained(SMALL[name], kind, SMALL_SIZES[name], threads=2)[0]
