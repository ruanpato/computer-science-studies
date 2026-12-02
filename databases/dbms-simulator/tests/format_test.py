"""A second reader of the files, written from the description of the format in the README.

It makes tables with the program, reads their files by itself, and compares the rows that it finds with the ones that
were inserted. It also follows the index and the lists of free pages.
"""

import random
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

FILE_HEADER, ROWS, VALUE, LEAF, INNER, FREE = range(1, 7)


class PagedFile:
    def __init__(self, path: Path, kind: int) -> None:
        data = path.read_bytes()
        magic, version, found_kind, self.page_size = struct.unpack_from("<8sBBH", data, 16)
        assert (magic, version, found_kind) == (b"DBMSPAGE", 1, kind)
        self.page_count, self.first_free, self.items, self.extra = struct.unpack_from("<IIQI", data, 28)
        assert len(data) == self.page_size * self.page_count
        self.pages = [data[i : i + self.page_size] for i in range(0, len(data), self.page_size)]
        for number, page in enumerate(self.pages):
            crc, found_number, page_type = struct.unpack_from("<IIB", page)
            assert crc == zlib.crc32(page[4:]), f"{path.name}: the checksum of page {number}"
            assert found_number == number
            assert (page_type == FILE_HEADER) == (number == 0)

    def header(self, number: int) -> tuple[int, int, int, int]:
        """The type, the level, the count and the link of a page."""
        return struct.unpack_from("<BBHI", self.pages[number], 8)

    def free_pages(self) -> list[int]:
        pages, number = [], self.first_free
        while number != 0:
            pages.append(number)
            page_type, _, _, number = self.header(number)
            assert page_type == FREE
        return pages


def read_columns(table: PagedFile) -> tuple[list[tuple[str, str]], int]:
    """The names and the types of the columns, and the position of the one with the index."""
    count, indexed = struct.unpack_from("<BB", table.pages[0], 48)
    columns, offset = [], 50
    for _ in range(count):
        kind, length = struct.unpack_from("<BB", table.pages[0], offset)
        name = table.pages[0][offset + 2 : offset + 2 + length].decode("ascii")
        columns.append((name, {1: "INTEGER", 2: "TEXT"}[kind]))
        offset += 2 + length
    return columns, indexed


def read_value(values: PagedFile, number: int, length: int, used: list[int]) -> bytes:
    text = b""
    while number != 0:
        page_type, _, count, following = values.header(number)
        assert page_type == VALUE
        used.append(number)
        text += values.pages[number][16 : 16 + count]
        number = following
    assert len(text) == length
    return text


def read_rows(table: PagedFile, values: PagedFile) -> dict[tuple[int, int], tuple[int | bytes, ...]]:
    """The rows by page and slot. Every page of the file of values has to be in one value or free."""
    rows, used = {}, []
    columns, _ = read_columns(table)
    for number in range(1, table.page_count):
        page = table.pages[number]
        page_type, _, slots, _ = table.header(number)
        assert page_type == ROWS
        for slot in range(slots):
            offset, length = struct.unpack_from("<HH", page, 18 + 4 * slot)
            if length == 0:
                continue
            record, row, at = page[offset : offset + length], [], 0
            for _, kind in columns:
                if kind == "INTEGER":
                    row.append(struct.unpack_from("<q", record, at)[0])
                    at += 8
                elif record[at] == 0:
                    size = struct.unpack_from("<H", record, at + 1)[0]
                    row.append(record[at + 3 : at + 3 + size])
                    at += 3 + size
                else:
                    assert record[at] == 1
                    size, first = struct.unpack_from("<II", record, at + 1)
                    row.append(read_value(values, first, size, used))
                    at += 9
            assert at == length
            rows[number, slot] = tuple(row)
    assert len(rows) == table.items
    assert sorted(used + values.free_pages()) == list(range(1, values.page_count))
    return rows


def read_index(index: PagedFile) -> list[tuple[int, int, int]]:
    """The keys, going down from the root. The links between the leaves have to give the same order."""
    keys, leaves, pages = [], [], []

    def visit(number: int, parent_level: int | None) -> None:
        page_type, level, count, _ = index.header(number)
        page = index.pages[number]
        pages.append(number)
        assert parent_level is None or level == parent_level - 1
        if page_type == LEAF:
            assert level == 0
            leaves.append(number)
            keys.extend(struct.unpack_from("<qIH", page, 16 + 14 * i) for i in range(count))
            return
        assert page_type == INNER
        for i in range(count + 1):
            visit(struct.unpack_from("<I", page, 16 + 18 * i)[0], level)

    visit(index.extra, None)
    assert [index.header(leaf)[3] for leaf in leaves] == [*leaves[1:], 0]
    assert sorted(pages + index.free_pages()) == list(range(1, index.page_count))
    assert len(keys) == index.items
    return keys


def quoted(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def check_table(program: str, page_size: int, seed: int) -> None:
    chosen = random.Random(seed)
    words = ["umbrella", "tuba", "d'Artagnan's hat", "guarda-chuva", "", "pão de queijo", "left sock; alone"]
    rows = []
    for number in range(300):
        item = chosen.choice(words)
        story = " ".join(chosen.choices(words, k=chosen.choice([0, 1, 5, 60])))
        rows.append((chosen.randrange(-(2**63), 2**63) if number % 10 == 0 else number, item, story))
    sql = ["CREATE TABLE lost_items (id INTEGER, item TEXT, story TEXT);", "CREATE INDEX ON lost_items (id);"]
    for id_, item, story in rows:
        sql.append(f"INSERT INTO lost_items VALUES ({id_}, {quoted(item)}, {quoted(story)});")
    sql.append("DELETE FROM lost_items WHERE id BETWEEN 100 AND 180;")
    sql.append("DELETE FROM lost_items WHERE item = 'tuba';")
    kept = [row for row in rows if not 100 <= row[0] <= 180 and row[1] != "tuba"]
    with tempfile.TemporaryDirectory() as folder:
        command = [program, "--page-size", str(page_size), folder]
        subprocess.run(command, input="\n".join(sql), encoding="utf-8", check=True, stdout=subprocess.DEVNULL)
        table = PagedFile(Path(folder, "lost_items.table"), 1)
        values = PagedFile(Path(folder, "lost_items.values"), 2)
        index = PagedFile(Path(folder, "lost_items.index"), 3)
        assert table.page_size == page_size
        assert read_columns(table) == ([("id", "INTEGER"), ("item", "TEXT"), ("story", "TEXT")], 0)
        found = read_rows(table, values)
        expected = sorted((id_, item.encode(), story.encode()) for id_, item, story in kept)
        assert sorted(found.values()) == expected
        keys = read_index(index)
        assert keys == sorted((row[0], page, slot) for (page, slot), row in found.items())


def main() -> None:
    for seed, page_size in enumerate([128, 256, 1024, 4096, 32768]):
        check_table(sys.argv[1], page_size, seed)
    print("ok      a reader in Python, written from the README, finds the same rows and keys in the files")


if __name__ == "__main__":
    main()
