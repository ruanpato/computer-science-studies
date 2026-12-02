**English** · [Português](README.pt-BR.md)

# Turing machine simulator

A Go package and a command-line tool, `tm`, that run Turing machines written in text files. The tool prints
each configuration of a run, plays it as an animation, counts steps, and recognises some of the runs that
never end. Among the samples there is a universal machine: it reads the code of another machine and does
what that one would do, which is where the proof that no program solves the halting problem begins.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go, like the toolkits for [finite automata](../automata/README.md) and for
[context-free grammars and pushdown automata](../context-free-grammars/README.md). The three go through the
hierarchy of languages: finite automata, automata with a stack, and automata with a tape.

## What it asks

Build a simulator of Turing machines and write some machines for it, and explain what machines cannot do.

- a text format for machines: states, alphabet, transitions, start and halting states;
- a simulator with a tape that has no end and a limit of steps;
- a trace that prints each configuration: the tape, the head and the state;
- three sample machines with their test words: the addition of numbers in unary, the copy of a word, and the
  recognition of $a^n b^n c^n$;
- a text on decidability, recognisability and the halting problem, with the diagonal argument and
  references.

The text is [Turing machines, decidability and the halting problem](../notes/decidability.md).

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/turing-machines test                                       # gofmt, go vet and every test
./run theory-of-computation/turing-machines demo                                       # the scripted tour, without input
./run theory-of-computation/turing-machines run help                                   # the commands of tm
./run theory-of-computation/turing-machines run run --trace examples/anbncn.tm aabbcc  # every configuration of a run
./run theory-of-computation/turing-machines run play examples/copy.tm abb              # the same, animated
./run theory-of-computation/turing-machines run universal examples/unary-addition.tm 11+1
./run theory-of-computation/turing-machines shell                                      # a shell in the go image
```

After `run`, the first word is the command of `tm`; paths are relative to this folder. On Windows
PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/tm demo`, `go build -o build/tm ./cmd/tm` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/tm demo`, `go build -o build\tm.exe ./cmd/tm` |

The commands were checked inside the container, and not natively on any system. `dot -Tsvg`, to draw the
output of `tm dot`, comes from [Graphviz](https://graphviz.org/), which the container does not have.

### Commands

```text
run MACHINE WORD...     the verdict, the steps and what is left on the tape (--trace: every configuration)
play MACHINE WORD       an animation in the terminal (--delay MS between steps, 150 by default)
steps MACHINE... WORD...  the steps of each machine on each word, side by side
info MACHINE            tapes, alphabet, states and rules
dot MACHINE             a drawing for Graphviz
encode MACHINE [WORD]   the code of a machine, and of a word after it, over 0 and 1 (--table: explained)
universal MACHINE WORD  run the universal machine on the code, and compare it with a direct run
diagonal MACHINE...     what each machine says about the code of each, and the machine that disagrees with all
--limit N               the steps after which a run stops without a verdict (1000000, and 200 with --trace)
```

A run ends in one of four ways: accepted, rejected, *never halts*, when a configuration came back, or *no
verdict*, when the limit of steps ran out. `run`, `play` and `universal` exit with status 0 when the word is
accepted and 1 when it is not; a mistake in the command line or in a file exits with status 2. Colours turn
off with `--no-color` or the `NO_COLOR` variable.

### Example

Two flocks of macaws meet on a wire. The machine turns the `+` into a `1`, which makes one macaw too many,
and takes one off the end. The head is in brackets.

```text
$ tm run --trace examples/unary-addition.tm 11+1
   step  state   tape
      0  first    _[1]1 + 1 _
      1  first    _ 1[1]+ 1 _
      2  first    _ 1 1[+]1 _
      3  second   _ 1 1 1[1]_
      4  second   _ 1 1 1 1[_]
      5  shoo     _ 1 1 1[1]_
      6  home     _ 1 1[1]_ _
      7  home     _ 1[1]1 _ _
      8  home     _[1]1 1 _ _
      9  home    [_]1 1 1 _ _
     10  done     _[1]1 1 _ _
  11+1  ✔ accepted after 10 steps, with 111 on the tape

$ tm run examples/anbncn.tm aabbcc aabbc
  aabbcc  ✔ accepted after 23 steps, with XXYYZZ on the tape
  aabbc   ✘ rejected after 13 steps, in state find-c, which has no rule for _

$ tm run examples/pacing.tm ...
  ...  ↻ never halts: the configuration of step 2 comes back at step 4

$ tm run examples/coffee.tm ...
  ...  ? no verdict after 1,000,000 steps: it may halt later, or never
```

`./run theory-of-computation/turing-machines demo` plays a tour of fifteen steps through every command.

## The text format

The format follows the one of the [finite automata toolkit](../automata/README.md):

```text
# add one to a number in unary
alphabet  1            # the symbols of the words
blank     _            # optional: the blank, _ when there is no such line
tapes     1            # optional: how many tapes
states    find done    # optional: the order of the states
start     find
accept    done         # the machine stops in these states and accepts
reject    no           # optional: it stops in these and rejects
find 1 -> find 1 R     # state, symbol read -> state, symbol written, move: L, R or S (stay)
find _ -> done 1 S
```

- A symbol is one character. The star `*` matches any symbol when it is read, and leaves the symbol as it is
  when it is written; `\*` is the star itself and `\#` the hash.
- When several rules match, the first one is taken, so a rule with `*` after the others means "in any other
  case". Two rules for the same state and symbols are an error: the machines are deterministic.
- A state and symbols without a rule stop the machine, and it rejects.
- With `tapes k`, a rule has $k$ symbols read, $k$ written and $k$ moves, in the order of the tapes:
  `listen a _ -> listen a a R R`. The word is on the first tape, and the others begin blank.

| File | What it does |
|---|---|
| [unary-addition.tm](examples/unary-addition.tm) | `111+11` becomes `11111` |
| [copy.tm](examples/copy.tm), [copy-two-tapes.tm](examples/copy-two-tapes.tm) | the parrot of Café Quântico turns an order `abb` into `abb#abb`, with one tape and with two |
| [anbncn.tm](examples/anbncn.tm) | accepts as many `a` as `b` as `c`, in this order: the capybaras cross the lake in threes |
| [coffee.tm](examples/coffee.tm) | accepts the words with a `c`, and walks for ever on the others |
| [pacing.tm](examples/pacing.tm) | goes back to the same configuration every two steps |
| [busy-beaver-4.tm](examples/busy-beaver-4.tm), [busy-beaver-5.tm](examples/busy-beaver-5.tm) | start on an empty tape and stop after 107 and 47,176,870 steps |
| [universal.tm](examples/universal.tm) | runs the code of any machine with one tape |
| [diagonal/](examples/diagonal/) | five small machines that read codes |

## Concepts

### Configurations and verdicts

A configuration is the state, the tapes and the places of the heads, and a run is a sequence of them. A
finite automaton always stops at the end of the word. A Turing machine may never stop, and that is the
reason for the limit of steps.

One kind of endless run can be recognised for sure. The machine is deterministic, so once a configuration
comes back the machine repeats itself for ever. The simulator keeps a copy of one configuration and knows,
at each step, how many cells differ from it: a write changes the count by at most one, so the test costs
constant time. The copy is renewed at the steps 1, 2, 4, 8 and so on, so that at some point it is inside the
cycle and not older than its length.

`coffee.tm` shows why this is not enough. It moves to a new cell at each step, and no configuration ever
comes back. No method covers every case, which is what the undecidability of the halting problem says.

### More tapes

A second tape does not recognise anything new, but it can save steps. `tm steps` on the two machines that
copy a word of $n$ letters:

```text
$ tm steps examples/copy.tm examples/copy-two-tapes.tm ab abab abababab abababababababab
  word              length  copy  copy-two-tapes
  ──────────────────────────────────────────────
  ab                2       21    9
  abab              4       55    15
  abababab          8       171   27
  abababababababab  16      595   51
```

The tests check the exact numbers, $2n^2 + 5n + 3$ and $3n + 3$, on every word of up to 6 letters.

### A machine that runs machines

`tm encode` writes a machine as a word: the states, the symbols and the moves get numbers, and a rule
becomes five of them, in zeros, with a 1 between two.

```text
$ tm encode --table examples/unary-addition.tm 1+1
  states   first=1 done=2 second=4 shoo=5 home=6
  symbols  _=1 1=2 +=3
  moves    L=1 R=2 S=3
  rules
    010010100100
    0100010000100100
    0000101000001010
    000010010000100100
    0000010010000001010
    0000001010010100
    000000100100000010010
  133 symbols, the 111 at the end included
  word   001000100
```

The first rule, `0 1 00 1 0 1 00 1 00`, says: in state 1 (*first*) with symbol 2 (`1`), go to state 1, write
symbol 2 and move right. `examples/universal.tm` reads such a word. It has five tapes: the code, two stacks
with the cells to the left and to the right of the simulated head, the simulated state, and the symbol under
the simulated head.

```mermaid
flowchart LR
    M[machine] -- encode --> C["⟨M, w⟩ over 0 and 1"]
    W[word] -- encode --> C
    C --> U[universal machine]
    U --> E["last state and tapes, in code"]
    M --> D[direct run]
    W --> D
    D --> S["last state and tape"]
    E -. the same .- S
```

```text
$ tm universal examples/unary-addition.tm 11+1
  unary-addition on 11+1 is 145 symbols of 0 and 1, with 7 rules
  directly   ✔ accepted after 10 steps, with 111 on the tape
  universal  ✔ accepted after 2,199 steps, in state done with 111 on its tapes
  the same end; about 219 steps of the universal machine for each step of unary-addition
```

### The diagonal

Since a machine is a word, it can be given its own code. `tm diagonal examples/diagonal/*.tm` prints what
each of five machines says about the code of each, and then a line $D$ that turns the diagonal around. $D$
is different from each machine of the list in one place, whatever the list. If a program could fill the
table for every machine, the question marks included, $D$ would itself be a machine, and it would have to
disagree with itself.

The full explanation is in
[Turing machines, decidability and the halting problem](../notes/decidability.md): the definitions, the
simulation of many tapes by one, the universal machine, the proofs about $A_{TM}$ and the halting problem,
the busy beavers and Rice's theorem.

## Using the package

```go
m, err := turing.Parse(text)
word, err := m.Word("111+11")
r := m.Run(word, turing.DefaultLimit, nil) // or a function that gets each configuration
r.Verdict   // Accepted, Rejected, Loops or Unsettled
r.Steps
r.Output(m) // "11111"

code, encoding, err := turing.Encode(m) // the code of the machine
input := code + encoding.Word(word)     // what universal.tm reads
```

[doc.go](doc.go) has the overview and [example_test.go](example_test.go) an example that runs.

## Tests

```sh
./run theory-of-computation/turing-machines test
```

- **The sample machines** ([turing_test.go](turing_test.go)), on words with known outcomes: every sum up to
  12 + 12, with the tape checked, and words that are not sums; the copy of every word of up to 6 letters,
  with the tape and the exact number of steps; all the words over `a`, `b` and `c` of up to 9 letters, of
  which exactly four are accepted; the busy beavers, with their steps and their ones; and the machines that
  never halt. The same file tests the text format and its errors, the limit of steps, the trace and the
  code.
- **Property tests** ([property_test.go](property_test.go)), on thousands of random machines from fixed
  seeds:
  - the simulator goes through the same configurations as a direct transcription of the definition, with
    one, two and three tapes, and gives the same verdict; when it says that a machine never halts, the two
    configurations it names are equal;
  - the universal machine ends with the same verdict, the same state and the same tape as the encoded
    machine.
- **End to end** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): the scripted tour plays to the end,
  the output of `encode` is an input of `universal.tm`, `play` draws over itself in a terminal, and mistakes
  say what to do.

A failing property test prints the seed and the machine that broke it.

## Limitations

- *No verdict* is all that `tm` says about most endless runs: it recognises only those in which a
  configuration comes back.
- The machines are deterministic. There is no search over the choices of a nondeterministic machine.
- A symbol is one character, and a tape has 255 of them at most. The trace is aligned for characters that
  take one column.
- `encode` takes machines with one tape, and the universal machine has five, so it cannot run its own code.
- The numbers of the code are in unary, so the code grows with the square of the size of a machine, and so
  does the time of the universal machine.
- `diagonal` writes `?` for a run without a verdict and lets $D$ take it as "never accepts". A higher
  `--limit` can change a `?` into an answer.
- `play` draws one frame per step, also on runs of millions of steps; choose a short word, or a `--limit`.

## Beyond the assignment

- **Machines with several tapes,** up to nine, and a comparison of steps with one tape:
  `tm steps examples/copy.tm examples/copy-two-tapes.tm ab abab`.
- **A universal machine written in the same format,** with the encoder that feeds it and a command that
  compares its end with that of a direct run: `tm universal examples/copy.tm ab`.
- **Endless runs recognised** when a configuration comes back: `tm run examples/pacing.tm ...`.
- **The diagonal argument on real codes:** `tm diagonal examples/diagonal/*.tm`.
- **Busy beavers:** `tm run --limit 50000000 examples/busy-beaver-5.tm ''` takes about a second for its
  47,176,870 steps.
- **An animated tape:** `tm play examples/copy.tm abb`.
- **A scripted tour:** `./run theory-of-computation/turing-machines demo`, which stops with an error if a
  step does not show what it says.

## References

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. Proceedings of the
  London Mathematical Society, s2-42(1), 1937. DOI 10.1112/plms/s2-42.1.230.
- RADO, T. On Non-Computable Functions. Bell System Technical Journal, 41(3), 1962. DOI
  10.1002/j.1538-7305.1962.tb00480.x.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
