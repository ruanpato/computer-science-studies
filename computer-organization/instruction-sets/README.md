**English** · [Português](README.pt-BR.md)

# Instruction sets and the levels of a computer

Two concept notes with code in them, and the program that checks that code: [RISC and CISC](../notes/risc-and-cisc.md)
compares ways of making an instruction set, and [a computer in levels](../notes/multilevel-machine.md) follows one line of C
down to the gates. Both quote MIPS, RISC-V, VHDL, C and Python that live in this repository. One routine, the largest
element of an array, is written in RV32I and in MIPS, so that the two sets can be read side by side with the words that the
assemblers make.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | RISC-V assembly (RV32I), RARS 1.6, Perl; MIPS assembly and MARS 4.5 for [the other version](mips/README.md) |
| Runs in | `riscv`; the MIPS version in `mips` |

## What it asks

How much should one instruction do, and how should it be written in bits? And what is between a program and a circuit?

- A note on RISC and CISC, with the instruction formats, the addressing modes, the load-store design and the cost of
  decoding, each one shown in MIPS and in RISC-V.
- A note on the levels of a computer, from the digital logic to a high-level language, which says where each project of the
  repository lives.
- Both in English and in Portuguese, with every piece of code taken from a file of the repository, and with the assembly
  accepted by the simulators.

## Contents

| File | What it holds |
|---|---|
| [largest.s](largest.s) | the largest of eight naps, in RV32I |
| [mips/largest.s](mips/largest.s) | the same in MIPS, in [a work of its own](mips/README.md) |
| [check_notes.pl](check_notes.pl) | the check of the two notes, which runs in both images |

The processor with an accumulator has the same routine in a third set of instructions:
[largest.asm](../accumulator-cpu/programs/largest.asm).

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/instruction-sets test        # check the notes, with the RISC-V code in RARS
./run computer-organization/instruction-sets/mips test   # check the notes, with the MIPS code in MARS
./run computer-organization/instruction-sets run         # run the RISC-V routine: it prints 240
./run computer-organization/instruction-sets/mips run    # run the MIPS one
./run computer-organization/instruction-sets shell       # open a shell in the riscv image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

RARS is a Java program: install a Java runtime and download `rars1_6.jar` from the
[releases of RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Then, in this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar rars1_6.jar nc ic largest.s` |
| macOS | a Java runtime | the Linux command |
| Windows | a Java runtime | the Linux command, in PowerShell or in the command prompt |

`ic` also prints how many instructions ran. The check needs Perl, and commands named `rars`, `rars-trace` and `mars`, which
the images have; natively, run the check in the container. The commands were checked inside the container, and not natively
on any system.

### Example

In the shell of the image, RARS lists the routine with its words:

```text
$ rars a dump .text SegmentWindow /tmp/largest.txt largest.s
$ tail -n 11 /tmp/largest.txt
0x0040002c  0x00052283  lw x5,0(x10)                 27           lw      t0, 0(a0)               # t0 = the largest so far
0x00400030  0x00259313  slli x6,x11,2                28           slli    t1, a1, 2
0x00400034  0x00650333  add x6,x10,x6                29           add     t1, a0, t1              # t1 = the address after the last element
...
0x00400054  0x00008067  jalr x0,x1,0                 39           jalr    zero, 0(ra)
```

## Concepts

- **RISC and CISC.** A reduced instruction set keeps the work of each instruction small and its forms few, and a complex one
  lets an instruction do several things. The time of a program is the number of instructions, times the cycles of each one,
  times the length of a cycle, and each design bets on a different factor.
- **Load-store.** In MIPS and in RISC-V only loads and stores touch the memory. A processor with an accumulator adds straight
  from the memory, because it has one register to work with.
- **Levels.** A high-level language, assembly, the operating system, the instruction set, the microarchitecture and the
  digital logic: each level is a machine made with the one below it, by translation or by interpretation.

The full explanations are in [RISC and CISC](../notes/risc-and-cisc.md) and in
[a computer in levels](../notes/multilevel-machine.md).

## Tests

`check_notes.pl` reads the four files of the notes. Comments that GitHub does not draw say where the code below them is
from:

| Comment | What is checked |
|---|---|
| `<!-- from: FILE -->` | the lines of the block are in the file, in the same order; a line `...` stands for lines that are not shown |
| `<!-- words: FILE -->` | each instruction of the table is in the file, and the assembler makes of it the word next to it |
| `<!-- routine: FILE -->` | the same, and the table has the whole routine, in order and up to the end of the file |

A block of code without a comment fails, and so does a Portuguese note that does not quote as much as the English one. Then
the check assembles every file that the notes quote in its own set, and runs `largest.s`: RARS runs 52 instructions and
MARS 60, and both print 240. The `riscv` image checks the RISC-V words and the `mips` image the MIPS ones, so a change to the
notes needs both:

```sh
./run computer-organization/instruction-sets test
./run computer-organization/instruction-sets/mips test
```

A failure gives the line of the comment and what is different, for example
`line 198: not in computer-organization/instruction-sets/largest.s: lw t0, 0(a0) = 0x00052284`.

## Limitations

- The check is about the code, and not about the sentences: the numbers that the text takes from it, such as the limits of
  the constants and the worked example, were worked out by hand.
- Instructions inside a paragraph, and in the table of the addressing modes, are not checked.
- The VHDL, C and Python blocks are only compared with their files. The works that hold them build and test them.
- What the notes say about x86 comes from two pages of documentation and is not run here: the repository has no x86 code.
- The routine is one example. It says nothing about the size or the speed of programs in general.

## Beyond the assignment

- The same routine in both sets, side by side with the encodings and with the number of instructions that each one runs:
  [the same routine in both sets](../notes/risc-and-cisc.md#the-same-routine-in-both-sets).
- One line of C followed through the six levels, down to the carries of a four-bit adder:
  [one line, from the top to the bottom](../notes/multilevel-machine.md#one-line-from-the-top-to-the-bottom).

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software interface.
  2nd ed. Morgan Kaufmann/Elsevier, 2021.
- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall, 2007.

See the [computer organization references](../../docs/references/computer-organization.md).
