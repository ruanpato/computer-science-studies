**English** · [Português](mips-calling-convention.pt-BR.md)

# MIPS assembly and the calling convention

MIPS is a RISC instruction set: every instruction is one 32-bit word, arithmetic works only on registers,
and memory is reached only by loads and stores. Its rules for calling a routine are a convention, not
something the hardware enforces: which registers carry the arguments and the results, which ones a
routine must give back unchanged, and how the stack is used. Programs written by different people can call
each other only when both follow it.

**Before reading:** binary and hexadecimal numbers, and what a function call and a stack are in C.
**In this repository:** [MIPS assembly](../mips/README.md), the exercises and the minesweeper game, which
run in the MARS simulator. [RISC and CISC](risc-and-cisc.md) puts the instructions of MIPS and of RISC-V side by side.

## Instruction formats

All instructions are 32 bits wide and come in three formats. The first 6 bits, `op`, say which format
and, mostly, which instruction it is.

| Format | Fields, in bits | Used by |
|---|---|---|
| R | `op` 6, `rs` 5, `rt` 5, `rd` 5, `shamt` 5, `funct` 6 | operations on registers: `op` is 0 and `funct` chooses the operation |
| I | `op` 6, `rs` 5, `rt` 5, `imm` 16 | an immediate operand, loads and stores, and conditional branches |
| J | `op` 6, `addr` 26 | the jumps `j` and `jal` |

A register field has 5 bits because there are 32 registers. In an R instruction the result goes to `rd`;
in an I instruction it goes to `rt`, and `imm` is a 16-bit constant that is extended to 32 bits with its
sign (or with zeros for the logical `andi` and `ori`).

### Worked example

`add $s1, $s2, $s3` puts $s2 + $s3 into $s1. The registers are numbered $s1 = 17, $s2 = 18 and
$s3 = 19, and `add` is an R instruction with `funct` 32:

| `op` | `rs` ($s2) | `rt` ($s3) | `rd` ($s1) | `shamt` | `funct` |
|---|---|---|---|---|---|
| 000000 | 10010 | 10011 | 10001 | 00000 | 100000 |

Read in groups of four bits, `0000 0010 0101 0011 1000 1000 0010 0000` is `0x02538820`, the word that
MARS writes for that line.

A branch counts in instructions from the one after it: `beq $s1, $s2, skip` with `skip` three
instructions further down has `imm` = 2, since the processor adds $4 \cdot \text{imm}$ to the address of
the next instruction. A jump keeps the 26 bits of the target address after dropping its last two bits,
which are always 0, since instructions are aligned on words.

### The instructions of this repository

These are the instructions the programs use, with the codes that
[`tests/encodings.s`](../mips/tests/encodings.s) checks against MARS every time the tests run. The
examples use $s1 = 17, $s2 = 18 and $s3 = 19.

| Kind | Instruction | Format | `op` | `funct` | Meaning | Machine code |
|---|---|---|---|---|---|---|
| Arithmetic | `add $s1, $s2, $s3` | R | 0 | 32 | $s1 = $s2 + $s3, an exception on overflow | `0x02538820` |
| | `sub $s1, $s2, $s3` | R | 0 | 34 | $s1 = $s2 − $s3, an exception on overflow | `0x02538822` |
| | `addi $s1, $s2, 10` | I | 8 | | $s1 = $s2 + 10, an exception on overflow | `0x2251000a` |
| | `addu $s1, $s2, $s3` | R | 0 | 33 | $s1 = $s2 + $s3, without the overflow check | `0x02538821` |
| | `addiu $s1, $s2, 10` | I | 9 | | $s1 = $s2 + 10, without the overflow check | `0x2651000a` |
| | `mult $s2, $s3` | R | 0 | 24 | Hi, Lo = the 64-bit product $s2 × $s3 | `0x02530018` |
| | `div $s2, $s3` | R | 0 | 26 | Lo = $s2 / $s3, Hi = $s2 mod $s3 | `0x0253001a` |
| | `mfhi $s1` | R | 0 | 16 | $s1 = Hi | `0x00008810` |
| | `mflo $s1` | R | 0 | 18 | $s1 = Lo | `0x00008812` |
| Logic | `and $s1, $s2, $s3` | R | 0 | 36 | bitwise AND | `0x02538824` |
| | `or $s1, $s2, $s3` | R | 0 | 37 | bitwise OR | `0x02538825` |
| | `andi $s1, $s2, 10` | I | 12 | | bitwise AND with a constant | `0x3251000a` |
| | `ori $s1, $s2, 10` | I | 13 | | bitwise OR with a constant | `0x3651000a` |
| | `sll $s1, $s2, 2` | R | 0 | 0 | $s1 = $s2 shifted left by `shamt` = 2 bits, that is, × 4 | `0x00128880` |
| | `srl $s1, $s2, 2` | R | 0 | 2 | $s1 = $s2 shifted right by 2 bits, with zeros | `0x00128882` |
| Memory | `lw $s1, 100($s2)` | I | 35 | | $s1 = the word at address $s2 + 100 | `0x8e510064` |
| | `sw $s1, 100($s2)` | I | 43 | | the word at address $s2 + 100 = $s1 | `0xae510064` |
| | `lui $s1, 100` | I | 15 | | $s1 = 100 × 2¹⁶ | `0x3c110064` |
| Comparison | `slt $s1, $s2, $s3` | R | 0 | 42 | $s1 = 1 if $s2 < $s3, otherwise 0 | `0x0253882a` |
| | `slti $s1, $s2, 10` | I | 10 | | $s1 = 1 if $s2 < 10, otherwise 0 | `0x2a51000a` |
| Branch | `beq $s1, $s2, skip` | I | 4 | | go to `skip` if $s1 = $s2 | `0x12320002` |
| | `bne $s1, $s2, skip` | I | 5 | | go to `skip` if $s1 ≠ $s2 | `0x16320001` |
| Jump | `j start` | J | 2 | | go to `start` | `0x08100000` |
| | `jal start` | J | 3 | | $ra = the address of the next instruction, then go to `start` | `0x0c100000` |
| | `jr $ra` | R | 0 | 8 | go to the address in $ra | `0x03e00008` |
| System | `syscall` | R | 0 | 12 | ask the simulator for the service whose number is in $v0 | `0x0000000c` |

Some lines of the programs are pseudo-instructions, which MARS turns into one or more of the above:
`li $v0, 4` loads a constant and `la $a0, msg` an address, with `lui` and `ori` or `addiu`; `move` copies
a register; `sge`, in the game, sets a register to 1 when one value is greater than or equal to another.

## Registers

| Name | Number | Use | Kept across a call |
|---|---|---|---|
| $zero | 0 | always 0 | it never changes |
| $at | 1 | reserved for the assembler, which uses it in pseudo-instructions | no |
| $v0, $v1 | 2, 3 | results of a routine; $v0 also holds the number of a `syscall` | no |
| $a0 to $a3 | 4 to 7 | the first four arguments | no |
| $t0 to $t7 | 8 to 15 | temporaries | no |
| $s0 to $s7 | 16 to 23 | saved: a routine that changes one must give it back | yes |
| $t8, $t9 | 24, 25 | more temporaries | no |
| $k0, $k1 | 26, 27 | reserved for the operating system | no |
| $gp | 28 | global pointer, into the static data | yes |
| $sp | 29 | stack pointer, the top of the stack | yes |
| $fp | 30 | frame pointer | yes |
| $ra | 31 | return address, written by `jal` | see below |

"Kept across a call" is a promise of the routine that is called, the callee, to the one that calls it, the
caller. After a call, the caller can count on $s0 to $s7, $sp and $fp holding what they held before; any
$t, $a or $v register may have changed, so a caller that still needs one saves it first. $ra is overwritten
by the `jal` of the call itself, so a routine that calls another must save its own $ra first.

## Calling a routine

`jal label` writes into $ra the address of the instruction after it and jumps to `label`; the routine
returns with `jr $ra`. A routine that calls no other, a **leaf**, can leave $ra alone. Any other has to
keep its own $ra somewhere before its first `jal`, and that place is the stack.

### How it works

The stack lives at the top of memory and grows towards lower addresses; $sp points at the word on top.
In MARS, $sp starts at `0x7fffeffc`. A routine that needs to save registers makes room by subtracting
from $sp, saves them, and does the opposite before it returns:

```text
routine:
    addi $sp, $sp, -8      # room for two words
    sw   $ra, 4($sp)       # save the return address
    sw   $s0, 0($sp)       # save a saved register that the routine will change
    ...                    # the body, which can call others with jal
    lw   $s0, 0($sp)       # give $s0 back
    lw   $ra, 4($sp)
    addi $sp, $sp, 8       # free the room
    jr   $ra
```

The words between the old and the new $sp are the **frame** of the routine. Every routine leaves $sp as
it found it, so frames nest the way the calls do.

### System calls

`syscall` hands control to MARS, which reads the number of the service in $v0 and its arguments in $a0
to $a3. The programs here use these, as listed by the help of MARS 4.5:

| $v0 | Service | Arguments and result |
|---|---|---|
| 1 | print an integer | $a0 = the integer |
| 4 | print a string | $a0 = the address of a string that ends with a zero byte |
| 5 | read an integer | the integer comes back in $v0 |
| 8 | read a string | $a0 = the address of a buffer, $a1 = the most characters to read |
| 10 | end the program | |
| 11 | print a character | $a0 = the character |
| 12 | read a character | the character comes back in $v0 |
| 31 | play a MIDI note | $a0 = pitch, $a1 = duration in ms, $a2 = instrument, $a3 = volume |

### Worked example

[`for_loop.s`](../mips/assembly-exercises/for_loop.s) translates `A[x] = B[x] + x` for `x` from 0 to 9.
The address of `B[x]` is the address of `B` plus $4x$, since each element is a word of 4 bytes:

```text
loop_test:
    slti $t0, $s2, 10      # $t0 = 1 while x < 10
    beq  $t0, $zero, end
    sll  $t1, $s2, 2       # $t1 = 4x
    add  $t3, $s1, $t1     # $t3 = the address of B[x]
    lw   $t2, 0($t3)       # $t2 = B[x]
    add  $t2, $t2, $s2     # $t2 = B[x] + x
    add  $t3, $s0, $t1     # $t3 = the address of A[x]
    sw   $t2, 0($t3)       # A[x] = $t2
    addi $s2, $s2, 1       # x = x + 1
    j    loop_test
```

With `B = 31, 5, -2, ...`, the first words of `A` are 31, 6 and 0; the test dumps them from
`0x10010000`, the start of the data segment in MARS, as `0x0000001f 0x00000006 0x00000000`.

### In the code

Each routine of [`minesweeper/main.s`](../mips/minesweeper/main.s) has a header with what it reads,
leaves and changes, and how it uses the stack. `option_to_n` is a leaf: it returns with `jr $ra` and
saves nothing. `print_user_matrix` calls three routines, and saves its $ra around each call:

```text
addi    $sp, $sp, 4
sw      $ra, 0($sp)
jal     print_user_matrix_column_indices
lw      $ra, 0($sp)
addi    $sp, $sp, -4
```

The game keeps its state in saved registers for the whole run, such as $s0 = n and $s1 = n × n, and
passes the row and the column to `check_move` in $t0 and $t1. Both work because every routine of the game
was written together, but neither follows the convention, as the next section says.

## Common mistakes

- **Growing the stack upwards.** The game adds 4 to $sp before it stores $ra, so its stack grows towards
  higher addresses, above `0x7fffeffc`. It works because every routine of the game does the same, but it
  writes over the words that a caller following the convention keeps above its $sp.
- **Leaving a word on the stack.** A routine that leaves by a jump without undoing its push changes $sp
  for good. In the game, each invalid move leaves `check_move` through `invalid_option` with the $ra
  pushed by `menu_loop` still there, so $sp moves 4 bytes per invalid move.
- **Passing arguments in temporaries.** A routine that expects its arguments in $t0 and $t1, as
  `check_move` does, cannot be called by code that follows the convention, which puts them in $a0 and
  $a1, and the caller must remember that the call changes those registers.
- **Forgetting the factor of 4.** Addresses count bytes and a word has 4 of them, so element $x$ of a
  word array is at offset $4x$, not $x$. `sll $t1, $s2, 2` computes it with one instruction.
- **Using `add` on addresses or counters that may wrap.** `add` and `addi` raise an exception on signed
  overflow; `addu` and `addiu` do the same sum without it.

## Check yourself

1. Why must a routine that calls another save $ra, and why can a leaf skip it?
2. Encode `sub $t0, $t1, $t2` by hand ($t0 = 8, $t1 = 9, $t2 = 10), then add the line to
   `tests/encodings.s` and run `./run computer-organization/mips test`: the test shows the word that MARS
   writes in its diff.
3. Suppose `print_user_matrix` alone saved its $ra the conventional way, with `addi $sp, $sp, -4` first.
   Follow $sp by hand from `game_menu` through `menu_loop` into `print_user_matrix`: which word saved by
   another routine does its push write over?

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005. For
  the MIPS instructions, their formats, the registers and the calling convention.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Elsevier, 2014. For the MIPS instruction set beside other instruction sets.
- SANDERSON, Pete; VOLLMAR, Kenneth. MARS 4.5, August 2014. Its help, in the menu of the simulator, lists
  the system calls and the pseudo-instructions.

See the [computer organization references](../../docs/references/computer-organization.md).
