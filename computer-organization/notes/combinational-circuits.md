**English** · [Português](combinational-circuits.pt-BR.md)

# Combinational circuits

A combinational circuit computes its outputs from its inputs alone: it has no memory, so the same inputs
always give the same outputs, after the time the signals take to cross its gates. Code converters and
adders are the first circuits of this kind that most people build, and they show how a Boolean equation
becomes a VHDL description that a simulator can check. Two decoders show the way before the equation: from a table to
a small sum of products.

**Before reading:** binary numbers and the operations AND, OR and NOT.
**In this repository:** [digital systems](../digital-systems/README.md), the Gray code converters and the
adders in VHDL; [logic circuits](../logic-circuits/README.md), two decoders from the truth table to the gates;
[sequential circuits](../sequential-circuits/README.md), a 6-bit adder in two's complement.

## Boolean functions and XOR

A combinational circuit with $n$ inputs is a Boolean function: a table with $2^n$ rows, one per
combination of the inputs, which gives each output. A circuit is one way of computing that table with
gates; the same table has many circuits.

The gate that appears most in this area is the exclusive OR, XOR, written $\oplus$: its output is 1 when
exactly one of its two inputs is 1.

| $a$ | $b$ | $a \oplus b$ | $a \cdot b$ (AND) |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

Two facts about XOR do most of the work below:

- $a \oplus b$ is the last bit of $a + b$, and $a \cdot b$ is its carry.
- XOR undoes itself: $(a \oplus b) \oplus b = a$, because $b \oplus b = 0$.

A chain $a_1 \oplus a_2 \oplus \dots \oplus a_k$ is 1 when an odd number of the $a_i$ are 1: it is the
parity of the chain.

### In VHDL

A dataflow architecture writes each output as an expression of the inputs, with `<=`. The simulator
computes the expression again every time one of its inputs changes, which is how a combinational circuit
behaves. The designs here use two types for a wire: `bit`, which is only `'0'` or `'1'`, and
`std_logic`, of the `ieee` library, which also has values such as `'U'` (not initialised) and `'X'`
(unknown).

## Gray code

In binary, going from one number to the next can change many bits at once: from 7 (`0111`) to 8
(`1000`) all four change. A circuit or a sensor that reads the bits while they change may see a value
that is neither. In Gray code, two consecutive numbers differ in exactly one bit, so a reading in the
middle of a change is always one of the two values.

### How it works

For a 4-bit binary number $b_3 b_2 b_1 b_0$, the Gray code $g_3 g_2 g_1 g_0$ keeps the top bit and
replaces each other bit by the XOR of itself and the bit above it:

$$
g_3 = b_3, \qquad g_i = b_{i+1} \oplus b_i \quad (i = 2, 1, 0)
$$

Going back, each binary bit is the XOR of every Gray bit from the top down to it, that is, the parity of
those bits:

$$
b_3 = g_3, \qquad b_i = g_3 \oplus g_2 \oplus \dots \oplus g_i
$$

The second formula undoes the first: $g_3 \oplus g_2 = b_3 \oplus (b_3 \oplus b_2) = b_2$, and so on
down, because XOR undoes itself.

### Worked example

Binary `0110` (6) to Gray:

| Bit | Formula | Value |
|---|---|---|
| $g_3$ | $b_3$ | 0 |
| $g_2$ | $b_3 \oplus b_2 = 0 \oplus 1$ | 1 |
| $g_1$ | $b_2 \oplus b_1 = 1 \oplus 1$ | 0 |
| $g_0$ | $b_1 \oplus b_0 = 1 \oplus 0$ | 1 |

So 6 is `0101` in Gray code. 7 (`0111`) gives `0100`, which differs from `0101` only in $g_0$. Back from
`0101`: $b_3 = 0$, $b_2 = 0 \oplus 1 = 1$, $b_1 = 0 \oplus 1 \oplus 0 = 1$,
$b_0 = 0 \oplus 1 \oplus 0 \oplus 1 = 0$, which is `0110` again.

### Cost

The converter to Gray code has $n - 1$ XOR gates side by side, so its delay is one gate whatever $n$ is.
The converter back, written as above, needs a chain: $b_0$ depends on all $n$ Gray bits, so it waits
for $n - 1$ XOR gates one after the other, unless they are arranged as a tree, of depth
$\lceil \log_2 n \rceil$.

### In the code

[`binary_to_gray.vhd`](../digital-systems/gray-code-converters/binary_to_gray.vhd) writes the first formula one
bit per line, from `gray(3) <= binary(3);` down to `gray(0) <= binary(1) xor binary(0);`, and
[`gray_to_binary.vhd`](../digital-systems/gray-code-converters/gray_to_binary.vhd) writes the second, up to
`binary(0) <= gray(3) xor gray(2) xor gray(1) xor gray(0);`. Their testbenches step through the 16 inputs
and check each output with an assertion.

## From a table to gates

Any table has a circuit, and the way to it is mechanical. A **literal** is an input or its inverse, $a$ or $\overline{a}$.
The product of all the inputs that is 1 in one row alone is the **minterm** of that row: in the row 101 of three inputs
it is $a \overline{b} c$. The sum of the minterms of the rows with 1 is the table:

```math
f = \sum_{r \,:\, f(r) = 1} m_r
```

Each product is an AND gate, the sum is an OR gate, and a NOT gate gives each inverse. This **sum of products** is
right and large. What makes it smaller is one rule, applied as often as it goes:

```math
p\, q + p\, \overline{q} = p\, (q + \overline{q}) = p
```

Two products that differ only in one literal, inverted in one of them, join into one product without it.

## Karnaugh maps

A Karnaugh map is the table drawn so that the pairs the rule joins are next to each other. The rows and the columns go
in Gray code, 00, 01, 11, 10, so two neighbouring cells differ in one input.

### How it works

1. Write the table in the map: 1, 0, or $x$ where either value will do.
2. Cover the ones with rectangles of 1, 2, 4, 8 or 16 cells, without any 0. A rectangle may go over the edge of the map,
   because the last column differs from the first in one input, as the last row does from the first. Groups may overlap.
3. Take each group as large as it goes. A group of $2^k$ cells in a map of $n$ inputs is a product of $n - k$ literals:
   the inputs that do not change inside it.
4. Choose as few groups as cover every 1.

An $x$, a **don't care**, is a row that never happens or whose output nobody reads. It may go into a group that gets
larger with it, and nothing asks to cover it. What the circuit gives in that row is decided by the groups: it is 1 when
one of them has the cell.

### Worked example

Segment `e` of a display of seven segments, the lower left one, is lit in the digits 0, 2, 6 and 8. The four bits of the
input also make the numbers 10 to 15, which are no digit:

| $d_3 d_2$ \ $d_1 d_0$ | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| **00** | 1 (A) | 0 | 0 | 1 (A, B) |
| **01** | 0 | 0 | 0 | 1 (B) |
| **11** | $x$ | $x$ | $x$ | $x$ (B) |
| **10** | 1 (A) | 0 | $x$ | $x$ (A, B) |

- Group A is the four corners, which are neighbours over the edges. In all of them $d_2 = 0$ and $d_0 = 0$, and the other
  two inputs change, so its product is $`\overline{d_2}\, \overline{d_0}`$.
- Group B is the last column, where $d_1 = 1$ and $d_0 = 0$: $`d_1\, \overline{d_0}`$.

Together they have the four ones, so $`e = \overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0}`$: two products of two
literals, where the table gave four products of four. The circuit lights the segment for 10 and 14, whose cells are in
the groups, and not for 11, 12, 13 and 15.

### More than four inputs

With five inputs there are two maps of 16 cells, one for each value of the first input, and cells in the same place of both
are neighbours too. A group in the same place of both maps loses the first input from its product. The
[maps of the braille converter](../logic-circuits/README.md#karnaugh-maps) have groups of both kinds. With six inputs
there are four maps, and the eye starts to miss groups.

### In the code

[`KarnaughMap.java`](../logic-circuits/src/KarnaughMap.java) writes the maps of three to five inputs with their groups, and
`./run computer-organization/logic-circuits run map seven-segment e` prints the one above.

## The method of Quine and McCluskey

The same search can be done without a drawing, for any number of inputs. A group that fits in no larger one is a **prime
implicant**. A smallest sum can always be made of primes alone: putting in the place of a group the prime that has it
covers no less and never costs more literals.

### How it works

1. Write the rows with 1 and with $x$ in binary. Join every pair that differs in one bit, with a dash in the place of that
   bit, and repeat with the results: two of them join when their dashes are in the same places and one bit differs.
2. What joined with nothing is prime.
3. Make a chart of the primes against the rows with 1. The rows with $x$ stay out of it: they helped to make the groups
   large, and nobody has to cover them.
4. A 1 that only one prime covers makes it **essential**. Take the essential ones, and search among the others for the
   cheapest way to cover what remains.

### Worked example

Segment `e` again, with the ones 0000, 0010, 0110 and 1000, and $x$ from 1010 to 1111. The joins end in five primes:

| Prime | Product | Rows | 0000 | 0010 | 0110 | 1000 |
|---|---|---|---|---|---|---|
| `-0-0` | $`\overline{d_2}\, \overline{d_0}`$ | 0, 2, 8, 10 | yes | yes | | yes |
| `--10` | $`d_1\, \overline{d_0}`$ | 2, 6, 10, 14 | | yes | yes | |
| `1--0` | $`d_3\, \overline{d_0}`$ | 8, 10, 12, 14 | | | | yes |
| `1-1-` | $`d_3\, d_1`$ | 10, 11, 14, 15 | | | | |
| `11--` | $`d_3\, d_2`$ | 12, 13, 14, 15 | | | | |

Only `-0-0` covers 0000 and only `--10` covers 0110, so both are essential, and together they cover everything. It is the
sum that the map gave.

### Cost

In a product, each input is there, is there inverted, or is absent, so there are $3^n$ products of $n$ inputs, and the first
part may go through a good part of them. The second part is the problem of covering a set with the fewest of some given
sets, for which no fast method is known. With five inputs neither matters; with dozens, programs give up the
guarantee of the smallest sum.

### In the code

[`Minimizer.java`](../logic-circuits/src/Minimizer.java) has the first part in `primes` and the second in `cover`, which
tries, for the 1 with the fewest choices, each prime that covers it. It keeps every sum that ties for the smallest, and
the circuit then takes those that let the outputs share gates. Its tests compare the cost of each sum with a search that
knows nothing about primes.

The smallest sum of each output is not always the smallest circuit: when several outputs need the same product, one gate
serves them all, and the [comparison of gates](../logic-circuits/README.md#what-the-simplification-saves) has a case in
which the row-by-row circuit has fewer of them.

## Adding bits

A **half adder** adds two bits $a$ and $b$: the sum bit is $a \oplus b$ and the carry is $a \cdot b$. A
**full adder** also takes the carry $c$ from the bit to its right:

$$
s = a \oplus b \oplus c, \qquad c_{\text{out}} = a \cdot b + c \cdot (a \oplus b)
$$

The sum is the parity of the three inputs. The carry is 1 when the two bits are both 1, or when exactly
one of them is 1 and a carry comes in. It is the majority of the three, and a Karnaugh map gives it as
$a b + a c + b c$; the form above has the XOR that the sum already needs.

### Worked example

| $a$ | $b$ | $c$ | $a \oplus b$ | $s$ | $c_{\text{out}}$ |
|---|---|---|---|---|---|
| 1 | 0 | 1 | 1 | 0 | 1 |
| 1 | 1 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 |

The first row is $1 + 0 + 1 = 2$, binary `10`: sum 0, carry 1.

### Ripple-carry adders

Putting $n$ full adders side by side, each taking the carry out of the one to its right, gives an $n$-bit
adder. It is small, but slow: the carry into bit $i$ is known only after the carry into bit $i - 1$, so
the last sum bit waits for a carry that crossed every bit before it. Counting each AND, OR and XOR gate as
one delay, the carry adds two delays per bit, and the delay grows linearly with $n$:

$$
T_{\text{ripple}}(n) = \Theta(n)
$$

The 6-bit [`signed_adder.vhd`](../sequential-circuits/signed-adder/signed_adder.vhd) ripples like this. The
adders of the digital systems work do not: they compute every carry of a 4-bit block
from the inputs directly, which is the subject of [carry lookahead](carry-lookahead.md). The sum of each
bit is still the full-adder sum: `sum(1) <= x(1) xor y(1) xor carry(1);` in
[`adder_4_bits.vhd`](../digital-systems/eight-bit-adder/adder_4_bits.vhd).

### Negative numbers in two's complement

In **two's complement** with $n$ bits, the top bit has a negative weight:

```math
x = -x_{n-1} \, 2^{n-1} + \sum_{i=0}^{n-2} x_i \, 2^i
```

Six bits go from $-32$ (`100000`) to $31$ (`011111`). To change the sign of a number, invert every bit and
add 1: $7$ is `000111`, its bits inverted are `111000`, and one more is `111001`, which is
$-32 + 16 + 8 + 1 = -7$.

The same adder serves both readings. The weight of the top bit changes by $2^n$ between them, and the adder
works modulo $2^n$, so it does not notice. Subtraction comes for free: $x - y = x + \overline{y} + 1$, with the
1 going in as the first carry.

What changes is how to tell that the result does not fit. For numbers without sign, the carry out of the last
bit says it. For two's complement it is the **overflow**: two numbers of the same sign whose sum shows the
other sign. That happens exactly when the carry into the top bit and the carry out of it differ:

$$
\text{overflow} = c_n \oplus c_{n-1}
$$

| Sum in six bits | Result | $c_6$ | $c_5$ | Overflow |
|---|---|---|---|---|
| $20 + (-7)$: `010100 + 111001` | `001101` = 13 | 1 | 1 | 0: correct, and the carry out is dropped |
| $31 + 1$: `011111 + 000001` | `100000` = $-32$ | 0 | 1 | 1: 32 does not fit |
| $-32 + (-1)$: `100000 + 111111` | `011111` = 31 | 1 | 0 | 1: $-33$ does not fit |

[`signed_adder.vhd`](../sequential-circuits/signed-adder/signed_adder.vhd) is this adder, with one full adder
per bit, and its testbench compares all the sums of two 6-bit numbers with integers.

## Common mistakes

- **Reading the bits in the wrong order.** The vectors here are declared `(3 downto 0)`, so `"0110"` is
  $b_3 b_2 b_1 b_0$ and `binary(0)` is the rightmost bit. A vector declared `(0 to 3)` reads the other
  way.
- **Expecting a delay from the simulation.** A dataflow description without `after` has no gate delays:
  the outputs change at the same instant as the inputs. The testbenches here check each output 1 ns after
  the inputs change, which only waits for the simulator to settle. A simulation like this one cannot show
  that a ripple-carry adder is slower.
- **Building Gray code by XOR with the bit below.** Each Gray bit uses the bit above it, $b_{i+1}$, and
  the top bit stays as it is. Using $b_{i-1}$ gives another code, in which consecutive numbers can differ
  in more than one bit.

- **Writing the columns of a map as 00, 01, 10, 11.** Neighbours would differ in two inputs, and the groups would be
  products of nothing. The order is 00, 01, 11, 10.
- **Grouping three or six cells.** A product has $2^k$ cells. Three ones in a line are two groups of two that overlap.
- **Covering every $x$.** An $x$ goes into a group only when the group gets larger with it; a group made of $x$ alone is a gate
  for nothing.

## Check yourself

1. Why does a reading taken halfway through a change of a Gray counter always give one of the two
   values?
2. Write the Gray code of 8 and 9, and check that they differ in one bit.
3. Change `gray(1) <= binary(2) xor binary(1);` to use `binary(0)` instead of `binary(2)` and run
   `./run computer-organization/digital-systems test`: which assertion fails first, and for which input?

4. Put 0 in the place of each $x$ in the map of segment `e` and group the ones again: how many literals does the sum have now?
5. In the map of segment `c`, three groups of eight cells cover nine ones. Find them, and then compare with
   `./run computer-organization/logic-circuits run map seven-segment c`.

## References

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. For VHDL itself:
  entities, architectures, signals and testbenches.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. For the description of
  combinational circuits in VHDL, in Portuguese.

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann, 2007. For Boolean
  equations, Karnaugh maps and combinational building blocks.
- KARNAUGH, Maurice. The map method for synthesis of combinational logic circuits. Transactions of the American Institute of
  Electrical Engineers, Part I, v. 72, n. 5, 1953. For the maps, by the author of the method.
- MCCLUSKEY, Edward J. Minimization of Boolean functions. The Bell System Technical Journal, v. 35, n. 6, 1956. For the
  search of the smallest sum without a drawing.
- QUINE, W. V. The problem of simplifying truth functions. The American Mathematical Monthly, v. 59, n. 8, 1952. For the
  prime implicants.

See the [computer organization references](../../docs/references/computer-organization.md).
