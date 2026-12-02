"""Records as bytes: what is written is read again, and what is cut or changed is not."""

import unittest

from transactions.records import (
    Abort,
    CheckpointEnd,
    CheckpointStart,
    Commit,
    Compensation,
    Start,
    Update,
    decode,
    encode,
    read_entries,
)

RECORDS = [
    Start("T1"),
    Update("T1", "pão", None, "de queijo\n"),
    Update("T1", "A", -5, 2**70),
    CheckpointStart({"T1": 0, "T2": 931}),
    Compensation("T1", "A", -5, 48),
    CheckpointEnd(150),
    Commit("T2"),
    Abort("T1"),
]


class RecordsTest(unittest.TestCase):
    def test_a_record_is_the_same_after_the_log(self):
        for record in RECORDS:
            with self.subTest(record=record):
                self.assertEqual(decode(encode(record)), record)

    def test_the_positions_are_those_of_the_bytes(self):
        log = b"".join(map(encode, RECORDS))
        entries = list(read_entries(log, 0))
        self.assertTrue([entry.record for entry in entries] == RECORDS)
        self.assertTrue(all(log[e.position : e.end] == encode(e.record) for e in entries))
        self.assertTrue([e.position for e in entries[1:]] == [e.end for e in entries[:-1]])
        self.assertEqual(list(read_entries(log, entries[3].position)), entries[3:])

    def test_a_log_cut_at_any_byte_has_the_whole_records_before_the_cut(self):
        log = b"".join(map(encode, RECORDS))
        entries = list(read_entries(log, 0))
        for size in range(len(log) + 1):
            self.assertTrue(
                list(read_entries(log[:size], 0)) == [e for e in entries if e.end <= size]
            )

    def test_one_changed_byte_ends_the_log_at_its_record(self):
        log = b"".join(map(encode, RECORDS))
        entries = list(read_entries(log, 0))
        for i in range(len(log)):
            changed = log[:i] + bytes([log[i] ^ 1]) + log[i + 1 :]
            self.assertTrue(list(read_entries(changed, 0)) == [e for e in entries if e.end <= i])
