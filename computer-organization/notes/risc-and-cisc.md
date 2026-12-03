**English** · [Português](risc-and-cisc.pt-BR.md)

# RISC and CISC

An instruction set is a contract between programs and processors: which instructions there are, what each does, and
how each is written in bits. There are two old ways of writing that contract. A **CISC** (complex instruction set
computer) gives each instruction much to do. A **RISC** (reduced instruction set computer) keeps the instructions few,
simple and alike, so that each one is quick to decode and to run. This note compares the two on four points, with code
of this repository in MIPS and in RISC-V, which are both RISC, and with the accumulator processor, which is neither but
has instructions that work on memory.

**Before reading:** [MIPS assembly and the calling convention](mips-calling-convention.md) and
[RISC-V: memory access, recursion and the stack](riscv-memory-and-recursion.md).
**In this repository:** the [routine written in both sets](../instruction-sets/README.md), the
[MIPS](../mips/README.md) and [RISC-V](../riscv/README.md) programs, the [accumulator CPU](../accumulator-cpu/README.md)
and the [pipeline simulator](../pipeline-simulator/README.md). Where the instruction set stands among the other layers
of a computer is in [a computer in levels](multilevel-machine.md).

## The two at a glance

The right column says what the pages of Microsoft about x86 say, and nothing more; they call it a CISC processor.

| | MIPS and RV32I | x86, 32 bits |
|---|---|---|
| Registers for integers | 32, and nearly every instruction takes any of them; one is always 0 | eight, some with a use of their own: `ecx` counts, `esi` and `edi` are the source and the destination of string instructions |
| Memory in an addition | never: loads and stores are the only instructions that touch memory | one operand may be in memory, and not both |
| Size of an instruction | 32 bits | it varies |
| How a program decides | a branch looks at registers | a comparison sets flags, and a conditional jump looks at them |
| An instruction that does several things | few: `jal` saves the return address and jumps | `leave` copies `ebp` to `esp` and then pops `ebp`; a string instruction with `rep` repeats `ecx` times |

## Instruction formats

A processor reads an instruction as fields of bits. MIPS and RISC-V have 32 registers, so five bits name a register,
and three registers take fifteen.

### Worked example

The same addition and the same load in the two sets, from the routine at the end of this note:

<!-- words: computer-organization/instruction-sets/mips/largest.s computer-organization/instruction-sets/largest.s -->

| MIPS | Word | RISC-V | Word |
|---|---|---|---|
| `addu $t1, $a0, $t1` | `0x00894821` | `add t1, a0, t1` | `0x00650333` |
| `lw $t2, 0($a0)` | `0x8c8a0000` | `lw t2, 0(a0)` | `0x00052383` |

Cut in fields, with the bit numbers above:

| MIPS | 31-26 | 25-21 | 20-16 | 15-11 | 10-6 | 5-0 |
|---|---|---|---|---|---|---|
| `addu` (R) | `op` 000000 | `rs` 00100 | `rt` 01001 | `rd` **01001** | `shamt` 00000 | `funct` 100001 |
| `lw` (I) | `op` 100011 | `rs` 00100 | `rt` **01010** | immediate, 16 bits: | 0000000000 | 000000 |

| RISC-V | 31-25 | 24-20 | 19-15 | 14-12 | 11-7 | 6-0 |
|---|---|---|---|---|---|---|
| `add` (R) | `funct7` 0000000 | `rs2` 00110 | `rs1` 01010 | `funct3` 000 | `rd` **00110** | opcode 0110011 |
| `lw` (I) | immediate, 12 bits: 0000000 | 00000 | `rs1` 01010 | `funct3` 010 | `rd` **00111** | opcode 0000011 |

The register that receives the result is in bold. In MIPS it is in bits 15-11 for `addu` and in bits 20-16 for `lw`, so
the processor has to choose between two fields after it knows the format. In RISC-V it is always in bits 11-7. The price
is that the constants of stores and branches are cut in two pieces, to leave the registers where they are.

### What does not fit

A fixed size limits the constants. These limits follow from the widths of the fields:

| Constant | MIPS | RV32I |
|---|---|---|
| in an addition, or the offset of a load | 16 bits: $-32768$ to $32767$ | 12 bits: $-2048$ to $2047$ |
| how far a conditional branch reaches | 16 bits of words: about 128 KiB each way | 13 bits of bytes: about 4 KiB each way |
| how far a jump reaches | 26 bits of words: anywhere in the same 256 MiB | 21 bits of bytes: about 1 MiB each way |

A larger constant takes two instructions: one for the upper part and one for the rest. The address of an array is one
of those. A single line of the program becomes `lui` and `ori` in MARS, and `auipc` and `addi` in RARS:

<!-- from: computer-organization/mips/assembly-exercises/for_loop.s -->
```asm
        la      $s0, vector_A                   # s0 holds the address of A[0]
        la      $s1, vector_B                   # s1 holds the address of B[0]
```

An instruction whose size varies has no such limit, since a large constant only makes it longer.

## Addressing modes

An **addressing mode** is a way for an instruction to say where an operand is. RISC sets have few, and only loads,
stores and jumps compute addresses.

| Mode | The operand is | MIPS | RISC-V | Accumulator CPU |
|---|---|---|---|---|
| immediate | in the instruction | `addiu $a0, $a0, 4` | `addi a0, a0, 4` | `SUB #1` |
| register | in a register | `addu $t1, $a0, $t1` | `add t1, a0, t1` | no |
| base and displacement | in memory, at a register plus a constant | `lw $t2, 0($a0)` | `lw t2, 0(a0)` | no |
| direct | in memory, at the address in the instruction | no | no | `ADD number` |
| indirect | in memory, at an address that is in memory too | no | no | `SUB (pointer)` |
| relative to the program counter | the target of a jump, at a distance | `beq $a0, $t1, done` | `beq a0, t1, done`, `jal zero, next` | no |
| almost direct | the target of a jump, 26 bits of its address | `j next` | no | no |

Microsoft gives `BYTE PTR [esi+edx*8+3]` as an example of an x86 operand: a register, plus another times 8, plus a
constant. In RISC-V each of those steps is an instruction. Element $i$ of an array of words is at the base plus $4i$:

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
swap:
        slli    t0, a1, 2
        add     t0, a0, t0              # t0 = the address of element i
...
        lw      t2, 0(t0)
```

Three instructions for one element look like a loss. But a loop that walks an array needs only the first address, and
then one addition per element: the routine at the end of the note does that, and its loads have nothing left to compute.

## Load and store

In a **load-store** design, only loads and stores access memory, and arithmetic works only on registers. `for_loop.s`
does `A[x] = B[x] + x`, so it loads, adds and stores:

<!-- from: computer-organization/mips/assembly-exercises/for_loop.s -->
```asm
        lw      $t2, 0($t3)                     # Reads B[x]
        # Adds
        add     $t2, $t2, $s2                   # computes B[x]+x
...
        sw      $t2, 0($t3)                     # Writes A[x]
```

The accumulator processor is the opposite case. It has one working register, so the other operand of every addition is
in memory:

<!-- from: computer-organization/accumulator-cpu/programs/sum.asm -->
```asm
add_next:       LOAD total
                ADD number
                STORE total
```

Both take three instructions here. The difference comes with the second use of the same value. With 32 registers, `total`
and `number` could stay in registers for the whole loop, and the loop would have no memory access at all. An
instruction that adds from memory saves a load, and pays for the trip again each time.

It also matters for the machine underneath. The five stages of the [pipeline](pipelining.md) put the memory access *after*
the addition, because a load adds first, to find the address. An instruction that reads memory and then adds does not
fit in that order: it needs another stage, or a second pass through the same ones.

## The cost of decoding

### Where is the next instruction?

With a fixed size, the next instruction is at the program counter plus 4, and the fetch stage knows it without looking
at the instruction. A processor that fetches several per cycle knows where each begins at once. When the size varies, the
beginning of the second depends on the length of the first, which has to be found out first.

RISC-V allows both. Its C extension adds instructions of 16 bits, and the two lowest bits of an instruction tell the size:
`11` is for 32 bits, and the other three values for 16. The length is therefore known from two bits, before anything else
is decoded.

### Reading registers before knowing the instruction

Since the register fields never move in RISC-V, a processor can cut them out, and read the registers, while it is still
finding out which instruction it is. The decoder of the [pipeline simulator](../pipeline-simulator/README.md) begins that
way, for any word:

<!-- from: computer-organization/pipeline-simulator/pipesim/isa.py -->
```python
    opcode = word & 0x7F
    rd, rs1, rs2 = word >> 7 & 31, word >> 15 & 31, word >> 20 & 31
    funct3, funct7 = word >> 12 & 7, word >> 25
```

If the instruction has no `rs2`, what was read is thrown away, and nothing was lost. That is how decoding and the reading
of registers fit in the same stage.

### One thing at a time

In selection sort, the end of the routine gives back four registers and the stack, one per instruction:

<!-- from: computer-organization/riscv/lib/array.s -->
```asm
ss_done:
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
```

An instruction that does several of those steps makes the program shorter. Inside, it still takes the steps, and the
control of the processor has to count them. The accumulator processor has such instructions: its
[control unit](multicycle-processor.md) goes round one state many times for a multiplication or a division.

## The same routine in both sets

`largest` returns the largest element of an array. The two versions follow the same steps, and the words are the ones that
MARS and RARS make:

<!-- routine: computer-organization/instruction-sets/mips/largest.s computer-organization/instruction-sets/largest.s -->

| MIPS | Word | RISC-V | Word | What it does |
|---|---|---|---|---|
| `lw $t0, 0($a0)` | `0x8c880000` | `lw t0, 0(a0)` | `0x00052283` | the largest so far is the first one |
| `sll $t1, $a1, 2` | `0x00054880` | `slli t1, a1, 2` | `0x00259313` | the size of the array in bytes |
| `addu $t1, $a0, $t1` | `0x00894821` | `add t1, a0, t1` | `0x00650333` | the address after the last element |
| **next:** `addiu $a0, $a0, 4` | `0x24840004` | **next:** `addi a0, a0, 4` | `0x00450513` | go to the next element |
| `beq $a0, $t1, done` | `0x10890005` | `beq a0, t1, done` | `0x00650a63` | stop after the last one |
| `lw $t2, 0($a0)` | `0x8c8a0000` | `lw t2, 0(a0)` | `0x00052383` | read it |
| `slt $t3, $t0, $t2` | `0x010a582a` | | | is it larger? |
| `beq $t3, $zero, next` | `0x1160fffb` | `bge t0, t2, next` | `0xfe72dae3` | if it is not, go on |
| `addu $t0, $t2, $zero` | `0x01404021` | `addi t0, t2, 0` | `0x00038293` | if it is, keep it |
| `j next` | `0x0810000f` | `jal zero, next` | `0xfedff06f` | go on |
| **done:** `addu $v0, $t0, $zero` | `0x01001021` | **done:** `addi a0, t0, 0` | `0x00028513` | the result |
| `jr $ra` | `0x03e00008` | `jalr zero, 0(ra)` | `0x00008067` | return |

- The branches of MIPS used here test only whether two registers are equal, so "greater or equal" takes `slt` and then
  `beq`. RISC-V compares and branches in one instruction.
- A return is `jr` in MIPS. In RISC-V, `jal` and `jalr` do every jump, call and return: the register they save the return
  address in is `zero` when nobody needs it.
- `beq $a0, $t1, done` holds a 5: five instructions after the next one. `beq a0, t1, done` holds 20, cut in pieces: 20 bytes
  after itself.

For the eight naps of the program, with three new maxima after the first element, the MIPS routine runs

```math
3 + 7 \cdot 5 + 3 \cdot 2 + 2 + 2 = 48
```

instructions, and the RISC-V one, with one instruction less in each of the seven turns, 41. In memory they take 48 and
44 bytes.

### What to compare

The number of instructions alone decides nothing. The time of a program is

```math
\text{time} = \text{instructions} \times \frac{\text{cycles}}{\text{instruction}} \times \frac{\text{seconds}}{\text{cycle}}
```

A CISC tries to lower the first factor, with instructions that do more. A RISC accepts more instructions, to lower
the other two: simple instructions go down a pipeline one per cycle, and a short step allows a short cycle. Which one
wins depends on the processor and on the compiler, and not only on the instruction set.

## Common mistakes

- Reading "reduced" as "few instructions". What is reduced is the work of each one, and how many forms they have.
- Comparing two sets by the size of a program, or by how many instructions it runs, without the cycles of each and the
  length of the cycle.
- Taking a pseudo-instruction for an instruction. `la` and `li` are lines of the assembler, and may be one or two words.
- Thinking that load-store means more memory accesses. It means more instructions for them; with many registers there
  are usually fewer accesses.
- Counting the offset of a MIPS branch in bytes, or from the branch itself.

## Check yourself

1. Which bits of `0x00052383` hold the register that receives the value? And of `0x8c8a0000`? Check with the tables.
2. `bge t0, t2, next` is `0xfe72dae3`, and its offset is $-12$ bytes. Why is the offset of the MIPS branch to the same place
   `0xfffb`, which is $-5$?
3. How many instructions does each routine run for an array with one element? And for the same eight naps in ascending order?
4. Change `mips/largest.s` so that it returns the smallest. Which instructions change, and which would change in RISC-V?

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. The
  MIPS instructions, their formats and addressing modes, and the equation of the time of a program.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software
  interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021. The same for RISC-V.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. The chapters on
  instruction sets, addressing modes and reduced instruction set computers.
- PATTERSON, David A.; DITZEL, David R. The case for the reduced instruction set computer. ACM SIGARCH Computer
  Architecture News, v. 8, n. 6, p. 25-33, 1980. DOI 10.1145/641914.641917. The argument for few and simple instructions.
- PATTERSON, David A.; SEQUIN, Carlo H. RISC I. In: 25 years of the international symposia on computer architecture
  (selected papers). New York: ACM, 1998. p. 216-230. DOI 10.1145/285930.285981. A processor made that way.
- RISC-V International. The RISC-V Instruction Set Manual: unprivileged ISA. The chapters on RV32I and the introduction:
  why the register fields stay in place, and how the length of an instruction is encoded.
- MICROSOFT. x86 architecture; x86 instructions. Windows driver documentation. Everything this note says about x86.

See the [computer organization references](../../docs/references/computer-organization.md).
