"""Puts the packages of the other works on the path of Python."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORKS = (
    "mathematics-for-computing/linear-algebra",
    "self-study/machine-learning/linear-regression",
    "self-study/machine-learning/logistic-and-naive-bayes",
    "self-study/machine-learning/model-validation",
    "self-study/machine-learning/trees-and-forests",
    "self-study/machine-learning/clustering-and-mixtures",
)


def add() -> None:
    for work in WORKS:
        folder = ROOT / work
        if not folder.is_dir():
            raise ModuleNotFoundError(
                f"{folder} is missing: this work runs the code of the others, so it needs the whole repository."
            )
        if str(folder) not in sys.path:
            sys.path.append(str(folder))
