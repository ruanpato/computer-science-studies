"""Where the work finds its files, and the check of each fetched file against its SHA-256.

The collection, the rules of the stemmer and the stopword list are fetched by tools/fetch_dataset.py into
data/ at the root of the repository, which Git ignores. The index of the collection is written next to them.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent
DATA = ROOT / "data"
SAMPLES = WORK / "samples"
SAMPLE_COLLECTION = SAMPLES / "brejo-gazette.csv"
SAMPLE_RULES = SAMPLES / "mini-rules.rslp"
SAMPLE_STOPWORDS = SAMPLES / "mini-stopwords.txt"
INDEX = DATA / "juristcu-index"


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
    "juristcu-documents",
    DATA / "juristcu-documents" / "doc.csv",
    "5edd78a7e34457a015c345bbdca6b8fee3530423b29cdebfa9a907ce254300a8",
    "the document file of the JurisTCU collection",
)
RULES = Dataset(
    "rslp-portuguese",
    DATA / "rslp-portuguese" / "portuguese.rslp",
    "7f0f6d5b7b1419786f37fcbfcc51024eb6ff229bb5f35bd7ef85904a01614534",
    "the file of RSLP rules",
)
STOPWORDS = Dataset(
    "portuguese-stopwords",
    DATA / "portuguese-stopwords" / "portuguese_stop.txt",
    "1e3b65480bbc293597eeb2a6a84409ec166447a485014650e36a90d2805a0eea",
    "the Portuguese stopword list",
)
DATASETS = (COLLECTION, RULES, STOPWORDS)
FETCH_ALL = "uv run tools/fetch_dataset.py " + " ".join(d.name for d in DATASETS)


class DatasetMissing(Exception):
    def __init__(self, dataset: Dataset, path: Path) -> None:
        super().__init__(
            f"{dataset.what} is not at {path}; fetch it from the root of the repository with: "
            f"{dataset.fetch}\n(or add --sample to use the invented gazette of samples/)"
        )
        self.dataset = dataset


class DatasetChanged(Exception):
    pass


def shown(path: Path) -> str:
    """The path from the root of the repository, when it is inside it."""
    path = path.resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)


def sha256_of(path: Path) -> str:
    with open(path, "rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def checked(dataset: Dataset) -> Path:
    """The path of a fetched file whose SHA-256 is the registered one; DatasetMissing or DatasetChanged
    otherwise."""
    if not dataset.path.is_file():
        raise DatasetMissing(dataset, dataset.path)
    digest = sha256_of(dataset.path)
    if digest != dataset.sha256:
        raise DatasetChanged(
            f"{dataset.path} has the SHA-256 {digest}, not {dataset.sha256}; fetch it again with: "
            f"{dataset.fetch} --force"
        )
    return dataset.path


def available(*datasets: Dataset) -> bool:
    return all(dataset.path.is_file() for dataset in datasets)
