**English** · [Português](README.pt-BR.md)

# Digital systems

Combinational circuits in VHDL: code converters between binary and Gray code, and adders that compute their
carries ahead (carry lookahead) instead of rippling them from bit to bit.

| | |
|---|---|
| Area | Computer organization |
| Language and tools | VHDL (VHDL-93, `bit` and `std_logic`), GHDL |
| Runs in | `vhdl` |

## Contents

### gray-code-converters

| Entity | Ports | What it does |
|---|---|---|
| `BinToGray` | in `BIN(3:0)`; out `GRAY(3:0)` | converts a 4-bit binary number to Gray code: each Gray bit is the XOR of two neighbouring binary bits |
| `GrayToBin` | in `GRAY(3:0)`; out `BIN(3:0)` | converts back: each binary bit is the XOR of the Gray bits from the top down to it |
| `TBBinToGray`, `TBGrayToBin` | none | testbenches that step through the 16 inputs, one every 10 ns |

`TBGrayToBim.vhd` is an empty file.

### eight-bit-adder

| Entity | Ports | What it does |
|---|---|---|
| `GAP8` | in `x(3:0)`, `y(3:0)`; out `T(3:0)`, `U(3:0)` | the generate (`x and y`) and propagate (`x xor y`) signals of each bit |
| `UCL8` | in `x(3:0)`, `y(3:0)`, `Ci`; out `z(3:1)`, `Ct` | the carry lookahead unit: every carry of a 4-bit block computed directly from generate, propagate and the carry in |
| `SUM4Bits` | in `x(3:0)`, `y(3:0)`, `Ci`; out `R(3:0)`, `Ct` | a 4-bit adder built on `UCL8` |
| `SUM8Bits` | in `x(7:0)`, `y(7:0)`, `Ci`; out `R(7:0)`, `Ct` | an 8-bit adder: two 4-bit blocks, the carry of the first going into the second |
| `TSUM8Bits` | none | a testbench with ten pairs of operands, one every 11 ns, and a carry in from 77 ns |

### four-bit-adder

| Entity | Ports | What it does |
|---|---|---|
| `Cgp` | in `X(3:0)`, `Y(3:0)`; out `M(3:0)`, `N(3:0)` | the generate (`M`) and propagate (`N`) signals of each bit |
| `UL` | in `X(3:0)`, `Y(3:0)`, `C`; out `S(3:0)`, `Gen`, `Prop` | a 4-bit carry lookahead adder that also gives the generate and propagate of the whole block, for chaining blocks |
| `TSoma` | none | a testbench with twelve pairs of operands |

The four-bit adder does not elaborate as it was written (see Limitations).

## How to run

The folder is one work: `test.sh` analyses and elaborates each design, runs the testbenches, and compares
each waveform with a table in `expected/`. The table lists, at each instant a signal changes, the values of
the signals of the testbench, and was checked against the sums and the Gray code computed by hand.

In a container, from the root of the repository:

```sh
./run computer-organization/digital-systems test
```

The waveforms are written to `build/` as VCD and GHW files, which GTKWave opens. One by hand, in this
folder:

```sh
ghdl -a eight-bit-adder/*.vhd
ghdl --elab-run TSUM8Bits --stop-time=120ns --vcd=adder.vcd
vcd-table adder.vcd        # in the vhdl image; or: gtkwave adder.vcd
```

Natively, with GHDL installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `ghdl` from the package manager | `sh test.sh` (it also needs `vcd-table`, from `containers/vhdl/`, on the `PATH`) |
| macOS | GHDL from its release page | the `ghdl` commands above |
| Windows | WSL, with the Linux requirements | `sh test.sh` |

The commands were checked inside the container, and not natively on any system.

## Limitations

- `four-bit-adder` does not elaborate: `UL` declares the component `Cgp` with outputs `G` and `P`, but the
  entity names them `M` and `N`; and the testbench `TSoma` declares `UL` with ports `Z`, `Cre` and `BT`
  that the entity does not have. `test.sh` checks that both still fail.
- `TBGrayToBim.vhd` is empty.
- The testbenches drive inputs and do not check outputs; the comparison with `expected/` is done by
  `test.sh`.
