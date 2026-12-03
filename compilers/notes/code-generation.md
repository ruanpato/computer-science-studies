**English** · [Português](code-generation.pt-BR.md)

# Code generation: three-address code, optimisation and RISC-V

The annotated tree says what a program means; a processor wants a list of instructions that each do one
small thing to registers and memory. Code generation crosses that gap in steps: first a simple
intermediate code that names every value, then improvements on that code, then the instructions of the
machine, with each value given a register or a place in memory, and calls that follow the conventions
every function agrees on.

**Before reading:** [Semantic analysis](semantic-analysis.md), for the annotated tree, symbols and slots;
[RISC-V: memory access, recursion and the stack](../../computer-organization/notes/riscv-memory-and-recursion.md),
for the instructions, the registers and the stack.
**In this repository:** the [back end](../back-end/README.md) of the Tatu compiler, `tatuc`.

## Three-address code

An intermediate code that is a list of instructions, each with at most one operator and three
addresses: two operands and a result. An address is a constant, a variable of the source or a
**temporary**, a name the translator makes for a value that has none. Control flow is labels and jumps.

```text
x = y op z      x = op y      x = y      goto L      if x rel y goto L      x = call f(a, b)      return x
```

The code is between the tree and the machine on purpose. Like the machine, it is linear and every
intermediate value has a name, so a pass can ask "where is this value computed, where is it read?". Like
the tree, it knows nothing of registers, so the same code can be optimised once and then translated for
any processor.

### How it works

The translation is a walk of the tree that returns, for each expression, the address of its value:

```text
gen(e):
    if e is a constant or a variable: return it
    t = new temporary
    for an operator:  a = gen(left); b = gen(right); emit t = a op b
    for a call:       args = gen(each argument); emit t = call f(args)
    return t
```

A statement emits the code of its expressions and then its own instruction. An assignment can skip the
temporary at the top: `x = a + b` instead of `t = a + b; x = t`.

### Worked example

`int rooms = 2 + 3 * 4; return rooms;`: `gen` of `2 + 3 * 4` asks for `gen(3 * 4)`, which emits
`t1 = 3 * 4` and returns `t1`; the sum goes straight into `rooms`.

```text
t1 = 3 * 4
rooms = 2 + t1
return rooms
```

## Jumping code for conditions

A condition in an `if` or a `while` is never needed as a value: what matters is where control goes. So
it is translated with two labels, where to go when it holds and where when it does not:

```text
cond(a < b, T, F):   if a < b goto T; goto F
cond(!c, T, F):      cond(c, F, T)
cond(c1 && c2, T, F): cond(c1, next, F); next: cond(c2, T, F)
cond(c1 || c2, T, F): cond(c1, T, next); next: cond(c2, T, F)
```

`&&` jumps to `F` as soon as its left operand fails, without evaluating the right one, which is exactly
what the language promises. When one of the two targets is the next instruction, its jump is not written
and the comparison is negated where needed, so a loop costs one branch per test.

### Worked example

`while (i < 3 && !(i == 1)) { i = i + 1; }` with the body falling through:

```text
L1:
    if i >= 3 goto L2       # i < 3 fails: leave; it holds: fall through to the next test
    if i == 1 goto L2       # !(i == 1) fails when i == 1
    i = i + 1
    goto L1
L2:
```

## Basic blocks and liveness

A **basic block** is a run of instructions that control enters only at the first and leaves only after
the last. A block starts at a label or after a jump, and ends at a jump or before a label. The blocks and
the possible jumps between them form the **control-flow graph**.

A variable is **live** at a point when some path from that point reads its current value before writing
it again. Liveness is computed backwards over the graph. For a block $B$, $\mathit{use}[B]$ are the
variables it reads before writing, $\mathit{def}[B]$ those it writes:

$$
\mathit{out}[B] = \bigcup_{S \in \mathit{succ}(B)} \mathit{in}[S]
\qquad
\mathit{in}[B] = \mathit{use}[B] \cup (\mathit{out}[B] - \mathit{def}[B])
$$

Starting from empty sets and applying the equations until nothing changes reaches the smallest solution.

### Worked example

`int i = 0; int s = 0; while (i < 3) { s = s + i; i = i + 1; } print(s);`

```mermaid
flowchart TD
    B0["B0<br/>i = 0<br/>s = 0"] --> L1["L1<br/>if i >= 3 goto L2"]
    L1 --> B2["B2<br/>s = s + i<br/>i = i + 1<br/>goto L1"]
    B2 --> L1
    L1 --> L2["L2<br/>call print(s)<br/>return"]
```

| Block | use | def | in | out |
|---|---|---|---|---|
| B0 | — | i, s | — | i, s |
| L1 | i | — | i, s | i, s |
| B2 | s, i | s, i | i, s | i, s |
| L2 | s | — | s | — |

The first round gives $`\mathit{in}[L2] = \{s\}`$ and $`\mathit{in}[B2] = \{s, i\}`$; then
$`\mathit{out}[L1] = \{s, i\}`$, and so on until a round changes nothing. After the loop only `s` is live:
`i` may live in a register that `print` reuses.

### Cost

Each round visits every block; a variable can only be added to a set, so the number of rounds is bounded
by the number of variables times the number of blocks, and is small in practice when the blocks are
visited from the last to the first.

## Optimisation

An optimisation changes the code without changing what the program does. The ones here are classical and
simple.

- **Constant folding** computes an operation whose operands are constants: `t1 = 3 * 4` becomes
  `t1 = 12`. It must compute as the target does: in 32 bits that wrap around, with division toward zero,
  and it must not fold a division by zero, which has to stay a runtime error.
- **Constant and copy propagation** replace a read of `x` by 7 after `x = 7`, or by `y` after `x = y`,
  until `x` (or `y`) is written again. Inside one basic block this is a single pass forward; across blocks
  it needs a data-flow analysis, since another path may bring another value.
- **Algebraic identities**: $x + 0 = x$, $x \cdot 1 = x$, $x \cdot 0 = 0$, $x - x = 0$, $x / 1 = x$,
  $x \bmod 1 = 0$.
- **Common-subexpression elimination** by value numbering: inside a block, remember which variable holds
  `a * b`; a second `a * b`, with neither operand changed, becomes a copy of that variable.
- **Dead-code elimination** removes an assignment to a variable that is not live after it, unless the
  instruction does something else: a call, or a division that may stop the program.
- **Unreachable code and jumps**: blocks no path reaches go; a jump to a jump goes to the end of the
  chain; a jump to the next instruction goes.

The passes feed one another, so they run in rounds until none changes anything.

### Worked example

```text
per_night = 60 * 60 / 1200        fold:  t1 = 3600; per_night = 3
twice = beetles * per_night + 7   fold:  t2 = beetles * 3; twice = t2 + 7
again = beetles * per_night + 7   fold:  t3 = beetles * 3;   cse: t3 = t2
                                  next round, fold: again = t2 + 7;   cse: again = twice
                                  dce: t1, per_night and t3 are never read
```

## Instruction selection

Each instruction of the intermediate code becomes a short sequence of RISC-V, chosen by the shape of its
operands:

| Three-address code | RISC-V |
|---|---|
| `x = y + 5` | `addi x, y, 5` (a constant of 12 bits is an immediate) |
| `x = y + 5000` | `li t, 5000` then `add x, y, t` |
| `x = y < z` | `slt x, y, z` |
| `x = y >= z` | `slt x, y, z` then `xori x, x, 1` |
| `x = y == z` | `xor x, y, z` then `seqz x, x` |
| `if y > z goto L` | `blt z, y, L` (operands swapped: there is no `bgt` in the base set) |
| `x = y / z` | `beqz z, error` then `div x, y, z` |
| `x = @g` | `la t, g` then `lw x, 0(t)` |

The register `zero` stands for the constant 0 at no cost. Every sequence reads its operands before it
writes its result, so the result may take the register of an operand read for the last time.

## The calling convention and the frame

Separately compiled functions agree on where arguments and results travel and on which registers a call
may destroy. On RISC-V:

| Registers | Role | Saved by |
|---|---|---|
| `a0`–`a7` | the first eight arguments; `a0` the result | the caller, if it needs them |
| `ra` | the return address, written by `jal` | the callee, if it makes calls |
| `t0`–`t6` | temporaries | the caller, if it needs them |
| `s0`–`s11` | saved registers; `s0` is also the frame pointer | the callee, if it uses them |
| `sp` | the stack pointer, a multiple of 16 | the callee restores it |

Each call gets a **frame** on the stack, made by the prologue and removed by the epilogue:

```text
           ┌──────────────────────┐  ← s0 (the sp of the caller); arguments 9, 10, … above it
 s0 − 4    │ ra                   │
 s0 − 8    │ the s0 of the caller │
 s0 − 12…  │ saved s registers    │
           │ spilled variables    │
 sp + 0…   │ outgoing arguments   │  ← sp
           └──────────────────────┘
```

```text
prologue:  addi sp, sp, -F;  sw ra, F-4(sp);  sw s0, F-8(sp);  addi s0, sp, F;  sw s1, -12(s0) …
epilogue:  lw s1, -12(s0) …; lw ra, F-4(sp);  lw s0, F-8(sp);  addi sp, sp, F;  ret
```

The rule that matters for allocation: a value that must survive a call either lives in an `s` register,
which the callee gives back intact, or is saved by the caller around the call.

## Register allocation by linear scan

There are more values than registers. Allocation decides which values live in registers and which
**spill** to the frame. [Graph colouring](../../algorithms-and-data-structures/notes/graph-colouring.md) builds the graph of values that are live at the same time and
colours it with $k$ registers; linear scan is a cheaper scheme that works on intervals.

### How it works

1. Number the instructions. Each variable gets a **live interval** $[\mathit{start}, \mathit{end}]$, from
   its first write to its last read, from the liveness of each point. Reads at point $2i$ and writes at
   point $2i+1$ let a result reuse the register of an operand that dies in the same instruction.
2. Sort the intervals by start. Keep the **active** ones, those holding a register, by end.
3. For each interval: expire the active intervals with $\mathit{end} < \mathit{start}$, freeing their
   registers; if a register is free, take it; if not, among the active intervals and the new one, spill
   the one that ends last, and give its register to the new one if it was an active one.
4. A spilled variable lives in a word of the frame; each use loads it into a scratch register, each
   write stores it back.

The heuristic of spilling the interval that ends last frees a register for the longest time. A variable
live across a call is given only `s` registers, so the calls need no saving around them.

### Worked example

```text
0  c = a + b      a, b arrive in a0, a1: their intervals start at entry, point -1
1  d = c * a
2  t1 = d - b
3  return t1
```

| Variable | Interval (points) |
|---|---|
| a | −1 to 2 |
| b | −1 to 4 |
| c | 1 to 2 |
| d | 3 to 4 |
| t1 | 5 to 6 |

With two registers, `t0` and `t1`: `a` gets `t0` and `b` gets `t1`. At point 1, `c` needs one and none is
free; `b` ends at 4, after `c` (2), so `b` is spilled and `c` takes `t1`. At point 3, `a` and `c` have
ended and `d` takes `t0`; at point 5, `d` has ended and `t1` takes `t0`. Only `b` touches memory.

### Cost

After sorting, each interval is visited once and compared with at most $k$ active ones, so the scan
costs $O(n \log n + n k)$ for $n$ intervals and $k$ registers, against the graph of colouring, which
can have $O(n^2)$ edges. The price is that an interval is spilled whole, even where a register is free
for part of it.

## Common mistakes

- Folding with the arithmetic of the compiler's own language, in 64 bits, when the target has 32.
- Folding `x / 0` into something, or removing a dead division by a variable: the runtime error goes.
- Propagating a constant across a label: another path into the block may bring another value.
- Keeping a value live across a call in a `t` register: the callee may overwrite it.
- Writing the result of a sequence before reading all its operands, when the result shares a register
  with one of them.
- Forgetting that `sp` must stay a multiple of 16, or restoring `s0` before reading the saved registers
  through it.

## Check yourself

1. Translate `x = (a + b) * (a + b) - c` into three-address code, then apply `cse` and `fold` by hand;
   check with `tatuc opt --text`.
2. Why does `fold` keep `greedy = 5` out of the loop in `examples/pantry.tatu`? What analysis would carry
   it in?
3. In `int f(int x) { int y = g(x); return x + y; }`, why does `x` take `s1` and not `t0`? Check with
   `tatuc alloc`.
4. With `--registers 2`, which variables of `examples/pantry.tatu` are spilled, and why those? Check with
   `tatuc alloc --registers 2 --steps`.
5. Write the jumping code of `if (a || b && c) { … }` with the body falling through.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Chapter 6, on intermediate code: three-address code and the
  translation of control flow; chapter 7, on run-time environments and activation records; chapter 8, on
  code generation: basic blocks, flow graphs, the optimisation of basic blocks and register allocation;
  chapter 9, on data-flow analysis and live variables.
- POLETTO, M.; SARKAR, V. Linear scan register allocation. *ACM Transactions on Programming Languages and
  Systems*, 21(5), 1999. DOI 10.1145/330249.330250. The algorithm of the allocator.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition*. 2nd ed. Morgan
  Kaufmann/Elsevier, 2021. Procedure calls, the registers and the stack of RISC-V.

The full list is in the [compilers references](../../docs/references/compilers.md).
