**English** · [Português](README.pt-BR.md)

# Sequential circuits and state machines

A 6-bit adder for negative numbers, a shift register, a counter whose flip-flops clock each other, and a
snack cupboard that opens to a secret knock, written twice: as a Moore machine and as a Mealy machine. Each
design is in VHDL with a testbench that checks itself, and a script draws the waveforms in the terminal, where
the difference between the two machines is visible.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | VHDL-2008 (`std_logic`), GHDL; POSIX shell and awk for the drawings |
| Runs in | `vhdl` |

## What it asks

Two exercises on circuits and a pair of state machines:

- an adder of two 6-bit numbers in two's complement, built from a module that adds one bit, used six times;
- two registers made of D flip-flops: a 4-bit shift register whose flip-flops share one clock, and a 3-bit
  asynchronous counter, with clear, whose flip-flops do not;
- one behaviour written as a Moore machine and as a Mealy machine. Here it is a detector of the beats 1101 in
  a stream of knocks (1) and rests (0), where two openings may share beats;
- a testbench for each design, with an assertion on every output.

## Contents

Each file holds one entity or package and is named after it.

### signed-adder

| Entity | Ports | What it does |
|---|---|---|
| `full_adder` | in `x`, `y`, `carry_in`; out `sum`, `carry_out` | adds one bit of each operand and the carry from the right |
| `signed_adder` | generic `width` (6); in `x`, `y`, `carry_in`; out `sum`, `carry_out`, `overflow` | one `full_adder` per bit, each taking the carry of the one before; `overflow` is 1 when the true sum does not fit |

### registers

| Entity | Ports | What it does |
|---|---|---|
| `d_flip_flop` | generic `delay` (0 ns); in `clock`, `clear`, `enable`, `d`; out `q` | stores `d` on the rising edge when `enable` is 1; `clear` is asynchronous |
| `shift_register` | generic `width` (4); in `clock`, `clear`, `enable`, `serial_in`; out `q` | a chain of `d_flip_flop` with one clock: the bit enters at the top and leaves at `q(0)` |
| `ripple_counter` | generics `width` (3), `delay` (0 ns); in `clock`, `clear`; out `count` | each `d_flip_flop` stores its complement, and is clocked by the fall of the one before |

### state-machines

| Entity or package | Ports | What it does |
|---|---|---|
| `knock_states` | | the names of the states of the two machines below |
| `knock_detector_moore`, `knock_detector_mealy` | in `clock`, `clear`, `knock`; out `open_door` | open the cupboard on 1101, written state by state |
| `pattern_progress` | | the transition table of a detector, computed from its pattern |
| `sequence_detector_moore`, `sequence_detector_mealy` | generic `pattern` (1101); in `clock`, `clear`, `input_bit`; out `found` | the same two machines for any pattern of bits |

### The rest

| File | What it is |
|---|---|
| `*_tb.vhd` | the testbench of the design it is named after, next to it |
| [players/](players/) | entities that run one design with the input of the command line, for `show.sh` |
| [show.sh](show.sh), [waveform](waveform) | simulate a player and draw its signals |
| [test.sh](test.sh), [expected/](expected/) | the tests and what `show.sh` must print |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/sequential-circuits test                # analyse, synthesise, run the testbenches
./run computer-organization/sequential-circuits demo                # a scripted session, without input
./run computer-organization/sequential-circuits run knock 110^1101  # your own beats, on both machines
./run computer-organization/sequential-circuits run shift 10110000  # your own bits, in the shift register
./run computer-organization/sequential-circuits run counter         # the counter, with 2 ns per flip-flop
./run computer-organization/sequential-circuits run add 20 -7       # two numbers from -32 to 31
./run computer-organization/sequential-circuits shell               # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the beats, `1` is a knock, `0` a rest and
`^` a knock that stops before the clock edge.

### Natively

In this folder, with GHDL installed:

| System | Requirements | Run |
|---|---|---|
| Linux | `ghdl` from the package manager, awk, and `vcd-table` from `containers/vhdl/` on the `PATH` | `sh test.sh`, `sh show.sh knock 1101` |
| macOS | GHDL from its release page, and the same `vcd-table` | `sh test.sh`, `sh show.sh knock 1101` |
| Windows | WSL, with the Linux requirements | `sh test.sh`, `sh show.sh knock 1101` |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ ./run computer-organization/sequential-circuits run counter

clock  ____/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\
clear  ~~\______________________________________________________________________
q0     x\___/~~~~~~~\_______/~~~~~~~\_______/~~~~~~~\_______/~~~~~~~\_______/~~~
q1     x\____________/~~~~~~~~~~~~~~~\_______________/~~~~~~~~~~~~~~~\__________
q2     x\_____________________________/~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\_________
```

A column is 2 ns: `_` is 0, `~` is 1, `/` and `\` are the edges, and `x` is a flip-flop before its first
clear. `q0` changes one column after the clock, `q1` one column after `q0` falls, and `q2` one after `q1`.

`run knock` and `run shift` draw theirs the same way. The three also write `build/<name>_player.vcd` and
`build/<name>_player.ghw`; the second, opened in GTKWave, also has the states of the machines by name.

## Moore and Mealy

The Moore machine has its output inside the state: only `whole_knock` opens the door.

```mermaid
stateDiagram-v2
    direction LR
    state "nothing / 0" as n
    state "one_knock / 0" as a
    state "two_knocks / 0" as b
    state "rest / 0" as r
    state "whole_knock / 1" as w
    [*] --> n
    n --> n: 0
    n --> a: 1
    a --> n: 0
    a --> b: 1
    b --> b: 1
    b --> r: 0
    r --> n: 0
    r --> w: 1
    w --> n: 0
    w --> b: 1
```

The Mealy machine has its output on the transition, written `input / output`: the one that leaves `rest` with
a knock opens the door. `whole_knock` is not needed, since after the opening the last knock is worth as much
as `one_knock`.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> nothing
    nothing --> nothing: 0 / 0
    nothing --> one_knock: 1 / 0
    one_knock --> nothing: 0 / 0
    one_knock --> two_knocks: 1 / 0
    two_knocks --> two_knocks: 1 / 0
    two_knocks --> rest: 0 / 0
    rest --> nothing: 0 / 0
    rest --> one_knock: 1 / 1
```

The same seven beats, 1101101, on both. They hold two openings, which share the knock of beat 4:

```text
$ ./run computer-organization/sequential-circuits run knock 1101101
beat  knock  Mealy state  opens now  Moore state after the edge  open
   1  1      nothing      no         one_knock                   no
   2  1      one_knock    no         two_knocks                  no
   3  0      two_knocks   no         rest                        no
   4  1      rest         yes        whole_knock                 yes
   5  1      one_knock    no         two_knocks                  no
   6  0      two_knocks   no         rest                        no
   7  1      rest         yes        whole_knock                 yes

clock       ___/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\
clear       ~\_________________________________________
knock       ~~~~~~~~~~~~\_____/~~~~~~~~~~~\_____/~~~~~~
mealy_open  __________________/~~\______________/~~\___
moore_open  _____________________/~~~~~\___________/~~~
```

- **Mealy answers first.** `mealy_open` rises together with the fourth beat, because the state `rest` and the
  input 1 are enough to know. `moore_open` rises at the clock edge, 6 ns later, when the state becomes
  `whole_knock`.
- **Moore lasts a whole period.** `moore_open` stays for the 12 ns between two edges. `mealy_open` ends at the
  edge, when the state leaves `rest`.

And a knock that stops before the edge, in beat 4:

```text
$ ./run computer-organization/sequential-circuits run knock 110^01101
clock       ___/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\
clear       ~\_____________________________________________________
knock       ~~~~~~~~~~~~\_____/~\_________/~~~~~~~~~~~\_____/~~~~~~
mealy_open  __________________/~\___________________________/~~\___
moore_open  ___________________________________________________/~~~
```

- **Mealy follows the input.** The door of the Mealy machine is open for the 4 ns of the shy knock, although no
  edge saw it and the machine goes back to `nothing`. What opens on a level should come from the Moore
  machine; what is read at the next clock edge, inside the same circuit, may come from either.

## Concepts

- **Two's complement.** In six bits the top bit weighs $-32$, so the range is $-32$ to $31$, and one adder
  serves numbers with and without sign. The sum does not fit exactly when the carry into the top bit differs
  from the carry out of it: $\text{overflow} = c_6 \oplus c_5$.
- **Synchronous and asynchronous.** The flip-flops of the shift register look at their inputs at the same edge,
  so each one takes the old value of its neighbour. In the counter the carry goes from clock to clock: with
  $t$ per flip-flop, $n$ bits settle after $n t$, and from 3 to 4 the count passes through 2 and 0.
- **State machines.** The state is how much of the pattern the last beats match. A Moore output is a function
  of the state, $\lambda(s)$, and a Mealy output of the state and the input, $\lambda(s, x)$.
- **Any pattern.** From $k$ matched bits and a new bit $x$, the next state is the longest beginning of the
  pattern that ends $p_1 \dots p_k x$. `pattern_progress` computes that table once, when the design is
  elaborated.

The full explanation is in [sequential circuits and state machines](../notes/sequential-circuits.md), and the
adder is in [combinational circuits](../notes/combinational-circuits.md).

## Tests

`test.sh` analyses every file as VHDL-2008 with each warning as an error, and then:

- **synthesises each design** with `ghdl --synth`, which fails on what has no hardware for it, such as a latch
  left by an incomplete `case`;
- **runs the testbenches**, which stop at the first failed assertion and say the input that caused it:

| Testbench | What it goes through | What it compares with |
|---|---|---|
| `signed_adder_tb` | the 4096 pairs of 6-bit numbers, with and without carry in | integer sums, for `sum`, `carry_out` and `overflow` |
| `d_flip_flop_tb` | edges, `enable` and `clear` in 11 situations | the value each one must leave |
| `shift_register_tb` | the 256 sequences of eight bits, with a disabled edge in the middle | the last four bits sent |
| `ripple_counter_tb` | 20 edges, the step from 3 to 4 seen every 2 ns, a clear from 7 | the count, the passing ones included |
| `knock_detector_tb` | the 1024 sequences of ten beats, a shy knock, a clear in the middle | a window with the last four beats, before and after each edge |
| `sequence_detector_tb` | 600 bits sent to 62 detectors of each kind, one per pattern of one to five bits | a window with the last bits; for 1101, also the machines written state by state |

- **compares what `show.sh` prints** with `expected/`, the refused inputs included, and plays the demo.

```sh
./run computer-organization/sequential-circuits test
```

`sh test.sh --record`, in the shell of the image, writes the expected files again after a change that is meant.

## Limitations

- The only delay is the one of the flip-flops, in the counter. The gates have none, so the simulation does not
  show the carry crossing the adder.
- `clear` ends without waiting for the clock. A real circuit would release it away from an edge, through
  flip-flops of its own, and would do the same with a knock that comes from a button.
- Synthesis stops at a netlist: no design was placed on an FPGA board, and no clock frequency was measured.
- A detector treats an input that is neither 0 nor 1 as 0, so an unknown value does not spread in the
  simulation.
- `waveform` draws one-bit signals only, two nanoseconds per column, and a long sequence makes a long line.

## Beyond the assignment

- Detectors for any pattern, whose transitions are computed from a generic: `sequence_detector_moore` and
  `sequence_detector_mealy`, checked on 62 patterns.
- Waveforms drawn in the terminal, with your own input, and beats that stop between two edges:
  `./run computer-organization/sequential-circuits run knock 110^1101`.
- The passing counts of the asynchronous counter, with a delay per flip-flop, asserted in its testbench:
  `./run computer-organization/sequential-circuits run counter`.
- Synthesis as a test, for every design.
- Widths as generics: `signed_adder`, `shift_register` and `ripple_counter` work with any number of bits. The
  [accumulator CPU](../accumulator-cpu/README.md) is built from them: its registers are made of `d_flip_flop`, its ALU
  adds with a 16-bit `signed_adder`, its random source is a 16-bit `shift_register`, and its control unit is a state
  machine with Moore and Mealy outputs.

## References

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.
- KNUTH, Donald E.; MORRIS, James H.; PRATT, Vaughan R. Fast pattern matching in strings. SIAM Journal on
  Computing, v. 6, n. 2, 1977.

See [computer organization references](../../docs/references/computer-organization.md).
