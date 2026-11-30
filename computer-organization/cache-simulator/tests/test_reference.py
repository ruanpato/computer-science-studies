"""The cache against the list-based model of tests/reference.py, and properties of whole runs.

Each comparison replays a seeded pseudo-random trace with loops, strides and scattered accesses, and
checks every access and every counter of memory traffic, for each mapping, policy and write policy.
"""

import os
import random
import unittest

from reference import ListCache

from cachesim import REPLACEMENT_POLICIES, Cache, CacheConfig, read_trace

HERE = os.path.dirname(os.path.abspath(__file__))
TRACES = os.path.join(HERE, "..", "traces")


def mixed_trace(seed: int, length: int = 1500) -> list[tuple[str, int]]:
    """Accesses that a small program might make: array loops, a stride and scattered reads."""
    rng = random.Random(seed)
    accesses = []
    while len(accesses) < length:
        shape = rng.choice(("loop", "stride", "scatter"))
        base = rng.randrange(0, 4096, 4)
        if shape == "loop":
            for i in range(rng.randint(4, 40)):
                accesses.append((rng.choice("RRRW"), base + 4 * i))
        elif shape == "stride":
            step = rng.choice((32, 64, 128, 256))
            for i in range(rng.randint(4, 24)):
                accesses.append((rng.choice("RW"), (base + step * i) % 8192))
        else:
            for _ in range(rng.randint(1, 10)):
                accesses.append((rng.choice("IRW"), rng.randrange(0, 8192, 4)))
    return accesses[:length]


class ComparisonTest(unittest.TestCase):
    def check(self, trace, cache_size, block_size, ways, policy, write_back, allocate):
        config = CacheConfig(
            cache_size=cache_size,
            block_size=block_size,
            ways=ways,
            replacement=policy,
            write_policy="write-back" if write_back else "write-through",
            write_allocate=allocate,
            seed=7,
        )
        cache = Cache(config)
        model = ListCache(cache_size, block_size, ways, policy, write_back, allocate, seed=7)
        for number, (kind, address, *size) in enumerate(trace, start=1):
            hit = cache.access(kind, address, size[0] if size else 4).hit
            if hit != model.access(kind, address):
                self.fail(f"access {number} ({kind} {address:#x}): the cache says hit={hit}")
        stats = cache.stats
        self.assertEqual(stats.total_hits, model.hits)
        self.assertEqual(stats.blocks_read, model.block_reads)
        self.assertEqual(stats.blocks_written_back, model.write_backs)
        self.assertEqual(stats.words_written, model.memory_writes)
        self.assertEqual(cache.dirty_lines(), len(model.dirty))

    def test_every_mapping_and_policy_against_the_list_model(self):
        trace = mixed_trace(seed=2026)
        for ways in (1, 2, 4, 32):  # 32 lines of 32 bytes: direct, 2-way, 4-way, fully
            for policy in REPLACEMENT_POLICIES:
                for write_back in (True, False):
                    for allocate in (True, False):
                        with self.subTest(
                            ways=ways, policy=policy, write_back=write_back, allocate=allocate
                        ):
                            self.check(trace, 1024, 32, ways, policy, write_back, allocate)

    def test_odd_shapes_against_the_list_model(self):
        trace = mixed_trace(seed=58, length=800)
        for cache_size, block_size, ways in ((48, 16, 3), (96, 8, 3), (64, 64, 1), (192, 4, 6)):
            for policy in REPLACEMENT_POLICIES:
                with self.subTest(size=cache_size, block=block_size, ways=ways, policy=policy):
                    self.check(trace, cache_size, block_size, ways, policy, True, True)

    def test_the_recorded_risc_v_traces_against_the_list_model(self):
        for name in ("matrix-rows", "matrix-columns"):
            entries = read_trace(os.path.join(TRACES, f"{name}.trace"))
            trace = [(entry.kind, entry.address, entry.size) for entry in entries]
            for policy in REPLACEMENT_POLICIES:
                with self.subTest(trace=name, policy=policy):
                    self.check(trace, 256, 16, 2, policy, True, True)


class PropertyTest(unittest.TestCase):
    def test_hits_and_misses_add_up(self):
        trace = mixed_trace(seed=1)
        for policy in REPLACEMENT_POLICIES:
            cache = Cache(CacheConfig.build(cache_size=512, block_size=16, replacement=policy))
            for kind, address in trace:
                cache.access(kind, address)
            stats = cache.stats
            self.assertEqual(stats.total_hits + stats.total_misses, len(trace))
            self.assertEqual(sum(stats.causes.values()), stats.total_misses)
            # Every block read is a miss that allocated; with write-allocate, every miss does.
            self.assertEqual(stats.blocks_read, stats.total_misses)
            self.assertEqual(
                stats.evictions,
                stats.blocks_read - sum(line.valid for lines in cache.sets for line in lines),
            )

    def test_lru_fully_associative_never_misses_more_with_more_lines(self):
        # LRU is a stack algorithm: a larger cache holds everything a smaller one holds.
        for seed in range(5):
            trace = mixed_trace(seed, length=1000)
            previous = None
            for lines in (2, 4, 8, 16, 32, 64):
                config = CacheConfig.build(
                    cache_size=16 * lines, block_size=16, mapping="fully-associative"
                )
                cache = Cache(config)
                for kind, address in trace:
                    cache.access(kind, address)
                misses = cache.stats.total_misses
                if previous is not None:
                    self.assertLessEqual(misses, previous, f"seed {seed}, {lines} lines")
                previous = misses

    def test_fully_associative_lru_has_no_conflict_misses(self):
        trace = mixed_trace(seed=3)
        cache = Cache(CacheConfig.build(cache_size=256, block_size=16, mapping="fully-associative"))
        for kind, address in trace:
            cache.access(kind, address)
        self.assertEqual(cache.stats.causes["conflict"], 0)

    def test_compulsory_misses_are_the_distinct_blocks(self):
        trace = mixed_trace(seed=4)
        cache = Cache(CacheConfig.build(cache_size=256, block_size=16, ways=2))
        for kind, address in trace:
            cache.access(kind, address)
        distinct = len({address // 16 for _, address in trace})
        self.assertEqual(cache.stats.causes["compulsory"], distinct)


if __name__ == "__main__":
    unittest.main()
