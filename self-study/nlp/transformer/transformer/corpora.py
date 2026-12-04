"""The texts that a model can learn: the bulletins of the village, made by a grammar, and the ten novels of Machado de
Assis, from the collection of his works that NLTK distributes."""

import re
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from transformer import village

WORK = Path(__file__).resolve().parents[1]
ROOT = WORK.parents[2]
FETCH = "uv run tools/fetch_dataset.py machado"

# The novels by the name of their file, in the order of publication.
NOVELS = {
    "marm01": "Ressurreição",
    "marm02": "A Mão e a Luva",
    "marm03": "Helena",
    "marm04": "Iaiá Garcia",
    "marm05": "Memórias Póstumas de Brás Cubas",
    "marm06": "Casa Velha",
    "marm07": "Quincas Borba",
    "marm08": "Dom Casmurro",
    "marm09": "Esaú e Jacó",
    "marm10": "Memorial de Aires",
}
VALIDATION, TEST = "marm06", "marm10"


class DatasetMissing(Exception):
    pass


@dataclass(frozen=True)
class Corpus:
    """The texts of each part. The training part teaches, the validation part chooses, and the test part measures once."""

    name: str
    train: list[str]
    validation: list[str]
    test: list[str]


def village_corpus() -> Corpus:
    return Corpus("the bulletins of Vila Marreca", *village.bulletins())


def clean(raw: str) -> str:
    """A novel with one paragraph per line. The file opens with a few lines about the edition, up to the paragraphs that say
    where it was first published, and ends with the word FIM; neither is part of the novel. The lines of a paragraph are
    broken at a fixed width, and some files write the dash of a dialogue as two hyphens."""
    paragraphs = [" ".join(part.split()) for part in re.split(r"\n\s*\n", raw)]
    edition = [
        i for i, text in enumerate(paragraphs[:12]) if text.startswith("Publicado")
    ]
    kept = [text for text in paragraphs[edition[-1] + 1 :] if text]
    if kept[-1].casefold() == "fim":
        kept.pop()
    return re.sub(r"--+", "—", "\n".join(kept))


def machado_corpus() -> Corpus:
    path = ROOT / "data" / "machado" / "machado.zip"
    if not path.is_file():
        raise DatasetMissing("the novels are not at data/machado/machado.zip")
    with zipfile.ZipFile(path) as archive:
        novels = {
            name: clean(archive.read(f"machado/romance/{name}.txt").decode("cp1252"))
            for name in NOVELS
        }
    train = [text for name, text in novels.items() if name not in (VALIDATION, TEST)]
    return Corpus(
        "the novels of Machado de Assis", train, [novels[VALIDATION]], [novels[TEST]]
    )


CORPORA: dict[str, Callable[[], Corpus]] = {
    "village": village_corpus,
    "machado": machado_corpus,
}
