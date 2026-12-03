**English** · [Português](riscv-memory-and-recursion.pt-BR.md)

# RISC-V: memory access, recursion and the stack

RISC-V is an open instruction set built from a small base and optional extensions. RV32I, the base for
32-bit integers, has loads and stores, arithmetic and logic on registers, branches and jumps, and nothing
else: not even a multiply. This note follows the programs of this repository through the three things
every assembly programmer meets first: reaching the elements of an array in memory, calling a routine
by the rules of the calling convention, and the stack that makes recursion possible.

**Before reading:** binary and hexadecimal numbers, and what a function call is in C. The note on
[MIPS assembly and the calling convention](mips-calling-convention.md) covers the same ideas for MIPS;
RISC-V differs mostly in names and details, which this note points out.
**In this repository:** [RISC-V assembly](../riscv/README.md), eight programs run in the RARS simulator,
and their [C versions](../riscv/c-versions/README.md). The note on
[Stirling numbers](stirling-recursion-and-wide-integers.md) goes on from the recursion of this one, and
[RISC and CISC](risc-and-cisc.md) says what the choices of the instruction set cost and give.

## RV32I in one page

There are 32 registers of 32 bits, `x0` to `x31`. The calling convention gives each a name by its use, and
assembly code is written with those names:

| Name | Register | Use | Kept across a call |
|---|---|---|---|
| `zero` | `x0` | always 0; writing it does nothing | — |
| `ra` | `x1` | return address, written by `jal` | no |
| `sp` | `x2` | stack pointer | yes |
| `gp`, `tp` | `x3`, `x4` | global and thread pointers | — |
| `t0` to `t6` | `x5` to `x7`, `x28` to `x31` | temporaries | no |
| `s0` to `s11` | `x8`, `x9`, `x18` to `x27` | saved registers | yes |
| `a0` to `a7` | `x10` to `x17` | arguments; `a0` and `a1` also return the results | no |

Every instruction is one 32-bit word, in one of six formats. The register fields sit in the same bits in
all of them, which keeps the decoder simple:

| Format | Used by | Example |
|---|---|---|
| R | operations on two registers | `add t0, t0, t1` |
| I | an immediate of 12 bits, loads, `jalr` | `addi sp, sp, -16`, `lw a0, 0(t0)` |
| S | stores | `sw ra, 12(sp)` |
| B | conditional branches, which compare two registers | `blt a0, t0, rib_out_of_range` |
| U | a 20-bit upper immediate | `lui`, `auipc` |
| J | `jal` | `jal factorial` |

Three differences from MIPS show up all over the programs:

- a branch compares two registers itself (`blt`, `bge`, `bltu`, `bgeu`, `beq`, `bne`), so MIPS's `slt`
  followed by `beq` becomes one instruction;
- `ecall` reads the number of the service in `a7` (MIPS used `$v0`), and its arguments in `a0` and on;
- there is no multiply or divide: `mul` and `div` belong to the M extension.

The assembler also accepts **pseudo-instructions** that it turns into one or two real ones: `li` (load a
constant), `la` (load an address, with `auipc` and `addi`), `mv`, `neg`, `j`, `ret` (which is
`jalr x0, ra, 0`), `beqz` and `bgt` (a `blt` with its operands swapped).

### Worked example: an S-type word

`sw ra, 12(sp)` stores `x1` at the address `x2 + 12`. An S instruction splits its immediate in two so that
`rs1` and `rs2` keep their places:

| `imm[11:5]` | `rs2` (`x1`) | `rs1` (`x2`) | `funct3` | `imm[4:0]` | opcode |
|---|---|---|---|---|---|
| 0000000 | 00001 | 00010 | 010 | 01100 | 0100011 |

Read in groups of four bits, `0000 0000 0001 0001 0010 0110 0010 0011` is `0x00112623`, the word RARS
writes for that line of `lib/recursion.s`.

## Memory access: arrays of words

Memory is addressed in bytes and a word has four of them, so element $i$ of a word array that starts at
`base` is at

$$
\text{address}(i) = \text{base} + 4i .
$$

The only instructions that touch memory are loads and stores, with an address made of a register plus a
12-bit offset: `lw rd, offset(rs1)` and `sw rs2, offset(rs1)`. To reach element $i$ the code computes
$4i$ with a shift, adds the base, and then loads:

```text
slli    t0, a1, 2               # t0 = 4i
add     t0, a0, t0              # t0 = base + 4i, the address of element i
lw      t2, 0(t0)               # t2 = values[i]
```

### Worked example: a swap seen in the memory trace

`swap.s` reads five values into the array `values`, the first label of its data segment, which RARS places
at `0x10010000`; then it swaps positions 0 and 4. `swap` computes the two addresses, loads both words and
stores each one in the place of the other. The memory trace of that run (`./run computer-organization/riscv
build`, then `build/traces/swap.trace`) has these data accesses for it, between instruction fetches:

```text
R 0x10010000 4      lw t2, 0(t0)    values[0] = 101
R 0x10010010 4      lw t3, 0(t1)    values[4] = 568, at base + 4 x 4
W 0x10010000 4      sw t3, 0(t0)
W 0x10010010 4      sw t2, 0(t1)
```

The addresses differ by 16 bytes, four words. A cache with blocks of 16 bytes puts the two in different
blocks; one with blocks of 32 bytes puts them in the same one. This is the question the cache simulator of
this area answers by replaying the trace.

## Selection sort, built on minimum and swap

`min_index` scans an array once and returns the index of its smallest element; `swap` exchanges two
positions. A selection sort is the two in a loop: position $i$ receives the smallest element of positions
$i$ to $n - 1$.

```text
selection_sort(values, n):
    for i from 0 to n - 2:
        k = i + min_index(values + i, n - i)    # the rest of the array starts at base + 4i
        if k != i: swap(values, i, k)
```

### Worked example

| $i$ | array before the step | smallest of the rest | swap |
|---|---|---|---|
| 0 | **7** 3 9 5 | 3, at index 1 | 0 and 1 |
| 1 | 3 **7** 9 5 | 5, at index 3 | 1 and 3 |
| 2 | 3 5 **9** 7 | 7, at index 3 | 2 and 3 |
| | 3 5 7 9 | | |

### Cost

Step $i$ compares $n - 1 - i$ pairs, whatever the input, and makes at most one swap:

$$
C(n) = \sum_{i=0}^{n-2} (n - 1 - i) = \frac{n(n-1)}{2}, \qquad S(n) \le n - 1 .
$$

The comparisons make it $\Theta(n^2)$; the few writes are why selection sort is still taught. Because it
passes `values + i` to `min_index`, the index that comes back counts from $i$, and the caller adds $i$.

## The calling convention

A routine is called with `jal label`, which writes the address of the next instruction into `ra`, and
returns with `ret`. Arguments go in `a0` to `a7` and results come back in `a0` and `a1`. The routine that is
called may change `t0` to `t6` and `a0` to `a7` freely, but it must give back `s0` to `s11` and `sp` as it
found them. So a caller keeps in `s` registers what it needs after a call, and a routine that uses an `s`
register saves it first.

A **leaf** routine calls no other: `min_index`, `swap`, `multiply` and `digit_count` use only `t` and `a`
registers, touch no stack and end with `ret`. Any other routine overwrites `ra` with its first `jal`, so it
must save `ra` before. It does so in its **frame**, a block it reserves on the stack:

```text
selection_sort:
        addi    sp, sp, -16             # reserve 16 bytes; the convention keeps sp a multiple of 16
        sw      ra, 12(sp)
        sw      s0, 8(sp)               # s0 to s2 are about to hold base, n and i
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        ...                             # the body calls min_index and swap
        lw      s2, 0(sp)               # give everything back, in any order
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

### How the tests check it

`tests/unit_tests.s` calls each routine through `call_checked`, which fills `s0` to `s11` with known values
(`0x5a5a0000` to `0x5a5a000b`) and keeps `sp` in memory, makes the call, and compares them afterwards. A
routine that forgets to restore an `s` register, or restores it from the wrong offset, or leaves `sp`
moved, fails its group even when its result is right.

## Recursion and the stack

A recursive routine is an ordinary non-leaf routine that happens to call itself. Each call gets its own
frame, so each call has its own `ra` and its own copy of the values it keeps in `s` registers; the frames
pile up while the calls go deeper, and come off in the opposite order as they return.

### Worked example: the frames of 5!

`factorial` keeps $n$ in `s0` across the recursive call and then multiplies:

```text
factorial:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a0                  # s0 = n, kept across the calls below
        li      t0, 1
        bgt     s0, t0, fact_recurse
        li      a0, 1                   # 0! = 1! = 1
        j       fact_return
fact_recurse:
        addi    a0, s0, -1
        jal     factorial               # a0 = (n - 1)!
        mv      a1, s0
        jal     multiply                # a0 = (n - 1)! x n
fact_return:
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

RARS starts `sp` at `0x7fffeffc`. The trace of `factorial.example` (n = 5) shows the five frames being
written 16 bytes apart, `ra` first and then `s0`, and read back in the opposite order:

```text
W 0x7fffeff8 4      factorial(5): ra      W 0x7fffefc8 4      factorial(2): ra
W 0x7fffeff4 4      factorial(5): s0      W 0x7fffefc4 4      factorial(2): s0
W 0x7fffefe8 4      factorial(4): ra      W 0x7fffefb8 4      factorial(1): ra
W 0x7fffefe4 4      factorial(4): s0      W 0x7fffefb4 4      factorial(1): s0
W 0x7fffefd8 4      factorial(3): ra      R 0x7fffefb4 4      factorial(1) returns ...
W 0x7fffefd4 4      factorial(3): s0      R 0x7fffefb8 4
```

```mermaid
flowchart TB
    F5["factorial(5) frame, sp = 0x7fffefec: ra = main, s0 = 5, the n of main"]
    F4["factorial(4) frame, sp = 0x7fffefdc: ra = fact_recurse, s0 = 5"]
    F3["factorial(3) frame, sp = 0x7fffefcc: ra = fact_recurse, s0 = 4"]
    F2["factorial(2) frame, sp = 0x7fffefbc: ra = fact_recurse, s0 = 3"]
    F1["factorial(1) frame, sp = 0x7fffefac: ra = fact_recurse, s0 = 2"]
    F5 --> F4 --> F3 --> F2 --> F1
```

Each frame keeps the `s0` of its caller, which is the caller's $n$; the deepest call, the base case,
returns 1, and each return multiplies by the $n$ it restores. Five frames of 16 bytes is the 80 in the
"stack bytes" column of the table that `traces.sh` writes. The depth grows linearly, $16n$ bytes for $n!$.

### Worked example: the calls of Fibonacci

`fibonacci` calls itself twice, keeping $n$ in `s0` across the first call and its result in `s1` across
the second. It counts its calls in the word `fib_calls`. Let $C(n)$ be the number of calls to compute
$\text{fib}(n)$: one for the call itself plus those of the two below it, and one for each base case:

$$
C(0) = C(1) = 1, \qquad C(n) = 1 + C(n-1) + C(n-2) .
$$

Adding 1 to both sides gives $C(n) + 1 = (C(n-1) + 1) + (C(n-2) + 1)$, the Fibonacci recurrence itself,
with $`C(0) + 1 = C(1) + 1 = 2 = 2\,\text{fib}(1) = 2\,\text{fib}(2)`$. So

```math
C(n) = 2\,\text{fib}(n+1) - 1 ,
```

which grows like $\varphi^n$ with $\varphi = (1 + \sqrt 5)/2 \approx 1.618$: fib(10) takes 177 calls and
fib(24) takes 150049. The unit tests check this formula for every $n$ from 0 to 24.

```mermaid
flowchart TB
    A["fib(4)"] --> B["fib(3)"]
    A --> C["fib(2)"]
    B --> D["fib(2)"]
    B --> E["fib(1)"]
    D --> F["fib(1)"]
    D --> G["fib(0)"]
    C --> H["fib(1)"]
    C --> I["fib(0)"]
```

The tree of fib(4) has $C(4) = 2 \cdot 5 - 1 = 9$ nodes, but the stack holds only one path of it at a time:
its depth is $n - 1$ frames, since a call with $n < 2$ returns without a frame. That is why fib(10) runs
2782 instructions yet uses only 144 bytes of stack, nine frames.

## Multiplication without a multiply instruction

RV32I has no `mul`, so `multiply` builds the product from shifts and adds, as long multiplication in base
2. Write $b$ in binary as $\sum_k b_k 2^k$; then

```math
a \times b = \sum_{k \,:\, b_k = 1} a \cdot 2^k = \sum_{k \,:\, b_k = 1} (a \ll k) .
```

The loop looks at the lowest bit of $b$, adds $a$ when it is 1, then shifts $a$ left and $b$ right:

| $k$ | bit $k$ of 11 (`1011`) | $a \ll k$ | product |
|---|---|---|---|
| 0 | 1 | 13 | 13 |
| 1 | 1 | 26 | 39 |
| 2 | 0 | 52 | 39 |
| 3 | 1 | 104 | 143 |

The sums are taken modulo $2^{32}$, as the registers wrap. In two's complement, a negative number is its
value plus $2^{32}$, so the same additions give the right product for negative factors too, as long as it
fits in 32 bits. The right shift is logical (`srli`): a negative $b$ has its top bit set, so the loop runs
over all 32 bits instead of stopping early, and still ends.

## Reading a memory trace

`rars-trace`, in the `riscv` image, records every memory access of a run, one per line: `I` for an
instruction fetch, `R` for a data read and `W` for a data write, then the address and the size. Counting the
lines of each kind gives the table that `traces.sh` writes in `build/counts.txt`:

- `I` lines are instructions executed. The count is one above what RARS prints with its `ic` option,
  because the trace also has the fetch of the last `ecall`, the one that ends the program.
- `R` lines include the reads of system calls: printing a string reads it byte by byte. That is why
  `multiply`, which keeps everything in registers, still has 210 data reads.
- The stack lies near `0x7fffeffc` and the data segment at `0x10010000`, so the addresses alone tell which
  accesses are to the stack.

## Common mistakes

- **Forgetting the factor of 4.** Element $i$ is at offset $4i$; `lw a0, 1(t0)` reads a misaligned word,
  and RARS stops with an error.
- **Comparing signed values with `bltu`.** `bltu` reads both registers as unsigned, so $-1$ is larger than
  everything. `min_index` uses `bge`; `digit_count` uses `bltu` on purpose, on a magnitude.
- **Not saving `ra`.** A routine that calls another and returns with `ret` without having saved `ra` jumps
  back into itself, forever.
- **Restoring from the wrong offset.** Saving `s0` at `8(sp)` and loading it from `4(sp)` gives the caller
  someone else's value. The program may still print the right result; `call_checked` catches it.
- **Counting on a `t` register after a call.** The routine called may change `t0` to `t6` and `a0` to
  `a7`. The programs keep what they need after a call in `s` registers.
- **Doubly recursive code on large inputs.** `fibonacci(40)` would take more than 300 million calls; the
  program limits $n$ to 24.

## Check yourself

1. Why does `fibonacci` need two saved registers, `s0` and `s1`, while `factorial` needs only `s0`?
2. Encode `lw ra, 12(sp)` by hand (an I-type load, opcode `0000011`, `funct3` 010), then check it against
   the word RARS writes with
   `./run computer-organization/riscv shell` and `rars a dump .text SegmentWindow /dev/stdout programs/factorial.s lib/*.s`.
3. `sort.example` sorts twelve values. Using $C(n) = n(n-1)/2$, how many comparisons does `min_index`
   make in all? Then count the fetches of `bge t4, t2` in `build/traces/sort.trace` to check it: the dump
   of question 2, run on `programs/sort.s`, gives its address, and `grep -c "^I <address> "` counts them.

## References

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. For the RISC-V instructions and their
  formats, procedure calls and the stack, and multiplication by shifts and adds.
- RISC-V International. The RISC-V unprivileged ISA, version 20260120. For the exact definition of RV32I and
  of the M extension.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions". For the register names, which
  registers are saved, and the alignment of `sp`.
- RARS 1.6. Its wiki lists the environment calls (`ecall`) that the programs use.

See the [computer organization references](../../docs/references/computer-organization.md).
