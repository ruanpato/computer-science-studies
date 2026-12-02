**English** · [Português](stirling-recursion-and-wide-integers.pt-BR.md)

# Stirling numbers: recursion that repeats itself, and 64-bit integers on RV32

The Stirling numbers of the first and of the second kind are two triangles of numbers, each defined by the
row above it. That makes them a good exercise for assembly: the definition is a routine that calls itself
twice, the obvious code repeats the same work thousands of times, and the numbers soon need more than one
register. This note follows the three ideas.

**Before reading:** [RISC-V: memory access, recursion and the stack](riscv-memory-and-recursion.md), for the
registers, the calling convention and the frames of a recursion.
**In this repository:** [Stirling number triangles](../stirling-triangles/README.md), in RV32IM assembly, and
[the same programs in C](../stirling-triangles/c-version/README.md).

## The two kinds

Both count ways of splitting $n$ different things into $k$ groups, none of them empty.

- **Second kind**, $S(n, k)$: the groups are plain groups, such as socks in equal drawers.
- **First kind** without signs, $c(n, k)$: each group is a cycle, such as guests at a round table, where
  turning the table changes nothing but changing who sits at whose left does. It is also the number of
  permutations of $n$ things with $k$ cycles.

Look at the last thing, number $n$. For the second kind, it is either alone in a group, and the others form
$k - 1$ groups, or it joins one of the $k$ groups of the others. For the first kind, it is either alone at a
table or at the left of one of the $n - 1$ guests already seated. Hence, for $n \ge 1$ and $k \ge 1$,

```math
S(n, k) = k\,S(n-1, k) + S(n-1, k-1), \qquad c(n, k) = (n-1)\,c(n-1, k) + c(n-1, k-1),
```

with the same borders for both: 1 when $n = k = 0$, and 0 when only one of the two is 0. From them follow
$S(n, n) = c(n, n) = 1$ and 0 for $k > n$, which the programs use as base cases.

### Worked example: row 4 from row 3

Row 3 of the second kind is $1, 3, 1$ and row 3 of the first kind is $2, 3, 1$.

| $k$ | $`S(4, k) = k\,S(3, k) + S(3, k-1)`$ | $`c(4, k) = 3\,c(3, k) + c(3, k-1)`$ |
|---|---|---|
| 1 | $1 \cdot 1 + 0 = 1$ | $3 \cdot 2 + 0 = 6$ |
| 2 | $2 \cdot 3 + 1 = 7$ | $3 \cdot 3 + 2 = 11$ |
| 3 | $3 \cdot 1 + 3 = 6$ | $3 \cdot 1 + 3 = 6$ |
| 4 | $4 \cdot 0 + 1 = 1$ | $3 \cdot 0 + 1 = 1$ |

The sum of the row of the first kind is a check: $6 + 11 + 6 + 1 = 24 = 4!$, because every permutation has
some number of cycles. That of the second kind is 15, the Bell number of 4, which counts all the partitions of
four things.

## The recursion, call by call

Written as it is, the recurrence of the second kind is a routine that keeps three values across its calls:
$n - 1$ and $k$, for the second call, and the result of the first one. This is the 32-bit version, in
[lib/words.s](../stirling-triangles/lib/words.s):

```text
stirling2_word:
        beq     a0, a1, w2_one
        blez    a1, w2_zero
        blt     a0, a1, w2_zero
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling2_word
        mul     s2, a0, s1              # s2 = k S(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling2_word          # a0 = S(n - 1, k - 1)
        add     a0, s2, a0
        ...                             # give back s2, s1, s0, ra and sp
        ret
```

The base cases come before the frame is made, so half of the calls never touch the stack.

### Worked example: the calls of S(4, 2)

```mermaid
flowchart TB
    A["S(4,2) = 2·3 + 1 = 7"] --> B["S(3,2) = 2·1 + 1 = 3"]
    A --> C["S(3,1) = 1·1 + 0 = 1"]
    B --> D["S(2,2) = 1"]
    B --> E["S(2,1) = 1·1 + 0 = 1"]
    C --> F["S(2,1) = 1·1 + 0 = 1"]
    C --> G["S(2,0) = 0"]
    E --> H["S(1,1) = 1"]
    E --> I["S(1,0) = 0"]
    F --> J["S(1,1) = 1"]
    F --> K["S(1,0) = 0"]
```

Eleven calls, and $S(2, 1)$ is computed twice. In general let $T(n, k)$ be the number of calls for one value.
It is 1 on the two borders, $k = 0$ and $k = n$, and $1 + T(n-1, k) + T(n-1, k-1)$ inside. Adding 1 to both
sides,

$$
T(n, k) + 1 = \bigl(T(n-1, k) + 1\bigr) + \bigl(T(n-1, k-1) + 1\bigr),
$$

which is Pascal's rule, with 2 on the borders instead of 1. So

$$
T(n, k) = 2\binom{n}{k} - 1 ,
$$

and $T(4, 2) = 2 \cdot 6 - 1 = 11$. Summing over the whole triangle with $N$ rows and $k \ge 1$ gives
$2^{N+2} - 4 - 2N - N(N+1)/2$ calls: 4017 for 10 rows and 261972 for 16. One more row doubles the work.

The stack does not double. It holds one path of the tree at a time, and every step of a path goes to row
$n - 1$, so there are at most $n - 1$ frames: the base cases have none. With frames of 16 bytes, 12 rows use
176 bytes of stack while they execute 215867 instructions.

## Remembering the results

A triangle with $N$ rows has only $N(N+1)/2$ different values. **Memoisation** keeps each one in a table the
first time it is computed, and looks there before calling again. The table needs a mark for "not computed
yet". Here 0 is free for that, because the values with $1 \le k \le n$ are never 0, and the `.data` segment
starts as zeros.

```text
stirling_memo(n, k, kind):
    if n = k: return 1
    if k <= 0 or n < k: return 0
    if table[n][k] = 0:
        factor = n - 1 for the first kind, k for the second
        table[n][k] = stirling_memo(n - 1, k, kind) * factor + stirling_memo(n - 1, k - 1, kind)
    return table[n][k]
```

### Cost

The program asks for each of the $N(N+1)/2$ values once. Each of the $N(N-1)/2$ values with $k < n$ is computed
once, in whatever order they come, and makes two calls when it is. That is

$$
\frac{N(N+1)}{2} + 2 \cdot \frac{N(N-1)}{2} = \frac{N(3N - 1)}{2}
$$

calls: 145 for 10 rows. The depth of the stack stays at $N - 1$ frames, since the programs start from the last
row. Loops that fill the table from row 1 down make no calls at all, and need no stack for the values: each
one is already there when the next row asks for it. These are the instructions executed, counted from the
memory traces, for the second kind with 64-bit values and with the printing included:

| Rows | plain recursion | memoised | loops |
|---:|---:|---:|---:|
| 4 | 2322 | 2120 | 1398 |
| 8 | 30816 | 8972 | 5182 |
| 12 | 455278 | 22544 | 13286 |

For four rows, remembering hardly pays: the table costs about what it saves.

### In the code

The table is at `triangle` in [lib/table.s](../stirling-triangles/lib/table.s), with 32 places of 8 bytes per
row, so that the address of $(n, k)$ needs no multiplication:
$`\text{triangle} + 256\,n + 8\,k`$, two shifts and two sums. The places after the end of a row are never used;
the price is a table of 6912 bytes for at most 351 values.

## 64-bit integers in 32-bit registers

Row 13 of the first kind still fits in a signed word, and row 14 does not: $c(14, 1) = 13!$ is above $2^{32}$.
On RV32 a 64-bit number takes two registers. The calling convention passes it as a pair, the low word in the
lower register: an argument in `a0` and `a1`, a result in `a0` and `a1`.

### Multiply and add

Both recurrences need $x m + y$, with $x$ and $y$ of 64 bits and $m$ small. Write $x = x_1 2^{32} + x_0$. Then

```math
x m = x_0 m + (x_1 m)\,2^{32} .
```

The product $x_0 m$ has up to 64 bits. The M extension gives its low word with `mul` and its high word with
`mulhu`, the version without signs. The product $x_1 m$ only matters in its low word, since the rest is past
bit 64. RISC-V has no carry flag, so the carry of a sum is found by a comparison: a sum of unsigned words
wrapped around if, and only if, it is smaller than one of its terms.

```text
mulhu   t0, a0, a2              # t0 = the high word of x0 * m
mul     a1, a1, a2
add     a1, a1, t0              # a1 = the high word of x * m
mul     a0, a0, a2              # a0 = the low word of x * m
add     a0, a0, a3              # plus the low word of y
sltu    t0, a0, a3              # t0 = 1 when that sum carried
add     a1, a1, a4
add     a1, a1, t0
```

### Worked example: c(14, 2)

$`c(14, 2) = 13\,c(13, 2) + c(13, 1)`$, with $c(13, 2) = \texttt{0x58995180}$ and
$c(13, 1) = 12! = \texttt{0x1c8cfc00}$.

| Step | Value |
|---|---|
| `mulhu`: high word of `0x58995180` × 13 | 4 |
| `mul`: low word | `0x7fc92380` |
| plus `0x1c8cfc00` | `0x9c561f80`, not below `0x1c8cfc00`: no carry |
| high word | 4 + 0 + 0 = 4 |

The result is `0x4_9c561f80`, which is 19,802,759,040.

### Printing 64 bits

The simulator prints signed 32-bit integers, so the programs write the digits themselves. The digits of a
number are the remainders of divisions by 10, the last digit first. `divu` divides 32 bits by 32 bits, and
the number has 64, so the division is done in three pieces, as in long division by hand: the high word, then
the upper 16 bits of the low word, then its lower 16 bits. Each remainder is at most 9, so the remainder and
the next 16 bits make a number below $10 \cdot 2^{16}$, which fits in a register.

For 19,802,759,040 the pieces are 4, 40022 and 8064:

| Piece | Divided by 10 | Quotient | Remainder |
|---|---|---:|---:|
| high word | 4 | 0 | 4 |
| upper half of the low word | $4 \cdot 65536 + 40022 = 302166$ | 30216 | 6 |
| lower half of the low word | $6 \cdot 65536 + 8064 = 401280$ | 40128 | **0** |

The last digit is 0, and the quotient is $30216 \cdot 65536 + 40128 = 1{,}980{,}275{,}904$, as it should be.

### How far 64 bits go

The largest value of row 21 of the first kind, and that of row 26 of the second kind, lie between $2^{63}$ and
$2^{64}$: they fit only because the numbers have no sign. Row 22 has $21!$, above $2^{65}$, and row 27 of the
second kind does not fit either. The programs stop there, and the plain recursion stops at 16 rows, for its
time.

## Common mistakes

- **Testing the base cases in the wrong order.** With $n = k = 0$, the answer is 1. A routine that tests
  $k = 0$ first returns 0.
- **No test for $k > n$.** Without it, $S(0, 1)$ calls $S(-1, 1)$, and so on until the stack ends.
- **Keeping the first result in a `t` or an `a` register.** The second call may change it. It belongs in an
  `s` register, saved in the frame.
- **`mulh` instead of `mulhu`.** They differ as soon as the low word has its top bit set, which here means
  any value whose low half is $2^{31}$ or more.
- **Looking for the carry after changing the term.** `sltu t0, a0, a3` compares the sum with a term that must
  still be in `a3`.
- **A mark for "not computed" that can be a result.** With column $k = 0$ in the table, 0 would be both.

## Check yourself

1. How many calls does $S(5, 2)$ take, and how many frames are on the stack at the deepest point?
2. `stirling1` multiplies by $n - 1$ and `stirling2` by $k$. Which register of each one holds the factor, and
   why does neither need a frame larger than the other's?
3. Run `printf '2\n1\n11\n' | ./run computer-organization/stirling-triangles run` and check the number of
   calls with the formula for 11 rows. What would 12 rows take?
4. Work out the next digit of 19,802,759,040, from the quotient 1,980,275,904.

## References

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994. For the Stirling numbers of both kinds, their recurrences
  and the identities between the two triangles.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. For procedure calls, the stack and integer
  multiplication and division in RISC-V.
- RISC-V International. The RISC-V unprivileged ISA, version 20260120. For `mul`, `mulhu`, `divu` and `remu`.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions". For the registers of a 64-bit value.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393, A008277 and A000110. For the first
  rows of both triangles and the Bell numbers.

See the [computer organization references](../../docs/references/computer-organization.md).
