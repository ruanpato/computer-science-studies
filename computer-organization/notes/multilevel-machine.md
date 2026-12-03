**English** · [Português](multilevel-machine.pt-BR.md)

# A computer in levels

Nobody writes a game with transistors. Between the person and the circuit there is a pile of machines, each made with
the one below it and simpler to use than it. A program for one level knows nothing about the levels underneath. This
note goes down the pile with one line of C, from the language to the gates, and says which projects of this repository
live on each level.

**Before reading:** [combinational circuits](combinational-circuits.md) and
[RISC-V: memory access, recursion and the stack](riscv-memory-and-recursion.md).
**In this repository:** nearly all of [computer organization](../README.md), the [compilers](../../compilers/README.md) and
the [operating systems](../../operating-systems/README.md); the work that checks the code quoted here is
[instruction sets](../instruction-sets/README.md).

## Six levels

| Level | Machine | Its "instructions" | How it runs on the level below |
|---|---|---|---|
| 5 | high-level language | statements and expressions: C, Tatu, Scheme | a compiler translates it, or an interpreter runs it |
| 4 | assembly language | one name per machine instruction, and labels | an assembler translates it |
| 3 | operating system | the instructions of level 2, and system calls | level 2 runs the plain instructions, and the system serves the calls |
| 2 | instruction set (ISA) | 32-bit words: `add`, `lw`, `beq` | the processor carries out each one |
| 1 | microarchitecture | transfers between registers, once per clock cycle | the control sets the signals of the circuits |
| 0 | digital logic | gates and flip-flops | it is the circuit |

There are two ways to go down a level:

- **translation**: the whole program becomes another one, of the level below, which then runs by itself. Compilers and
  assemblers do that;
- **interpretation**: a program, or a circuit, of the level below reads each instruction and does what it says. The
  processor does that with the words of level 2, and so does a simulator such as RARS.

Level 3 is a mix. A program on an operating system still uses the instructions of the processor, with no one in
between. Only the system calls, and what the system does behind the scenes, such as virtual memory, are new.

Levels 5 and 4 are for people who solve a problem, and those under them mostly run programs of others. That is why the
change from translation to interpretation happens around there. It is a habit and not a law: the interpreter of Scheme
in this repository runs level 5 by interpretation.

### The projects of this repository

```mermaid
flowchart TB
    subgraph L5[Level 5: high-level languages]
        direction LR
        C[C versions of the exercises] ~~~ TATU[Tatu and its compiler] ~~~ SCHEME[Scheme interpreter]
    end
    subgraph L4[Level 4: assembly]
        direction LR
        MIPS[MIPS exercises and minesweeper] ~~~ RV[RISC-V exercises] ~~~ ST[Stirling triangles]
    end
    subgraph L3[Level 3: operating system]
        direction LR
        CPUS[CPU scheduling] ~~~ PAGE[page replacement] ~~~ THREADS[threads and semaphores]
    end
    subgraph L2[Level 2: instruction set]
        direction LR
        ISA[largest, in two sets] ~~~ IMG[images of the pipeline simulator]
    end
    subgraph L1[Level 1: microarchitecture]
        direction LR
        PIPE[five-stage pipeline] ~~~ CACHE[cache simulator] ~~~ ACC[accumulator CPU]
    end
    subgraph L0[Level 0: digital logic]
        direction LR
        COMB[adders and Gray code] ~~~ SEQ[registers and state machines]
    end
    L5 -->|compiled, or interpreted| L4
    L4 -->|assembled| L3
    L3 -->|system calls are served, the rest runs directly| L2
    L2 -->|interpreted by the control| L1
    L1 -->|made of| L0
```

| Level | Works |
|---|---|
| 5 | the C versions of the [MIPS](../mips/c-versions/README.md) and [RISC-V](../riscv/c-versions/README.md) programs, [Tatu](../../compilers/tatu-language/README.md), the [Scheme interpreter](../../programming-languages/scheme-interpreter/README.md) |
| from 5 to 4 | the [front end](../../compilers/front-end/README.md), the [semantic analysis](../../compilers/semantic-analysis/README.md) and the [back end](../../compilers/back-end/README.md) of the Tatu compiler |
| 4 | [MIPS](../mips/README.md), [RISC-V](../riscv/README.md), the [Stirling triangles](../stirling-triangles/README.md) |
| 3 | [CPU scheduling](../../operating-systems/cpu-scheduling/README.md), [page replacement](../../operating-systems/page-replacement/README.md), a [shell](../../operating-systems/unix-shell/README.md), and the programs with [threads](../../operating-systems/README.md) |
| 2 | [instruction sets](../instruction-sets/README.md), the [images](../pipeline-simulator/programs/README.md) of the pipeline simulator |
| 1 | the [pipeline simulator](../pipeline-simulator/README.md), the [cache simulator](../cache-simulator/README.md), the [accumulator CPU](../accumulator-cpu/README.md) |
| 0 | [digital systems](../digital-systems/README.md), [sequential circuits](../sequential-circuits/README.md) |

The accumulator CPU goes through the pile by itself: it has an assembler (4 to 2), an instruction set (2), a datapath with
its control unit (1), and is written in VHDL, on top of registers and an adder (0).

## One line, from the top to the bottom

### Level 5: the language

`swap`, of the C version of the RISC-V exercises, starts by reading an element of an array:

<!-- from: computer-organization/riscv/c-versions/array.c -->
```c
void swap(int32_t *values, int i, int j) {
    int32_t kept = values[i];
```

There is an array, an index and a variable with a type. No register appears, and neither does the size of an element.

### Level 4: assembly

In the RISC-V version, the same routine names the registers, and computes the address: a word has 4 bytes, so element
$i$ is $4i$ bytes after the start.

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
swap:
        slli    t0, a1, 2
        add     t0, a0, t0              # t0 = the address of element i
...
        lw      t2, 0(t0)
```

`values` is now `a0`, `i` is `a1`, and `kept` is `t2`. What is still for people is the names: of the instructions, of the
registers, and of the place called `swap`.

### Level 3: the operating system

None of those three instructions needs the system. A program calls it for what it cannot do alone, such as writing on the
screen. `minimum` prints a number by asking for service 1:

<!-- from: computer-organization/riscv/programs/minimum.s -->
```asm
        mv      a0, s2
        li      a7, 1                   # PrintInt
        ecall
```

`ecall` leaves the program and enters whoever serves the calls: here RARS, and in a computer the operating system. The
program sees one instruction that prints. A real system also takes the processor from a program at times, to give it to
another, and moves its pages between memory and disk, and the program does not notice; those are the subjects of
[CPU scheduling](../../operating-systems/notes/cpu-scheduling.md) and
[page replacement](../../operating-systems/notes/page-replacement.md).

### Level 2: the instruction set

The assembler takes the names away. Each instruction is now a word:

<!-- words: computer-organization/riscv/lib/array.s -->

| Instruction | Word |
|---|---|
| `slli t0, a1, 2` | `0x00259293` |
| `add t0, a0, t0` | `0x005502b3` |
| `lw t2, 0(t0)` | `0x0002a383` |

The middle one, cut in fields:

| `funct7` | `rs2` (`t0`, 5) | `rs1` (`a0`, 10) | `funct3` | `rd` (`t0`, 5) | opcode |
|---|---|---|---|---|---|
| 0000000 | 00101 | 01010 | 000 | 00101 | 0110011 |

The manual of the instruction set ends here. It says that the sum of registers 10 and 5 goes to register 5, and not how, nor
in how many cycles. [RISC and CISC](risc-and-cisc.md) compares what two manuals choose at this level.

### Level 1: the microarchitecture

In a [five-stage pipeline](pipelining.md), `add` is fetched in one cycle, reads `a0` and `t0` in the next, adds in the third,
passes by the memory in the fourth, and writes `t0` in the fifth. `slli` is one stage ahead of it, and its result is
taken from the register between two stages, since it has not reached `t0` yet. None of that is visible in level 2:
another processor, with other stages, runs the same word with the same result.

```mermaid
flowchart LR
    W["0x005502b3"] --> D[decode: registers 10 and 5] --> A[adder]
    F[result of slli] -->|forwarding| A
    A --> R[register 5]
```

A processor without a pipeline makes each step a state instead. The control unit of the accumulator CPU says what happens in the
state that fetches an instruction:

<!-- from: computer-organization/accumulator-cpu/hardware/control_unit.vhd -->
```vhdl
            when fetch =>
                control.address_from_pc <= '1';
                control.memory_read <= '1';
                control.load_ir <= '1';
```

### Level 0: digital logic

The adder is a circuit, with no steps and no instructions. These are two of the four bits of the sum in the carry
lookahead adder of [digital systems](../digital-systems/README.md), where `gen` is $x \wedge y$ and `prop` is
$x \oplus y$, bit by bit:

<!-- from: computer-organization/digital-systems/four-bit-adder/lookahead_adder.vhd -->
```vhdl
    sum(0) <= carry_in xor prop(0);
    sum(1) <= ((carry_in and prop(0)) or gen(0)) xor prop(1);
```

### Worked example

Let the array start at `0x10010004`, and $i = 3$. Then `slli` gives $12$, and `add` has to give `0x10010010`. In the
lowest four bits, $0100 + 1100$:

| Bit | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| $x$ | 0 | 1 | 0 | 0 |
| $y$ | 1 | 1 | 0 | 0 |
| `gen` | 0 | 1 | 0 | 0 |
| `prop` | 1 | 0 | 0 | 0 |
| carry into the bit | 1 | 0 | 0 | 0 |
| sum, `prop` xor carry | 0 | 0 | 0 | 0 |

The carry that bit 2 generates goes through bit 3 and out to the next four bits, which turn from 0000 to 0001. That is the
`1` in `0x10010010`. Eight such blocks make a 32-bit adder, and `values[3]` in C has become the level of a few
wires.

## What the levels are for

- **Each level can change by itself.** The eight [RISC-V exercises](../riscv/README.md) run in RARS, which has no pipeline,
  and in the [pipeline simulator](../pipeline-simulator/README.md) with five predictors and any cache, and print the
  same. The tests of the simulator compare the two.
- **The border is where things are compared.** The C versions and the assembly ones print the same bytes. The Tatu
  compiler is tested by running what it generates against an interpreter of the same language.
- **Performance crosses the levels.** The two walks of a matrix in the [traces](../cache-simulator/traces/README.md) are the
  same loop with the indices exchanged, and one misses the cache 513 times and the other 129. Nothing at level 5 says so.
- **What is hardware is a choice.** A function of one level can move to another. RV32I has no multiplication, and the
  [exercises](../riscv/README.md) multiply with a routine of shifts and adds (level 4). The M extension has `mul` (level
  2). The accumulator CPU has `MUL` as an instruction, done in steps by its control (level 1).

## Common mistakes

- Taking the levels for places in the machine. They are ways of describing the same machine: while `swap` runs, all six are
  happening.
- Saying that a compiler "runs" the program. It translates, and what runs is the result. An interpreter runs it.
- Putting assembly and machine code in one level. A label and a pseudo-instruction exist only for the assembler; after it,
  there are words.
- Thinking that the instruction set says how fast an instruction is. Two processors with the same set may take different
  numbers of cycles for it.

## Check yourself

1. On which level does each of these live: a register called `t0`, the register ID/EX, a page table, a `for`, a flip-flop?
2. RARS runs a RISC-V program in a computer whose processor is not RISC-V. Between which levels is it, and does it translate
   or interpret?
3. Cut `0x0002a383` in fields and find the register that receives the value. Check with
   `python -m pipesim show sort`, in the folder of the pipeline simulator, which shows the same word.
4. Do the worked example again with $i = 4$. Does any carry leave the lowest four bits?

## References

- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall, 2007. The book
  built around these levels, with a chapter for each one from the digital logic to assembly.
- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. The
  way from a program in C to the words, and from the words to the datapath.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. The parts of a computer
  and the execution of a program, in Portuguese.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. San Francisco: Morgan Kaufmann/Elsevier,
  2007. The way up: from the gates to a processor and its assembly.

See the [computer organization references](../../docs/references/computer-organization.md).
