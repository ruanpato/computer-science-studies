"""What a program leaves behind: the same on the pipeline, in the plain interpreter and in RARS."""

import itertools
import unittest

from random_programs import random_program
from support import digest, explained, image_of, recorded, run

from pipesim.catalog import PROGRAMS, REPOSITORY, RISCV, STIRLING, find
from pipesim.isa import OPERATIONS
from pipesim.memory import CacheConfig
from pipesim.predictors import PREDICTORS
from pipesim.sequential import Sequential

SMALL = CacheConfig.build(cache_size=64, block_size=16, ways=2)
THROUGH = CacheConfig.build(cache_size=128, block_size=16, ways=1, write_policy="write-through")
MACHINES = [
    {"forwarding": forwarding, "predictor": predictor, "btb": btb, "entries": 8, **caches}
    for forwarding, predictor, btb, caches in itertools.product(
        (True, False),
        PREDICTORS,
        (0, 4),
        (
            {},
            {"icache": SMALL, "dcache": SMALL, "penalty": 3},
            {"dcache": THROUGH, "penalty": 7},
        ),
    )
]


class AgainstRars(unittest.TestCase):
    def test_the_plain_interpreter_does_what_rars_did(self):
        """Every program of the catalog: the same instructions in the same order, and the same
        registers, memory, output and exit status at the end."""
        for program in PROGRAMS:
            with self.subTest(program=program.name):
                rars = recorded(program)
                plain = Sequential(image_of(program), program.input_text())
                fetches = []

                def keep(pc, _instruction, _following, fetches=fetches):
                    fetches.append(f"I 0x{pc:08x} 4\n")

                status = plain.run(on_instruction=keep)
                self.assertEqual(status, int(rars.values["status"]))
                self.assertEqual(plain.retired, int(rars.values["instructions"]))
                self.assertEqual(digest(fetches), rars.values["instruction-digest"])
                self.assertEqual(plain.registers, rars.registers)
                self.assertEqual(plain.memory.contents(), rars.memory)
                self.assertEqual(plain.system.output, rars.output)

    def test_the_pipeline_does_what_rars_did(self):
        """The same on the pipeline, with the data accesses in the order of the trace of RARS."""
        for program in PROGRAMS:
            rars = recorded(program)
            for forwarding in (True, False):
                with self.subTest(program=program.name, forwarding=forwarding):
                    pipeline = run(
                        image_of(program),
                        program.input_text(),
                        forwarding=forwarding,
                        predictor="two-bit",
                        btb=16,
                        icache=SMALL,
                        dcache=SMALL,
                    )
                    memory = pipeline.memory
                    self.assertEqual(pipeline.system.status, int(rars.values["status"]))
                    self.assertEqual(pipeline.stats.instructions, int(rars.values["instructions"]))
                    self.assertEqual(memory.reads, int(rars.values["reads"]))
                    self.assertEqual(memory.writes, int(rars.values["writes"]))
                    self.assertEqual(digest(memory.accesses), rars.values["data-digest"])
                    self.assertEqual(pipeline.registers, rars.registers)
                    self.assertEqual(memory.contents(), rars.memory)
                    self.assertEqual(pipeline.system.output, rars.output)

    def test_the_counts_are_the_ones_the_other_works_recorded(self):
        """Instructions, reads and writes as in the counts.txt of the RISC-V exercises and of the
        Stirling triangles."""
        checked = 0
        for folder, names in (
            (RISCV, {p.name: p.name for p in PROGRAMS if p.sources[0].startswith(RISCV)}),
            (STIRLING, {"words-second 8": "stirling-words"}),
        ):
            table = (REPOSITORY / folder / "tests/expected/counts.txt").read_text(encoding="utf-8")
            for line in table.splitlines()[1:]:
                fields = line.split()
                if folder == STIRLING:
                    fields = [f"{fields[0]} {fields[1]}", *fields[2:]]
                if fields[0] not in names:
                    continue
                program = find(names[fields[0]])
                pipeline = run(image_of(program), program.input_text())
                memory = pipeline.memory
                counts = [pipeline.stats.instructions, memory.reads, memory.writes]
                self.assertEqual(counts, [int(field) for field in fields[1:4]], program.name)
                checked += 1
        self.assertEqual(checked, 9)

    def test_the_recorded_cases_of_the_riscv_exercises(self):
        """Each case of computer-organization/riscv prints on the pipeline what it printed in RARS,
        the refused inputs among them. fibonacci.largest runs over two million instructions and is
        the only one that the test skips."""
        tests = REPOSITORY / RISCV / "tests"
        cases = [
            line.split()[0]
            for line in (tests / "cases.txt").read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")
        ]
        self.assertGreater(len(cases), 30)
        for case in cases:
            if case == "fibonacci.largest":
                continue
            with self.subTest(case=case):
                stdin = (tests / "input" / f"{case}.in").read_text(encoding="utf-8")
                expected = (tests / "expected" / f"{case}.txt").read_text(encoding="utf-8")
                pipeline = run(image_of(find(case.split(".")[0])), stdin, predictor="two-bit")
                status = pipeline.system.status
                ending = f"(exit status {status})\n" if status else ""
                self.assertEqual(pipeline.system.output + ending, expected)

    def test_the_compiled_samples_print_what_tatu_expects(self):
        samples = REPOSITORY / "compilers/tatu-language/samples/expected"
        for name in ("factorial", "gcd", "stirling-second"):
            program = find(f"tatu-{name}")
            expected = (samples / f"{name}.txt").read_text(encoding="utf-8")
            self.assertEqual(run(image_of(program)).system.output, expected)

    def test_every_instruction_runs_in_a_program_that_rars_ran_too(self):
        """So what each of them computes was compared with RARS, and not only with this code."""
        ran = set()
        program = find("instructions")
        Sequential(image_of(program)).run(on_instruction=lambda _pc, i, _next: ran.add(i.op))
        self.assertEqual(set(OPERATIONS) - ran, set())


class AgainstThePlainInterpreter(unittest.TestCase):
    def check(self, image, stdin, machines):
        plain = Sequential(image, stdin)
        plain.run()
        for machine in machines:
            pipeline = run(image, stdin, **machine)
            where = (image.name, machine)
            self.assertEqual(pipeline.registers, plain.registers, where)
            self.assertEqual(pipeline.memory.contents(), plain.memory.contents(), where)
            self.assertEqual(pipeline.system.output, plain.system.output, where)
            self.assertEqual(pipeline.stats.instructions, plain.retired, where)
            self.assertEqual(pipeline.stats.cycles, explained(pipeline), where)

    def test_random_programs(self):
        """60 random programs on 60 machines: every choice of forwarding, predictor, branch target
        buffer and caches leaves the same registers, memory and output."""
        self.assertEqual(len(MACHINES), 60)
        for seed in range(60):
            self.check(random_program(seed), "", MACHINES)

    def test_the_programs_of_the_catalog_on_every_machine(self):
        for program in PROGRAMS:
            if int(recorded(program).values["instructions"]) < 2000:
                self.check(image_of(program), program.input_text(), MACHINES)


if __name__ == "__main__":
    unittest.main()
