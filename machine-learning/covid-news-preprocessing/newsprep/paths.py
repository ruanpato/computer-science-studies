"""Where the work finds its files, and the check of each fetched file against its SHA-256.

The collection and WordNet are fetched by tools/fetch_dataset.py into data/ at the root of the repository,
which Git ignores; the processed collection is written next to them, in data/cbc-covid-news-processed/.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent
DATA = ROOT / "data"
SAMPLES = WORK / "samples"
SAMPLE_COLLECTION = SAMPLES / "capybara-courier.csv"
SAMPLE_LEXICON = SAMPLES / "mini-lexicon.txt"
PROCESSED = DATA / "cbc-covid-news-processed"


@dataclass(frozen=True)
class Dataset:
    name: str
    path: Path
    sha256: str
    what: str

    @property
    def fetch(self) -> str:
        return f"uv run tools/fetch_dataset.py {self.name}"


COLLECTION = Dataset(
    "cbc-covid-news",
    DATA / "cbc-covid-news" / "cbc_news.csv",
    "aa35306cb07a19aa813dc9ebba7e714e407f5056376fdc84239d591720e4bf3f",
    "the CBC news collection about COVID-19",
)
WORDNET = Dataset(
    "wordnet",
    DATA / "wordnet" / "WordNet-3.0.tar.gz",
    "640db279c949a88f61f851dd54ebbb22d003f8b90b85267042ef85a3781d3a52",
    "WordNet 3.0",
)


class DatasetMissing(Exception):
    def __init__(self, dataset: Dataset, path: Path) -> None:
        super().__init__(
            f"{dataset.what} is not at {path}; fetch it from the root of the repository with: {dataset.fetch}"
        )
        self.dataset = dataset


class DatasetChanged(Exception):
    pass


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checked(dataset: Dataset, path: Path | None = None) -> Path:
    """The path of a fetched file whose SHA-256 is the registered one; DatasetMissing or DatasetChanged
    otherwise. A path other than the registered one is accepted only with the same SHA-256."""
    path = path or dataset.path
    if not path.is_file():
        raise DatasetMissing(dataset, path)
    digest = sha256_of(path)
    if digest != dataset.sha256:
        raise DatasetChanged(
            f"{path} has the SHA-256 {digest}, not {dataset.sha256}; fetch it again with: "
            f"{dataset.fetch} --force"
        )
    return path


def available(dataset: Dataset) -> bool:
    return dataset.path.is_file()
