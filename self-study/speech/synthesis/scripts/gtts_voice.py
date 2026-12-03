# /// script
# requires-python = ">=3.12"
# dependencies = ["gTTS==2.5.4"]
# ///
"""Google's voice says the sentences, through gTTS. It needs the network: every sentence is sent to Google.

    uv run scripts/gtts_voice.py          shows the sentences and sends nothing
    uv run scripts/gtts_voice.py --send   sends them, and writes MP3 files to build/voices/gtts

gTTS uses the voice of Google Translate through an interface that Google does not document, and is not affiliated
with Google. The service returns MP3; the comparison turns the files into WAV.
"""

import argparse
import json
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
FOLDER = WORK / "build" / "voices" / "gtts"
PAUSE = 1.0  # seconds between two requests


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--send", action="store_true", help="send the sentences to Google"
    )
    parser.add_argument(
        "--out", type=Path, default=FOLDER, help="default build/voices/gtts"
    )
    args = parser.parse_args()
    path = WORK / "samples" / "sentences.txt"
    sentences = path.read_text(encoding="utf-8").splitlines()
    if not args.send:
        print(f"These {len(sentences)} sentences would be sent to Google:", "")
        print(*sentences, "", "Nothing was sent. Add --send to send them.", sep="\n")
        return 0
    from gtts import gTTS, gTTSError

    args.out.mkdir(parents=True, exist_ok=True)
    seconds = []
    for k, text in enumerate(sentences, start=1):
        start = time.perf_counter()
        try:
            gTTS(text, lang="pt", tld="com.br").save(str(args.out / f"{k:02}.mp3"))
        except gTTSError as error:
            print(f"{k:02}.mp3: {error}. Nothing after it was sent; try again later.")
            return 2
        seconds.append(round(time.perf_counter() - start, 4))
        (args.out / f"{k:02}.wav").unlink(missing_ok=True)
        print(f"{k:02}.mp3  {seconds[-1]:.2f} s  {text}", flush=True)
        time.sleep(PAUSE)
    run = {
        "engine": "gtts",
        "threads": 0,
        "load_seconds": 0.0,
        "repeat": 1,
        "sentences": sentences,
        "seconds": seconds,
    }
    (args.out / "run.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
