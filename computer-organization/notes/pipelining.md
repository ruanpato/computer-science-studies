**English** · [Português](pipelining.pt-BR.md)

# The five-stage pipeline

A processor can start an instruction before the one ahead of it is done, as a cook pours the second pancake while the
first one gets its syrup. Each instruction takes as long as before, and more of them finish per second. The
trouble begins when an instruction needs something that the one ahead of it has not delivered yet: a value, or the
answer to where the program goes next. This note follows that trouble cycle by cycle, with the numbers that a model in
this repository gives.

**Before reading:** [a processor in several cycles](multicycle-processor.md), for the datapath and the cycles per
instruction, and the RISC-V instructions of
[RISC-V: memory access, recursion and the stack](riscv-memory-and-recursion.md). The last part uses
[cache memory](cache-memory.md).
**In this repository:** the [pipeline simulator](../pipeline-simulator/README.md), which drew every diagram below, and
its [programs](../pipeline-simulator/programs/README.md). What an instruction set does to make these stages possible is in
[RISC and CISC](risc-and-cisc.md).

## Five stages

The work of an instruction is cut into five parts, each with its own hardware:

| Stage | Name | What it does | What it uses |
|---|---|---|---|
| IF | fetch | reads the instruction at the program counter | the instruction memory |
| ID | decode | finds out what the instruction is and reads its registers | the register file |
| EX | execute | adds, compares, or computes an address | the ALU |
| ME | memory | reads or writes data | the data memory |
| WB | write-back | puts the result in its register | the register file |

Between two stages there is a **pipeline register**, named after both: IF/ID, ID/EX, EX/MEM and MEM/WB. At each
clock edge the registers take what the stage before them produced, and every instruction moves one stage ahead. So
that an instruction finds everything it needs with it, the registers carry the values and also the facts about the
instruction, such as the number of the register it will write three cycles later.

```mermaid
flowchart LR
    IF[IF] --> R1[[IF/ID]] --> ID[ID] --> R2[[ID/EX]] --> EX[EX] --> R3[[EX/MEM]] --> ME[ME] --> R4[[MEM/WB]] --> WB[WB]
    WB -->|the register file| ID
```

### The ideal gain

The first instruction ends in cycle 5, and each of the others one cycle later. For $n$ instructions,

```math
\text{cycles} = n + 4
```

Suppose that the five stages take 300, 200, 250, 300 and 150 picoseconds. A processor that does the whole
instruction in one clock cycle needs a cycle of 1200 ps. With a pipeline, the cycle only has to fit the slowest stage,
300 ps. For many instructions the gain tends to

```math
\lim_{n \to \infty} \frac{1200 \cdot n}{300 \cdot (n + 4)} = 4
```

It is 4 and not 5, because the stages are not equal. The time of one instruction even grows, from 1200 to
$5 \cdot 300 = 1500$ ps: a pipeline improves how many instructions finish per second, not how long one of them takes.

What spoils the ideal count is a **hazard**: a cycle in which an instruction cannot go on. The average number of
cycles per instruction, the **CPI**, tells how bad it is:

```math
\text{CPI} = \frac{\text{cycles}}{n} \approx 1 + \frac{\text{cycles lost}}{n}
```

## Data hazards

An instruction is in decode while the one ahead of it is only in execute. If it reads the register that the other one
writes, the register file still has the old value.

### Waiting

The plain remedy is to hold the instruction in decode until its operands are in the register file. The stages ahead go
on, and the place that opens in execute gets a **bubble**, an instruction that does nothing.

The register file helps a little: it writes in the first half of a cycle and reads in the second half. An instruction
can therefore be in decode in the same cycle in which the other one is in write-back. The wait depends on how many
instructions are between the two:

| Instructions in between | Cycles of waiting |
|---|---|
| 0 | 2 |
| 1 | 1 |
| 2 or more | 0 |

### Worked example

In `chain`, each of `add`, `sub` and `xor` uses the result of the instruction before it. An instruction that waits is
shown in lower case:

```text
$ python -m pipesim diagram chain --no-forwarding
chain
Operands: without forwarding
Predictor: not-taken (never taken)

                         1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
   1 addi a7, zero, 10  IF ID EX ME WB
   2 addi t0, zero, 5      IF ID EX ME WB
   3 add t1, t0, t0           IF ID id id EX ME WB
   4 sub t2, t1, t0              IF if if ID id id EX ME WB
   5 xor t3, t2, t1                       IF if if ID id id EX ME WB
   6 ecall                                         IF if if ID EX ME WB
...
16 cycles = 6 instructions + 4 to fill the pipeline + 6 waiting for operands + 0 lost to branches, jumps and caches
```

`add` (3) waits in decode in cycles 5 and 6, and reads `t0` in cycle 6, when `addi` (2) is in WB. The instruction
behind it waits in fetch at the same time. Three dependent instructions, two cycles each: $6 + 4 + 6 = 16$.

### Forwarding

The result of `addi` exists long before it gets to the register file: the ALU computed it in EX. **Forwarding** takes
it from a pipeline register straight to the input of the ALU. For a register `r` that the instruction in execute
reads:

```text
if r is x0:                               the value is 0
else if the instruction in ME writes r:   take its result from EX/MEM
else if the instruction in WB writes r:   take its value from MEM/WB
else:                                     use what decode read
```

The order matters. If both instructions write `r`, the one in ME is the newer one, and its value is the right one.

```text
$ python -m pipesim step chain --from 6 --cycles 1
...
Cycle 6
  stage  instruction          what it does
  IF     #6 ecall             0x00400014
  ID     #5 xor t3, t2, t1
  EX     #4 sub t2, t1, t0    result 0x00000005
  ME     #3 add t1, t0, t0    passes on
  WB     #2 addi t0, zero, 5  t0 = 0x00000005
  > #4 takes t1 from EX/MEM, the result of #3
  > #4 takes t0 from MEM/WB, the result of #2
...
```

With forwarding, `chain` takes $6 + 4 = 10$ cycles.

### The load that forwarding does not save

A load has its value at the end of ME, when the instruction right behind it is at the end of EX. A value cannot go back
in time, so that instruction waits one cycle:

```text
$ python -m pipesim diagram load-use
load-use
Operands: with forwarding
Predictor: not-taken (never taken)

                         1  2  3  4  5  6  7  8  9 10
   1 addi a7, zero, 10  IF ID EX ME WB
   2 lui t0, 0x10010       IF ID EX ME WB
   3 lw t1, 0(t0)             IF ID EX ME WB
   4 add t2, t1, t1              IF ID id EX ME WB
   5 ecall                          IF if ID EX ME WB
...
```

This is the **load-use hazard**. Decode detects it, by comparing the registers it reads with the one that a load in
EX will write. Whoever writes the code, a person or a compiler, can fill that cycle with an instruction that does not
need the value, as the program `load-gap` does.

### In the code

In the simulator, `Pipeline._must_wait` in
[pipesim/pipeline.py](../pipeline-simulator/pipesim/pipeline.py) decides whether decode holds its instruction. It runs
after the instructions ahead moved, so `me` is the one that has just left EX. Without the lines that tell the story of
the cycle, it is:

```python
for older in (self.me, self.wb):
    if not older or older.instruction.destination not in sources:
        continue
    if self.forwarding and not (older is self.me and older.instruction.late):
        continue
    return True
return False
```

`late` is true for the instructions whose value comes from the memory stage. Without forwarding, both `older`
instructions are a reason to wait; with it, only a late one right ahead.

## Control hazards

The fetch stage needs the address of the next instruction in every cycle. A conditional branch only compares its
registers in EX, two cycles after it was fetched. In the meantime the fetch follows a guess. If the guess was wrong,
the two instructions behind the branch are turned into bubbles: a **flush**. They did no harm, since nothing writes a
register or memory before ME.

```text
$ python -m pipesim diagram branch-taken
branch-taken
Operands: with forwarding
Predictor: not-taken (never taken)

                                  1  2  3  4  5  6  7  8  9 10
   1 addi a7, zero, 10           IF ID EX ME WB
   2 beq zero, zero, 0x00400010     IF ID EX ME WB
   3 addi t0, zero, 1                  IF ID --
   4 addi t1, zero, 2                     IF --
   5 addi t2, zero, 3                        IF ID EX ME WB
   6 ecall                                      IF ID EX ME WB
...
```

How many cycles are lost depends on when the processor knows better. In this model:

| What happened | When the fetch is corrected | Cycles lost |
|---|---|---|
| a branch guessed not taken, and not taken | never | 0 |
| a branch guessed taken, and taken | in ID, which adds the offset to the address | 1 |
| a branch guessed wrong | in EX, which compares | 2 |
| `jal` | in ID | 1 |
| `jalr`, whose target is in a register | in EX | 2 |

A processor can also compare in decode, with a comparator of its own there. A wrong guess then costs 1 cycle, and in
exchange a branch waits for a value that the instruction just ahead of it is still computing.

### Guessing

A **static** predictor says the same about a branch every time: never taken, always taken, or taken when it goes back,
because a branch that goes back usually closes a loop.

A **dynamic** predictor remembers. It has a table of small counters, and the low bits of the address of the branch
choose one. With one bit, the counter is the last outcome. With two bits, it counts from 0 to 3, goes up when the branch is
taken and down when it is not, and guesses taken from 2 on:

```mermaid
stateDiagram-v2
    direction LR
    s0: 0, not taken
    s1: 1, not taken
    s2: 2, taken
    s3: 3, taken
    s0 --> s1: taken
    s1 --> s2: taken
    s2 --> s3: taken
    s3 --> s3: taken
    s3 --> s2: not taken
    s2 --> s1: not taken
    s1 --> s0: not taken
    s0 --> s0: not taken
```

### Worked example

In `nested-loops`, a loop of three turns runs inside a loop of four, and both test at the bottom. The inner branch
goes taken, taken, not taken, four times over. The counters start at the highest value that says not taken: 0 with one
bit, 1 with two.

| Turn of the outer loop | 1 | | | 2 | | | 3 | | | 4 | | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| outcome | T | T | N | T | T | N | T | T | N | T | T | N |
| one bit, before | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 |
| the guess is | wrong | right | wrong | wrong | right | wrong | wrong | right | wrong | wrong | right | wrong |
| two bits, before | 1 | 2 | 3 | 2 | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 |
| the guess is | wrong | right | wrong | right | right | wrong | right | right | wrong | right | right | wrong |

One bit is wrong twice in every turn: when the loop ends, and when it starts again, since the last outcome was the
end. Two bits survive the end of the loop: 3 goes to 2, which still says taken. That is 8 wrong guesses against 5. The outer
branch, with its outcomes T, T, T, N, adds 2 to each. Of the 16 branches, one bit guesses 6 and two bits 9:

```text
$ python -m pipesim predictors nested-loops
Operands: with forwarding; 64 counters

Conditional branches guessed right
  program       branches    taken  not-taken    taken  backward  one-bit  two-bit
  nested-loops        16  68.75 %    31.25 %  68.75 %   68.75 %  37.50 %  56.25 %
  all                 16             31.25 %  68.75 %   68.75 %  37.50 %  56.25 %

Cycles
  program       instructions  not-taken  taken  backward  one-bit  two-bit
  nested-loops            39         65     64        64       69       66
  all                     39         65     64        64       69       66
```

Both branches of this program close a loop, so always saying taken is wrong only once per loop, and no counter beats
it. Other branches skip something, or leave a loop from its top, and go the other way: over the
[eighteen programs](../pipeline-simulator/README.md#branch-predictors) of the simulator, two bits are right in 82.36 %
of the branches, and always saying taken in 39.68 %.

### Knowing where to go

A right guess of taken still lost a cycle, because only decode knows the target. A **branch target buffer** is a table in
the fetch stage, from the address of an instruction to where it went last time. If the address being fetched is in the
table, the next fetch goes to the target at once. A loop with a right guess then loses nothing:

```text
$ python -m pipesim diagram countdown --predictor two-bit --btb 16
...
   3 addi t0, t0, -1                 IF ID EX ME WB
   4 bne t0, zero, 0x00400008           IF ID EX ME WB
   5 ecall                                 IF ID --
   6 (no instruction)                         IF --
   7 addi t0, t0, -1                             IF ID EX ME WB
   8 bne t0, zero, 0x00400008                       IF ID EX ME WB
   9 addi t0, t0, -1                                   IF ID EX ME WB
  10 bne t0, zero, 0x00400008                             IF ID EX ME WB
...
```

The first time, the branch is not in the table and costs 2 cycles. Then `addi` follows `bne` with no gap. The
table compares the whole address, since a target of another instruction would send the program to the wrong place.

## Caches in a pipeline

IF and ME both use memory, in the same cycle and for different instructions. One memory with one door would make them
wait for each other, a **structural hazard**. Two caches, one for instructions and one for data, solve it.

A miss in the instruction cache holds only IF: the instructions ahead go on, and bubbles follow them. A miss in the data
cache holds ME, and nobody can pass an instruction that is stopped there, so IF, ID and EX stop too. If each miss waits
$p$ cycles,

```math
\text{CPI} \le 1 + \frac{4 + s + b + p \cdot (m_I + m_D)}{n}
```

where $s$ are the waits for operands, $b$ the cycles lost to branches and jumps, and $m_I$ and $m_D$ the misses of each
cache. It is a bound and not an equality because waits overlap: while a load waits in ME, an instruction cache miss
goes on being served, and only the longer one is felt. A guess that was wrong can also cut a fetch miss short.

### Worked example

The selection sort of the RISC-V exercises runs 1078 instructions. With the 2-bit predictor, 512 bytes of instruction
cache and 256 of data cache, and $p = 10$, the simulator counts $s = 87$, $b = 307$, $m_I = 34$ and $m_D = 12$. The
bound gives $1078 + 4 + 87 + 307 + 460 = 1936$ cycles. The run takes 1803, a CPI of 1.673: the 12 data misses cost their 120
cycles, and the 34 instruction misses cost 207 of the 340 that they would cost alone.

## Common mistakes

- Expecting five times the speed from five stages. The slowest stage sets the clock, and the hazards add cycles.
- Counting a wait of 3 cycles for the instruction after the one that writes its operand. It is 2 when the register
  file writes in the first half of the cycle and reads in the second.
- Thinking that forwarding ends all the waiting. The use of a loaded value in the next instruction still waits.
- Taking the value from MEM/WB when both pipeline registers have one for the same register. The newer instruction is
  the one in ME.
- Forwarding a result whose destination is `x0`. It is thrown away, and the next instruction must read 0.
- Judging a predictor only by its share of right guesses. What counts is cycles: a right guess of taken may still cost one,
  and programs with few branches gain little.

## Check yourself

1. How many cycles does `load-gap` take without forwarding? Count the waits from the table of this note, then check with
   `python -m pipesim diagram load-gap --no-forwarding`.
2. A 2-bit counter is at 3. After how many outcomes not taken in a row does its guess change? And from 0, how many taken?
3. Give the inner loop of `nested-loops` ten turns instead of three. How many of its 40 branches does each of `taken`,
   `one-bit` and `two-bit` guess wrong? Count first. Then change a copy of the program, assemble it as the
   [README of the programs](../pipeline-simulator/programs/README.md) says, and run it with each `--predictor`.
4. Why can a wrong path bring a block into the instruction cache, and why does that never change what the program
   prints?

## References

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. The chapter on the processor: the five stages and their registers,
  forwarding, the load-use hazard and the branches.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014. The appendix on pipelining, and the cost of each hazard in cycles per instruction.
- SMITH, James E. A study of branch prediction strategies. In: 25 years of the international symposia on computer
  architecture (selected papers). New York: ACM, 1998. p. 202-215. DOI 10.1145/285930.285980. Static strategies and
  tables of counters, compared by the share of right guesses.
- LEE; SMITH. Branch prediction strategies and branch target buffer design. Computer, v. 17, n. 1, p. 6-22, 1984. DOI
  10.1109/MC.1984.1658927. The table of targets, and what it holds.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA. What each instruction does; it says nothing
  about stages, which are up to the processor.
