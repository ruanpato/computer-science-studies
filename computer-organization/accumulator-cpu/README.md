**English** · [Português](README.pt-BR.md)

# Accumulator CPU

A 16-bit computer in VHDL, from the flip-flops up: a processor with one working register, the accumulator,
which takes each instruction through several clock cycles; a memory; and a console. An assembler turns programs
into memory images, GHDL simulates the computer running them, and the terminal shows the registers cycle by
cycle. The largest program is a game, with a raccoon, four snacks and a dog.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | VHDL-2008, GHDL; Perl 5, core modules only, for the assembler, the model and the command line |
| Runs in | `vhdl` |

The tools are in Perl because it is already in the image of GHDL, next to the simulator they call.

## What it asks

Join three exercises in one machine: an instruction set with an accumulator, a circuit split into a datapath and a
control unit, and a processor that runs a program:

- an instruction set where one operand is always the accumulator and the other comes from memory or from the
  instruction, with arithmetic, loads of constants, stores and jumps, enough to evaluate an expression and to
  add up a sequence;
- the datapath: accumulator, program counter, instruction register, ALU and memory interface;
- the control unit, as a state machine with fetch, decode and execute states;
- an assembler that writes memory images;
- sample programs, from arithmetic loops to a game with memory-mapped input and output;
- testbenches for each block and for the whole computer running the programs.

## The instruction set

Words, addresses and instructions: a word has 16 bits, in two's complement, and is the only unit of memory. An
address has 10 bits, so there are 1024 of them. An instruction is one word:

| Bits | 15 to 12 | 11 and 10 | 9 to 0 |
|---|---|---|---|
| Field | opcode | mode | operand |

The mode says what the operand is. In the assembler, its form says the mode:

| Mode | Bits | Written | The value of the instruction |
|---|---|---|---|
| immediate | `00` | `ADD #5` | the operand itself, from -512 to 511 |
| direct | `01` | `ADD total` | the word at that address |
| indirect | `10` | `ADD (pointer)` | the word whose address is in the low 10 bits of the word at that address |

W is the accumulator, $v$ the value above, and $a$ the address where the value is, in the direct and indirect
modes. The last three columns are clock cycles.

| Opcode | Name | What it does | immediate | direct | indirect |
|---|---|---|---|---|---|
| 0 | `HALT` | stops; it has no operand | 2 | | |
| 1 | `LOAD` | $W \leftarrow v$ | 3 | 4 | 5 |
| 2 | `STORE` | word at $a \leftarrow W$ | | 3 | 4 |
| 3 | `ADD` | $W \leftarrow W + v$ | 3 | 4 | 5 |
| 4 | `SUB` | $W \leftarrow W - v$ | 3 | 4 | 5 |
| 5 | `MUL` | $W \leftarrow W \cdot v$, the low 16 bits | 20 | 21 | 22 |
| 6 | `DIV` | $W \leftarrow W / v$, rounded towards zero | 20 | 21 | 22 |
| 7 | `REM` | $W \leftarrow$ the remainder, with the sign of $W$ | 20 | 21 | 22 |
| 8 | `AND` | $W \leftarrow W$ and $v$, bit by bit | 3 | 4 | 5 |
| 9 | `OR` | $W \leftarrow W$ or $v$ | 3 | 4 | 5 |
| A | `XOR` | $W \leftarrow W$ xor $v$ | 3 | 4 | 5 |
| B | `JUMP` | goes on at $a$ | | 3 | 4 |
| C | `JZERO` | goes on at $a$ when $W = 0$ | | 3, or 2 | 4, or 2 |
| D | `JNEG` | goes on at $a$ when $W < 0$ | | 3, or 2 | 4, or 2 |
| E | `CALL` | word at $a \leftarrow$ the address of the next instruction; goes on at $a + 1$ | | 3 | 4 |

A jump that is not taken has 2 cycles. Opcode F, mode `11`, and an immediate operand where an address is needed
are illegal, and stop the computer; so does a division by zero, which leaves W as it was. Arithmetic wraps around
at 16 bits without a word about it.

`CALL` keeps the return address in the first word of the routine, and the routine goes back by jumping through
that word, so there is no stack:

```text
                CALL add_ten
                ...
add_ten:        .word 0             ; the return address goes here
                ADD #10
                JUMP (add_ten)
```

The last 16 addresses are devices and not memory. The assembler knows their names:

| Address | Name | What it is |
|---|---|---|
| 1008 | `CONSOLE_OUT` | a store writes the character of the low 8 bits |
| 1009 | `CONSOLE_IN` | a load takes the next character of the input, or -1 at its end |
| 1010 | `RANDOM` | a load gives a number from 0 to 32767, which changes on every clock cycle |
| others | | read as 0; a store there is lost |

### The assembler

A line has an optional label with a colon, an instruction or a directive, and a comment after a semicolon. A value
is a decimal or `0x` number, a character such as `'a'` or `'\n'`, a name, or a sum of them, such as `map+WIDTH-1`.

| Directive | What it does |
|---|---|
| `.word a, b` | one word per value |
| `.string "text"` | one word per character, and a zero |
| `.space n` | `n` words with zero |
| `.equ NAME value` | gives a name to a value |
| `.include "file.asm"` | reads another file there, once |

## The datapath

```mermaid
flowchart LR
    MEM[("memory and devices")]
    PC["PC, 10 bits"]
    IR["IR, 16 bits"]
    MAR["MAR, 10 bits"]
    MDR["MDR, 16 bits"]
    W["W, 16 bits"]
    ADDER["+0 or +1"]
    ALU["ALU"]
    MD["multiply and divide, 1 bit per cycle"]
    OP{"operand"}
    PC -->|address| MEM
    MAR -->|address| MEM
    MEM -->|word read| IR
    MEM -->|word read| MDR
    MEM -->|pointer| MAR
    IR -->|address| MAR
    PC --> ADDER
    MAR --> ADDER
    ADDER --> PC
    IR -->|"number, sign extended"| OP
    MDR --> OP
    OP --> ALU
    OP --> MD
    W --> ALU
    W --> MD
    ALU --> W
    MD --> W
    W -->|word to write| MEM
    PC -->|"word to write, in a call"| MEM
```

Where two arrows reach the same place, a control signal chooses. Every register has a load signal, and all of them
share one clock.

| Entity | What it does |
|---|---|
| [`word_register`](hardware/word_register.vhd) | a register with a load signal, made of the `d_flip_flop` of the sequential circuits |
| [`alu`](hardware/alu.vhd) | the operations of one cycle; the sums come from the `signed_adder` of the sequential circuits |
| [`multiply_divide`](hardware/multiply_divide.vhd) | `MUL`, `DIV` and `REM`, 16 steps each |
| [`datapath`](hardware/datapath.vhd) | the diagram above |
| [`control_unit`](hardware/control_unit.vhd) | the state machine below |
| [`cpu`](hardware/cpu.vhd) | the datapath and the control unit |
| [`memory`](hardware/memory.vhd) | 1024 words, with the image of a program |
| [`random_source`](hardware/random_source.vhd) | the `shift_register` of the sequential circuits, 16 bits long, fed by its own bits |
| [`computer`](hardware/computer.vhd) | the processor, the memory and the devices |

The package [`cpu_types`](hardware/cpu_types.vhd) has the sizes, the opcodes, the states and the control signals. The
three blocks that come from another work are in [sequential circuits](../sequential-circuits/README.md).

## The control unit

```mermaid
stateDiagram-v2
    [*] --> fetch
    fetch --> decode
    decode --> execute: immediate
    decode --> read_operand: direct
    decode --> read_pointer: indirect
    decode --> write_word: STORE
    decode --> jump: JUMP, or a condition that holds
    decode --> save_return: CALL
    decode --> fetch: the condition does not hold
    decode --> halted: HALT
    decode --> illegal_stop: not an instruction
    read_pointer --> read_operand
    read_pointer --> write_word: STORE
    read_pointer --> jump: jumps
    read_pointer --> save_return: CALL
    read_operand --> execute
    execute --> fetch: one cycle is enough
    execute --> iterate: MUL, DIV, REM
    execute --> divide_stop: division by zero
    iterate --> iterate: not done
    iterate --> fetch: done
    write_word --> fetch
    jump --> fetch
    save_return --> fetch
```

The transitions from `decode` to `write_word`, `jump` and `save_return` are the ones of the direct mode.

| State | What the datapath does at the end of the cycle |
|---|---|
| `fetch` | IR ← word at PC; PC ← PC + 1 |
| `decode` | MAR ← operand of IR |
| `read_pointer` | MAR ← word at MAR |
| `read_operand` | MDR ← word at MAR |
| `execute` | W ← result of the ALU, or the iterative unit starts |
| `iterate` | one step; when it is done, W ← its result |
| `write_word` | word at MAR ← W |
| `jump` | PC ← MAR |
| `save_return` | word at MAR ← PC; PC ← MAR + 1 |
| `halted`, `illegal_stop`, `divide_stop` | nothing, until a clear |

The signals of most states depend on the state alone, as in a Moore machine. In `execute` and `iterate` they also
depend on the instruction and on whether the unit is done, as in a
[Mealy machine](../sequential-circuits/README.md#moore-and-mealy): W loads in the same cycle that sees `done`.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/accumulator-cpu test                # blocks, programs and the comparison with the model
./run computer-organization/accumulator-cpu demo                # a scripted session, without input
./run computer-organization/accumulator-cpu run run pantry      # play the game
./run computer-organization/accumulator-cpu run run sum         # run another program
./run computer-organization/accumulator-cpu run step sum        # the registers, cycle by cycle
./run computer-organization/accumulator-cpu run step sum --animate   # one cycle per Enter
./run computer-organization/accumulator-cpu run count primes    # where the cycles went
./run computer-organization/accumulator-cpu shell               # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `perl tools/acc.pl` and
appends its own arguments, hence the two `run` above. A program is a name from the list below, or the path of an
`.asm` file relative to this folder.

| Command | What it does |
|---|---|
| `programs` | lists the sample programs |
| `run PROGRAM` | runs it on the VHDL computer, with the terminal as its console |
| `step PROGRAM` | one line per clock cycle; `--from`, `--cycles`, `--animate` and `--delay` choose what to show |
| `count PROGRAM` | how often each kind of instruction ran, and in how many cycles |
| `list PROGRAM` | the words the assembler makes, next to the source |
| `emulate PROGRAM` | runs it on the model that the tests use |
| `check PROGRAM` | runs it on both and compares them; `--expect W=5050,total=5050` also checks values |

`--limit N` stops any run after N cycles, and `--no-color` or the `NO_COLOR` variable turn the colours off.

### Natively

In this folder, with GHDL and Perl installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `ghdl` from the package manager, Perl 5 | `sh build.sh`, then `perl tools/acc.pl run pantry` or `sh test.sh` |
| macOS | GHDL from its release page; Perl 5 | the same |
| Windows | WSL, with the Linux requirements | the same |

The commands were checked inside the container, and not natively on any system. `acc.pl` calls GHDL with
`--elab-run`, as the mcode back end of the image needs.

### The programs

| Program | What it shows | Instructions | Cycles | Cycles per instruction |
|---|---|---|---|---|
| [sum](programs/sum.asm) | a loop: the numbers from 1 to 100 | 903 | 3066 | 3.40 |
| [snack_bill](programs/snack_bill.asm) | an expression with constants and words of memory | 197 | 749 | 3.80 |
| [largest](programs/largest.asm) | a list read through a pointer | 554 | 1966 | 3.55 |
| [primes](programs/primes.asm) | the sieve of Eratosthenes up to 120 | 5124 | 19221 | 3.75 |
| [pantry](programs/pantry.asm) | the game, for the 18 moves of a raid that ends well | 31530 | 106839 | 3.39 |

[lib.asm](programs/lib.asm) has the routines they share, which write a text, a number and the end of a line.

### The Pantry Raid

The raccoon `R` collects the four snacks `*` while the dog `D` wanders in the dark, one random step after each
move. `w`, `a`, `s` and `d` move, and `q` gives up; a line may have several moves. The raccoon first waits outside
for as many turns of a loop as the letters of its name add up to. The random source changes on every clock cycle,
so another name is another night, and the same name with the same moves is the same night again.

```text
$ ./run computer-organization/accumulator-cpu run run pantry
THE PANTRY RAID
Name of the raccoon: Mochi

###########
#R..#....*#
#.#.#.##..#
#*#...D#.##
#...##...*#
#.#..*.#..#
###########
Snacks left: 4
w a s d, or q: s

###########
#...#....*#
#R#.#.##..#
#*#..D.#.##
#...##...*#
#.#..*.#..#
###########
Snacks left: 4
w a s d, or q: q

The raccoon leaves on tiptoe. 1 moves.
Halted at address 111 (finish+6) after 6050 instructions in 19607 cycles, with W = 4.
```

### Example: one addition, cycle by cycle

```text
$ ./run computer-organization/accumulator-cpu run step sum --from 6 --cycles 11
  cycle  state          PC    IR   MAR   MDR       W  memory        instruction
      6  fetch           2  240F    15  0000     100     2 -> 1410
      7  decode          3  1410    15  0000     100                LOAD total
      8  read_operand    3  1410    16  0000     100    16 -> 0000
      9  execute         3  1410    16  0000     100
     10  fetch           3  1410    16  0000       0     3 -> 340F
     11  decode          4  340F    16  0000       0                ADD number
     12  read_operand    4  340F    15  0000       0    15 -> 0064
     13  execute         4  340F    15  0064       0
     14  fetch           4  340F    15  0064     100     4 -> 2410
     15  decode          5  2410    15  0064     100                STORE total
     16  write_word      5  2410    16  0064     100    16 <- 0064
```

A line has the registers as they are during the cycle; what the cycle loads appears in the next one. `16 -> 0000` is a
read of address 16, and `16 <- 0064` a write. PC, MAR, W and addresses are in decimal, and IR, MDR and the words of
memory in hexadecimal.

## Concepts

- **Accumulator.** One operand and the result are always W, so an instruction names one address and fits in a word.
  The price is in loads and stores: in `sum`, they take 52 % of the cycles.
- **Datapath and control.** The datapath has the registers and the paths between them, and the control unit decides,
  in each cycle, which registers load and from where. The program is a third level, in memory.
- **Multi-cycle.** Each cycle does one thing that fits in it: one use of the memory, or one of the ALU. Instructions
  take as many cycles as they need, and a run of $n_i$ instructions of each kind takes $\sum_i n_i c_i$ cycles.
- **Multiplying and dividing by steps.** The product adds a doubled $a$ for each 1 in the bits of $b$. The division
  brings down one bit of the dividend at a time and subtracts the divisor where it fits. Both need 16 steps for 16 bits.
- **Memory-mapped devices.** The console has an address, so `LOAD` and `STORE` are enough to read and write it.

The full explanation is in [a processor in several cycles](../notes/multicycle-processor.md).

## Tests

`test.sh` analyses every file with each warning as an error and goes from the smallest block to the programs. It stops
early when a block fails, since a broken processor may run a program for ever.

- **Synthesis.** `ghdl --synth` turns each entity into a netlist, with no latches.
- **Blocks.**

| Testbench | What it goes through | What it compares with |
|---|---|---|
| `word_register_tb` | edges with and without `load`, and `clear` | the word each one must leave |
| `alu_tb` | six operations on 2064 pairs, the ends of the range included | integers modulo $2^{16}$ and the operators of `std_logic` |
| `multiply_divide_tb` | 596 pairs, the ends of the range included | `*`, `/` and `rem` of the VHDL integers, ready after 16 edges |
| `datapath_tb` | the control signals, driven by hand through a load, an addition, a pointer, a call, a jump and a product | every register after each one |
| `control_unit_tb` | the 64 opcodes and modes with the 8 answers of the datapath | the states in order, the signals of each, and the reason for stopping |
| `memory_tb` | the image, and the 1024 words written and read back | what was written |
| `random_source_tb` | the whole period | its first values, and the 65535 steps until it repeats |

- **Programs.** [`tests/cases.txt`](tests/cases.txt) has one run per line: the program, the accumulator and the words it
  must leave behind, and a sentence with what it shows. The console of each run is compared with `tests/expected/`.
- **Comparison with a model.** [`Emulator.pm`](tools/Emulator.pm) runs the same programs one instruction at a time, without
  registers or states. For each case and for 40 random programs, the two must have the same output, registers,
  1024 words, number of instructions, and cycles of each kind of instruction.
- **Command line.** The assembler, its messages, the tables, the refused arguments and the demo.

```sh
./run computer-organization/accumulator-cpu test
```

A difference names the register, the label or the kind of instruction: `position should be 3 and is 4`.
`sh test.sh --record`, in the shell of the image, writes the expected files again, except for a case that leaves wrong
values.

## Limitations

- There are no interrupts. A program asks the console for a character and the simulation waits for a whole line; on
  hardware the device would need a word that says whether there is one.
- A routine keeps its return address in a fixed word, so it cannot call itself, directly or through another one.
- Nothing tells a sum that wrapped around from one that fits, and `JNEG` after a `SUB` compares two numbers correctly only
  when their difference fits in 16 bits.
- Reading the memory takes no clock edge, which suits the small memories of an FPGA made of logic cells. The block
  memories answer one edge later, and the control unit would need one more state in each read.
- `multiply_divide` always takes its 16 steps, even for a product by 1.
- A program is one file with its includes, up to 1008 words, with no linker and no relocation.
- The simulation runs some tens of thousands of cycles per second, so a move of the game takes a fraction of a second.
- The computer was synthesised to a netlist and was not placed on a board.

## Beyond the assignment

- A terminal front end: `step` as a table, and `step --animate` as a screen with the state, the registers, two windows
  of memory and the console, one cycle per Enter or by itself with `--delay`.
- Cycle counts per kind of instruction, measured on the VHDL computer: `count`.
- A model of the computer as a reference, and random programs to compare both.
- Multiplication, division and remainder in an iterative unit, indirect addresses, subroutines, and a stop with its reason
  for what is not an instruction.
- A random source made of a shift register, whose whole period is checked.
- Synthesis notes: the registers add up to 146 flip-flops, 68 in PC, IR, MAR, MDR and W, 58 in the unit that multiplies and
  divides, 16 in the random source and 4 for the state, if the tool numbers the 12 states in binary. The memory is
  16384 bits. No timing was measured. The carry of the ALU ripples through 16 bits, so the [carry lookahead](../digital-systems/README.md)
  of this area would be the first thing to try for a faster clock. On a board, `computer` needs a clock, a
  `clear` from a button, and something like a serial port at the four console ports.

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.

See [computer organization references](../../docs/references/computer-organization.md).
