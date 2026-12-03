"""How long the programs take: short programs worked out by hand, and the same counts by formulas."""

import unittest

from encoder import EXIT, assemble
from random_programs import random_program
from support import explained, image_of, run
from timing import count_cycles

from pipesim.catalog import PROGRAMS, find
from pipesim.memory import CacheConfig
from pipesim.pipeline import BRANCH, DATA, DATA_MISS, FETCH_MISS, JUMP
from pipesim.predictors import PREDICTORS, make_predictor

# program, forwarding, predictor, entries of the target buffer, then: instructions, cycles lost to data
# hazards, to branches and to jumps, and cycles. The comment at the top of each program of
# programs/short/ works the numbers out; cycles = instructions + 4 + the three losses.
BY_HAND = [
    ("independent", True, "not-taken", 0, 5, 0, 0, 0, 9),
    ("independent", False, "not-taken", 0, 5, 0, 0, 0, 9),
    ("chain", True, "not-taken", 0, 6, 0, 0, 0, 10),
    ("chain", False, "not-taken", 0, 6, 6, 0, 0, 16),
    ("load-use", True, "not-taken", 0, 5, 1, 0, 0, 10),
    ("load-use", False, "not-taken", 0, 5, 4, 0, 0, 13),
    ("load-gap", True, "not-taken", 0, 6, 0, 0, 0, 10),
    ("load-gap", False, "not-taken", 0, 6, 3, 0, 0, 13),
    ("branch-taken", True, "not-taken", 0, 4, 0, 2, 0, 10),
    ("branch-taken", True, "taken", 0, 4, 0, 1, 0, 9),
    ("branch-not-taken", True, "not-taken", 0, 6, 0, 0, 0, 10),
    ("branch-not-taken", True, "taken", 0, 6, 0, 2, 0, 12),
    ("load-branch", True, "not-taken", 0, 6, 1, 2, 0, 13),
    ("load-branch", True, "taken", 0, 6, 1, 1, 0, 12),
    ("load-branch", False, "not-taken", 0, 6, 4, 2, 0, 16),
    ("call", True, "not-taken", 0, 5, 0, 0, 3, 12),
    ("call", False, "not-taken", 0, 5, 0, 0, 3, 12),
    ("countdown", True, "not-taken", 0, 11, 0, 6, 0, 21),
    ("countdown", True, "taken", 0, 11, 0, 5, 0, 20),
    ("countdown", True, "backward", 0, 11, 0, 5, 0, 20),
    ("countdown", True, "one-bit", 0, 11, 0, 6, 0, 21),
    ("countdown", True, "two-bit", 0, 11, 0, 6, 0, 21),
    ("countdown", True, "two-bit", 16, 11, 0, 4, 0, 19),
    ("countdown", False, "not-taken", 0, 11, 10, 6, 0, 31),
]


class ByHand(unittest.TestCase):
    def test_short_programs(self):
        for name, forwarding, predictor, btb, instructions, data, branch, jump, cycles in BY_HAND:
            with self.subTest(program=name, forwarding=forwarding, predictor=predictor, btb=btb):
                pipeline = run(
                    image_of(find(name)), forwarding=forwarding, predictor=predictor, btb=btb
                )
                stats = pipeline.stats
                self.assertEqual(stats.instructions, instructions)
                self.assertEqual(stats.bubbles[DATA], data)
                self.assertEqual(stats.bubbles[BRANCH], branch)
                self.assertEqual(stats.bubbles[JUMP], jump)
                self.assertEqual(stats.cycles, cycles)
                self.assertEqual(stats.cycles, instructions + 4 + data + branch + jump)

    def test_the_distance_between_a_result_and_its_use(self):
        """With 0, 1, 2 and 3 instructions in between, the use waits, without forwarding, 2, 1, 0 and
        0 cycles; with forwarding it waits 1 cycle, and only right after a load."""
        filler = [("addi", 28 + i, 0, i) for i in range(3)]
        for first, waits in ((("addi", 5, 0, 1), (0, 0, 0, 0)), (("lw", 5, 0, 8), (1, 0, 0, 0))):
            for distance in range(4):
                program = [("lui", 8, 0x10010), *filler, first, *filler[:distance]]
                program += [("add", 6, 5, 5), ("addi", 17, 0, 10), *filler, ("ecall",)]
                for forwarding, wait in (
                    (True, waits[distance]),
                    (False, (2, 1, 0, 0)[distance]),
                ):
                    pipeline = run(assemble(program), forwarding=forwarding)
                    where = (first, distance, forwarding)
                    self.assertEqual(pipeline.stats.bubbles[DATA], wait, where)

    def test_the_newest_result_wins(self):
        """Two instructions write t0 in a row: the one that reads it takes the second, from EX/MEM."""
        program = [("addi", 5, 0, 1), ("addi", 5, 5, 1), ("addi", 6, 5, 0), *EXIT]
        pipeline = run(assemble(program))
        self.assertEqual((pipeline.registers[6], pipeline.stats.bubbles[DATA]), (2, 0))

    def test_a_write_to_x0_is_never_forwarded(self):
        pipeline = run(assemble([("addi", 0, 0, 7), ("add", 5, 0, 0), *EXIT]))
        self.assertEqual((pipeline.registers[5], pipeline.stats.bubbles[DATA]), (0, 0))

    def test_nested_loops(self):
        """Of 16 branches, the one-bit predictor misses 10 and the two-bit one 7, as the comment of
        the program counts."""
        image = image_of(find("nested-loops"))
        for predictor, wrong in (("one-bit", 10), ("two-bit", 7)):
            stats = run(image, predictor=predictor).stats
            self.assertEqual((stats.branches, stats.mispredicted), (16, wrong))

    def test_what_is_thrown_away(self):
        """A branch guessed wrong throws two instructions away, and a jump from decode throws one."""
        stats = run(image_of(find("branch-taken"))).stats
        self.assertEqual((stats.flushes, stats.flushed), (1, 2))
        stats = run(image_of(find("call"))).stats
        self.assertEqual((stats.flushes, stats.flushed), (2, 3))


class WithCaches(unittest.TestCase):
    CACHE = CacheConfig.build(cache_size=64, block_size=16, ways=1)

    def test_a_data_miss_holds_the_pipeline(self):
        """load-use misses once in an empty cache: 10 cycles, and 10 more while the block comes."""
        stats = run(image_of(find("load-use")), dcache=self.CACHE, penalty=10).stats
        self.assertEqual((stats.bubbles[DATA], stats.bubbles[DATA_MISS]), (1, 10))
        self.assertEqual(stats.cycles, 20)

    def test_a_fetch_miss_overlaps_a_stall(self):
        """load-use has 5 instructions, in two blocks of 16 bytes. The first one is fetched in cycles 1 to
        11, and the next three in 12, 13 and 14. The fetch of the fifth takes cycles 15 to 25; the
        add waits for the load in decode in cycle 15, so one of the ten cycles is not lost twice. The
        last instruction writes back four cycles after its fetch, in cycle 29."""
        stats = run(image_of(find("load-use")), icache=self.CACHE, penalty=10).stats
        self.assertEqual((stats.bubbles[DATA], stats.bubbles[FETCH_MISS]), (1, 19))
        self.assertEqual(stats.cycles, 29)

    def test_the_two_caches_wait_at_the_same_time(self):
        """The same with a data cache too. The load is in memory from cycle 16 to 26, while its block
        comes, and the second block of instructions, asked for in cycle 15, arrives meanwhile: it costs
        nothing. 5 instructions, 4 to fill, 10 for the first block, 1 for the load and 10 for its block."""
        caches = {"icache": self.CACHE, "dcache": self.CACHE}
        stats = run(image_of(find("load-use")), **caches, penalty=10).stats
        self.assertEqual((stats.bubbles[FETCH_MISS], stats.bubbles[DATA_MISS]), (10, 10))
        self.assertEqual((stats.bubbles[DATA], stats.cycles), (1, 30))

    def test_a_branch_waits_behind_a_data_miss(self):
        """The branch is in execute while the load before it waits 10 cycles in memory: it is decided
        once, and the fetch goes to the target when the load leaves."""
        program = [("lui", 8, 0x10010), ("lw", 5, 0, 8), ("beq", 0, 0, "over"), ("addi", 6, 0, 1)]
        pipeline = run(assemble([*program, "over", *EXIT]), dcache=self.CACHE, penalty=10)
        stats = pipeline.stats
        self.assertEqual((stats.branches, stats.mispredicted, stats.flushes), (1, 1, 1))
        # 5 instructions, 4 to fill, 10 for the miss and 2 for the branch.
        self.assertEqual(stats.cycles, 21)

    def test_a_data_cache_adds_its_misses_and_nothing_else(self):
        """Each block brought in costs the whole penalty: nothing overlaps it without an instruction
        cache."""
        for seed in range(40):
            image = random_program(seed)
            plain = run(image)
            cached = run(image, dcache=self.CACHE, penalty=9)
            blocks = cached.memory.dcache.stats.blocks_read
            self.assertEqual(cached.stats.cycles, plain.stats.cycles + 9 * blocks)
            self.assertEqual(cached.stats.bubbles[DATA_MISS], 9 * blocks)


class ByFormulas(unittest.TestCase):
    def check(self, image, stdin):
        for forwarding in (True, False):
            for name in PREDICTORS:
                pipeline = run(image, stdin, forwarding=forwarding, predictor=name, entries=8)
                expected = count_cycles(image, stdin, make_predictor(name, 8), forwarding)
                where = (image.name, forwarding, name)
                self.assertEqual(pipeline.stats.cycles, expected, where)
                self.assertEqual(pipeline.stats.cycles, explained(pipeline), where)

    def test_the_programs_of_the_catalog(self):
        """The pipeline and the formulas of timing.py agree on the cycles of every program."""
        for program in PROGRAMS:
            self.check(image_of(program), program.input_text())

    def test_random_programs(self):
        for seed in range(200, 350):
            self.check(random_program(seed), "")


if __name__ == "__main__":
    unittest.main()
