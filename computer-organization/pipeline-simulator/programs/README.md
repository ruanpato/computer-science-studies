**English** · [Português](README.pt-BR.md)

# Programs of the pipeline simulator

The machine code that the [pipeline simulator](../README.md) runs, as text, and how each program ran in RARS: its
counts, its registers and memory at the end, and its output. One script assembles the programs, records the runs, and
checks that both are still the ones in this folder.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | RV32IM assembly, RARS 1.6 and `rars-trace`, Python 3, and the [Tatu compiler](../../../compilers/back-end/README.md), in Go |
| Runs in | `riscv` |

## What it asks

A pipeline model needs programs whose result is known without it. This folder gives each program of the simulator two
files that come from RARS and not from the simulator:

- an image, with the instructions and the data as RARS assembles them;
- a record of the run, to compare with what the model leaves behind.

### The image

```text
# load-branch: a load, and a branch on its value, taken
# Sources: computer-organization/pipeline-simulator/programs/short/load-branch.s
T 0x00400000 00a00893 100102b7 0002a303 00030663 00100393 00200e13 00300e93 00000073
```

| Part | What it holds |
|---|---|
| `T address words...` | instructions: the address of the first word and up to eight words, in hexadecimal |
| `D address words...` | data, the same way; data that no line gives is zero |
| `#` | a comment, to the end of the line |

The instructions start at `0x00400000` and have no gaps, and the data segment of RARS starts at `0x10010000`. The program
starts at its first instruction, with the `sp` and the `gp` of RARS, and zero in the other registers.

### The record

`recorded/<name>.txt` has the exit status, the number of instructions, reads and writes, a digest of the addresses of
the instructions in the order they ran and another of the data accesses, the registers at the end, the words of
memory that are not zero (lines `D`), and the output. The digests tell whether two runs did the same without keeping
the accesses of every run.

## Contents

| File | What it holds |
|---|---|
| `short/*.s` | eleven small programs, written for the simulator; the comment at the top of each works out its cycles |
| `images/*.img` | the machine code of the 29 programs of the simulator |
| `recorded/*.txt` | how each one ran in RARS |
| [build_images.py](build_images.py) | writes `images/` and `recorded/`, or checks them, or assembles a program of yours |
| `build/` | what the script makes when it checks or assembles; Git ignores it |

The other programs stay in their own works, and the list of them is in
[pipesim/catalog.py](../pipesim/catalog.py): the [RISC-V exercises](../../riscv/README.md), the
[Stirling triangles](../../stirling-triangles/README.md), the matrix walks of the
[traces](../../cache-simulator/traces/README.md), and six Tatu programs, which `tatuc` compiles first.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/pipeline-simulator/programs test    # make every file in build/ and compare
./run computer-organization/pipeline-simulator/programs run     # write images/ and recorded/ again
./run computer-organization/pipeline-simulator/programs run my_program.s   # assemble a file of this folder
./run computer-organization/pipeline-simulator/programs shell   # a shell with rars and rars-trace
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The third command writes
`build/my_program.img` and prints the command that runs it in the simulator. A program in several files takes them all,
and the first one gives the name.

### Natively

The script needs `rars` and `rars-trace`, which the `riscv` image has, and Go to build `tatuc`. Outside the
container, RARS alone assembles a program into two lists of words, which become an image by putting them in lines `T` and
`D`. With Java and `rars1_6.jar`, in this folder:

| System | Requirements | Assemble a program |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar rars1_6.jar a dump .text HexText text.txt dump .data HexText data.txt short/load-use.s` |
| macOS | a Java runtime | the same |
| Windows | a Java runtime | the same |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ python3 build_images.py short/load-use.s
Wrote build/load-use.img: 5 instructions from 0x00400000.
Run it with:
  ./run computer-organization/pipeline-simulator run run programs/build/load-use.img
```

## Concepts

- **Machine code.** A pseudo-instruction such as `li` or `bnez` becomes one or two instructions, and a label becomes a
  distance from the instruction that names it. What the simulator counts are these instructions.
- **An independent record.** The simulator and the plain interpreter of the same work share their decoder, so an error in
  it would be in both. RARS shares nothing with them.

The full explanation of what the programs show is in [the five-stage pipeline](../../notes/pipelining.md).

## Tests

`build_images.py --check` builds `tatuc`, assembles the 29 programs, runs each one in RARS, and compares the two files
with the ones of this folder byte by byte. It also compares each instruction in the listing of RARS, its name and its
operands, with what the decoder of the simulator makes of the same word. When a program of another work changes, the check
names it and leaves the new files in `build/`; the `run` command writes them to their place.

```sh
./run computer-organization/pipeline-simulator/programs test
```

## Limitations

- The images have the text and the data segments. The libraries and extensions of RARS, floating point and self-modifying
  code have no place in them.
- A run is recorded with one input, the one of the list.
- The memory at the end covers the data segment and the 8 KiB at the top of the stack.
- The digests have 64 bits. They say that two runs differ, and not where.

## References

- RARS: RISC-V Assembler and Runtime Simulator, release 1.6. See
  [computer organization references](../../../docs/references/computer-organization.md).
