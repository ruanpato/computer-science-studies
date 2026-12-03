**English** · [Português](multicycle-processor.pt-BR.md)

# A processor in several cycles

A processor is a circuit that reads its own orders from a memory. It has two parts: a datapath, with registers and
the arithmetic between them, and a control unit, a state machine that says what the datapath does in each clock
cycle. This note builds one with a single working register, the accumulator, and follows its instructions cycle by
cycle.

**Before reading:** [combinational circuits](combinational-circuits.md) and
[sequential circuits and state machines](sequential-circuits.md).
**In this repository:** the [accumulator CPU](../accumulator-cpu/README.md), in VHDL; the registers and the adder it
is made of, in [sequential circuits](../sequential-circuits/README.md). Processors with many registers, seen from
their programs, are in [MIPS assembly](mips-calling-convention.md) and
[RISC-V](riscv-memory-and-recursion.md), and [RISC and CISC](risc-and-cisc.md) compares them with this one.

## Where the operands are

An addition has two operands and a result, so three places. Sets of instructions differ in how many of them an
instruction names:

| Kind | `total = total + number` | Places named by an addition |
|---|---|---|
| registers (MIPS, RISC-V) | `lw t0, total`, `lw t1, number`, `add t0, t0, t1`, `sw t0, total` | three registers |
| accumulator | `LOAD total`, `ADD number`, `STORE total` | one address: the accumulator W is the other operand and the result |

With an accumulator, the instruction is short and the processor is small. Values that a program needs again soon go
to memory and come back, since there is one place to keep them. In the program that adds the numbers from 1 to 100,
loads and stores take about half of the cycles.

### The instruction as a word

The instructions of this machine have 16 bits: an opcode (4), a mode (2) and an operand (10). The mode says how to
get from the operand to the value:

- **immediate**: the operand is the value. It has ten bits, and its sign fills the other six, so the values go from
  $-512$ to $511$;
- **direct**: the operand is the address of the value;
- **indirect**: the operand is the address of a word that has the address of the value. That word is a pointer: adding 1
  to it goes to the next element of a list.

### Worked example

`ADD number`, with `number` at address 15, in the direct mode:

| Field | Meaning | Bits |
|---|---|---|
| opcode | `ADD` is 3 | `0011` |
| mode | direct | `01` |
| operand | 15 | `0000001111` |

Together, `0011 0100 0000 1111`, or `340F`. That is the word the listing of the assembler shows.

## The datapath

The registers are the ones that an instruction needs between two clock edges:

| Register | What it holds |
|---|---|
| PC | the address of the next instruction |
| IR | the instruction that is running |
| MAR | the address of its operand |
| MDR | the word that came from that address |
| W | the accumulator |

Between them there are only gates: the ALU, which combines W and the operand, and an adder for PC. A place that can
take its value from more than one path has a selector, and each register has a load signal. The selectors and the
load signals are the **control signals**. A set of values for them says what one clock cycle does, such as
"MAR ← the operand of IR".

### Why several cycles

An addition with a word of memory uses the memory twice, for the instruction and for the operand, and the memory
has one port. A single cycle for everything would need two memories, and a clock as slow as the slowest instruction.
With a cycle per step, the memory and the ALU are used again and again, the clock fits the longest **step**, and
short instructions end sooner. What it needs is a place to keep the result of each step, which is why IR, MAR and
MDR exist.

## The control unit

The control unit is a [state machine](sequential-circuits.md#finite-state-machines). Every instruction starts in the same two
states:

1. `fetch`: the word at PC goes to IR, and PC goes on to the next address;
2. `decode`: the operand goes to MAR, whether or not the instruction needs it, while the opcode and the mode choose the
   next state.

Then each kind has its own:

| Kind | States after decode |
|---|---|
| arithmetic with an immediate | `execute` |
| arithmetic, direct | `read_operand`, `execute` |
| arithmetic, indirect | `read_pointer`, `read_operand`, `execute` |
| `STORE`, direct | `write_word` |
| `JUMP`, or a condition that holds | `jump` |
| a condition that does not hold | none |

### Worked example

One turn of the loop of `sum` starts at cycle 6 with `LOAD total` and `ADD number`. `total` is at address 16, `number` at
15, and the registers are the ones **after** each cycle:

| Cycle | State | Loaded | PC | IR | MAR | MDR | W |
|---|---|---|---|---|---|---|---|
| 6 | `fetch` | IR ← word 2, PC ← 3 | 3 | `1410` | 15 | 0 | 100 |
| 7 | `decode` | MAR ← 16 | 3 | `1410` | 16 | 0 | 100 |
| 8 | `read_operand` | MDR ← word 16 | 3 | `1410` | 16 | 0 | 100 |
| 9 | `execute` | W ← MDR | 3 | `1410` | 16 | 0 | 0 |
| 10 | `fetch` | IR ← word 3, PC ← 4 | 4 | `340F` | 16 | 0 | 0 |
| 11 | `decode` | MAR ← 15 | 4 | `340F` | 15 | 0 | 0 |
| 12 | `read_operand` | MDR ← word 15 | 4 | `340F` | 15 | 100 | 0 |
| 13 | `execute` | W ← W + MDR | 4 | `340F` | 15 | 100 | 100 |

`./run computer-organization/accumulator-cpu run step sum` prints the same run, with the registers as they are **during**
each cycle.

### Cost

If a program runs $n_i$ instructions of kind $i$ and each takes $c_i$ cycles, with a clock period $T$:

$$
\text{cycles} = \sum_i n_i c_i, \qquad \text{CPI} = \frac{\sum_i n_i c_i}{\sum_i n_i}, \qquad \text{time} = \text{cycles} \cdot T
$$

CPI is the number of cycles per instruction. A turn of the loop of `sum` has `LOAD`, `ADD`, `STORE`, `LOAD`, `SUB #1`, `STORE`,
`JZERO`, which is not taken, and `JUMP`:

$$
4 + 4 + 3 + 4 + 3 + 3 + 2 + 3 = 26 \text{ cycles}, \qquad \text{CPI} = 26 / 8 = 3.25
$$

### In the code

[`control_unit.vhd`](../accumulator-cpu/hardware/control_unit.vhd) starts every state with all the signals at 0, and each state
turns on the ones it needs:

```vhdl
when read_operand =>
    control.memory_read <= '1';
    control.load_mdr <= '1';
    following <= execute;
```

[`datapath.vhd`](../accumulator-cpu/hardware/datapath.vhd) has the other end of each signal, such as
`address <= pc when control.address_from_pc = '1' else mar;`.

## Multiplying and dividing in steps

A circuit that multiplies 16 bits in one cycle is large. The method of pencil and paper needs only an adder and two shifts:
for each 1 in the bits of $b$, add $a$, doubled as many times as the place of that bit.

```math
a \cdot b = \sum_{i} b_i \, (a \cdot 2^i)
```

| Step | $a$ | $b$ | last bit of $b$ | total |
|---|---|---|---|---|
| 1 | 13 | 6 = `110` | 0 | 0 |
| 2 | 26 | 3 = `11` | 1 | 26 |
| 3 | 52 | 1 = `1` | 1 | 78 |

The division also goes bit by bit, from the top of the dividend. Each step brings one bit down to the remainder. If the divisor
fits, it is subtracted and the bit of the quotient is 1. The quotient enters $a$ from the right as the dividend leaves from
the left. For $13 / 4$ in four bits:

| Step | Comes down | Remainder with it | 4 fits | Remainder | $a$ after the step |
|---|---|---|---|---|---|
| | | | | 0 | `1101` |
| 1 | 1 | 1 | no | 1 | `1010` |
| 2 | 1 | 3 | no | 3 | `0100` |
| 3 | 0 | 6 | yes | 2 | `1001` |
| 4 | 1 | 5 | yes | 1 | `0011` |

The quotient is `0011` = 3 and the remainder is 1. With signs, the steps use the absolute values, and the signs come at the
end: the quotient is negative when the signs differ, and the remainder takes the sign of the dividend, so that
$x = q \cdot y + r$ still holds. $-7 / 2$ gives $-3$, with remainder $-1$.

The control unit waits for the steps in one state, `iterate`. When the unit says it is done, W loads in that same cycle,
which is an output that depends on an input: a Mealy output.

## Routines without a stack

`CALL` has to keep the address to go back to. This machine writes it in the first word of the routine and goes on at the
second. The routine ends with `JUMP (routine)`, an indirect jump through that word.

A routine that calls another one is fine, since each has its own word. One that calls itself is not: the second call writes
over the first return address. A stack solves it by giving a new place to every call, as in the
[calling convention of RISC-V](riscv-memory-and-recursion.md).

## Devices as addresses

A processor needs no instruction for a keyboard or a screen. If a circuit watches the address, it can answer a load, or
take a store, in the place of the memory: that is **memory-mapped input and output**. Here the last 16 addresses belong to
devices, and the circuit compares the top six bits with ones:

```vhdl
device <= '1' when address(address'high downto 4) = device_page else '0';
```

Reading such an address may change something. Each load from the console takes a character, so two loads of the same address
give different values. That is why the control unit has a `memory_read` signal that is 1 only when the word will be used.

## Common mistakes

- **Reading a register in the cycle that loads it.** It still has the old value; the new one is there in the next cycle. In
  `fetch`, the address is the old PC, although PC is being added to.
- **Forgetting that PC has already moved.** When `CALL` runs, PC points at the next instruction, which is exactly the address to
  return to.
- **Extending a number with zeros.** `#-3` is `1111111101` in ten bits. With zeros on the left it becomes 1021.
- **Taking data for instructions.** They are in the same memory, and nothing marks them. A program that runs past its end
  executes its variables; here a word with zero is `HALT`, which stops most of those accidents.

## Check yourself

1. How many cycles does `LOAD (pointer)` take, and which register changes in each one?
2. Encode `SUB #1` and `JUMP (add_ten)`, with `add_ten` at address 70. Check with the command `list`.
3. Follow $11 / 3$ in four bits, as in the table above.
4. What would change in the control unit if the memory gave the word one clock edge after the address?
5. The squares from 1 to 10 can go to a list with `MUL`, or only with additions. Which of the two programs takes fewer cycles in the
   command `count`, and why?

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005. For the
  datapath and the control of a multi-cycle processor, and for multiplication and division in steps.
- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007. For a multi-cycle
  processor built from its registers, with its description in VHDL.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. For addressing modes, the
  instruction cycle and input and output.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. For the instruction cycle and the
  registers of a processor, in Portuguese.

See the [computer organization references](../../docs/references/computer-organization.md).
