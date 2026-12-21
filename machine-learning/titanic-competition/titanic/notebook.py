"""The notebook for Kaggle: the same package, written out by its first cell, then the commands of this work.

The rules of the competition ask that code shared in public be shared on Kaggle too, in a notebook of the
competition. write() builds that notebook (nbformat 4) from the files of this package as they are, so the
code on Kaggle is the code of the repository. On Kaggle the competition files are found under /kaggle/input;
the TITANIC_INPUT variable points elsewhere, and the cells write into the current folder.
"""

from __future__ import annotations

import json
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
MODULES = tuple(sorted(p.name for p in PACKAGE.glob("*.py")))
QUOTES = "'" * 3
REPOSITORY = "https://github.com/ruanpato/computer-science-studies/tree/main/machine-learning/titanic-competition"


def _source(text: str) -> list[str]:
    lines = text.splitlines(keepends=True)
    if lines and lines[-1].endswith("\n"):
        lines[-1] = lines[-1][:-1]
    return lines


def _markdown(index: int, text: str) -> dict[str, object]:
    return {
        "cell_type": "markdown",
        "id": f"cell-{index}",
        "metadata": {},
        "source": _source(text),
    }


def _code(index: int, text: str) -> dict[str, object]:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": f"cell-{index}",
        "metadata": {},
        "outputs": [],
        "source": _source(text),
    }


def package_files() -> dict[str, str]:
    files = {name: (PACKAGE / name).read_text(encoding="utf-8") for name in MODULES}
    for name, text in files.items():
        if QUOTES in text:
            raise ValueError(
                f"{name} holds three single quotes, which would end the string of the notebook"
            )
    return files


def cells(model: str) -> list[dict[str, object]]:
    files = json.dumps(package_files(), indent=1, ensure_ascii=False)
    texts: list[tuple[str, str]] = [
        (
            "markdown",
            (
                "# Titanic: features, cross-validation and a submission\n\n"
                f"The code of [machine-learning/titanic-competition]({REPOSITORY}), shared here as the rules of "
                "the competition ask. On Kaggle this notebook is under the Apache 2.0 licence, as every public "
                "notebook there; in the repository the same code is under the MIT licence. The next cell writes "
                "the package `titanic` into the working folder; the cells after it run its commands: the "
                "description of the lists, the comparison of models by stratified cross-validation, and the "
                "submission file."
            ),
        ),
        (
            "code",
            (
                "import json, sys\nfrom pathlib import Path\n\n"
                f"FILES = json.loads(r{QUOTES}{files}{QUOTES})\n\n"
                "package = Path.cwd() / 'titanic-competition' / 'titanic'\n"
                "package.mkdir(parents=True, exist_ok=True)\n"
                "for name, text in FILES.items():\n"
                "    (package / name).write_text(text, encoding='utf-8')\n"
                "sys.path.insert(0, str(package.parent))\n"
                "print(f'wrote {len(FILES)} modules into {package}')"
            ),
        ),
        (
            "code",
            (
                "import os\n\n"
                "from titanic import cli\n\n"
                "INPUT = next(p.parent for p in sorted(Path(os.environ.get('TITANIC_INPUT', '/kaggle/input')).rglob('train.csv')))\n"
                f"MODEL = {model!r}\n"
                "DATA = ['--data', str(INPUT)]\n"
                "print('competition files in', INPUT)"
            ),
        ),
        (
            "markdown",
            "## The lists\n\nThe empty fields and survival by each main variable; the files are checked against their SHA-256 first.",
        ),
        ("code", "assert cli.main(['--no-color', 'describe', *DATA]) == 0"),
        (
            "markdown",
            (
                "## The models\n\nEvery model in a scikit-learn pipeline that fills the empty fields, derives the "
                "features and encodes them inside each training fold; stratified 5-fold cross-validation repeated "
                "5 times, seed 67."
            ),
        ),
        ("code", "assert cli.main(['--no-color', 'compare', *DATA]) == 0"),
        (
            "markdown",
            "## The submission\n\nThe chosen model fitted on the whole training list; the file is checked against the format before it is written out.",
        ),
        (
            "code",
            "assert cli.main(['--no-color', 'predict', *DATA, '--model', MODEL, '--out', 'submission.csv']) == 0",
        ),
    ]
    return [
        (_markdown if kind == "markdown" else _code)(i, text)
        for i, (kind, text) in enumerate(texts, start=1)
    ]


def notebook(model: str) -> dict[str, object]:
    return {
        "cells": cells(model),
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def write(path: Path, model: str) -> int:
    """Writes the notebook and returns the number of its cells."""
    data = notebook(model)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return len(data["cells"])  # type: ignore[arg-type]
