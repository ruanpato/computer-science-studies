"""The predictors, the target buffer, the images, the caches next to the cache simulator, and errors."""

import unittest

from encoder import EXIT, assemble
from support import image_of, make, run

from pipesim.catalog import REPOSITORY, TRACES, find
from pipesim.image import ImageError, format_image, parse_image
from pipesim.memory import CacheConfig, ProgramError
from pipesim.predictors import PREDICTORS, OneBit, TargetBuffer, TwoBit, make_predictor
from pipesim.sequential import Sequential

from cachesim import Cache, read_trace  # isort: skip


class Predictors(unittest.TestCase):
    def guesses(self, predictor, outcomes):
        out = []
        for outcome in outcomes:
            out.append(predictor.predict(0x400010, 0x400000))
            predictor.update(0x400010, outcome)
        return out

    def test_one_bit_repeats_the_last_outcome(self):
        outcomes = [True, True, False, True]
        self.assertEqual(self.guesses(OneBit(), outcomes), [False, True, True, False])

    def test_two_bits_need_two_surprises(self):
        """From 1, two taken go to 3; one not taken goes to 2 and the guess stays, and the next
        changes it."""
        outcomes = [True, True, False, False, False]
        self.assertEqual(self.guesses(TwoBit(), outcomes), [False, True, True, True, False])

    def test_a_counter_stays_between_its_ends(self):
        predictor = TwoBit()
        self.guesses(predictor, [True] * 9)
        self.assertEqual(max(predictor.table), 3)
        self.guesses(predictor, [False] * 9)
        self.assertEqual(min(predictor.table), 0)

    def test_two_branches_share_a_counter_when_the_table_is_small(self):
        for entries, shared in ((4, True), (8, False)):
            predictor = OneBit(entries)
            predictor.update(0x400000, True)
            self.assertEqual(predictor.predict(0x400010, 0), shared)

    def test_static_guesses(self):
        back, forward = (0x400010, 0x400000), (0x400010, 0x400020)
        for name, guesses in (
            ("not-taken", (False, False)),
            ("taken", (True, True)),
            ("backward", (True, False)),
        ):
            predictor = make_predictor(name)
            self.assertEqual((predictor.predict(*back), predictor.predict(*forward)), guesses)

    def test_the_target_buffer_compares_the_whole_address(self):
        buffer = TargetBuffer(4)
        buffer.update(0x400000, 0x400080, True)
        self.assertEqual(buffer.lookup(0x400000), (0x400080, True))
        self.assertIsNone(buffer.lookup(0x400010))

    def test_a_return_that_goes_elsewhere(self):
        """The target buffer remembers the last return: a function called from two places comes back
        to the wrong one the second time, and the pipeline notices."""
        program = [("jal", 1, "nap"), ("addi", 5, 5, 1), ("jal", 1, "nap"), ("addi", 5, 5, 2)]
        program += [*EXIT, "nap", ("addi", 6, 6, 1), ("jalr", 0, 0, 1)]
        pipeline = run(assemble(program), btb=16)
        self.assertEqual((pipeline.registers[5], pipeline.registers[6]), (3, 2))
        self.assertEqual(pipeline.stats.flushes, 4)

    def test_sizes_that_do_not_exist(self):
        for name in ("one-bit", "two-bit"):
            with self.assertRaisesRegex(ValueError, "a power of two of entries"):
                make_predictor(name, 12)
        with self.assertRaisesRegex(ValueError, "a power of two of entries"):
            TargetBuffer(3)
        with self.assertRaisesRegex(ValueError, "unknown predictor 'crystal-ball'"):
            make_predictor("crystal-ball")


class Images(unittest.TestCase):
    def test_there_and_back(self):
        for name in ("sort", "instructions"):
            image = image_of(find(name))
            again = parse_image(format_image(image, ["a comment"]), name)
            self.assertEqual(again.text, image.text)
            self.assertEqual(again.data, image.data)

    def test_errors_name_the_line(self):
        for text, message in (
            ("T 0x00400000 00000073\nQ 0 0", "line 2: expected T or D"),
            ("T 0x00400000 snack", "line 1: an address or a word is not hexadecimal"),
            ("T 0x00400002 00000073", "line 1: addresses are multiples of 4"),
            ("D 0x10010000 00000001", "no line T"),
            ("T 0x00400004 00000073", "with no gap"),
        ):
            with self.assertRaisesRegex(ImageError, message):
                parse_image(text, "broken")


class WithTheCacheSimulator(unittest.TestCase):
    def test_the_data_cache_sees_the_recorded_trace(self):
        """The matrix walks: the data cache of the pipeline has the hits and misses that the cache
        simulator finds in the trace recorded by RARS, 129 misses by rows and 513 by columns."""
        for order, misses in (("rows", 129), ("columns", 513)):
            config = CacheConfig.build(cache_size=256, mapping="direct")
            pipeline = run(image_of(find(f"matrix-{order}")), dcache=config)
            alone = Cache(config)
            trace = read_trace(str(REPOSITORY / TRACES / f"matrix-{order}.trace"))
            alone.replay(entry for entry in trace if entry.kind != "I")
            alone.flush()  # as the pipeline does at the end
            self.assertEqual(pipeline.memory.dcache.stats, alone.stats)
            self.assertEqual(alone.stats.total_misses, misses)

    def test_wrong_path_fetches_go_through_the_instruction_cache(self):
        """The loop of countdown is guessed wrong three times. Each time the fetch had asked for the
        ecall after it, which is thrown away, and for the address after the end of the program, which
        never reaches the cache: 11 + 3 accesses."""
        config = CacheConfig.build(cache_size=256)
        pipeline = run(image_of(find("countdown")), icache=config)
        self.assertEqual(pipeline.memory.icache.stats.accesses["I"], 14)

    def test_the_same_block_size_on_both_sides(self):
        small, large = (CacheConfig.build(cache_size=64, block_size=size) for size in (16, 32))
        with self.assertRaisesRegex(ValueError, "same block size"):
            make(image_of(find("sort")), icache=small, dcache=large)


class Errors(unittest.TestCase):
    def test_a_program_that_does_something_wrong(self):
        """The pipeline and the plain interpreter stop with the same message, which says where."""
        for program, message in (
            ([("lw", 5, 2, 2)], "at 0x00400000, lw t0, 2(sp): a load of 4 bytes"),
            ([("sw", 5, 0, 0)], "a store at 0x00000000"),
            ([("addi", 17, 0, 99), ("ecall",)], "the system call 99"),
            ([("addi", 17, 0, 5), ("ecall",)], "after the end of the input"),
            ([("word", 0x0000000F)], "illegal 0x0000000f: not an instruction of RV32IM"),
            ([("addi", 5, 0, 1)], "at 0x00400004, (no instruction): the program left"),
            ([("jalr", 0, 0, 0)], "at 0x00000000, (no instruction): the program left"),
        ):
            image = assemble(program)
            messages = set()
            for attempt in (
                lambda image=image: run(image),
                lambda image=image: run(image, forwarding=False),
                lambda image=image: Sequential(image).run(),
            ):
                with self.assertRaises(ProgramError) as caught:
                    attempt()
                messages.add(str(caught.exception))
            self.assertEqual(len(messages), 1, messages)
            self.assertIn(message, messages.pop())

    def test_the_wrong_path_does_no_harm(self):
        """After a branch that is taken come a store to address 0, a word that is no instruction and a
        call that does not exist: they are fetched, and thrown away before they do anything."""
        for bad in (("sw", 5, 0, 0), ("word", 0xFFFFFFFF), ("ecall",)):
            program = [("addi", 17, 0, 99), ("beq", 0, 0, "over"), bad, bad, "over", *EXIT]
            for predictor in PREDICTORS:
                self.assertEqual(run(assemble(program), predictor=predictor).system.status, 0)

    def test_nothing_runs_after_the_end(self):
        """Behind the exit call come a branch and a store: neither happens."""
        for after in (("beq", 0, 0, "back"), ("sw", 5, 0, 8)):
            program = [("lui", 8, 0x10010), ("addi", 5, 0, 7), "back", *EXIT, after, after]
            pipeline = run(assemble(program))
            self.assertEqual(pipeline.memory.contents(), {})
            self.assertEqual((pipeline.stats.branches, pipeline.stats.flushes), (0, 0))

    def test_a_program_that_never_ends_is_stopped(self):
        pipeline = make(assemble(["here", ("jal", 0, "here")]))
        with self.assertRaisesRegex(ProgramError, "more than 1000 cycles"):
            pipeline.run(max_cycles=1000)


if __name__ == "__main__":
    unittest.main()
