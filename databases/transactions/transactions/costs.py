"""What a recovery costs, with checkpoints and without them, and what the checkpoints cost."""

import random
from dataclasses import dataclass

from transactions.disk import Disk
from transactions.engine import Engine
from transactions.recovery import recover


@dataclass(frozen=True)
class Cost:
    """The same transactions, with a checkpoint after each group of some of them, or none."""

    every: int | None
    records_read: int
    bytes_read: int
    repeated: int
    undone: int
    blocks_in_recovery: int  # read and written
    blocks_before: int  # written by the transactions and by the checkpoints


def measure_recovery(
    every: int | None, transactions: int = 999, keys: int = 100, buffer_size: int = 20
) -> Cost:
    """Commits transactions that change two keys each, and crashes in the middle of one more."""
    chosen = random.Random(2)
    engine = Engine(Disk(), buffer_size)
    for number in range(1, transactions + 1):
        name = f"T{number}"
        engine.begin(name)
        for key in chosen.sample(range(keys), 2):
            engine.write(name, f"K{key}", number)
        engine.commit(name)
        if every is not None and number % every == 0:
            engine.start_checkpoint()
            engine.end_checkpoint()
    last = f"T{transactions + 1}"
    engine.begin(last)
    engine.write(last, "K0", "unfinished")
    engine.disk.flush_log()
    blocks_before = engine.disk.counts.blocks_written
    disk = engine.disk.crash()
    size = disk.log_size
    _, report = recover(disk, buffer_size)
    return Cost(
        every,
        len(report.entries),
        size - report.read_from,
        report.repeated,
        report.undone,
        disk.counts.blocks_read + disk.counts.blocks_written,
        blocks_before,
    )
