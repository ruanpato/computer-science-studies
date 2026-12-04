**English** · [Português](README.pt-BR.md)

# Computer organization

Combinational and sequential circuits in gates and in VHDL, programs in MIPS and RISC-V assembly, and simulators of a
cache and of a pipeline:
two decoders, from ASCII to braille and from four bits to a display of seven segments, taken from the truth table to a
circuit of Logisim Evolution and to VHDL;
code converters between binary and Gray code, adders, registers, state machines and a processor with an
accumulator that runs a game, simulated with GHDL; a loop over two vectors, a menu, a MIDI note and a
minesweeper game, run in the MARS simulator, with C versions of two of them; exercises on arrays, recursion
and loops in RV32I, run in RARS with their memory traces, each with a C version; the triangles of the Stirling
numbers in RV32IM and in C, compared line by line; a cache whose mapping and policies are parameters,
which replays the memory accesses of RISC-V programs recorded in RARS; and a five-stage pipeline that runs those
programs, by hand and compiled, and says where their cycles go. Two notes compare the instruction sets and place
everything in the levels of a computer, with their code checked by the simulators. Each folder below is a work of its
own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [logic-circuits](logic-circuits/README.md) | an ASCII to braille converter and a decoder for a display of seven segments, from the truth table through Karnaugh maps to circuits of gates for Logisim Evolution, with a minimizer that draws them and a simulation of every row | `java` |
| [logic-circuits/vhdl](logic-circuits/vhdl/README.md) | the same two decoders in VHDL, checked against the same test vectors | `vhdl` |
| [digital-systems](digital-systems/README.md) | Gray code converters, a four-bit carry lookahead adder and an eight-bit adder made of two lookahead blocks, with self-checking testbenches | `vhdl` |
| [sequential-circuits](sequential-circuits/README.md) | a 6-bit adder in two's complement, a shift register and an asynchronous counter made of D flip-flops, and one sequence detector as a Moore and as a Mealy machine, with exhaustive testbenches and waveforms drawn in the terminal | `vhdl` |
| [accumulator-cpu](accumulator-cpu/README.md) | a 16-bit multi-cycle processor with an accumulator, its datapath and control unit, a memory and a console, with an assembler, programs up to a game, a view of the registers cycle by cycle, and a model that every run is compared with | `vhdl` |
| [mips](mips/README.md) | MIPS programs run in MARS without its window: the exercises and the minesweeper game, with recorded games and the machine code of each kind of instruction | `mips` |
| [mips/c-versions](mips/c-versions/README.md) | the vector exercise and the minesweeper game in C, built with warnings as checks and run under Valgrind | `c-cpp` |
| [riscv](riscv/README.md) | RV32I programs run in RARS: the minimum, a swap and a selection sort of an array, recursive factorial and Fibonacci, multiplication by shifts and adds, a times table and Floyd's triangle, with unit tests that check the calling convention and the memory trace of each run | `riscv` |
| [riscv/c-versions](riscv/c-versions/README.md) | the same eight programs in C, which print the same bytes as the RISC-V ones for every recorded case, with unit tests against references | `c-cpp` |
| [instruction-sets](instruction-sets/README.md) | the largest element of an array in RV32I, and the check of the code that the notes on RISC and CISC and on the levels of a computer quote: every block is in its file, every RISC-V word is the one RARS makes | `riscv` |
| [instruction-sets/mips](instruction-sets/mips/README.md) | the same routine in MIPS, and the same check of the notes with the MIPS words of MARS | `mips` |
| [stirling-triangles](stirling-triangles/README.md) | the triangles of the Stirling numbers of both kinds in RV32IM: recursion with its frames on the stack, the same with a table, and loops, in 64-bit numbers kept in pairs of registers, with instructions and stack counted per size | `riscv` |
| [stirling-triangles/c-version](stirling-triangles/c-version/README.md) | the same programs in C, which print the same bytes, with unit tests that list the permutations and the partitions the numbers count | `c-cpp` |
| [cache-simulator](cache-simulator/README.md) | a cache with direct, set-associative and fully associative mapping, five replacement policies and two write policies, which replays memory traces and shows hits, misses, their causes and the lines of each set | `python` |
| [cache-simulator/traces](cache-simulator/traces/README.md) | the trace format, and two RISC-V programs that walk a matrix by rows and by columns, recorded by RARS as traces | `riscv` |
| [pipeline-simulator](pipeline-simulator/README.md) | a five-stage RISC-V pipeline with and without forwarding, five branch predictors, a branch target buffer and the caches of the cache simulator, with diagrams of the stages by cycle, a step mode and the cause of every lost cycle | `python` |
| [pipeline-simulator/programs](pipeline-simulator/programs/README.md) | the machine code of the 29 programs of the pipeline simulator, assembled by RARS, and how each ran there | `riscv` |

From the root of the repository:

```sh
./run computer-organization/logic-circuits test     # simulate the circuits of gates and check them, their maps and their counts
./run computer-organization/logic-circuits demo     # a scripted session, with a word in braille and a price on the display
./run computer-organization/logic-circuits/vhdl test  # check the same two decoders in VHDL
./run computer-organization/digital-systems test    # simulate every testbench and compare the waveforms
./run computer-organization/sequential-circuits test  # synthesise the registers and state machines and run their testbenches
./run computer-organization/sequential-circuits demo  # a scripted session, with the waveforms in the terminal
./run computer-organization/accumulator-cpu test    # test the blocks of the processor and run the programs on it
./run computer-organization/accumulator-cpu run run pantry   # play a game on the processor
./run computer-organization/mips test               # run every program in MARS and compare its output
./run computer-organization/mips shell              # open a shell where mars minesweeper/main.s plays the game
./run computer-organization/riscv test              # run every RISC-V program in RARS and compare its output
./run computer-organization/riscv demo              # play the scripted session of the RISC-V programs
./run computer-organization/instruction-sets test       # check the code of two notes, with RARS
./run computer-organization/instruction-sets/mips test  # check the code of two notes, with MARS
./run computer-organization/stirling-triangles test   # run the Stirling triangles in RARS and compare their output
./run computer-organization/stirling-triangles demo   # a scripted session of the Stirling triangles
./run computer-organization/cache-simulator test    # unit, comparison and end-to-end tests of the simulator
./run computer-organization/cache-simulator demo    # a scripted session of the simulator
./run computer-organization/pipeline-simulator test   # state against RARS, cycles by hand and by formulas, and end-to-end tests
./run computer-organization/pipeline-simulator demo   # a scripted session of the pipeline simulator
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Combinational circuits](notes/combinational-circuits.md) | Boolean functions and XOR, Gray code and the conversion both ways, sums of products, Karnaugh maps and rows that do not matter, the method of Quine and McCluskey, the half and the full adder, why a ripple-carry adder is slow, and two's complement with its overflow |
| [Sequential circuits and state machines](notes/sequential-circuits.md) | the D flip-flop, the shift register and the asynchronous counter, Moore and Mealy machines and how their outputs differ, and the detector of any pattern |
| [A processor in several cycles](notes/multicycle-processor.md) | the accumulator and the addressing modes, the datapath, the control unit with its states, cycles per instruction, multiplication and division in steps, routines without a stack, and memory-mapped devices |
| [Carry lookahead](notes/carry-lookahead.md) | the generate and propagate signals, the carry equations of a 4-bit block, the group signals, and the two ways of joining blocks |
| [Cache memory](notes/cache-memory.md) | locality, the split of an address into tag, index and offset, the three mappings, the replacement and write policies, the three kinds of misses and the average access time, with traces worked out by hand |
| [The five-stage pipeline](notes/pipelining.md) | the stages and the registers between them, the ideal gain, data hazards, waiting and forwarding, the load and its use, branches and their flushes, predictors with one and two bits, the branch target buffer, and what a cache miss costs, with the cycles drawn by the simulator |
| [MIPS assembly and the calling convention](notes/mips-calling-convention.md) | the instruction formats and their machine code, the registers, `jal` and `jr`, the stack frame and the system calls of MARS, with the departures of the game from the convention |
| [RISC-V: memory access, recursion and the stack](notes/riscv-memory-and-recursion.md) | the registers and formats of RV32I, the address of an array element, selection sort, the calling convention, the frames of a recursion, the calls of Fibonacci, multiplication by shifts and adds, and how to read a memory trace |
| [RISC and CISC](notes/risc-and-cisc.md) | instruction formats and their fields, the limits of a fixed size, addressing modes, the load-store design, the cost of decoding, and one routine in MIPS and in RISC-V with the encodings side by side |
| [A computer in levels](notes/multilevel-machine.md) | the six levels from the digital logic to a high-level language, translation and interpretation, where each project of the repository lives, and one line of C followed down to the carries of an adder |
| [Stirling numbers: recursion and 64-bit integers](notes/stirling-recursion-and-wide-integers.md) | the two recurrences and what they count, a routine that calls itself twice and its number of calls, memoisation, 64-bit products, sums and decimal text on RV32IM, with each step worked out by hand |

The books and manuals are in the [computer organization references](../docs/references/computer-organization.md).
