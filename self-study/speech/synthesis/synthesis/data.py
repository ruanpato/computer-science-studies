"""Where the voices are, once tools/fetch_dataset.py has put them in data/, and the sentences they say."""

from pathlib import Path

from synthesis.siblings import recogniser_data

WORK = Path(__file__).resolve().parents[1]
BUILD = WORK / "build"
VOICES = BUILD / "voices"  # one folder per engine, written by the scripts
SENTENCES = WORK / "samples" / "sentences.txt"

PIPER = ("piper-cadu-voice", "piper-cadu-config")
COQUI = ("coqui-pt-voice", "coqui-pt-tokens")

DataError = recogniser_data.DataError
fetch_hint = recogniser_data.fetch_hint
missing = recogniser_data.missing


def require(names: tuple[str, ...]) -> list[Path]:
    """The files of some datasets, or an error that says how to fetch all that are missing."""
    absent = missing(names)
    if absent:
        raise DataError(f"not in data/: {', '.join(absent)}. {fetch_hint(absent)}")
    return [recogniser_data.require(name) for name in names]


def sentences() -> list[str]:
    return SENTENCES.read_text(encoding="utf-8").splitlines()
