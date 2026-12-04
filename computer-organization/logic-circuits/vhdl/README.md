**English** · [Português](README.pt-BR.md)

# Logic circuits in VHDL

The two decoders of [logic circuits](../README.md), from ASCII to braille and from four bits to a display of seven
segments, written in VHDL with the same simplified expressions and checked against the same test vector files as the
circuits of gates.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | VHDL-2008, GHDL |
| Runs in | `vhdl` |

## What it asks

Whether a description in VHDL and a drawing of gates are the same circuit: one test vector file has to pass in both.

| Entity | Ports | What it does |
|---|---|---|
| `braille_converter` | in `b(5:1)`; out `dot(1:6)` | the five low bits of an ASCII letter or space to the dots of a braille cell |
| `seven_segment_decoder` | in `d(3:0)`; out `segment(0:6)` | a digit to the segments `a` to `g` |
| `braille_converter_tb`, `seven_segment_decoder_tb` | none; the generic `vectors` is the path of a file | testbenches that give each row of the file to the circuit and check its outputs |

The package `vector_files` reads the format of the vector files.

## How to run

In a container, from the root of the repository:

```sh
./run computer-organization/logic-circuits/vhdl test
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. One circuit by hand, in the shell that
`./run computer-organization/logic-circuits/vhdl shell` opens:

```sh
ghdl -a --std=08 vector_files.vhd braille_converter.vhd braille_converter_tb.vhd
ghdl --elab-run --std=08 braille_converter_tb -gvectors=../vectors/braille.txt
```

Natively, with GHDL installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `ghdl` from the package manager | `sh test.sh` |
| macOS | GHDL from its release page | `sh test.sh` |
| Windows | WSL, with the Linux requirements | `sh test.sh` |

The commands were checked inside the container, and not natively on any system.

### Example

The second command above prints:

```text
braille_converter_tb.vhd:41:9:@32ns:(report note): 32 rows checked
```

## Concepts

- **One equation per output.** A concurrent assignment such as `segment(4) <= p02 or p26;` is an OR gate with its wires: it
  is computed again whenever one of them changes.
- **Shared products are signals.** `p02` is $\overline{d_2} \cdot \overline{d_0}$, which three segments use. In the drawing it
  is one AND gate with three wires leaving it, and here it is a signal with three readers.
- **Matching with a "don't care".** The operator `?=` compares with `-` as a value that matches 0 and 1, and the testbenches
  read the `x` of the vector files as `-`.

The full explanation is in [combinational circuits](../../notes/combinational-circuits.md).

## Tests

`test.sh` analyses the files with every warning as an error, synthesises the two designs, and runs the testbenches on
the files of [`vectors/`](../vectors/): 32 rows for the braille and 16 for the display. Each testbench must also fail
with a copy of its file that has one bit changed, which shows that it compares something. A failure prints the inputs, what
the circuit gave and what the file asks, such as `0001 gave 0110000, not 0110001`.

## Limitations

- The expressions were copied by hand from the ones of the parent folder. The tests check them in the rows that the tables
  ask for, and not that they have the same products.
- There is no delay in the gates, and the designs were not put in a device.

## References

- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.

See the [computer organization references](../../../docs/references/computer-organization.md).
