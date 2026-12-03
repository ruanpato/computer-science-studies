"""Draws the pictures of tests/expected/pictures.txt and compares each one with what is written there.

    python3 tests/pictures_test.py PROGRAM            check
    python3 tests/pictures_test.py PROGRAM --record   write what the program draws now to pictures.txt

The folder of the work is the current one, so that computer-graphics/ray-tracer has its own pictures.txt.

The first check is the SHA-256 of the whole file. The second one, for a picture with other bytes, tells a rounding apart
from a picture that looks different: the mean colour of each of 16 by 10 blocks, in hexadecimal, may differ by 2 levels of 255.
"""

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED = Path("tests/expected/pictures.txt")
COLUMNS, ROWS, TOLERANCE = 16, 10, 2

Block = tuple[int, int, int]


def draw(program: str, options: str, folder: Path) -> bytes:
    path = folder / "picture.ppm"
    subprocess.run([program, *options.split(), "--size", "320x200", "-o", str(path)], check=True, stdout=subprocess.DEVNULL)
    return path.read_bytes()


def checksum(picture: bytes) -> str:
    """The SHA-256 in hexadecimal, in groups of 8 digits."""
    return hashlib.sha256(picture).digest().hex(" ", 4)


def blocks(picture: bytes) -> list[Block]:
    """The mean of the levels of each block, row by row."""
    magic, size, most, pixels = picture.split(b"\n", 3)
    width, height = map(int, size.split())
    if magic != b"P6" or most != b"255" or len(pixels) != 3 * width * height:
        raise ValueError("this is not a PPM file with a byte for each colour")
    wide, high = width // COLUMNS, height // ROWS
    means = []
    for top in range(0, ROWS * high, high):
        for left in range(0, COLUMNS * wide, wide):
            rows = [pixels[3 * (y * width + left) : 3 * (y * width + left + wide)] for y in range(top, top + high)]
            sums = [sum(sum(row[channel::3]) for row in rows) for channel in range(3)]
            means.append(tuple(round(value / (wide * high)) for value in sums))
    return means


def compare(found: list[Block], expected: list[Block]) -> str:
    """Where the blocks differ the most, in words."""
    distances = [max(abs(a - b) for a, b in zip(one, other)) for one, other in zip(found, expected, strict=True)]
    worst = max(range(len(distances)), key=distances.__getitem__)
    if distances[worst] <= TOLERANCE:
        return f"the blocks differ by at most {distances[worst]} levels, so it looks the same: was something rounded another way?"
    changed = sum(distance > TOLERANCE for distance in distances)
    row, column = divmod(worst, COLUMNS)
    return (
        f"{changed} of {len(distances)} blocks look different; the worst one, row {row + 1} and column {column + 1}, "
        f"was #{'%02x%02x%02x' % expected[worst]} and is #{'%02x%02x%02x' % found[worst]}"
    )


def entry(sentence: str, options: str, picture: bytes) -> str:
    lines = [f"# {sentence}", f"options {options}", f"sha256 {checksum(picture)}"]
    means = ["%02x%02x%02x" % block for block in blocks(picture)]
    lines += [" ".join(means[i : i + COLUMNS]) for i in range(0, len(means), COLUMNS)]
    return "\n".join(lines) + "\n"


def main() -> int:
    program, record = sys.argv[1], "--record" in sys.argv[2:]
    failed, entries = 0, []
    with tempfile.TemporaryDirectory() as folder:
        for text in EXPECTED.read_text(encoding="utf-8").split("\n\n"):
            sentence, options, *rest = text.strip().splitlines()
            sentence, options = sentence.removeprefix("# "), options.removeprefix("options ")
            picture = draw(program, options, Path(folder))
            if record:
                entries.append(entry(sentence, options, picture))
                continue
            if checksum(picture) == rest[0].removeprefix("sha256 "):
                print(f"ok      {program}: {sentence}")
                continue
            failed += 1
            expected = [tuple(bytes.fromhex(word)) for line in rest[1:] for word in line.split()]
            print(f"FAILED  {program}: {sentence}\n        {options}: other bytes; {compare(blocks(picture), expected)}")
    if record:
        EXPECTED.write_text("\n".join(entries), encoding="utf-8", newline="\n")
        print(f"{EXPECTED}: {len(entries)} pictures recorded")
    return failed > 0


if __name__ == "__main__":
    sys.exit(main())
