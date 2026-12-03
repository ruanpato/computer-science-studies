"""The listening protocol: files without names, a sheet to fill in, and the count of the answers.

The order is drawn, the files are numbered, and key.json, which says who spoke, is opened only at the end. Each
file gets two marks from 1 to 5, one for how easy the words were to understand and one for how much the voice
sounded like a person, before the sentence is read on the sheet of the next one.
"""

import csv
import json
import statistics
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from synthesis import data
from synthesis.engines import Speech
from synthesis.siblings import wav

QUESTIONS = ("understood", "natural")
SHEET = "sheet.csv"
KEY = "key.json"
PEAK = 0.5


def prepare(
    voices: dict[str, list[Speech]], chosen: Sequence[int], folder: Path, seed: int
) -> int:
    """Writes the numbered files, the empty sheet and the key; every voice says every chosen sentence."""
    folder.mkdir(parents=True, exist_ok=True)
    items = [(name, k) for name in voices for k in chosen]
    order = np.random.default_rng(seed).permutation(len(items))
    key = {}
    for number, at in enumerate(order, start=1):
        name, k = items[at]
        speech = voices[name][k]
        peak = float(np.max(np.abs(speech.samples))) or 1.0
        label = f"{number:03}"
        wav.write(folder / f"{label}.wav", speech.rate, PEAK * speech.samples / peak)
        key[label] = {"engine": name, "sentence": k + 1}
    (folder / KEY).write_text(json.dumps(key, indent=1), encoding="utf-8")
    with (folder / SHEET).open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(
            [["file", *QUESTIONS], *([label, "", ""] for label in key)]
        )
    return len(items)


def tally(sheet: Path, key: Path) -> dict[str, dict[str, list[int]]]:
    """The marks of each engine for each question; an unfinished sheet is an error that names the file."""
    names = json.loads(key.read_text(encoding="utf-8"))
    marks: dict[str, dict[str, list[int]]] = {}
    with sheet.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            label = row["file"]
            if label not in names:
                raise data.DataError(f"{sheet.name}: no file {label} in {key.name}")
            for question in QUESTIONS:
                text = (row[question] or "").strip()
                if text not in ("1", "2", "3", "4", "5"):
                    raise data.DataError(
                        f"{sheet.name}: {label} needs a mark from 1 to 5 under {question!r}"
                    )
                found = marks.setdefault(
                    names[label]["engine"], {q: [] for q in QUESTIONS}
                )
                found[question].append(int(text))
    return marks


def summary(values: Sequence[int]) -> tuple[float, float]:
    """The mean and the standard error, 0 with a single mark."""
    error = statistics.stdev(values) / len(values) ** 0.5 if len(values) > 1 else 0.0
    return statistics.fmean(values), error
