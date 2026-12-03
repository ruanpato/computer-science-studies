"""Where the models and the recordings are, once tools/fetch_dataset.py has put them in data/.

The recordings are the development part of FLEURS in Brazilian Portuguese. Most of its sentences were read by
more than one person; `recordings` takes the first reading of each sentence, in the order of the table, so that
no sentence counts twice. The converted recordings are kept in build/, which Git ignores.
"""

import tarfile
import zipfile
from dataclasses import dataclass
from pathlib import Path

from recognition import audio
from recognition.siblings import wav

WORK = Path(__file__).resolve().parents[1]
ROOT = WORK.parents[2]
BUILD = WORK / "build"

VOSK = "vosk-small"
WHISPER_TINY = "whisper-tiny"
WHISPER_BASE = "whisper-base"
MODELS = {
    VOSK: "vosk-small-pt",
    WHISPER_TINY: "whisper-tiny",
    WHISPER_BASE: "whisper-base",
}
AUDIO = "fleurs-pt-br-dev-audio"
TEXT = "fleurs-pt-br-dev-text"
RECORDINGS = (TEXT, AUDIO)


class DataError(ValueError):
    """Something is not in data/ or is not what it should be; the message says what to do."""


@dataclass(frozen=True)
class Recording:
    sentence: int  # the number of the sentence in FLEURS
    file: str  # the name of the WAV file in the archive
    text: str  # what was read, with capitals, punctuation and digits


def find(name: str) -> Path | None:
    """The fetched file of a dataset, or None."""
    folder = ROOT / "data" / name
    files = [p for p in folder.glob("*") if p.is_file() and p.name[0] != "."]
    return files[0] if files else None


def fetch_hint(names: list[str]) -> str:
    return (
        "From the root of the repository, outside the container (it needs the network): "
        f"uv run tools/fetch_dataset.py {' '.join(names)}"
    )


def missing(names: list[str] | tuple[str, ...]) -> list[str]:
    return [name for name in names if find(name) is None]


def require(name: str) -> Path:
    path = find(name)
    if path is None:
        raise DataError(f"{name} is not in data/ yet. {fetch_hint([name])}")
    return path


def vosk_folder(archive: Path, target: Path) -> Path:
    """The model of Vosk, which reads a folder: the archive is unpacked once."""
    with zipfile.ZipFile(archive) as file:
        top = file.namelist()[0].split("/")[0]
        done = target / f"{top}.done"
        if not done.exists():
            file.extractall(target)
            done.touch()
    return target / top


def parse_table(text: str) -> list[Recording]:
    """The first reading of each sentence of a table of FLEURS."""
    found: dict[int, Recording] = {}
    for line in text.splitlines():
        sentence, file, written, *_ = line.split("\t")
        found.setdefault(int(sentence), Recording(int(sentence), file, written))
    return list(found.values())


def recordings(limit: int | None = None) -> list[Recording]:
    return parse_table(require(TEXT).read_text(encoding="utf-8"))[:limit]


def load(
    chosen: list[Recording], archive: Path | None = None, cache: Path | None = None
) -> list[audio.Audio]:
    """The converted audio of each recording; the archive is read only for those not in the cache."""
    cache = cache or BUILD / "fleurs-pt-br"
    absent = {r.file for r in chosen if not (cache / r.file).is_file()}
    if absent:
        with tarfile.open(archive or require(AUDIO), "r|gz") as file:
            for member in file:
                name = Path(member.name).name
                if member.isfile() and name in absent:
                    heard = audio.parse(file.extractfile(member).read())
                    wav.write(cache / name, audio.RATE, heard.samples / 32768.0)
                    absent.remove(name)
                    if not absent:
                        break
    if absent:
        raise DataError(f"the archive of FLEURS has no {', '.join(sorted(absent))}")
    return [audio.read(cache / r.file) for r in chosen]
