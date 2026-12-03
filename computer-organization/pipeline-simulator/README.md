**English** · [Português](README.pt-BR.md)

# Five-stage RISC-V pipeline

A model of a processor that works on five instructions at once, one in each stage, and runs the RISC-V
programs of this repository cycle by cycle: the exercises written by hand, and the programs that the
[Tatu compiler](../../compilers/back-end/README.md) generates. It draws which stage holds each instruction in each
cycle, says why every cycle was lost (an operand that was not ready, a branch, a jump, a cache miss), and compares
five branch predictors. Its memory accesses go through the caches of the
[cache simulator](../cache-simulator/README.md).

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | Python 3.10 or newer, standard library only, with the `cachesim` package of the [cache simulator](../cache-simulator/README.md); ruff |
| Runs in | `python`; the [programs](programs/README.md) are assembled in `riscv` |

## What it asks

A simple model of the classic pipeline, and the numbers that come out of running real programs on it:

- decode the RISC-V instructions that the programs of the repository use;
- model fetch, decode, execute, memory and write-back, with the registers between them;
- detect data hazards and solve them by waiting and by forwarding, chosen by an option;
- throw away the instructions that follow a wrong path, with static predictors and one with 2-bit counters;
- report the cycles, the instructions, the stalls, the flushes and how many branches were guessed right;
- draw the diagram of the stages by cycle in the terminal;
- send the accesses to memory to the cache simulator.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/pipeline-simulator test    # format, lint, unit and end-to-end tests
./run computer-organization/pipeline-simulator run run sort --predictor two-bit
./run computer-organization/pipeline-simulator demo    # a scripted session, without input
./run computer-organization/pipeline-simulator shell   # a shell where python -m pipesim runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts
`python -m pipesim` and appends its own arguments, hence the two `run` above; paths are relative to
this folder.

### Natively

In this folder, inside a clone of the repository, with Python 3.10 or newer and nothing else installed:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3.10+ | `python3 -m pipesim run sort --predictor two-bit` |
| macOS | Python 3.10+ | `python3 -m pipesim run sort --predictor two-bit` |
| Windows | Python 3.10+ | `py -m pipesim run sort --predictor two-bit` |

The package of the cache simulator is found in the folder next to this one. `python3 -m unittest discover -s tests`,
with `PYTHONPATH=.`, runs the unit tests; `sh tests/run-tests.sh` runs everything and also needs ruff. The commands
were checked in the container, and the simulator and the unit tests also with Python 3.12 on Windows through
`uv run --no-project python`.

### Commands

| Command | What it does |
|---|---|
| `list` | the 29 programs that come with the simulator, and what each does |
| `show PROGRAM` | the instructions and the data of a program |
| `run PROGRAM` | runs a program: its output, the cycles by cause, the branches and the caches; `--check` also runs it in a plain interpreter and compares registers, memory and output |
| `diagram PROGRAM` | one row per instruction and one column per cycle; `--from` and `--cycles` choose the window |
| `step PROGRAM` | one cycle at a time: what is in each stage, what happened, and what the pipeline registers keep; in a terminal it waits for Enter, for the number of a cycle or for `q` |
| `predictors [PROGRAM...]` | the share of the branches that each predictor guesses, and the cycles |
| `forwarding [PROGRAM...]` | the stalls and the cycles of each program with and without forwarding |

`PROGRAM` is a name from `list` or the path of an image (see
[a program of your own](#a-program-of-your-own)).

| Option | Meaning | Default |
|---|---|---|
| `--no-forwarding` | an operand comes only from the register file | forwarding on |
| `--predictor` | `not-taken`, `taken`, `backward`, `one-bit` or `two-bit` | `not-taken` |
| `--entries N` | counters of `one-bit` and `two-bit`, a power of two | 64 |
| `--btb N` | entries of a branch target buffer, a power of two; 0 is none | 0 |
| `--icache SIZE`, `--dcache SIZE` | an instruction cache and a data cache: `256`, `4KiB` | none: memory answers at once |
| `--block-size`, `--ways`, `--policy`, `--write` | the organisation of both caches, as in the cache simulator | 16, 4, `lru`, `write-back` |
| `--miss-penalty N` | cycles that a miss waits for its block | 10 |
| `--input FILE` | what the program reads, `-` for standard input | the input of `list`; none for an image of yours |
| `--no-color` | no colours; the `NO_COLOR` variable does the same | colours in a terminal |

### Example

A load, and a branch on the value it brings:

```text
$ python -m pipesim diagram load-branch
load-branch
Operands: with forwarding
Predictor: not-taken (never taken)

                                1  2  3  4  5  6  7  8  9 10 11 12 13
   1 addi a7, zero, 10         IF ID EX ME WB
   2 lui t0, 0x10010              IF ID EX ME WB
   3 lw t1, 0(t0)                    IF ID EX ME WB
   4 beq t1, zero, 0x00400018           IF ID id EX ME WB
   5 addi t2, zero, 1                      IF if ID --
   6 addi t3, zero, 2                            IF --
   7 addi t4, zero, 3                               IF ID EX ME WB
   8 ecall                                             IF ID EX ME WB
   9 (no instruction)                                     IF ID EX --
  10 (no instruction)                                        IF ID --
  11 (no instruction)                                           IF --

A stage in lower case repeats the one before it: the instruction waits there. -- is an instruction thrown away.
13 cycles = 6 instructions + 4 to fill the pipeline + 1 waiting for operands + 2 lost to branches, jumps and caches
```

The branch waits one cycle in decode (`id`), because the value leaves memory only at the end of cycle 6. It is
taken, and the two instructions fetched behind it are thrown away.

## The model

```mermaid
flowchart LR
    IF[IF: fetch] -->|IF/ID| ID[ID: decode, read registers]
    ID -->|ID/EX| EX[EX: compute, decide branches]
    EX -->|EX/MEM| ME[ME: data memory, system calls]
    ME -->|MEM/WB| WB[WB: write the register]
    ME -.->|forwarding from EX/MEM| EX
    WB -.->|forwarding from MEM/WB| EX
    EX -.->|jalr, and a branch guessed wrong| IF
    ID -.->|jal, and a branch guessed taken| IF
    IF <--> IC[(instruction cache)]
    ME <--> DC[(data cache)]
    IC <--> M[(main memory)]
    DC <--> M
```

The choices that decide the number of cycles:

| Question | In this model |
|---|---|
| A register is written and read in the same cycle | it is written in the first half and read in the second, so decode sees the value that write-back is writing |
| Where a conditional branch is decided | in execute: a wrong guess costs 2 cycles |
| Where the target is known | in decode: `jal` and a branch rightly guessed taken cost 1 cycle; `jalr` needs a register and costs 2 |
| With a branch target buffer | fetch knows the target by itself, and a right guess costs nothing, for `jal` and `jalr` too |
| Forwarding | from EX/MEM and from MEM/WB to execute; only the use of a loaded value by the very next instruction waits, 1 cycle |
| Without forwarding | an operand written by the instruction just before waits 2 cycles, by the one before that 1, by older ones none |
| An instruction cache miss | fetch waits `--miss-penalty` cycles, and the stages after it go on |
| A data cache miss | memory waits as many cycles, and every stage before it too |
| Both misses at once | the two waits overlap |
| What leaves a cache | goes to a write buffer that never fills, and costs nothing |
| `ecall` | reads `a7` and `a0` to `a2`, is served in the memory stage and gives `a0` back like a load |

Every cycle that brings no instruction to write-back carries its cause. The four cycles that fill the pipeline are
fixed, so the report adds up to the last cycle:

```math
\text{cycles} = \text{instructions} + 4 + \text{data hazards} + \text{branches} + \text{jumps} + \text{cache misses}
```

### The programs and their machine code

The simulator reads machine code. The [programs](programs/README.md) are assembled by RARS, in the `riscv` image, and
kept as text images, instead of being assembled by a new assembler in Python. This way the words are the ones that
run in RARS, the programs that `tatuc` compiles arrive in the same format, and the decoder is checked against the
listing of RARS for every instruction; an assembler of this work would be one more thing to check, and would have to
know the pseudo-instructions and the macros of RARS.

| Group | Programs |
|---|---|
| short | ten programs of a few instructions, each for one situation, with the cycles worked out in the comments, and one with every instruction of RV32IM on edge values |
| by hand | the eight [RISC-V exercises](../riscv/README.md), two of the [Stirling triangles](../stirling-triangles/README.md) and the two matrix walks of the [traces](../cache-simulator/traces/README.md) |
| compiled | from Tatu: `pantry`, `tunnels` and `crumbs`, of the [examples of the back end](../../compilers/back-end/examples/), and `factorial`, `gcd` and `stirling-second`, of the [samples of the language](../../compilers/tatu-language/README.md) |

### A program of your own

```sh
./run computer-organization/pipeline-simulator/programs run my_program.s
./run computer-organization/pipeline-simulator run run programs/build/my_program.img
```

The first command assembles a file of the folder `programs/` with RARS, and the second runs the image it writes. The
[README of the programs](programs/README.md) has the format.

## What the programs show

### Branch predictors

The 18 programs that are not short ones, with the inputs of the list:

```text
$ python -m pipesim predictors
Operands: with forwarding; 64 counters

Conditional branches guessed right
  program               branches    taken  not-taken    taken  backward  one-bit  two-bit
  minimum                     27  29.63 %    70.37 %  29.63 %   70.37 %  81.48 %  77.78 %
  swap                        24  20.83 %    79.17 %  20.83 %   79.17 %  79.17 %  83.33 %
  sort                       207  34.30 %    65.70 %  34.30 %   65.70 %  76.33 %  80.19 %
  factorial                   31  38.71 %    61.29 %  38.71 %   61.29 %  51.61 %  61.29 %
  fibonacci                  179  49.72 %    50.28 %  49.72 %   50.28 %  62.57 %  51.40 %
  multiply                     9  22.22 %    77.78 %  22.22 %   77.78 %  66.67 %  77.78 %
  times_table                205  42.93 %    57.07 %  42.93 %   57.07 %  59.51 %  73.17 %
  triangle                   135  43.70 %    56.30 %  43.70 %   56.30 %  62.96 %  75.56 %
  stirling-words            2205  23.17 %    76.83 %  23.17 %   76.83 %  64.72 %  75.01 %
  stirling-triangle          377  33.42 %    66.58 %  33.42 %   62.86 %  55.97 %  71.62 %
  matrix-rows                544  93.75 %     6.25 %  93.75 %   93.75 %  87.50 %  93.01 %
  matrix-columns             544  93.75 %     6.25 %  93.75 %   93.75 %  87.50 %  93.01 %
  tatu-pantry                 25  36.00 %    64.00 %  36.00 %   64.00 %  60.00 %  72.00 %
  tatu-tunnels                78  35.90 %    64.10 %  35.90 %   64.10 %  58.97 %  60.26 %
  tatu-crumbs                  8  12.50 %    87.50 %  12.50 %   87.50 %  87.50 %  87.50 %
  tatu-factorial              93  72.04 %    27.96 %  72.04 %   27.96 %  75.27 %  83.87 %
  tatu-gcd                  2486   7.64 %    92.36 %   7.64 %   92.36 %  94.77 %  96.98 %
  tatu-stirling-second      2200  65.23 %    34.77 %  65.23 %   34.77 %  64.64 %  74.95 %
  all                       9377             60.32 %  39.68 %   70.32 %  75.14 %  82.36 %

Cycles
  program               instructions  not-taken  taken  backward  one-bit  two-bit
  minimum                        191        251    281       251      248      249
  swap                           206        263    296       263      264      262
  sort                          1078       1494   1695      1494     1493     1477
  factorial                      182        252    278       252      262      255
  fibonacci                     2782       3676   3767      3676     3687     3727
  multiply                       179        199    211       199      201      199
  times_table                   1221       1657   1803      1657     1691     1649
  triangle                       762       1045   1138      1045     1058     1029
  stirling-words               12939      16957  19834     16957    17611    17094
  stirling-triangle             4470       5592   5968      5626     5709     5583
  matrix-rows                   2676       3956   3514      3514     3548     3518
  matrix-columns                2738       4018   3576      3576     3610     3580
  tatu-pantry                    425        523    546       523      528      525
  tatu-tunnels                  1260       1506   1578      1506     1525     1519
  tatu-crumbs                    124        145    158       145      145      145
  tatu-factorial                1624       2028   2013      2028     1995     1986
  tatu-gcd                     10037      12425  16827     12425    12428    12365
  tatu-stirling-second         25226      31553  31648     31553    31283    31015
  all                          68120      87540  95131     86690    87286    86177
```

- `backward` guesses exactly what `not-taken` does on 15 of the 18 programs. Their loops test at the top and come
  back with a `j`, which is a jump and not a branch, so their conditional branches only go forward. The two matrix
  walks test at the bottom.
- A program with short loops in a longer one, such as `stirling-words`, loses with `one-bit`: each time an inner loop
  ends, the guess is wrong there and again when the loop starts over. Two bits pay only the first, and even so guess
  less there than `not-taken`, which is right at every turn but the last.
- In the recursion of `fibonacci`, the outcome of the test for the base case has no steady side, and one bit, which
  repeats the last outcome, does better than two.
- Guesses and cycles are not the same thing. Over all the programs `two-bit` guesses 82.36 % against the 60.32 % of
  `not-taken` and saves only 1.6 % of the cycles, since a branch guessed taken still costs a cycle in decode.

That cycle is what a branch target buffer saves. With 64 entries, the last line becomes:

```text
$ python -m pipesim predictors --btb 64
...
Cycles
  program               instructions  not-taken  taken  backward  one-bit  two-bit
...
  all                          68120      79349  83304     77487    76569    75215
```

The column `not-taken` gains too: the buffer also holds the `jal` and the `jalr` instructions.

### Forwarding

```text
$ python -m pipesim forwarding sort stirling-words tatu-stirling-second
Predictor: not-taken. Stalls are cycles in which decode waits for an operand.

  program               instructions  stalls without  cycles    CPI  stalls with  cycles    CPI  speed-up
  sort                          1078             457    1864  1.729           87    1494  1.386     1.248
  stirling-words               12939            2042   18997  1.468            2   16957  1.311     1.120
  tatu-stirling-second         25226           10242   41795  1.657            0   31553  1.251     1.325
  all                          39243           12741   62656  1.597           89   50004  1.274     1.253
```

On the 18 programs together, forwarding takes the cycles per instruction (CPI) from 1.688 to 1.285. The 1220 stalls
that remain follow a load, or a system call, whose result the next instruction uses. The two last programs print the same
numbers, one written by hand and the other compiled from Tatu. The compiled one runs 1.95 times as many instructions
and takes 1.86 times as many cycles: its CPI is lower, because it loses fewer cycles to
jumps and branches for each instruction.

### Caches

```text
$ python -m pipesim run sort --predictor two-bit --icache 512 --dcache 256
...
Cycles
  what                       count  where it comes from
  instructions                1078  one per cycle when nothing is in the way
  filling the pipeline           4  before the first write-back
  stalls: data hazards          87  decode waits for an operand
  flushes: branches            125  the fetch followed another path
  flushes: jumps               182  jal and jalr, whose target comes late
  stalls: instruction cache    207  fetch waits for a block
  stalls: data cache           120  memory waits for a block
  cycles                      1803  1.673 per instruction (CPI)

Branches
  what                           count
  conditional branches             207  71 taken
  guessed right                    166  80.19 %
  mispredicted                      41  19.81 %
  jumps (jal, jalr)                159  always taken
  times the fetch was sent back    256  307 instructions thrown away

Caches
  cache         accesses  hits  misses  hit rate  blocks read  written back
  instructions      1388  1354      34   97.55 %           34             0
  data               251   239      12   95.22 %           12             5
```

The 12 misses of the data cache cost 10 cycles each. The 34 of the instruction cache cost 207 and not 340: part of a
wait happens while decode was going to wait anyway, or ends early because a branch sends the fetch elsewhere. The
instruction cache sees 1388 accesses for 1078 instructions, because the wrong paths are fetched too.

`matrix-rows` and `matrix-columns` are the programs of the recorded [traces](../cache-simulator/traces/README.md).
Their 129 and 513 misses in a direct-mapped data cache of 256 bytes are the same here and there:
`python -m pipesim run matrix-columns --dcache 256 --ways 1`.

## Concepts

- **Pipeline.** An instruction still takes five cycles, but a new one starts in each, so $n$ instructions that never
  get in the way of each other take $n + 4$ cycles instead of $5n$.
- **Data hazard.** An instruction needs a value that an older one has not written yet. It waits in decode, or takes the
  value from a pipeline register (forwarding). A value that comes from memory is too late for the next instruction.
- **Control hazard.** After a branch, the fetch has to go on before the outcome is known. It follows a guess, and what
  was fetched from a wrong path is thrown away.
- **Predictors.** The static ones always say the same for a branch. The dynamic ones keep a counter per branch: one
  bit repeats the last outcome, and two bits need two surprises in a row to change a firm guess.
- **Branch target buffer.** A table from the address of a jump to where it went, which fetch reads before it knows
  that the instruction is a jump.

The full explanation is in [the five-stage pipeline](../notes/pipelining.md).

## Tests

`tests/run-tests.sh` runs, in order:

- `ruff format --check` and `ruff check` on every source;
- the unit tests of `tests/test_*.py`, with `python -m unittest`:
  - [test_state.py](tests/test_state.py): what a program leaves behind. The plain interpreter, which runs one instruction
    after the other, ends every program with the registers, the memory, the output and the exit status that RARS
    recorded, after the same instructions in the same order. So does the pipeline, with the data accesses in the order
    of the trace of RARS and the counts that the RISC-V works recorded. Then 60 random programs, and every program of
    up to 2000 instructions, run on 60 machines (forwarding, predictor, target buffer and caches), and each must end as
    the interpreter does;
  - [test_cycles.py](tests/test_cycles.py): how long it takes. The cycles and the stalls of the short programs are worked
    out by hand, in the comments of the programs and in the test. For every program and 150 random ones, the pipeline
    also agrees with [timing.py](tests/timing.py), which computes the cycles from formulas, without stages;
  - [test_isa.py](tests/test_isa.py) and [test_parts.py](tests/test_parts.py): decoding, arithmetic at the edges, the
    predictors, the target buffer, the images, the errors, and a data cache with the same hits and misses as the
    cache simulator on the recorded traces;
  - [test_docs.py](tests/test_docs.py): each session shown in this README, in the Portuguese one and in the concept
    note prints what they show;
- end-to-end runs of the command line, each with a sentence that says what it shows, compared with
  `tests/expected/`, including the errors;
- the demo, which must play to its end.

```sh
./run computer-organization/pipeline-simulator test
./run computer-organization/pipeline-simulator/programs test   # assemble and run every program in RARS again
```

A state that differs is reported with the program and the machine. `sh tests/run-tests.sh --record` writes the expected
files again after a change that is meant.

## Limitations

- The instructions are those of RV32IM without `fence` and `ebreak`. There are no exceptions or interrupts: an illegal
  instruction, or an access that is not aligned, ends the simulation with a message.
- Every instruction spends one cycle in execute, `mul` and `div` too, where a real processor takes several.
- The system calls are the seven that the programs use, with the numbers of RARS, and cost one cycle, which says nothing
  about the time of input and output.
- A program cannot change its own instructions, and the two caches do not look at each other.
- A miss waits a fixed number of cycles, the write buffer never fills, and a wrong path abandons its instruction cache
  miss at no cost. The numbers with caches are therefore optimistic.
- Data to store is forwarded to execute and not to memory, so a load followed by a store of the same value waits a cycle.
- The predictors look only at the branch itself: there is no history of other branches, and no stack of return
  addresses.
- The model counts cycles and not time: a shorter clock cycle, the reason to have a pipeline, is not in it.
- It runs some tens of thousands of instructions per second. `fib(20)`, with over two million, is the one recorded
  case of the RISC-V exercises that the tests skip.

## Beyond the assignment

- Step mode, with the pipeline registers and what was forwarded, guessed and thrown away in each cycle:
  `python -m pipesim step load-branch`.
- The comparison of predictors over the programs, with a 1-bit predictor and one that guesses by the direction:
  `python -m pipesim predictors`.
- A branch target buffer: `python -m pipesim diagram countdown --predictor two-bit --btb 16`.
- A cause for every lost cycle, so that the report always adds up.
- Programs compiled from a language of this repository: `python -m pipesim run tatu-gcd --check`.
- A second count of the cycles, by formulas, compared with the pipeline.

## References

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014.
- SMITH, James E. A study of branch prediction strategies. In: 25 years of the international symposia on computer
  architecture (selected papers). New York: ACM, 1998. p. 202-215. DOI 10.1145/285930.285980.
- LEE; SMITH. Branch prediction strategies and branch target buffer design. Computer, v. 17, n. 1, p. 6-22, 1984. DOI
  10.1109/MC.1984.1658927.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA.

See [computer organization references](../../docs/references/computer-organization.md).
