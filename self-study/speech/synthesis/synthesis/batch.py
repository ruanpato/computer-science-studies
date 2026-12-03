"""What the scripts of scripts/ share: one tool, the same sentences, one WAV file for each.

The folder of a tool has 01.wav, 02.wav and so on, and run.json with how long everything took. `gtts_voice.py`
writes the same folder with MP3 files, which is what its service returns; `read` turns them into WAV files.
"""

import argparse
import json
import statistics
import sys
import time
from collections.abc import Sequence
from pathlib import Path

from synthesis import check, data, engines
from synthesis.engines import Engine, Speech
from synthesis.siblings import wav

RUN = "run.json"


def write(engine: Engine, texts: Sequence[str], folder: Path, repeat: int = 1) -> dict:
    """Every sentence `repeat` times; the files are those of the first round and the times are medians."""
    folder.mkdir(parents=True, exist_ok=True)
    times: list[list[float]] = [[] for _ in texts]
    for turn in range(repeat):
        for k, text in enumerate(texts):
            start = time.perf_counter()
            speech = engine.synthesise(text)
            times[k].append(time.perf_counter() - start)
            if turn == 0:
                wav.write(folder / f"{k + 1:02}.wav", speech.rate, speech.samples)
    run = {
        "engine": engine.name,
        "threads": engine.threads,
        "load_seconds": round(engine.load_seconds, 3),
        "repeat": repeat,
        "sentences": list(texts),
        "seconds": [round(statistics.median(t), 4) for t in times],
    }
    (folder / RUN).write_text(
        json.dumps(run, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return run


def _decode(path: Path) -> Path:
    """An MP3 file as a WAV file beside it, by the libsndfile of the soundfile package."""
    target = path.with_suffix(".wav")
    if not target.is_file():
        try:
            import soundfile
        except ImportError as error:
            raise data.DataError("reading MP3 needs the package soundfile") from error
        samples, rate = soundfile.read(str(path), always_2d=True)
        wav.write(target, rate, samples.mean(axis=1))
    return target


def read(folder: Path) -> tuple[dict, list[Speech]]:
    """The run of a tool and what it said."""
    path = folder / RUN
    if not path.is_file():
        raise data.DataError(f"{folder.name} has no files yet: run its script first")
    run = json.loads(path.read_text(encoding="utf-8"))
    heard = []
    for k in range(len(run["sentences"])):
        name = folder / f"{k + 1:02}"
        if name.with_suffix(".mp3").is_file():
            _decode(name.with_suffix(".mp3"))
        found = wav.read(name.with_suffix(".wav"))
        heard.append(
            Speech(
                found.samples.reshape(found.samples.shape[0], -1).mean(1), found.rate
            )
        )
    return run, heard


def available(folder: Path | None = None) -> list[str]:
    """The tools that have files, in the order of the comparison."""
    return [
        name
        for name in engines.NAMES
        if ((folder or data.VOICES) / name / RUN).is_file()
    ]


def script(name: str, argv: Sequence[str] | None = None) -> int:
    """The command line of the scripts that run inside the container."""
    parser = argparse.ArgumentParser(
        description=f"Synthesise the sentences of samples/sentences.txt to WAV with {name}."
    )
    parser.add_argument(
        "--repeat", type=int, default=1, help="rounds for the times, default 1"
    )
    parser.add_argument("--threads", type=int, default=4, help="default 4")
    parser.add_argument(
        "--out", type=Path, default=None, help=f"default build/voices/{name}"
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    folder = args.out or data.VOICES / name
    texts = data.sentences()
    try:
        run = write(
            engines.load(name, args.threads), texts, folder, max(args.repeat, 1)
        )
    except (data.DataError, engines.MissingEngine) as error:
        print(error)
        return 2
    _, heard = read(folder)
    bad = 0
    for k, (text, speech, seconds) in enumerate(
        zip(texts, heard, run["seconds"], strict=True), start=1
    ):
        found = check.inspect(speech, text)
        bad += not found.ok
        state = "ok" if found.ok else "; ".join(found.problems)
        print(
            f"{k:02}.wav  {speech.seconds:5.2f} s in {seconds:6.3f} s  {state}  {text}"
        )
    total = sum(run["seconds"]) / sum(speech.seconds for speech in heard)
    print(f"{name}: real-time factor {total:.3f}; files in {folder}")
    return 1 if bad else 0
