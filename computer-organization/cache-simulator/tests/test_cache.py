"""Unit tests of the cache, and small traces whose hits and misses were worked out by hand.

In the hand-worked cases, blocks are 16 bytes, so the block of an address is the address without its
last hexadecimal digit: 0x44 is in block 4. The comment above each case follows the sets access by
access; H is a hit and M a miss.
"""

import unittest

from cachesim import AddressError, Cache, CacheConfig, MainMemory


def cache_of(**options) -> Cache:
    options.setdefault("block_size", 16)
    return Cache(CacheConfig.build(**options))


def pattern(cache: Cache, trace: str) -> str:
    """Serves a trace written as 'R 0x00, W 0x10, ...' and returns its hits and misses as 'MHM...'."""
    out = []
    for item in trace.split(","):
        kind, address = item.split()
        out.append("H" if cache.access(kind, int(address, 0)).hit else "M")
    return "".join(out)


class HandWorkedTest(unittest.TestCase):
    # Direct-mapped, 4 lines (set = block mod 4); blocks 0 0 1 4 0 4 1 8 0.
    #   0: M, set 0 holds 0     0: H                 1: M, set 1 holds 1
    #   4: M, 4 replaces 0      0: M, 0 replaces 4   4: M, 4 replaces 0
    #   1: H                    8: M, 8 replaces 4   0: M, 0 replaces 8
    # Blocks 0, 1, 4 and 8 are new (4 compulsory); a fully associative cache of 4 lines would
    # have kept the others, so they are conflict misses.
    TRACE_A = "R 0x00, R 0x04, R 0x10, R 0x40, R 0x00, R 0x44, R 0x14, R 0x80, R 0x0c"

    def test_direct_mapped(self):
        cache = cache_of(cache_size=64, mapping="direct")
        self.assertEqual(pattern(cache, self.TRACE_A), "MHMMMMHMM")
        self.assertEqual(cache.stats.causes, {"compulsory": 4, "capacity": 0, "conflict": 3})

    # Two ways, 2 sets (set = block mod 2), LRU; the same blocks 0 0 1 4 0 4 1 8 0.
    #   0: M [0]   0: H   1: M, set 1 [1]   4: M [0 4]   0: H [4 0]   4: H [0 4]   1: H
    #   8: M, 0 is the least recently used: [4 8]   0: M, 4 leaves: [8 0]
    def test_two_way_lru(self):
        cache = cache_of(cache_size=64, ways=2)
        self.assertEqual(pattern(cache, self.TRACE_A), "MHMMHHHMM")
        self.assertEqual(cache.stats.causes, {"compulsory": 4, "capacity": 0, "conflict": 1})

    # Fully associative, 2 lines; blocks 0 1 0 2 0 1 1 2 0. Each policy evicts another block.
    TRACE_C = "R 0x00, R 0x10, R 0x04, R 0x20, R 0x08, R 0x14, R 0x18, R 0x24, R 0x0c"

    def test_policies_on_a_full_set(self):
        expected = {
            # [0] [0 1] H:[1 0] 2 evicts 1:[0 2] H:[2 0] 1 evicts 2:[0 1] H 2 evicts 0 0 evicts 1
            "lru": "MMHMHMHMM",
            # [0] [0 1] H 2 evicts 0:[1 2] 0 evicts 1 1 evicts 2 H 2 evicts 0 0 evicts 1
            "fifo": "MMHMMMHMM",
            # [0] [0 1] H:[1 0] 2 evicts 0 (used last):[1 2] 0 evicts 2:[1 0] H H 2 evicts 1 H
            "mru": "MMHMMHHMH",
            # uses 0:1 1:1, 0:2; 2 evicts 1 (1 use); 0:3; 1 evicts 2; 1:2; 2 evicts 1 (2 < 3); H
            "lfu": "MMHMHMHMH",
        }
        for policy, hits in expected.items():
            with self.subTest(policy=policy):
                cache = cache_of(cache_size=32, mapping="fully-associative", replacement=policy)
                self.assertEqual(pattern(cache, self.TRACE_C), hits)

    def test_miss_causes_of_a_fully_associative_cache(self):
        # LRU: the shadow cache is the cache itself, so a miss is compulsory or capacity.
        lru = cache_of(cache_size=32, mapping="fully-associative")
        pattern(lru, self.TRACE_C)
        self.assertEqual(lru.stats.causes, {"compulsory": 3, "capacity": 3, "conflict": 0})
        # FIFO: the fifth access misses block 0, which LRU would have kept: a conflict miss.
        fifo = cache_of(cache_size=32, mapping="fully-associative", replacement="fifo")
        pattern(fifo, self.TRACE_C)
        self.assertEqual(fifo.stats.causes, {"compulsory": 3, "capacity": 3, "conflict": 1})

    # Direct-mapped, 2 lines; W 0x00 (block 0, set 0), W 0x04, R 0x10 (block 1, set 1),
    # W 0x20 (block 2, set 0), R 0x00, W 0x14.
    TRACE_D = "W 0x00, W 0x04, R 0x10, W 0x20, R 0x00, W 0x14"

    def test_write_policies(self):
        cases = {
            # M load 0 dirty; H; M load 1; M 0 dirty leaves (write-back), load 2 dirty;
            # M 2 dirty leaves (write-back), load 0; H, 1 dirty.
            ("write-back", True): ("MHMMMH", 4, 2, 0, 1),
            # M to memory; M to memory; M load 1; M to memory; M load 0; H, through to memory.
            ("write-through", False): ("MMMMMH", 2, 0, 4, 0),
            # As write-back with allocation, but every write goes through and nothing is dirty.
            ("write-through", True): ("MHMMMH", 4, 0, 4, 0),
            # Write misses go to memory; the last write hits block 1 and leaves it dirty.
            ("write-back", False): ("MMMMMH", 2, 0, 3, 1),
        }
        for (policy, allocate), (hits, reads, backs, words, dirty) in cases.items():
            with self.subTest(policy=policy, allocate=allocate):
                cache = cache_of(
                    cache_size=32, mapping="direct", write_policy=policy, write_allocate=allocate
                )
                self.assertEqual(pattern(cache, self.TRACE_D), hits)
                stats = cache.stats
                self.assertEqual(
                    (stats.blocks_read, stats.blocks_written_back, stats.words_written),
                    (reads, backs, words),
                )
                self.assertEqual(cache.dirty_lines(), dirty)

    # Blocks 1 2 3 4 1 2 5 1 2 3 4 5 in fully associative caches of 3 and 4 lines.
    BELADY = ",".join(f"R {block * 16:#x}" for block in (1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5))

    def test_fifo_can_miss_more_with_more_lines(self):
        # FIFO, 3 lines: 1 2 3 4 1 2 5 miss, 1 2 hit, 3 4 miss, 5 hit: 9 misses.
        # FIFO, 4 lines: 1 2 3 4 miss, 1 2 hit, then 5 1 2 3 4 5 all miss: 10 misses.
        misses = {}
        for lines in (3, 4):
            cache = cache_of(cache_size=16 * lines, mapping="fully-associative", replacement="fifo")
            misses[lines] = pattern(cache, self.BELADY).count("M")
        self.assertEqual(misses, {3: 9, 4: 10})

    def test_lru_never_misses_more_with_more_lines(self):
        # LRU, 3 lines: only 1 and 2 hit, once each after 5: 10 misses; 4 lines: 8 misses.
        misses = {}
        for lines in (3, 4):
            cache = cache_of(cache_size=16 * lines, mapping="fully-associative")
            misses[lines] = pattern(cache, self.BELADY).count("M")
        self.assertEqual(misses, {3: 10, 4: 8})


class CacheTest(unittest.TestCase):
    def test_counts_accesses_by_kind(self):
        cache = cache_of(cache_size=64)
        pattern(cache, "I 0x400000, I 0x400004, R 0x1000, W 0x1000, R 0x2000")
        stats = cache.stats
        self.assertEqual(stats.accesses, {"I": 2, "R": 2, "W": 1})
        self.assertEqual(stats.hits, {"I": 1, "R": 0, "W": 1})
        self.assertEqual((stats.total_accesses, stats.total_hits, stats.total_misses), (5, 2, 3))
        self.assertAlmostEqual(stats.hit_rate, 0.4)
        self.assertAlmostEqual(stats.miss_rate, 0.6)

    def test_an_empty_run_has_no_rates(self):
        stats = cache_of().stats
        self.assertEqual((stats.hit_rate, stats.miss_rate), (0.0, 0.0))

    def test_reports_the_fields_and_the_evicted_tag(self):
        cache = cache_of(cache_size=32, mapping="direct")
        cache.write(0x1004, b"\x01\x02\x03\x04")
        result = cache.access("R", 0x2008, 4)
        self.assertEqual((result.tag, result.set_index, result.offset), (0x100, 0, 8))
        self.assertEqual((result.hit, result.way, result.miss_cause), (False, 0, "compulsory"))
        self.assertEqual((result.evicted_tag, result.wrote_back), (0x80, True))

    def test_write_back_keeps_memory_old_until_the_line_leaves(self):
        cache = cache_of(cache_size=32, mapping="direct")
        cache.write(0x100, b"SNAX")
        self.assertEqual(cache.read(0x100), b"SNAX")
        self.assertEqual(cache.memory.peek(0x100, 4), bytes(4))
        cache.read(0x120)  # the same set: the dirty line leaves
        self.assertEqual(cache.memory.peek(0x100, 4), b"SNAX")

    def test_write_through_updates_memory_at_once(self):
        cache = cache_of(cache_size=32, mapping="direct", write_policy="write-through")
        cache.write(0x100, b"SNAX")
        self.assertEqual(cache.memory.peek(0x100, 4), b"SNAX")
        self.assertIsNone(cache.lookup(0x100))  # no-write-allocate: the block did not come in

    def test_reads_what_memory_holds(self):
        memory = MainMemory(1 << 16, 16)
        memory.poke(0x2000, b"pancakes")
        cache = Cache(CacheConfig.build(cache_size=64, memory_size=1 << 16), memory)
        self.assertEqual(cache.read(0x2000, 8), b"pancakes")
        self.assertEqual(cache.read(0x2004, 4), b"akes")

    def test_flush_writes_the_dirty_lines_back(self):
        cache = cache_of(cache_size=64)
        cache.write(0x10, b"\xaa")
        cache.write(0x20, b"\xbb")
        cache.read(0x30)
        self.assertEqual(cache.dirty_lines(), 2)
        self.assertEqual(cache.flush(), 2)
        self.assertEqual(cache.dirty_lines(), 0)
        self.assertEqual(cache.memory.peek(0x10, 1) + cache.memory.peek(0x20, 1), b"\xaa\xbb")
        self.assertEqual(cache.stats.blocks_written_back, 2)

    def test_lookup_does_not_count(self):
        cache = cache_of(cache_size=64, ways=2)
        cache.read(0x40)
        self.assertEqual(cache.lookup(0x44), (0, 0))
        self.assertIsNone(cache.lookup(0x80))
        self.assertEqual(cache.stats.total_accesses, 1)

    def test_policy_counters(self):
        trace = "R 0x00, R 0x10, R 0x20, R 0x00, R 0x00"
        expected = {"lru": [0, 2, 1], "mru": [0, 2, 1], "fifo": [2, 1, 0], "lfu": [3, 1, 1]}
        for policy, counters in expected.items():
            with self.subTest(policy=policy):
                cache = cache_of(cache_size=64, mapping="fully-associative", replacement=policy)
                pattern(cache, trace)
                self.assertEqual(cache.counters(0), counters + [None])
        cache = cache_of(cache_size=64, mapping="fully-associative", replacement="random")
        pattern(cache, trace)
        self.assertEqual(cache.counters(0), [None] * 4)

    def test_random_replacement_repeats_with_the_same_seed(self):
        trace = ", ".join(f"R {16 * (i * 7 % 13):#x}" for i in range(60))
        runs = []
        for _ in range(2):
            cache = cache_of(cache_size=64, mapping="fully-associative", replacement="random")
            runs.append(pattern(cache, trace))
        self.assertEqual(runs[0], runs[1])

    def test_rejects_accesses_it_cannot_serve(self):
        cache = cache_of(cache_size=64, memory_size=1 << 12)
        with self.assertRaisesRegex(AddressError, "outside the main memory"):
            cache.read(0x1000)
        with self.assertRaisesRegex(AddressError, "crosses the end"):
            cache.read(0x0E, 4)
        with self.assertRaisesRegex(ValueError, "unknown access kind"):
            cache.access("X", 0)
        with self.assertRaisesRegex(ValueError, "only a write"):
            cache.access("R", 0, 1, b"\x00")
        self.assertEqual(cache.stats.total_accesses, 0)


if __name__ == "__main__":
    unittest.main()
