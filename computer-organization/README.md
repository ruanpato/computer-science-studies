**English** · [Português](README.pt-BR.md)

# Computer organization

Combinational circuits in VHDL, and programs in MIPS assembly: code converters between binary and Gray
code and adders that compute their carries ahead, simulated with GHDL; and a loop over two vectors, a menu,
a MIDI note and a minesweeper game, run in the MARS simulator, with C versions of two of them. Each folder
below is a work of its own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [digital-systems](digital-systems/README.md) | Gray code converters, a four-bit carry lookahead adder and an eight-bit adder made of two lookahead blocks, with self-checking testbenches | `vhdl` |
| [mips](mips/README.md) | MIPS programs run in MARS without its window: the exercises and the minesweeper game, with recorded games and the machine code of each kind of instruction | `mips` |
| [mips/c-versions](mips/c-versions/README.md) | the vector exercise and the minesweeper game in C, built with warnings as checks and run under Valgrind | `c-cpp` |

From the root of the repository:

```sh
./run computer-organization/digital-systems test    # simulate every testbench and compare the waveforms
./run computer-organization/mips test               # run every program in MARS and compare its output
./run computer-organization/mips shell              # open a shell where mars minesweeper/main.s plays the game
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Combinational circuits](notes/combinational-circuits.md) | Boolean functions and XOR, Gray code and the conversion both ways, the half and the full adder, and why a ripple-carry adder is slow |
| [Carry lookahead](notes/carry-lookahead.md) | the generate and propagate signals, the carry equations of a 4-bit block, the group signals, and the two ways of joining blocks |
| [MIPS assembly and the calling convention](notes/mips-calling-convention.md) | the instruction formats and their machine code, the registers, `jal` and `jr`, the stack frame and the system calls of MARS, with the departures of the game from the convention |

The books and manuals are in the [computer organization references](../docs/references/computer-organization.md).
