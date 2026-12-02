**English** · [Português](compiled-and-hand-written-code.pt-BR.md)

# Compiled and hand-written code, measured

The same routine, once written by a person and once by a simple compiler, does the same work with different numbers
of instructions, frames and memory accesses. Counting them shows what each decision of the compiler costs, and how
to read numbers that seem to disagree, such as a higher hit rate next to more misses.

**Before reading:** [Code generation](code-generation.md), for frames, the calling convention and register
allocation; [RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md);
[Cache memory](../../computer-organization/notes/cache-memory.md), for hits and misses.
**In this repository:** [Tatu: language reference and sample programs](../tatu-language/README.md) measures the
factorial and the Stirling numbers; the routines by hand are in the
[Stirling triangles](../../computer-organization/stirling-triangles/README.md) and in the
[RISC-V exercises](../../computer-organization/riscv/README.md).

## What to count

| Measure | What it says | How it is taken |
|---|---|---|
| instructions written | the size of the code, and how much of the instruction cache it needs | the machine instructions between two labels |
| instructions run | the work; with one instruction per cycle, the time | the instruction fetches of a trace |
| loads and stores | the pressure on the memory | the data accesses of a trace |
| frame and stack | the memory each call takes, and the deepest point | what the prologue subtracts from `sp`, and its lowest value |
| hits and misses | how many accesses go past the cache | the trace replayed in a simulator |

The first is **static**, a property of the text. The others are **dynamic**, properties of one run with one input. A
routine can be longer and run less: the factorial that the compiler writes is shorter than the one by hand with its
`multiply`, 21 instructions against 26, and runs little more than half as many.

To compare two versions, everything else has to be the same: the same algorithm, the same input and the same output.
The loops that call the routine and print are never quite the same, so it helps to count the routine apart. A trace
makes that possible: a fetch belongs to the routine when its address is between the label of the routine and the next
one, and a data access belongs to the instruction fetched before it.

## Counting a recursion by its kinds of call

In a recursion the instructions run are a sum over the calls, and the calls are of a few kinds. Each kind takes one
path through the code, whose length can be counted in a listing.

### Worked example

$`S(n, k) = k\,S(n-1, k) + S(n-1, k-1)`$, with 1 when $k = n$ and 0 when $k = 0$. The routine by hand has three paths:

| Kind of call | The path by hand | Length |
|---|---|---:|
| $k = n$ | `beq`, `li`, `ret` | 3 |
| $k = 0$ | `beq`, `blez`, `li`, `ret` | 4 |
| $0 < k < n$ | 3 tests, 5 to make the frame, 9 in the middle, 5 to undo the frame, `ret` | 23 |

The compiled routine starts with 9 instructions, the prologue and two copies of parameters, and ends with 7, the
epilogue, whatever the path:

| Kind of call | The compiled path | Length |
|---|---|---:|
| $k = n$ | 9, then `bne`, `li`, `j`, then 7 | 19 |
| $k = 0$ | 9, then `bne`, `bge`, `li`, `j`, then 7 | 20 |
| $0 < k < n$ | 9, then 3 tests and 13 in the middle, then 7 | 32 |

How many calls there are of each kind does not depend on the code. Computing $S(n, k)$ ends in $\binom{n-1}{k-1}$ calls
with $k = n$ and $\binom{n-1}{k}$ with $k = 0$, which are $\binom{n}{k}$ calls that return at once, and a binary tree with that many
leaves has $\binom{n}{k} - 1$ inner nodes. Adding over the triangle of $N$ rows:

$$
E = 2^N - 1, \qquad Z = 2^N - 1 - N, \qquad R = 2^{N+1} - 2 - N - \frac{N(N+1)}{2}
$$

calls with $k = n$, with $k = 0$ and that go on. For $N = 8$: 255, 247 and 466, in all 968. Then

$$
3 \cdot 255 + 4 \cdot 247 + 23 \cdot 466 = 12471, \qquad 19 \cdot 255 + 20 \cdot 247 + 32 \cdot 466 = 24697,
$$

the two numbers that `tatu compare stirling-second` takes from the traces. For large $N$, $E$ and $Z$ are near $2^N$ and $R$
near $2 \cdot 2^N$, so the ratio tends to

$$
\frac{19 + 20 + 2 \cdot 32}{3 + 4 + 2 \cdot 23} = \frac{103}{53} \approx 1.94.
$$

### In the code

`TestCountByHand`, in [measure_test.go](../tatu-language/measure/measure_test.go), checks these sums for 3, 7 and 11
rows, and those of the factorial for 12. `tatu beside stirling-second` prints the two listings side by side.

## Where the extra instructions come from

**A frame made too early.** The compiled routine makes its frame on entry. By hand, the tests come first, in the argument
registers, and the frame only when the routine is going to call itself. More than half of the calls return at once, so
this is the largest difference: 16 of the 19 instructions of such a call make and undo a frame that nobody uses, or copy
parameters. Compilers that do better call it *shrink-wrapping*: they move the prologue down to the first place that
needs it.

```mermaid
flowchart LR
    subgraph by hand
        T1["test"] -->|"k = n or k = 0"| R1["return"]
        T1 -->|"else"| P1["make the frame"] --> C1["two calls"] --> U1["undo the frame"] --> R1
    end
    subgraph compiled
        P2["make the frame"] --> T2["test"]
        T2 -->|"k = n or k = 0"| U2["undo the frame"]
        T2 -->|"else"| C2["two calls"] --> U2 --> R2["return"]
    end
```

**One register more.** By hand, the first result waits in `s2`, and `n - 1` takes the place of `n` in `s0`. The compiler keeps `k`,
`n - 1` and the product in three saved registers, and uses `s0` as a frame pointer. With `ra`, that is five words to
save and not four. Frames are multiples of 16 bytes, so one word more takes the frame from 16 to 32.

**Copies.** `mv a0, s2`, `jal`, `mv t0, a0`: each argument and each result goes through a register of its own and is copied to the
one of the convention. The sum is computed in `t0` and then moved to `a0`. An allocator that *coalesces* gives
both sides of a copy the same register, and the copy goes.

None of these is a wrong decision for a simple compiler: each comes from a rule that is always correct, for any
function. A person, or a more careful compiler, looks at this function and finds that the rule can be relaxed.

## The instruction set is part of the comparison

The factorial of the RISC-V exercises multiplies with shifts and adds, because the base instruction set has no
multiplication. It runs 2611 instructions for $0!$ to $12!$. The compiled one, with `mul` of the M extension, runs 1449. It
would be wrong to say that the compiler beat the person: they had different machines. With `mul`, the version by hand
runs 910:

$$
\underbrace{4 \cdot 13 + 13 \cdot 66}_{\text{by hand}} = 910, \qquad \underbrace{15 \cdot 13 + 19 \cdot 66}_{\text{compiled}} = 1449,
$$

with 13 calls that end the recursion and $0 + 1 + \dots + 11 = 66$ that go on. And one `mul` is one instruction in these counts,
but a real multiplier often takes more cycles than an adder, which a count of instructions does not see.

## Reading hit rates

The hit rate is $h = \text{hits} / \text{accesses}$. It compares caches for one program. Between two programs, the number that
costs time is another:

$$
\text{misses} = \text{accesses} \cdot (1 - h)
$$

### Worked example

Eight rows of the second kind, in a cache with blocks of 16 bytes and four lines per set, replaced by LRU:

| Cache | Version | Accesses | Hit rate | Misses |
|---|---|---:|---:|---:|
| 1024 bytes | by hand | 16667 | 99.84 % | 26 |
| 1024 bytes | compiled | 34916 | 99.89 % | 37 |
| 256 bytes | by hand | 16667 | 99.04 % | 160 |
| 256 bytes | compiled | 34916 | 96.25 % | 1308 |

- In 1024 bytes everything fits, and the only misses are the first access to each block: 26 blocks of code and stack
  against 37. The compiled program has the higher rate because it divides a few more misses by twice as many accesses.
- In 256 bytes there are 16 blocks. The instructions of the routine take 7 or 8 blocks by hand and 9 or 10 compiled, and each
  live call takes about one block of stack by hand and two compiled. The set of blocks in use at one moment, the **working
  set**, fits in one case and not in the other, and the misses differ by a factor of 8.

So a smaller cache shows what a larger one hides: the size of the code and of the frames matters when the working
set is near the capacity.

### Cost

With a hit time $t_h$ and a penalty $t_m$ for each miss, the accesses take $\text{accesses} \cdot t_h + \text{misses} \cdot t_m$. In the
large cache the second term is small and the compiled program is about twice as slow for its accesses alone. In the
one of 256 bytes, with $t_h = 1$ and $t_m = 20$, the sums are $16667 + 3200 = 19867$ and $34916 + 26160 = 61076$, three times.

## Common mistakes

- Comparing whole programs and blaming the routine for what the loops and the printing do.
- Comparing hit rates of programs with different numbers of accesses.
- Counting pseudo-instructions as instructions: `la` is two machine instructions, and `li` one or two.
- Concluding from one input. At 4 rows the ratio is 2.23, because the short calls weigh more; at 12, it is 1.95.
- Calling a difference of instruction sets a difference of compilers.

## Check yourself

1. How many instructions does each version run for $S(3, 2)$ alone? There are 5 calls: say of which kinds.
2. If the compiler made its frame after the tests, with the rest unchanged, what would the lengths of the three paths
   be? And the ratio for large $N$?
3. Why does the stack of the compiled triangle of 8 rows go to 288 bytes? Count the frames: which is the deepest call?
4. Change the sample with `tatu compare --size 12 stirling-second` and check the instructions with the formulas.
5. With a penalty of 100 cycles, which costs more for the compiled program in the cache of 256 bytes, the hits or
   the misses?

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed. Pearson
  Addison Wesley, 2008. Chapter 7, on activation records and calling sequences; chapter 8, on the cost of
  the generated code and register allocation.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition*. 2nd ed. Morgan Kaufmann/Elsevier,
  2021. Procedures and the stack; performance as a count of instructions, cycles and time; caches and the cost
  of misses.

The full list is in the [compilers references](../../docs/references/compilers.md).
