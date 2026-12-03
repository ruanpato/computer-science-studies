**English** · [Português](README.pt-BR.md)

# The largest element in MIPS

The MIPS version of the routine of [instruction sets](../README.md): the largest element of an array, written step by step
like the RISC-V one. Its tests check the MIPS code that the notes [RISC and CISC](../../notes/risc-and-cisc.md) and
[a computer in levels](../../notes/multilevel-machine.md) quote.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | MIPS assembly, MARS 4.5, Perl |
| Runs in | `mips` |

## What it asks

- `largest`, which takes the address of an array and its number of elements, and gives back the largest, with the steps of
  [the RISC-V version](../largest.s).
- MIPS code in the two notes that is in a file of the repository and that MARS assembles.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/instruction-sets/mips test     # check the notes, with the MIPS code in MARS
./run computer-organization/instruction-sets/mips run      # run the routine: it prints 240
./run computer-organization/instruction-sets/mips shell    # open a shell in the mips image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

MARS is a Java program: install Java 8 or newer and download `Mars4_5.jar`, as in the [MIPS work](../../mips/README.md).
Then, in this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar Mars4_5.jar nc ic largest.s` |
| macOS | a Java runtime | the Linux command |
| Windows | a Java runtime | the Linux command, in PowerShell or in the command prompt |

The commands were checked inside the container, and not natively on any system.

### Example

In the shell of the image; the second number is how many instructions ran:

```text
$ mars ic largest.s
240

60
```

## Concepts

- **The same steps, one more instruction.** The MIPS branches used here compare two registers only for equality, so "this one
  is not larger" is a `slt` and a `beq`, where RISC-V has `bge`. The loop goes round seven times, and runs seven instructions
  more.
- **The result has its own register.** MIPS gives it back in `$v0`, and RISC-V in `a0`, where the first argument came.

The full explanation is in [RISC and CISC](../../notes/risc-and-cisc.md), and the convention is in
[MIPS assembly and the calling convention](../../notes/mips-calling-convention.md).

## Tests

`check_notes.pl`, in the folder above, with MARS: the [README of that folder](../README.md#tests) says what it checks.

```sh
./run computer-organization/instruction-sets/mips test
```

## Limitations

- `largest` wants at least one element, and does not check it.
- MARS runs the program without the delay slot of the branches, as it does when it starts; with that option on, the program
  would need an instruction after each branch.

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- SANDERSON, Pete; VOLLMAR, Kenneth. MARS 4.5, August 2014.

See the [computer organization references](../../../docs/references/computer-organization.md).
