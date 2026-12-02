"""A disk that can lose power.

What is written is first only on its way, as in the cache of an operating system. It is safe after a
flush (the log) or a sync (the blocks). A crash keeps what is safe. Of what was on its way, it keeps
a part that nobody can choose: here the caller of crash() does, so that a test can try them all.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass, field


class Crash(Exception):
    """The power went out. The engine that was running does not exist any more."""


@dataclass
class Counts:
    blocks_read: int = 0
    blocks_written: int = 0
    log_flushes: int = 0


@dataclass
class Disk:
    safe_log: bytes = b""
    moving_log: bytes = b""
    safe_blocks: dict[str, bytes] = field(default_factory=dict)
    moving_blocks: dict[str, bytes] = field(default_factory=dict)
    checkpoint: int | None = None  # the position of the last checkpoint that ended
    counts: Counts = field(default_factory=Counts)
    # Called before each operation that changes the disk, with its name. It may raise Crash.
    before: Callable[[str], None] = lambda operation: None

    @property
    def log(self) -> bytes:
        return self.safe_log + self.moving_log

    @property
    def log_size(self) -> int:
        return len(self.safe_log) + len(self.moving_log)

    def append_log(self, line: bytes) -> int:
        """Writes at the end of the log, without waiting, and returns the position."""
        self.before("append a record")
        position = self.log_size
        self.moving_log += line
        return position

    def flush_log(self) -> None:
        self.before("flush the log")
        self.safe_log, self.moving_log = self.log, b""
        self.counts.log_flushes += 1

    def cut_log(self, size: int) -> None:
        """Removes what is after a size: the piece of a record that a crash left there."""
        self.before("cut the log")
        self.safe_log, self.moving_log = self.log[:size], b""

    def read_block(self, key: str) -> bytes | None:
        self.counts.blocks_read += 1
        return self.moving_blocks.get(key, self.safe_blocks.get(key))

    def write_block(self, key: str, content: bytes) -> None:
        self.before(f"write the block of {key}")
        self.moving_blocks[key] = content
        self.counts.blocks_written += 1

    def sync_blocks(self) -> None:
        self.before("sync the blocks")
        self.safe_blocks |= self.moving_blocks
        self.moving_blocks = {}

    def write_checkpoint(self, position: int) -> None:
        """Remembers where the last checkpoint is. It is so small that it is written at once."""
        self.before("write the place of the checkpoint")
        self.checkpoint = position

    def crash(self, log_bytes: int = 0, blocks: Collection[str] = ()) -> "Disk":
        """The disk when the power comes back.

        Of what was on its way, it has the first log_bytes of the log, and the blocks given.
        """
        kept = {key: self.moving_blocks[key] for key in blocks}
        return Disk(
            safe_log=self.safe_log + self.moving_log[:log_bytes],
            safe_blocks=self.safe_blocks | kept,
            checkpoint=self.checkpoint,
        )
