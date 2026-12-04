**English** · [Português](README.pt-BR.md)

# Logic circuits

Two decoders taken from a truth table to a circuit of gates that opens in Logisim Evolution: one turns an ASCII
letter into a braille cell and the other turns four bits into a digit on a display of seven segments. Each step in
between is here: the expression, the Karnaugh maps, the gates before and after them, and the test vectors that the
simulated circuit has to pass. The converter from ASCII to braille recreates an earlier project from memory.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | Logisim Evolution 5.1.0, Java 25, JUnit |
| Runs in | `java` |

## What it asks

Two combinational circuits, each with:

- its truth table, with the inputs whose output does not matter;
- the Boolean expression that the table gives, and a simplified one found with Karnaugh maps;
- a circuit of gates with named inputs and outputs, in a file of Logisim Evolution;
- a test vector file with the whole truth table, which the simulated circuit passes.

| File | Inputs | Outputs |
|---|---|---|
| [`circuits/braille.circ`](circuits/braille.circ) | `b5` to `b1`, the five low bits of a letter in ASCII | `dot1` to `dot6`, 1 for a raised dot, and six LEDs that show the cell |
| [`circuits/seven-segment.circ`](circuits/seven-segment.circ) | `d3` to `d0`, a number in four bits | `a` to `g`, 1 for a lit segment, and a display |
| [`circuits/majority.circ`](circuits/majority.circ) | `a`, `b`, `c` | `m`, 1 when two or more inputs are 1; a small circuit to warm up |

[`vectors/`](vectors/) has the test vector file of each one.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/logic-circuits test     # simulate the circuits and check them, the maps and this file
./run computer-organization/logic-circuits demo     # a scripted session, without input
./run computer-organization/logic-circuits run      # the list of commands
./run computer-organization/logic-circuits run write coffee   # a word in braille, through the circuit
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### In the window of the simulator

[Logisim Evolution](https://github.com/logisim-evolution/logisim-evolution/releases/tag/v5.1.0) is one jar:

```sh
java -jar logisim-evolution-5.1.0-all.jar circuits/braille.circ
```

With the poke tool, the hand, a click on an input changes its value, and the wires and the LEDs follow. To run the test
vectors, open *Simulate → Test vector*, choose *Load Vector* and pick the file of `vectors/` with the name of the
circuit. The same test has a command, which needs a screen; the last circuit is called `seven_segment` there, because
the simulator takes no hyphen in a name:

```sh
java -jar logisim-evolution-5.1.0-all.jar --test-vector braille vectors/braille.txt circuits/braille.circ
```

### Natively

Logisim Evolution comes as the jar above, and `LOGISIM_JAR` says where it is. In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | JDK 25 and the jar | `sh build.sh && LOGISIM_JAR=/path/to/the.jar sh demo.sh` |
| macOS | JDK 25 and the jar | `sh build.sh && LOGISIM_JAR=/path/to/the.jar sh demo.sh` |
| Windows | WSL, with the Linux requirements | `sh build.sh && LOGISIM_JAR=/path/to/the.jar sh demo.sh` |

`sh test.sh` also needs `JUNIT_JAR`, the path of the JUnit Platform Console Standalone jar. The commands of this
table and of the window were not run natively; everything else was run in the container.

### Example

The letters come from the outputs of `circuits/braille.circ`, read from the simulator. Filled circles are raised dots.

<!-- generated: run write Free coffee -->

```text
$ ./run computer-organization/logic-circuits run write Free coffee
● ●   ● ·   ● ·   ● ·   · ·   ● ●   ● ·   ● ●   ● ●   ● ·   ● ·
● ·   ● ●   · ●   · ●   · ·   · ·   · ●   ● ·   ● ·   · ●   · ●
· ·   ● ·   · ·   · ·   · ·   · ·   ● ·   · ·   · ·   · ·   · ·
F     r     e     e           c     o     f     f     e     e

⠋⠗⠑⠑⠀⠉⠕⠋⠋⠑⠑
```

<!-- end -->

## Warm-up: the majority of three

Three friends vote on pizza, and the output is 1 when two or more say yes. The table has four rows with 1:

<!-- generated: rows majority -->

| Row | a | b | c | m |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 | 0 |
| 2 | 0 | 1 | 0 | 0 |
| 3 | 0 | 1 | 1 | 1 |
| 4 | 1 | 0 | 0 | 0 |
| 5 | 1 | 0 | 1 | 1 |
| 6 | 1 | 1 | 0 | 1 |
| 7 | 1 | 1 | 1 | 1 |

<!-- end -->

Reading the table row by row gives one product for each 1, with every input in it:

$$
m = \overline{a} b c + a \overline{b} c + a b \overline{c} + a b c
$$

In the Karnaugh map the columns go 00, 01, 11, 10, so that neighbours differ in one input. Two neighbours with 1 are one
product without that input. In each cell, the letters after the value are the groups that take it:

<!-- generated: run map majority m -->

```text
$ ./run computer-organization/logic-circuits run map majority m
    b c
a   00      01      11      10
0   0       0       1 C     0
1   0       1 B     1 ABC   1 A

A  a b            2 cells
B  a c            2 cells
C  b c            2 cells

m = a b + a c + b c
```

<!-- end -->

An apostrophe, in the text of the program, is the bar of the formulas: `a'` is $\overline{a}$. The cell in the middle is
in the three groups, which is allowed: a group may take cells that others have. The circuit:

<!-- generated: diagram majority -->

```mermaid
flowchart LR
    p0["AND: a b"]
    in_a([a]) --> p0
    in_b([b]) --> p0
    p1["AND: a c"]
    in_a([a]) --> p1
    in_c([c]) --> p1
    p2["AND: b c"]
    in_b([b]) --> p2
    in_c([c]) --> p2
    p0 & p1 & p2 --> or_0{{OR}}
    or_0 --> out_0([m])
```

<!-- end -->

## Circuit 1: from ASCII to braille

A braille cell has six places for dots, numbered 1 to 3 down the left side and 4 to 6 down the right.

### Where the five inputs come from

ASCII has seven bits, which RFC 20 numbers from `b7`, the highest, to `b1`:

| Characters | `b7` `b6` | `b5` to `b1` |
|---|---|---|
| capital letters | 10 | the place of the letter in the alphabet, 1 to 26 |
| small letters | 11 | the same place |
| space | 01 | 00000 |

The two high bits only tell a capital from a small letter, and both have the same cell. Five bits are enough for the 26
letters and the space, and four are not, because they have 16 values. So the circuit reads `b5` to `b1`.

What it does not read has a price: every ASCII character has some five low bits, and the circuit takes `!`, which is
0100001, for the letter `a`. Whoever uses it gives it only letters and spaces, and the command `write` refuses the rest.
A capital letter gives the cell of the small one; braille marks a capital with another cell before it, which is a second
symbol and not an output of this circuit.

The values 27 to 31 belong to no letter, so the table asks nothing there: each output is an $x$, a "don't care".

### Truth table

<details>
<summary>The 27 rows with a letter or a space</summary>

<!-- generated: rows braille -->

| Row | Letter | b5 | b4 | b3 | b2 | b1 | dot1 | dot2 | dot3 | dot4 | dot5 | dot6 | Cell |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | space | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | ⠀ |
| 1 | a | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | ⠁ |
| 2 | b | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | ⠃ |
| 3 | c | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | ⠉ |
| 4 | d | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | ⠙ |
| 5 | e | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 1 | 0 | ⠑ |
| 6 | f | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | ⠋ |
| 7 | g | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | ⠛ |
| 8 | h | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 0 | ⠓ |
| 9 | i | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | ⠊ |
| 10 | j | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | ⠚ |
| 11 | k | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | ⠅ |
| 12 | l | 0 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | ⠇ |
| 13 | m | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | ⠍ |
| 14 | n | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | ⠝ |
| 15 | o | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | ⠕ |
| 16 | p | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | 0 | ⠏ |
| 17 | q | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | ⠟ |
| 18 | r | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | ⠗ |
| 19 | s | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | ⠎ |
| 20 | t | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 0 | ⠞ |
| 21 | u | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | ⠥ |
| 22 | v | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | ⠧ |
| 23 | w | 1 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | ⠺ |
| 24 | x | 1 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | ⠭ |
| 25 | y | 1 | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | ⠽ |
| 26 | z | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | ⠵ |

<!-- end -->

</details>

The letters `a` to `j` use the four upper dots. `k` to `t` are the same ten with dot 3, and `u`, `v`, `x`, `y` and `z` are
`a` to `e` with dots 3 and 6. The `w` is out of the sequence, because the French alphabet of Louis Braille did not use
it, and that one letter makes a hole in the map of dot 3.

### Karnaugh maps

Five inputs make 32 cells, which go in two maps of 16, one for each value of `b5`. A cell of one map is also a neighbour of
the cell in the same place of the other, since only `b5` changes between them. Dot 3 is raised from `k` to `z`, except in
`w`:

<!-- generated: run map braille dot3 -->

```text
$ ./run computer-organization/logic-circuits run map braille dot3
b5 = 0
        b2 b1
b4 b3   00      01      11      10
00      0       0       0       0
01      0       0       0       0
11      1 D     1 D     1 DE    1 D
10      0       0       1 E     0

b5 = 1
        b2 b1
b4 b3   00      01      11      10
00      1 ABC   1 AB    1 A     1 AC
01      1 BC    1 B     0       1 C
11      x BCD   x BD    x DE    x CD
10      1 ABC   1 AB    x AE    1 AC

A  b5 b3'         8 cells
B  b5 b2'         8 cells
C  b5 b1'         8 cells
D  b4 b3          8 cells
E  b4 b2 b1       4 cells

dot3 = b5 b3' + b5 b2' + b5 b1' + b4 b3 + b4 b2 b1
```

<!-- end -->

- `A`, `B` and `C` are in the lower map alone, so `b5` is in their products. They go around the 0 of the `w`, row 10111:
  its `b3`, `b2` and `b1` are 1, and each of the three groups takes one of them inverted.
- `D` and `E` are in the same places of both maps, so `b5` is not in their products.
- The groups take the cells with `x`, which makes them larger. Without them, `D` would be only the upper half of itself.

`./run computer-organization/logic-circuits run map braille dot1` shows the maps of the other dots. The smallest sum of
each output:

<!-- generated: sums braille -->

| Output | Rows with 1 | Products | Simplified expression |
|---|---|---|---|
| `dot1` | 21 | 7 | $`b_5\, b_4 + \overline{b_5}\, b_3 + b_5\, \overline{b_3}\, \overline{b_2} + \overline{b_5}\, b_2\, b_1 + b_4\, \overline{b_2}\, \overline{b_1} + \overline{b_4}\, b_2\, \overline{b_1} + \overline{b_4}\, \overline{b_2}\, b_1`$ |
| `dot2` | 14 | 6 | $`b_5\, \overline{b_4}\, \overline{b_3} + b_5\, \overline{b_4}\, \overline{b_1} + \overline{b_4}\, b_3\, b_2 + \overline{b_5}\, b_4\, \overline{b_3}\, \overline{b_2} + \overline{b_5}\, b_4\, \overline{b_2}\, \overline{b_1} + \overline{b_5}\, \overline{b_3}\, b_2\, \overline{b_1}`$ |
| `dot3` | 15 | 5 | $`b_5\, \overline{b_3} + b_5\, \overline{b_2} + b_5\, \overline{b_1} + b_4\, b_3 + b_4\, b_2\, b_1`$ |
| `dot4` | 15 | 6 | $`b_5\, \overline{b_3}\, \overline{b_2} + b_5\, \overline{b_2}\, \overline{b_1} + b_4\, \overline{b_2}\, b_1 + \overline{b_4}\, b_2\, b_1 + \overline{b_5}\, \overline{b_4}\, b_3\, \overline{b_1} + \overline{b_5}\, b_4\, b_2\, \overline{b_1}`$ |
| `dot5` | 13 | 7 | $`b_4\, b_3\, b_2 + b_3\, b_2\, b_1 + \overline{b_5}\, \overline{b_4}\, b_3\, \overline{b_2} + \overline{b_5}\, b_4\, \overline{b_3}\, \overline{b_1} + b_5\, b_3\, \overline{b_2}\, \overline{b_1} + b_5\, \overline{b_3}\, b_2\, \overline{b_1} + b_5\, \overline{b_3}\, \overline{b_2}\, b_1`$ |
| `dot6` | 6 | 3 | $`b_5\, b_4 + b_5\, b_3\, b_2 + b_5\, b_3\, b_1`$ |

<!-- end -->

Dots 1, 2, 4 and 5 have the letters `a` to `j` in them, which Louis Braille did not arrange by the bits of their places, so
their ones are scattered over the maps and the sums are long. Dot 6, which follows the alphabet, takes three products.

### Gates

Each rectangle is an AND gate with its product in it, and each hexagon is an OR gate. The inputs and their NOT gates are
left to the names of the products, and are drawn in the file of the circuit.

<!-- generated: diagram braille -->

```mermaid
flowchart LR
    p0["AND: b5 b4"]
    p1["AND: b5' b3"]
    p2["AND: b5 b3' b2'"]
    p3["AND: b5' b2 b1"]
    p4["AND: b4 b2' b1'"]
    p5["AND: b4' b2 b1'"]
    p6["AND: b4' b2' b1"]
    p7["AND: b5 b4' b3'"]
    p8["AND: b5 b4' b1'"]
    p9["AND: b4' b3 b2"]
    p10["AND: b5' b4 b3' b2'"]
    p11["AND: b5' b4 b2' b1'"]
    p12["AND: b5' b3' b2 b1'"]
    p13["AND: b5 b3'"]
    p14["AND: b5 b2'"]
    p15["AND: b5 b1'"]
    p16["AND: b4 b3"]
    p17["AND: b4 b2 b1"]
    p18["AND: b5 b2' b1'"]
    p19["AND: b4 b2' b1"]
    p20["AND: b4' b2 b1"]
    p21["AND: b5' b4' b3 b1'"]
    p22["AND: b5' b4 b2 b1'"]
    p23["AND: b4 b3 b2"]
    p24["AND: b3 b2 b1"]
    p25["AND: b5' b4' b3 b2'"]
    p26["AND: b5' b4 b3' b1'"]
    p27["AND: b5 b3 b2' b1'"]
    p28["AND: b5 b3' b2 b1'"]
    p29["AND: b5 b3' b2' b1"]
    p30["AND: b5 b3 b2"]
    p31["AND: b5 b3 b1"]
    p0 & p1 & p2 & p3 & p4 & p5 & p6 --> or_0{{OR}}
    or_0 --> out_0([dot1])
    p7 & p8 & p9 & p10 & p11 & p12 --> or_1{{OR}}
    or_1 --> out_1([dot2])
    p13 & p14 & p15 & p16 & p17 --> or_2{{OR}}
    or_2 --> out_2([dot3])
    p2 & p18 & p19 & p20 & p21 & p22 --> or_3{{OR}}
    or_3 --> out_3([dot4])
    p23 & p24 & p25 & p26 & p27 & p28 & p29 --> or_4{{OR}}
    or_4 --> out_4([dot5])
    p0 & p30 & p31 --> or_5{{OR}}
    or_5 --> out_5([dot6])
```

<!-- end -->

### The inputs that no letter uses

The table asks nothing of the rows 27 to 31, and the simplified circuit raises these dots there:

<!-- generated: unused braille -->

| Row | Characters | Dots | Cell |
|---|---|---|---|
| 27 | `[`, `{` | 1-3-6 | ⠥ |
| 28 | `\`, `\|` | 1-3-4-5-6 | ⠽ |
| 29 | `]`, `}` | 1-3-4-6 | ⠭ |
| 30 | `^`, `~` | 1-3-5-6 | ⠵ |
| 31 | `_`, DEL | 1-3-5-6 | ⠵ |

<!-- end -->

They are the cells of `u`, `y`, `x` and `z` again: the circuit cannot say that it was given no letter.

## Circuit 2: a display of seven segments

The segments are named from `a`, at the top, clockwise to `f`, with `g` in the middle:

```text
  aaa
 f   b
 f   b
  ggg
 e   c
 e   c
  ddd
```

The input is a digit in four bits. The digits are drawn with the tails of the 6 and of the 9, segments `a` and `d`.

### Truth table

The rows 10 to 15 are no digit, so they are all $x$.

<!-- generated: rows seven-segment -->

| Row | d3 | d2 | d1 | d0 | a | b | c | d | e | f | g |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| 3 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |
| 4 | 0 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 1 | 1 |
| 5 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 |
| 6 | 0 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 |
| 7 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 9 | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 1 |

<!-- end -->

### Karnaugh maps

The seven maps, with their groups. The first row and the last are neighbours, and so are the first column and the last:
the four corners of the map of `a` are one group, `D`.

<!-- generated: run map seven-segment a -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment a
        d1 d0
d3 d2   00      01      11      10
00      1 D     0       1 B     1 BD
01      0       1 C     1 BC    1 B
11      x A     x AC    x ABC   x AB
10      1 AD    1 A     x AB    x ABD

A  d3             8 cells
B  d1             8 cells
C  d2 d0          4 cells
D  d2' d0'        4 cells

a = d3 + d1 + d2 d0 + d2' d0'
```

<!-- end -->

<!-- generated: run map seven-segment b -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment b
        d1 d0
d3 d2   00     01     11     10
00      1 AC   1 A    1 AB   1 A
01      1 C    0      1 B    0
11      x C    x      x B    x
10      1 AC   1 A    x AB   x A

A  d2'            8 cells
B  d1 d0          4 cells
C  d1' d0'        4 cells

b = d2' + d1 d0 + d1' d0'
```

<!-- end -->

<!-- generated: run map seven-segment c -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment c
        d1 d0
d3 d2   00      01      11      10
00      1 B     1 BC    1 C     0
01      1 AB    1 ABC   1 AC    1 A
11      x AB    x ABC   x AC    x A
10      1 B     1 BC    x C     x

A  d2             8 cells
B  d1'            8 cells
C  d0             8 cells

c = d2 + d1' + d0
```

<!-- end -->

<!-- generated: run map seven-segment d -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment d
        d1 d0
d3 d2   00       01       11       10
00      1 C      0        1 B      1 BCD
01      0        1 E      0        1 D
11      x A      x AE     x A      x AD
10      1 AC     1 A      x AB     x ABCD

A  d3             8 cells
B  d2' d1         4 cells
C  d2' d0'        4 cells
D  d1 d0'         4 cells
E  d2 d1' d0      2 cells

d = d3 + d2' d1 + d2' d0' + d1 d0' + d2 d1' d0
```

<!-- end -->

<!-- generated: run map seven-segment e -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment e
        d1 d0
d3 d2   00     01     11     10
00      1 A    0      0      1 AB
01      0      0      0      1 B
11      x      x      x      x B
10      1 A    0      x      x AB

A  d2' d0'        4 cells
B  d1 d0'         4 cells

e = d2' d0' + d1 d0'
```

<!-- end -->

<!-- generated: run map seven-segment f -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment f
        d1 d0
d3 d2   00       01       11       10
00      1 D      0        0        0
01      1 BCD    1 B      0        1 C
11      x ABCD   x AB     x A      x AC
10      1 AD     1 A      x A      x A

A  d3             8 cells
B  d2 d1'         4 cells
C  d2 d0'         4 cells
D  d1' d0'        4 cells

f = d3 + d2 d1' + d2 d0' + d1' d0'
```

<!-- end -->

<!-- generated: run map seven-segment g -->

```text
$ ./run computer-organization/logic-circuits run map seven-segment g
        d1 d0
d3 d2   00      01      11      10
00      0       0       1 C     1 C
01      1 BD    1 B     0       1 D
11      x ABD   x AB    x A     x AD
10      1 A     1 A     x AC    x AC

A  d3             8 cells
B  d2 d1'         4 cells
C  d2' d1         4 cells
D  d2 d0'         4 cells

g = d3 + d2 d1' + d2' d1 + d2 d0'
```

<!-- end -->

Segment `g` has two smallest sums, which differ in one product: `d1 d0'` would do in the place of `d2 d0'`. The circuit
has the second, because segment `f` already needs it. The expressions:

<!-- generated: sums seven-segment -->

| Output | Rows with 1 | Products | Simplified expression |
|---|---|---|---|
| `a` | 8 | 4 | $`d_3 + d_1 + d_2\, d_0 + \overline{d_2}\, \overline{d_0}`$ |
| `b` | 8 | 3 | $`\overline{d_2} + d_1\, d_0 + \overline{d_1}\, \overline{d_0}`$ |
| `c` | 9 | 3 | $`d_2 + \overline{d_1} + d_0`$ |
| `d` | 7 | 5 | $`d_3 + \overline{d_2}\, d_1 + \overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0} + d_2\, \overline{d_1}\, d_0`$ |
| `e` | 4 | 2 | $`\overline{d_2}\, \overline{d_0} + d_1\, \overline{d_0}`$ |
| `f` | 6 | 4 | $`d_3 + d_2\, \overline{d_1} + d_2\, \overline{d_0} + \overline{d_1}\, \overline{d_0}`$ |
| `g` | 7 | 4 | $`d_3 + d_2\, \overline{d_1} + \overline{d_2}\, d_1 + d_2\, \overline{d_0}`$ |

<!-- end -->

### Gates

A product of one literal, such as `d3`, is a wire and not a gate.

<!-- generated: diagram seven-segment -->

```mermaid
flowchart LR
    p0(["d3"])
    p1(["d1"])
    p2["AND: d2 d0"]
    p3["AND: d2' d0'"]
    p4(["d2'"])
    p5["AND: d1 d0"]
    p6["AND: d1' d0'"]
    p7(["d2"])
    p8(["d1'"])
    p9(["d0"])
    p10["AND: d2' d1"]
    p11["AND: d1 d0'"]
    p12["AND: d2 d1' d0"]
    p13["AND: d2 d1'"]
    p14["AND: d2 d0'"]
    p0 & p1 & p2 & p3 --> or_0{{OR}}
    or_0 --> out_0([a])
    p4 & p5 & p6 --> or_1{{OR}}
    or_1 --> out_1([b])
    p7 & p8 & p9 --> or_2{{OR}}
    or_2 --> out_2([c])
    p0 & p3 & p10 & p11 & p12 --> or_3{{OR}}
    or_3 --> out_3([d])
    p3 & p11 --> or_4{{OR}}
    or_4 --> out_4([e])
    p0 & p6 & p13 & p14 --> or_5{{OR}}
    or_5 --> out_5([f])
    p0 & p10 & p13 & p14 --> or_6{{OR}}
    or_6 --> out_6([g])
```

<!-- end -->

### The inputs that are no digit

An $x$ is a 1 when a group takes it and a 0 when none does, so the circuit shows something for 10 to 15 as well:

<!-- generated: run digits ABCDEF -->

```text
$ ./run computer-organization/logic-circuits run digits ABCDEF
 _    _    _    _    _    _
|_|  |_|  |_|  |_   |_   |_|
|_    _|   _|   _|  |_|   _|
10   11   12   13   14   15
```

<!-- end -->

11, 12 and 15 look like a 9, 13 like a 5 and 14 like a 6, and 10 is an 8 without its lower right side. A display that
has to stay dark there needs those cells as zeros. That costs 26 gates instead of 19, as the table of
[what the simplification saves](#what-the-simplification-saves) shows.

## Concepts

- **Sum of products.** A table gives an expression with one product for each 1, which is right and large. Two products
  that differ in one input join into one without it.
- **Karnaugh map.** The table drawn so that those pairs are neighbours. A group has 1, 2, 4, 8 or 16 cells, and the larger
  it is, the fewer literals its product has.
- **Don't care.** A cell with $x$ may go into a group that gets larger with it, and may be left alone.
- **Prime implicants.** The groups that fit in no larger one. A smallest sum can always be made of them, which is what
  the method of Quine and McCluskey searches, without looking at a drawing.

The full explanation is in [combinational circuits](../notes/combinational-circuits.md#karnaugh-maps).

### What the simplification saves

A gate counts once whatever the number of its inputs, so the table also adds up the inputs of all the gates. "Shared"
means that a product which several outputs use is one gate, as in the circuit files, and "with x as 0" is a circuit whose
outputs are 0 in the rows that do not matter.

<!-- generated: gates -->

| Circuit | Products | NOT | AND | OR | Gates | Gate inputs |
|---|---|---|---|---|---|---|
| `majority` | one per row; each output alone | 3 | 4 | 1 | 8 | 19 |
| `majority` | simplified; each output alone | 0 | 3 | 1 | 4 | 9 |
| `braille` | one per row; each output alone | 5 | 84 | 6 | 95 | 509 |
| `braille` | simplified, with x as 0; each output alone | 5 | 37 | 6 | 48 | 172 |
| `braille` | simplified; each output alone | 5 | 34 | 6 | 45 | 144 |
| `braille` | one per row; shared | 5 | 26 | 6 | 37 | 219 |
| `braille` | simplified, with x as 0; shared | 5 | 30 | 6 | 41 | 149 |
| `braille` | simplified; shared | 5 | 32 | 6 | 43 | 139 |
| `seven-segment` | one per row; each output alone | 4 | 49 | 7 | 60 | 249 |
| `seven-segment` | simplified, with x as 0; each output alone | 4 | 26 | 7 | 37 | 103 |
| `seven-segment` | simplified; each output alone | 3 | 16 | 7 | 26 | 61 |
| `seven-segment` | one per row; shared | 4 | 10 | 7 | 21 | 93 |
| `seven-segment` | simplified, with x as 0; shared | 4 | 15 | 7 | 26 | 71 |
| `seven-segment` | simplified; shared | 3 | 9 | 7 | 19 | 47 |

<!-- end -->

Output by output, the simplification takes away more than half of the gates of both circuits. When the outputs share their
products, the row-by-row version of the converter has fewer gates than the simplified one: each letter is one product
that serves all its dots, while the maps look for the best of each dot alone. Those gates have five inputs each, and the
simplified circuit has far fewer inputs in all.

## Tests

`test.sh` checks the format, runs the unit tests, compares the files that the program makes with the ones here and tries
the commands. Each test says in one sentence what it shows.

- **The simulator against the vectors and the expressions.** `logisim --tty table` opens a circuit without a window, tries
  every input and prints the truth table. Every row has to agree with the vector file, where `x` takes both values, and
  with the simplified expressions, also where the table asks nothing. A copy of a circuit with one gate changed has to
  disagree.
- **No smaller sum.** The expressions of the 14 outputs, of every table of three inputs with 0, 1 and $x$, and of 360
  random tables of four and five inputs are compared with a search that does not use prime implicants: the cheapest way
  to cover each set of ones with any product that fits.
- **The table of the alphabet** follows the pattern of the braille rows described above.
- **The drawings.** In the circuit files no wire lies on another, and wires meet only at their ends.
- **This file.** The maps, tables, diagrams, counts and sessions between the `generated` comments are made by the program,
  in both languages, and the test fails when one is different. `sh update.sh` writes them again.

```sh
./run computer-organization/logic-circuits test
```

## Limitations

- The circuit files were written by the program of this folder, not drawn by hand in the simulator. They were simulated
  and drawn as images by the simulator without its window; the window itself was not used.
- Each output is simplified alone, and among equal sums the circuit takes those that share the most gates. A simplification
  of all the outputs together may find a smaller circuit.
- "Smallest" is the fewest products and then the fewest literals, with gates of as many inputs as they need. A real family of
  gates has at most some number of inputs, and other forms, with XOR gates or with more levels, may be smaller.
- The converter knows the 26 letters and the space: no digits, punctuation, accented letters or sign for capitals.
- The simulation has no delays, so it does not show the short false values that an output can have while the inputs
  change.

## Beyond the assignment

- **A minimizer in Java** that finds the sums, the maps and the count of gates, and draws the circuit file from them:
  `run map seven-segment d`, `run sums braille` and `run gates braille`.
- **Text and digits through the simulated circuits**, in the terminal: `run write free coffee` and `run digits 1990`.
- **LEDs in the shape of a braille cell and a display** next to the gates, in the circuit files.
- **The comparison of gates** before and after the simplification, with and without shared products, and with the rows that
  do not matter kept at 0: `run gates seven-segment`.
- **The same two decoders in [VHDL](vhdl/README.md)**, checked against the same vector files.

## References

- CERF, Vint. ASCII format for network interchange. RFC 20, 1969. The codes of the characters and the names of the bits.
- DUXBURY SYSTEMS. Louis Braille and the braille system. The dots of each letter, and why the `w` is out of the sequence.
- KARNAUGH, Maurice. The map method for synthesis of combinational logic circuits. 1953. The maps.
- MCCLUSKEY, Edward J. Minimization of Boolean functions. 1956. The method of the minimizer.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann, 2007. Boolean equations, gates and maps.

See the [computer organization references](../../docs/references/computer-organization.md).
