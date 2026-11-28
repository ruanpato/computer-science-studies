**English** · [Português](carry-lookahead.pt-BR.md)

# Carry lookahead

A ripple-carry adder waits for each carry to cross every bit before it. A carry lookahead adder computes
every carry of a block directly from the inputs, with a fixed number of gates, so the carries of all
the bits come out together. It is the standard example of spending more gates to make a circuit faster.

**Before reading:** XOR, the full adder and the ripple-carry adder, in
[combinational circuits](combinational-circuits.md).
**In this repository:** [digital systems](../digital-systems/README.md): the four-bit lookahead adder and
the eight-bit adder made of two lookahead blocks.

## Generate and propagate

Look at one bit $i$ of the sum $x + y$ and ask what it does with the carry $c_i$ that comes in:

- if $x_i = y_i = 1$, bit $i$ makes a carry out whatever comes in: it **generates** one;
- if exactly one of them is 1, the carry out is the carry in: bit $i$ **propagates** it;
- if both are 0, no carry leaves bit $i$.

So each bit gets two signals, computed from its own inputs and nothing else:

$$
g_i = x_i \cdot y_i, \qquad p_i = x_i \oplus y_i
$$

and the carry out of bit $i$ is

$$
c_{i+1} = g_i + p_i \cdot c_i
$$

Some books define $p_i = x_i + y_i$ (OR). The carry equations stay right, because when both bits are 1,
$g_i$ already makes the carry; the designs here use XOR, so that $p_i$ is also the first half of the sum,
$s_i = p_i \oplus c_i$.

### How it works

Replace $c_i$ in the carry equation by its own equation, and again, until only $c_0$, the carry into
the block, is left. For a 4-bit block:

$$
\begin{aligned}
c_1 &= g_0 + p_0 c_0 \\
c_2 &= g_1 + p_1 g_0 + p_1 p_0 c_0 \\
c_3 &= g_2 + p_2 g_1 + p_2 p_1 g_0 + p_2 p_1 p_0 c_0 \\
c_4 &= g_3 + p_3 g_2 + p_3 p_2 g_1 + p_3 p_2 p_1 g_0 + p_3 p_2 p_1 p_0 c_0
\end{aligned}
$$

Each term reads as a sentence: "a carry reaches bit 3 if bit 2 generates one, or bit 1 generates one and
bit 2 propagates it, or ...". Each carry is now a sum of products of $g$, $p$ and $c_0$: one level of AND
gates and one OR gate, whatever the position of the bit.

```text
for each bit i:  g[i] = x[i] and y[i];  p[i] = x[i] xor y[i]          -- one gate
for each bit i:  c[i] = OR of the products in the equations above   -- two gates
for each bit i:  s[i] = p[i] xor c[i]                               -- one gate
```

### Worked example

A pair from the testbench of the four-bit adder: $x$ = `1001` (9), $y$ = `1110` (14) and $c_0 = 1$.

| Bit $i$ | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| $x_i$ | 1 | 0 | 0 | 1 |
| $y_i$ | 1 | 1 | 1 | 0 |
| $g_i$ | 1 | 0 | 0 | 0 |
| $p_i$ | 0 | 1 | 1 | 1 |

- $c_1 = g_0 + p_0 c_0 = 0 + 1 \cdot 1 = 1$
- $c_2 = g_1 + p_1 g_0 + p_1 p_0 c_0 = 0 + 0 + 1 = 1$
- $c_3 = g_2 + p_2 g_1 + p_2 p_1 g_0 + p_2 p_1 p_0 c_0 = 0 + 0 + 0 + 1 = 1$
- $c_4 = g_3 + \dots = 1$, because $g_3 = 1$

The sum bits are $s_i = p_i \oplus c_i$: $s_0 = 1 \oplus 1 = 0$, $s_1 = 1 \oplus 1 = 0$,
$s_2 = 1 \oplus 1 = 0$ and $s_3 = 0 \oplus 1 = 1$. The sum is `1000` with a carry out of 1, that is,
$16 + 8 = 24 = 9 + 14 + 1$. The table in
[`expected/four-bit-adder.txt`](../digital-systems/expected/four-bit-adder.txt) has the same row at 80 ns:
`80 1001 1110 1000 1 1 0`.

### Cost

Counting each gate as one delay, and allowing AND and OR gates with as many inputs as an equation needs:
$g$ and $p$ take one delay, every carry two more, and the sum one more, so every bit of the block is
ready after four delays, against about $2n$ for the carry of a ripple-carry adder. The price is in the
gates: the equation of $c_{i}$ has $i + 1$ products, the last of them with $i + 1$ inputs, so the
number of gates grows with the square of the width of the block, and gates with many inputs are slower
in practice. That is why the blocks are kept small, of 4 bits, and are combined.

## Combining blocks

Two ways of building a wider adder from 4-bit blocks appear in this repository.

**The carry ripples from block to block.** The eight-bit adder joins two 4-bit lookahead blocks: the
carry out of the low block is the carry into the high block. Inside each block the carries are computed
ahead; between blocks the carry ripples, so an $n$-bit adder made this way has a delay that grows with
$n / 4$.

**A second level of lookahead.** A block can also give two signals about itself, by the same reasoning
as one bit:

$$
G = g_3 + p_3 g_2 + p_3 p_2 g_1 + p_3 p_2 p_1 g_0, \qquad P = p_3 p_2 p_1 p_0
$$

$G$ is 1 when the block makes a carry out by itself, and $P$ when it passes the carry in through all its
bits. Its carry out is $G + P \cdot c_0$. A lookahead unit fed with the $G$ and $P$ of four blocks
computes their carries with the same equations as above, one level up, and the delay grows with
$\log n$ instead of $n$.

In the worked example, $G = 1$, because $g_3 = 1$, and $P = 0$, because $p_3 = 0$: the row at 80 ns of
the table shows `1 0` in the columns `group_generate` and `group_propagate`.

### In the code

- [`lookahead_adder.vhd`](../digital-systems/four-bit-adder/lookahead_adder.vhd) writes the carries as sums
  of products inside the sum bits, as in `sum(2) <= prop(2) xor ((carry_in and prop(0) and prop(1)) or
  (prop(1) and gen(0)) or gen(1));`, and gives `group_generate` and `group_propagate`. The folder has
  no second-level unit, so these two outputs are checked by the testbench and go nowhere else.
- [`lookahead_unit_8.vhd`](../digital-systems/eight-bit-adder/lookahead_unit_8.vhd) computes `carry(1)` to
  `carry(3)` and `carry_out` of a block, and
  [`adder_8_bits.vhd`](../digital-systems/eight-bit-adder/adder_8_bits.vhd) joins two blocks through the
  signal `carry_middle`.

## Common mistakes

- **Writing the equations nested.** `lookahead_unit_8.vhd` writes them factored, as
  `carry(2) <= gen(1) or (prop(1) and (gen(0) or (prop(0) and carry_in)));`. The function is the same,
  but built gate by gate as written, that expression is the chain of a ripple-carry adder again; the
  sum-of-products form of `lookahead_adder.vhd` is the one with a fixed depth. A synthesis tool may
  rewrite either form, and the simulation here has no gate delays, so it cannot tell them apart.
- **Thinking that $P$ means "the block makes a carry".** $P = 1$ only says that a carry in would cross
  the block; with $c_0 = 0$ no carry leaves it. In the table, the pair `0101 + 1111` at 40 ns has
  $G = 1$ and $P = 0$; no pair of this testbench has $P = 1$.

## Check yourself

1. Why do $g_i$ and $p_i$ not depend on any carry?
2. Write $c_4$ of the worked example from the equation, term by term, and check that only $g_3$ makes it
   1.
3. Add a pair with $x \oplus y$ = `1111`, such as `0101 + 1010`, to the testbench of
   `lookahead_adder_tb.vhd` and run `./run computer-organization/digital-systems test`: the test fails,
   because the waveform table is now different; check that the new row has `group_propagate` = 1.

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005. For
  addition in hardware, from the ripple-carry adder to carry lookahead.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. For adders written in
  VHDL.

See the [computer organization references](../../docs/references/computer-organization.md).
