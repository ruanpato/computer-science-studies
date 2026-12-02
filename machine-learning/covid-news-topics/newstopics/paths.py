"""Where the work finds the processed collection and where it writes its models.

The collection is processed by machine-learning/covid-news-preprocessing into data/cbc-covid-news-processed/;
the model goes next to it, in data/cbc-covid-news-topics/. Git ignores the whole of data/.
"""

from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent
DATA = ROOT / "data"
PROCESSED = DATA / "cbc-covid-news-processed"
MODEL = DATA / "cbc-covid-news-topics"
SAMPLE_MODEL = WORK / "build" / "sample-topics"
LABELS = WORK / "labels.toml"

HOW_TO_PROCESS = (
    "from the root of the repository, fetch the files with 'uv run tools/fetch_dataset.py "
    "cbc-covid-news wordnet' and process them with './run machine-learning/covid-news-preprocessing "
    "run process'"
)


class CollectionMissing(Exception):
    def __init__(self, folder: Path) -> None:
        super().__init__(
            f"the processed collection is not at {folder}; {HOW_TO_PROCESS}"
        )


def processed_available(folder: Path = PROCESSED) -> bool:
    return (folder / "documents.jsonl").is_file() and (
        folder / "manifest.json"
    ).is_file()
