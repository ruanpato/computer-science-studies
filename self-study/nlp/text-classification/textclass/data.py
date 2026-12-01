"""The labelled texts: the Sentiment Labelled Sentences of the UCI repository, and the sample of the work.

The UCI file is a zip archive fetched by tools/fetch_dataset.py into data/, outside Git. It holds three text
files, one per site the sentences were taken from (amazon_cells, imdb, yelp), each with 500 positive and
500 negative sentences; a line is the sentence, a tab and the score, 1 for positive and 0 for negative.
"""

import hashlib
import zipfile
from dataclasses import dataclass
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent.parent
DATASET_NAME = "uci-sentiment-labelled-sentences"
DATASET = ROOT / "data" / DATASET_NAME / "sentiment-labelled-sentences.zip"
DATASET_SHA256 = "afc26626d710899948693e1a61405dce197f57ffa719fa1130d346b4cc095343"
FETCH = f"uv run tools/fetch_dataset.py {DATASET_NAME}"
SAMPLE = WORK / "samples" / "vila-marreca-reviews.tsv"
SOURCES = ("amazon_cells", "imdb", "yelp")
LABELS = {"0": "negative", "1": "positive"}


@dataclass(frozen=True)
class Document:
    text: str
    label: str
    source: str


class DatasetMissing(Exception):
    pass


class DatasetChanged(Exception):
    pass


def read_uci(path: Path = DATASET) -> list[Document]:
    """The 3,000 sentences of the archive, in the order of the files and of their lines."""
    if not path.is_file():
        raise DatasetMissing(str(path))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != DATASET_SHA256:
        raise DatasetChanged(f"{path} has the SHA-256 {digest}, not {DATASET_SHA256}")
    documents = []
    with zipfile.ZipFile(path) as archive:
        for source in SOURCES:
            raw = archive.read(f"sentiment labelled sentences/{source}_labelled.txt")
            for line in raw.decode("utf-8").split("\n"):
                if not line.strip():
                    continue
                text, _, score = line.rpartition("\t")
                documents.append(Document(text.strip(), LABELS[score.strip()], source))
    return documents


def read_tsv(path: Path = SAMPLE) -> list[Document]:
    """Lines of label, source and text separated by tabs; blank lines and lines starting with # are skipped."""
    if not path.is_file():
        raise DatasetMissing(str(path))
    documents = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            raise ValueError(
                f"{path.name}:{number}: expected label, source and text separated by tabs"
            )
        label, source, text = parts
        documents.append(Document(text.strip(), label.strip(), source.strip()))
    return documents


def load(path: Path | None = None, sample: bool = False) -> tuple[str, list[Document]]:
    """A name for the report and the documents: the sample, a .tsv file, or the UCI archive."""
    if sample:
        return "the sample reviews of Vila Marreca", read_tsv(SAMPLE)
    if path is not None and path.suffix == ".tsv":
        return f"the file {path.name}", read_tsv(path)
    path = path or DATASET
    return "the UCI Sentiment Labelled Sentences", read_uci(path)
