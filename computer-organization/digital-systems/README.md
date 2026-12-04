**English** · [Português](README.pt-BR.md)

# Digital systems

Combinational circuits in VHDL: code converters between binary and Gray code, and adders that compute their
carries ahead (carry lookahead) instead of rippling them from bit to bit.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | VHDL-2008 (`bit` and `std_logic`), GHDL |
| Runs in | `vhdl` |

## Contents

Each file holds one entity and is named after it.

### gray-code-converters

| Entity | Ports | What it does |
|---|---|---|
| `binary_to_gray` | in `binary(3:0)`; out `gray(3:0)` | converts a 4-bit binary number to Gray code: each Gray bit is the XOR of two neighbouring binary bits |
| `gray_to_binary` | in `gray(3:0)`; out `binary(3:0)` | converts back: each binary bit is the XOR of the Gray bits from the top down to it |
| `binary_to_gray_tb`, `gray_to_binary_tb` | none | testbenches that step through the 16 inputs, one every 10 ns, and check each output |

### eight-bit-adder

| Entity | Ports | What it does |
|---|---|---|
| `generate_propagate_8` | in `x(3:0)`, `y(3:0)`; out `gen(3:0)`, `prop(3:0)` | the generate (`x and y`) and propagate (`x xor y`) signals of each bit |
| `lookahead_unit_8` | in `x(3:0)`, `y(3:0)`, `carry_in`; out `carry(3:1)`, `carry_out` | the carry lookahead unit: every carry of a 4-bit block computed directly from generate, propagate and the carry in |
| `adder_4_bits` | in `x(3:0)`, `y(3:0)`, `carry_in`; out `sum(3:0)`, `carry_out` | a 4-bit adder built on `lookahead_unit_8` |
| `adder_8_bits` | in `x(7:0)`, `y(7:0)`, `carry_in`; out `sum(7:0)`, `carry_out` | an 8-bit adder: two 4-bit blocks, the carry of the first going into the second |
| `adder_8_bits_tb` | none | a testbench with ten pairs of operands, one every 11 ns, and a carry in from 77 ns, which checks each sum |

### four-bit-adder

| Entity | Ports | What it does |
|---|---|---|
| `generate_propagate` | in `x(3:0)`, `y(3:0)`; out `gen(3:0)`, `prop(3:0)` | the generate and propagate signals of each bit |
| `lookahead_adder` | in `x(3:0)`, `y(3:0)`, `carry_in`; out `sum(3:0)`, `group_generate`, `group_propagate` | a 4-bit carry lookahead adder that also gives the generate and propagate of the whole block, for chaining blocks |
| `lookahead_adder_tb` | none | a testbench with twelve pairs of operands, which checks the sum and the two block outputs |

## How to run

The folder is one work: `test.sh` analyses each design as VHDL-2008 with every warning as an error,
elaborates it, runs the testbenches, and compares each waveform with a table in `expected/`.

In a container, from the root of the repository:

```sh
./run computer-organization/digital-systems test
```

The waveforms are written to `build/` as VCD and GHW files, which GTKWave opens. One by hand, in this
folder:

```sh
ghdl -a --std=08 eight-bit-adder/*.vhd
ghdl --elab-run --std=08 adder_8_bits_tb --stop-time=120ns --assert-level=error --vcd=adder.vcd
vcd-table adder.vcd        # in the vhdl image; or: gtkwave adder.vcd
```

Natively, with GHDL installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `ghdl` from the package manager | `sh test.sh` (it also needs `vcd-table`, from `containers/vhdl/`, on the `PATH`) |
| macOS | GHDL from its release page | the `ghdl` commands above |
| Windows | WSL, with the Linux requirements | `sh test.sh` |

The commands were checked inside the container, and not natively on any system.

## Concepts

- **Gray code.** Two consecutive numbers differ in one bit. Each Gray bit is the XOR of a binary bit and
  the one above it, and each binary bit is the XOR of the Gray bits from the top down to it, so one
  converter undoes the other.
- **Generate and propagate.** Bit $i$ of $x + y$ generates a carry when $g_i = x_i y_i = 1$ and passes
  the carry in along when $p_i = x_i \oplus y_i = 1$, so $c_{i+1} = g_i + p_i c_i$.
- **Carry lookahead.** Expanding that equation writes every carry of a 4-bit block as a sum of products
  of $g$, $p$ and the carry in, so all the carries are ready after the same number of gates, instead of
  rippling from bit to bit. The eight-bit adder joins two such blocks, and the carry ripples between them;
  `lookahead_adder` gives the group signals $G$ and $P$ that a second level of lookahead would use.

The full explanation is in [combinational circuits](../notes/combinational-circuits.md) and
[carry lookahead](../notes/carry-lookahead.md). Circuits with memory are in
[sequential circuits](../sequential-circuits/README.md), next to an adder whose carry ripples. The way from a truth
table to the equations is in [logic circuits](../logic-circuits/README.md).

## Tests

- **Self-checking testbenches.** Each testbench has a `check` process that waits for its inputs to change
  and asserts the outputs 1 ns later: the Gray code of each binary input and back; `carry_out & sum` of
  the eight-bit adder against the integer sum of `x`, `y` and `carry_in`; and the sum of
  `lookahead_adder` modulo 16, its `group_generate` (the block makes a carry by itself) and its
  `group_propagate` (`x xor y` is all ones). `test.sh` stops a simulation at the first failed assertion,
  and prints its message, such as `1111 + 1111 + 0 gave 1010`.
- **Waveform tables.** `expected/` holds, for each testbench, the values of its signals at each instant one
  of them changes, as `vcd-table` prints them; a difference is printed as a diff.

## Limitations

- `generate_propagate_8` and `lookahead_unit_8` work on 4-bit blocks; the 8 in their names is the eight-bit
  adder they belong to.
- `lookahead_adder` has no carry out: it gives `group_generate` and `group_propagate` for a second-level
  unit, which the folder does not have.
- An input that does not change, such as the last pair of `adder_8_bits_tb`, which repeats the one before,
  is not checked again.

## References

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.
- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005.

See the [computer organization references](../../docs/references/computer-organization.md).
