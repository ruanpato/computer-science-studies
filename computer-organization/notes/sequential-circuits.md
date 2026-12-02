**English** · [Português](sequential-circuits.pt-BR.md)

# Sequential circuits and state machines

A sequential circuit has memory: its outputs depend on the inputs of now and on what happened before.
Flip-flops hold that memory, a clock says when it may change, and a finite-state machine is the way to
decide what it changes to. Registers, counters and the control unit of a processor are built this way.

**Before reading:** [combinational circuits](combinational-circuits.md).
**In this repository:** [sequential circuits](../sequential-circuits/README.md), the registers and the
state machines in VHDL; [finite automata](../../theory-of-computation/notes/finite-automata.md), the same
machines seen as readers of words.

## The D flip-flop

A D flip-flop stores one bit. It has a data input $d$, a clock and an output $q$. On the **rising edge** of
the clock, the instant at which it goes from 0 to 1, $q$ takes the value of $d$; at every other instant $q$
keeps what it had, whatever $d$ does. Writing $q^+$ for the value after the edge:

$$
q^+ = d
$$

Two more inputs are common:

- `clear` puts $q$ at 0. It is **asynchronous** when it acts at once, without waiting for an edge, and it
  wins over the clock. It gives a circuit a known first state.
- `enable` says whether the edge counts. With `enable = 0` the flip-flop keeps its bit:
  $q^+ = e \cdot d + \overline{e} \cdot q$.

### In the code

[`d_flip_flop.vhd`](../sequential-circuits/registers/d_flip_flop.vhd) is a process that wakes up when the
clock or `clear` change:

```vhdl
if clear = '1' then
    q <= '0' after delay;
elsif rising_edge(clock) then
    if enable = '1' then
        q <= d after delay;
    end if;
end if;
```

No branch says what happens otherwise, and that is the memory: a signal that is not assigned keeps its
value. The order of the tests makes `clear` independent of the clock.

## One clock: the shift register

In a **synchronous** circuit every flip-flop has the same clock, so they all look at their inputs at the
same instant. In a shift register the input of each flip-flop is the output of the one before it:

```mermaid
flowchart LR
    S[serial_in] --> Q3[q3] --> Q2[q2] --> Q1[q1] --> Q0[q0]
```

At the edge, each flip-flop stores the value its neighbour had **before** the edge. If it saw the new one,
a bit would cross the whole register in one clock.

### Worked example

The bits 1, 0, 1, 1 enter one per edge, the leftmost first, in a register that starts at `0000`:

| Edge | `serial_in` | $q_3 q_2 q_1 q_0$ after it |
|---|---|---|
| 1 | 1 | 1000 |
| 2 | 0 | 0100 |
| 3 | 1 | 1010 |
| 4 | 1 | 1101 |

After four edges the register holds the four bits, the oldest at $q_0$: it turned a series of bits into a
parallel word. Reading a word as a number, a shift to the right is a division by two, and a shift to the
left a multiplication by two, which is why a multiplier contains shift registers.

## Many clocks: the ripple counter

A flip-flop whose input is its own complement **toggles**: it changes on every edge it sees. In binary
counting, bit 0 changes at every step and bit $i$ changes exactly when bit $i - 1$ goes from 1 to 0, which
is the carry. So a counter needs no adder: the first flip-flop takes the clock, and each of the others
takes the complement of the one before as its clock, which rises when that bit falls.

```mermaid
flowchart LR
    C[clock] -->|edge| Q0["q0: toggles"]
    Q0 -->|"not q0 rises when q0 falls"| Q1["q1: toggles"]
    Q1 -->|"not q1 rises when q1 falls"| Q2["q2: toggles"]
```

This is an **asynchronous** counter, also called a ripple counter: there is no common clock.

### Worked example

A flip-flop needs some time after its edge to show the new value; call it $t$. From 3 to 4, all three bits
change, one after the other:

| Time after the edge | $q_2 q_1 q_0$ | Count | What happened |
|---|---|---|---|
| 0 | 011 | 3 | the clock rose |
| $t$ | 010 | 2 | $q_0$ fell, so $q_1$ sees an edge |
| $2t$ | 000 | 0 | $q_1$ fell, so $q_2$ sees an edge |
| $3t$ | 100 | 4 | $q_2$ rose |

Between 3 and 4 the counter shows 2 and 0. A circuit that reads the count at the wrong instant gets a
number that was never counted.

### Cost

With $n$ bits the last one settles $n t$ after the edge, so the clock period cannot be shorter than that:

```math
T_{\text{ripple}} \ge n \, t
```

In a synchronous counter all the bits change $t$ after the edge, together, at the price of a combinational
circuit that computes the next count. That is the rule of most designs: one clock for everything, and
gates only between a register and the next.

## Finite-state machines

A finite-state machine has a set of states $S$, a first state $s_0$, inputs $X$, outputs $Y$, a transition
function $\delta: S \times X \to S$ that gives the next state, and an output function. The state is kept in
flip-flops and changes on each clock edge; both functions are combinational. There are two kinds of
output function:

$$
\text{Moore: } y = \lambda(s) \qquad\qquad \text{Mealy: } y = \lambda(s, x)
$$

A **Moore** output looks at the state only. A **Mealy** output looks at the state and at the input.

```mermaid
flowchart LR
    X[input] --> D[next state]
    R[state register] --> D --> R
    R --> O[output]
    X -. Mealy only .-> O
```

### Worked example

A snack cupboard opens to the secret knock 1101: in each beat of the clock there is a knock (1) or a rest
(0). The machine must open whenever the last four beats were 1101, even when two openings share a beat.

The question that gives the states is: how much of the knock could the beats so far be the beginning of?
Nothing, `1`, `11`, `110`, or all of `1101`. For each state and input, the next state is the longest
beginning of 1101 that the beats now end with. After `11`, one more 1 gives `111`, which still ends with
`11`, so the machine stays. After `1101`, a 1 gives `11011`, which ends with `11`.

| State | Heard | next for 0 | next for 1 |
|---|---|---|---|
| `nothing` | | `nothing` | `one_knock` |
| `one_knock` | 1 | `nothing` | `two_knocks` |
| `two_knocks` | 11 | `rest` | `two_knocks` |
| `rest` | 110 | `nothing` | `whole_knock` |
| `whole_knock` | 1101 | `nothing` | `two_knocks` |

As a Moore machine, the output belongs to the state, and only `whole_knock` has output 1. As a Mealy
machine, the output belongs to the transition: the one that leaves `rest` with a 1. Then nothing needs to
remember that the door just opened, and since `one_knock` and `whole_knock` have the same row in the table,
they become one state. The Mealy machine has four states, which fit in two flip-flops; the Moore machine has
five and needs three.

The state diagrams and the waveforms of both are in the
[README of the work](../sequential-circuits/README.md#moore-and-mealy).

### What differs at the outputs

- **When.** The Mealy output is already 1 during the last beat of the knock, before the edge, because the
  input is enough to know it. The Moore output becomes 1 at that edge, when the state changes, and stays for
  a whole clock period.
- **How long.** The Mealy output lasts while the state and the input say so. In the simulation of this
  repository the input changes half a period before the edge, so the output is 1 for half a period.
- **Noise.** If the input goes to 1 and back between two edges, no flip-flop sees it, but a Mealy output
  follows it. A Moore output cannot: between edges its state does not change.
- **Loops.** When the output of one Mealy machine is the input of another and the other way around, there
  can be a path that goes around through gates only, with no flip-flop on it. A Moore output always has the
  state register in between.

A common choice is to keep the Moore form for what leaves the circuit, and to use Mealy where a clock
period counts.

### In VHDL

An enumerated type gives names to the states, and two processes follow the diagram above: one is the state
register and the other the transition function.

```vhdl
type moore_state is (nothing, one_knock, two_knocks, rest, whole_knock);

when two_knocks => next_state <= two_knocks when knock = '1' else rest;

open_door <= '1' when state = whole_knock else '0';   -- Moore: no input here
```

The tool chooses how many flip-flops hold the state and which code each state gets. The `case` has no
branch for other values, since the type has none, and it assigns the next state in every branch. A
combinational process that forgot one would keep the old value there, which is a memory nobody asked for:
a latch.

## Any pattern

The same question, the longest beginning of the pattern that the last bits end with, answers every entry
of the table for any pattern $p$ of $m$ bits. With state $k$ meaning that the first $k$ bits match:

```math
\delta(k, x) = \max \{\, j \le m : p_1 \dots p_j \text{ is the end of } p_1 \dots p_k x \,\}
```

The table has $m + 1$ rows and two columns. It does not depend on the input that comes later, so it can be
computed before the circuit exists: in VHDL, a function that gives a constant runs when the design is
elaborated, and what remains in hardware is the table. The same table makes a text search that reads each
character once, which is the algorithm of Knuth, Morris and Pratt.

A shift register with the last $m$ bits and a comparator find the same pattern with $m$ flip-flops. The
state machine needs $\lceil \log_2 (m + 1) \rceil$, because it remembers only how much matters and not the
bits.

### In the code

[`pattern_progress.vhd`](../sequential-circuits/state-machines/pattern_progress.vhd) has `next_count`, which
is the formula above, and `transition_table`. The two `sequence_detector` entities take the pattern as a
generic. Their testbench builds 62 detectors of each kind, one per pattern of one to five bits, and compares
them with a window of the last bits, which is the shift register above written as a list.

## Common mistakes

- **Using a signal right after assigning it.** Inside a process, `state <= next_state;` takes effect when
  the process stops. The lines below still see the old state.
- **Reading a Mealy output after the edge.** The state has already moved on, and the output with it. A
  testbench looks at it before the edge.
- **Writing the pattern as if matches could not overlap.** Going back to the first state after a match
  misses the second opening of 1101101.
- **Using a decoded signal as a clock.** In the ripple counter the clocks are outputs of flip-flops, which
  change once per edge. The output of a gate may flicker before it settles, and each flicker is an edge. An
  `enable` does the job with a single clock.

## Check yourself

1. In the shift register, why does it matter that the four flip-flops share one clock?
2. Which counts does a 3-bit ripple counter show between 7 and 0, and for how long?
3. Draw the Moore and the Mealy machine for the knock 111. How many states does each have, and where does
   each go after a whole match?
4. Change the `rest` line of
   [`knock_detector_mealy.vhd`](../sequential-circuits/state-machines/knock_detector_mealy.vhd) so that a 1
   goes to `nothing`, and run `./run computer-organization/sequential-circuits test`: for which song does the
   first assertion fail?

## References

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
  For flip-flops, synchronous design and state machines, with their descriptions in VHDL.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. For processes, signal
  assignment and generics.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. For registers and state
  machines in VHDL, in Portuguese.
- MEALY, George H. A method for synthesizing sequential circuits. The Bell System Technical Journal, v. 34,
  n. 5, 1955. The machine whose output depends on the input.
- MOORE, Edward F. Gedanken-experiments on sequential machines. In: Automata Studies. Princeton University
  Press, 1956. The machine whose output depends on the state.
- KNUTH, Donald E.; MORRIS, James H.; PRATT, Vaughan R. Fast pattern matching in strings. SIAM Journal on
  Computing, v. 6, n. 2, 1977. The search that the detector for any pattern uses.

See the [computer organization references](../../docs/references/computer-organization.md).
