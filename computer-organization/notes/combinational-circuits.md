**English** · [Português](combinational-circuits.pt-BR.md)

# Combinational circuits

A combinational circuit computes its outputs from its inputs alone: it has no memory, so the same inputs
always give the same outputs, after the time the signals take to cross its gates. Code converters and
adders are the first circuits of this kind that most people build, and they show how a Boolean equation
becomes a VHDL description that a simulator can check.

**Before reading:** binary numbers and the operations AND, OR and NOT.
**In this repository:** [digital systems](../digital-systems/README.md), the Gray code converters and the
adders in VHDL; [sequential circuits](../sequential-circuits/README.md), a 6-bit adder in two's complement.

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

## Adding bits

A **half adder** adds two bits $a$ and $b$: the sum bit is $a \oplus b$ and the carry is $a \cdot b$. A
**full adder** also takes the carry $c$ from the bit to its right:

$$
s = a \oplus b \oplus c, \qquad c_{\text{out}} = a \cdot b + c \cdot (a \oplus b)
$$

The sum is the parity of the three inputs. The carry is 1 when the two bits are both 1, or when exactly
one of them is 1 and a carry comes in.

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

## Check yourself

1. Why does a reading taken halfway through a change of a Gray counter always give one of the two
   values?
2. Write the Gray code of 8 and 9, and check that they differ in one bit.
3. Change `gray(1) <= binary(2) xor binary(1);` to use `binary(0)` instead of `binary(2)` and run
   `./run computer-organization/digital-systems test`: which assertion fails first, and for which input?

## References

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. For VHDL itself:
  entities, architectures, signals and testbenches.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. For the description of
  combinational circuits in VHDL, in Portuguese.

See the [computer organization references](../../docs/references/computer-organization.md).
