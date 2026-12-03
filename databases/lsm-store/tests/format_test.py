"""A second reader of the files, written from the description of the format in the README.

It fills stores with the program, reads their files by itself, and compares what it finds with a dictionary that got the
same changes. The Bloom filters are compared, bit by bit, with those of the Python package of
probability-and-statistics/randomised-algorithms.
"""

import random
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "probability-and-statistics" / "randomised-algorithms"))
sys.dont_write_bytecode = True

from randomised import bloom

ENTRIES, MORE, INDEX, FILTER, FOOTER = range(7, 12)
TOMBSTONE = 0xFFFFFFFF

type Entry = tuple[bytes, bytes | None]  # a key, and its value or None for a tombstone


def take_entries(data: bytes, count: int) -> tuple[list[Entry], int]:
    """The entries at the beginning of some bytes, and where they end."""
    entries, at = [], 0
    for _ in range(count):
        key_length, value_length = struct.unpack_from("<HI", data, at)
        at += 6
        key = data[at : at + key_length]
        at += key_length
        if value_length == TOMBSTONE:
            entries.append((key, None))
            continue
        entries.append((key, data[at : at + value_length]))
        at += value_length
        assert at <= len(data)
    return entries, at


def read_manifest(path: Path) -> tuple[dict[str, str], list[tuple[int, int, int]]]:
    """The settings, and the sorted files as their number, their level and their pages."""
    text = path.read_text("ascii")
    body, last = text[: text.rindex("checksum")], text.splitlines()[-1]
    assert last == f"checksum {zlib.crc32(body.encode()):08x}"
    lines = [line.split() for line in body.splitlines()]
    assert lines[0] == ["lsm-store", "1"]
    settings = {words[0]: words[1] for words in lines if len(words) == 2}
    runs = [(int(words[1]), int(words[3]), int(words[5])) for words in lines if words[0] == "run"]
    return settings, runs


def read_log(path: Path, number: int) -> list[Entry]:
    data = path.read_bytes()
    magic, version, found_number, crc = struct.unpack_from("<8sIII", data)
    assert (magic, version, found_number) == (
        b"LSMWRLOG",
        1,
        number,
    ) and crc == zlib.crc32(data[:16])
    changes, at, count = [], 20, -1
    while at < len(data):
        crc, length, count = struct.unpack_from("<III", data, at)
        seed = struct.pack("<IQ", number, at)
        assert crc == zlib.crc32(seed + data[at + 4 : at + 8 + length]), f"the record at byte {at}"
        new, end = take_entries(data[at + 12 : at + 8 + length], count)
        assert end == length - 4
        changes += new
        at += 8 + length
    assert count in (0, -1)  # the program closed the store
    return changes


def read_run(path: Path, number: int, page_count: int, page_size: int, bits_per_key: int) -> list[Entry]:
    data = path.read_bytes()
    assert len(data) == page_count * page_size
    pages = [data[i : i + page_size] for i in range(0, len(data), page_size)]
    heads = []
    for i, page in enumerate(pages):
        crc, page_number, kind, _, count, link = struct.unpack_from("<IIBBHI", page)
        assert crc == zlib.crc32(page[4:]) and page_number == i
        heads.append((kind, count, link))

    footer = pages[-1]
    magic, version, hashes, found_size = struct.unpack_from("<8sBBH", footer, 16)
    assert (magic, version, found_size, heads[-1][0]) == (
        b"LSMSORTD",
        1,
        page_size,
        FOOTER,
    )
    entry_pages, index_pages, filter_pages = struct.unpack_from("<III", footer, 28)
    count, tombstones, bits, size, found_number, key_length = struct.unpack_from("<QQQQIH", footer, 40)
    last_key = footer[78 : 78 + key_length]
    assert found_number == number and entry_pages + index_pages + filter_pages + 1 == page_count

    entries: list[Entry] = []
    first_keys = []
    i = 0
    while i < entry_pages:
        kind, in_page, link = heads[i]
        assert kind == ENTRIES
        start, body = i, pages[i][16:]
        while link != 0:
            i += 1
            assert link == i and heads[i][0] == MORE
            body += pages[i][16 : 16 + heads[i][1]]
            link = heads[i][2]
        new, end = take_entries(body, in_page)
        assert i == start or (in_page == 1 and end == len(body))
        first_keys.append((start, new[0][0]))
        entries += new
        i += 1

    keys = [key for key, _ in entries]
    assert keys == sorted(set(keys)) and keys[-1] == last_key and len(keys) == count
    assert sum(value is None for _, value in entries) == tombstones
    assert sum(6 + len(key) + len(value or b"") for key, value in entries) == size

    found_index = []
    for i in range(entry_pages, entry_pages + index_pages):
        kind, in_page, _ = heads[i]
        assert kind == INDEX
        at = 16
        for _ in range(in_page):
            page, key_length = struct.unpack_from("<IH", pages[i], at)
            found_index.append((page, pages[i][at + 6 : at + 6 + key_length]))
            at += 6 + key_length
    assert found_index == first_keys

    array = b""
    for i in range(entry_pages + index_pages, page_count - 1):
        kind, in_page, _ = heads[i]
        assert kind == FILTER
        array += pages[i][16 : 16 + in_page]
    assert bits == bits_per_key * count
    if bits > 0:
        reference = bloom.BloomFilter(bits, bloom.best_hashes(bits_per_key))
        reference.update(keys)
        assert hashes == reference.hashes and array == bytes(reference.array), path.name
    else:
        assert hashes == 0 and array == b""
    return entries


def read_store(folder: Path) -> tuple[dict[bytes, bytes], int]:
    """What the store has, and how many sorted files."""
    settings, runs = read_manifest(folder / "manifest")
    log = int(settings["log"])
    names = {"manifest", "lock", f"{log:06}.log"} | {f"{number:06}.run" for number, _, _ in runs}
    assert {path.name for path in folder.iterdir()} == names
    assert [level for _, level, _ in runs] == sorted(level for _, level, _ in runs)
    state: dict[bytes, bytes | None] = {}
    for number, _, pages in reversed(runs):  # from the oldest to the newest
        run = read_run(
            folder / f"{number:06}.run",
            number,
            pages,
            int(settings["page-size"]),
            int(settings["bits-per-key"]),
        )
        state.update(run)
    state.update(read_log(folder / f"{log:06}.log", log))
    return {key: value for key, value in state.items() if value is not None}, len(runs)


def quoted(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def fill(
    program: str,
    folder: Path,
    options: list[str],
    rng: random.Random,
    state: dict[bytes, bytes],
) -> None:
    """Makes a thousand changes with the program, and the same ones in the dictionary."""
    letters = "abcdefghij 'çãé"
    lines = []
    for _ in range(1000):
        key = "".join(rng.choices(letters, k=rng.randrange(1, 4))) + str(rng.randrange(60))
        if rng.random() < 0.3:
            lines.append(f"delete {quoted(key)}")
            state.pop(key.encode(), None)
        else:
            longest = 1500 if rng.random() < 0.05 else 40
            value = "".join(rng.choices(letters, k=rng.randrange(longest)))
            lines.append(f"put {quoted(key)} {quoted(value)}")
            state[key.encode()] = value.encode()
    done = subprocess.run(
        [program, "--no-sync", *options, str(folder)],
        input="\n".join(lines).encode(),
        capture_output=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout[-500:] + done.stderr


def main() -> None:
    rng = random.Random(132)
    files = 0
    with tempfile.TemporaryDirectory() as temporary:
        for number in range(12):
            folder, state = Path(temporary) / str(number), {}
            options = [
                "--page-size",
                str(128 << rng.randrange(6)),
                "--memtable",
                str(rng.randrange(800, 9000)),
            ]
            options += [
                "--policy",
                rng.choice(["leveling", "tiering"]),
                "--fan-out",
                str(rng.randrange(2, 6)),
            ]
            options += ["--bits-per-key", str(rng.choice([0, 5, 10, 14]))]
            for _ in range(2):
                fill(sys.argv[1], folder, options, rng, state)
                found, runs = read_store(folder)
                assert found == state, options
                files += runs
    print(f"ok      {sys.argv[1]}: a reader in Python finds the same keys in 24 stores, and in their {files} sorted "
          "files the filters that bloom.py makes")  # fmt: skip


main()
