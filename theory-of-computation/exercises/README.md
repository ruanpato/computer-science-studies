**English** · [Português](README.pt-BR.md)

# Solved exercises on the theory of computation

Twenty-two exercises on regular languages, context-free languages and computability, each one solved step by step. The
exercises were written for this repository, with capybaras, macaws and Café Quântico in them. Every automaton, grammar
and machine of a solution is a file that the tools of this area read, the texts show the commands and what they print,
and the tests check that all of that is still true.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Markdown with LaTeX and Mermaid; Go 1.27 for the tests, with the packages of this area and the standard library |
| Runs in | `go` |

The tests are in Go because the packages that they check the solutions with are.

## What it asks

Solve a small set of exercises, so that each one shows a different idea and somebody who studies alone can follow it.

- three groups, regular languages, context-free languages and computability, from the simple to the interesting;
- the statement of each exercise and then its solution, step by step, with formulas and drawings;
- the automata, grammars and machines of the solutions as files for the tools of the area;
- tests that compare what the solutions say with what those files do;
- an index by topic, and links to the texts that explain the ideas.

## The exercises

Each statement comes before its solution. To try one first, stop at the heading "Solution".

### Regular languages

| Exercise | Topic | The question |
|---|---|---|
| [R1. The gate between the lake and the lawn](regular-languages.md#r1-the-gate-between-the-lake-and-the-lawn) | a DFA, its proof by induction, the smallest number of states | which records can the gate have, when two capybaras fit on the lawn? |
| [R2. The alarm of the macaws](regular-languages.md#r2-the-alarm-of-the-macaws) | from an NFA to the minimal DFA | who says the same thing twice in a row? |
| [R3. Coffees with and without milk](regular-languages.md#r3-coffees-with-and-without-milk) | from an expression to the minimal DFA, and back with equations | which other expression has the same orders? |
| [R4. The secret knock](regular-languages.md#r4-the-secret-knock) | complement and intersection | how does the armadillo at the door check two rules at once? |
| [R5. The numbers of Zorg, read backwards](regular-languages.md#r5-the-numbers-of-zorg-read-backwards) | the reverse of a language, remainders | why is there peace in one queue and not in the other? |
| [R6. The stained ticket](regular-languages.md#r6-the-stained-ticket) | a new closure property | what can a ticket show, when coffee hides one symbol? |
| [R7. A gate without a limit](regular-languages.md#r7-a-gate-without-a-limit) | the pumping lemma, and prefixes to tell apart | why does no finite automaton check this gate? |
| [R8. As many out as in, or not](regular-languages.md#r8-as-many-out-as-in-or-not) | closure properties against the lemma alone | what if the numbers have to be different? |

### Context-free languages

| Exercise | Topic | The question |
|---|---|---|
| [C1. The bill of Café Quântico](context-free-languages.md#c1-the-bill-of-café-quântico) | a grammar, its two proofs, and an automaton with a stack | is the bill right? |
| [C2. Who stayed on the lawn?](context-free-languages.md#c2-who-stayed-on-the-lawn) | ambiguity, and a grammar without it | which capybara is missing? |
| [C3. The song in normal form](context-free-languages.md#c3-the-song-in-normal-form) | Chomsky normal form, stage by stage | why do the stages come in that order? |
| [C4. A coin is missing](context-free-languages.md#c4-a-coin-is-missing) | the CYK table by hand | which part of a wrong bill is right? |
| [C5. The draw](context-free-languages.md#c5-the-draw) | a deterministic automaton with a stack, a grammar with one tree | which matches end level? |
| [C6. The combo](context-free-languages.md#c6-the-combo) | the pumping lemma | why does no grammar know how to multiply? |
| [C7. Three flavours](context-free-languages.md#c7-three-flavours) | closure, complements, and guesses that are needed | why is it easier to see that a party is unfair? |

### Computability

| Exercise | Topic | The question |
|---|---|---|
| [T1. The price of a combo](computability.md#t1-the-price-of-a-combo) | a Turing machine that decides, and its steps | how does a machine with one tape multiply? |
| [T2. The jar of beans](computability.md#t2-the-jar-of-beans) | recognising and deciding, an open question | does the café always close? |
| [T3. Did anybody wake up?](computability.md#t3-did-anybody-wake-up) | a search that takes turns | how does one look for a word without getting stuck? |
| [T4. A scanner that forgives](computability.md#t4-a-scanner-that-forgives) | a decidable question about automata | does the scanner accept every stained ticket? |
| [T5. The machine that may spill](computability.md#t5-the-machine-that-may-spill) | a reduction | will the printer of Robô Zé need a mop? |
| [T6. The night watch](computability.md#t6-the-night-watch) | a decidable question about runs | does the watch ever leave the corridor? |
| [T7. Which questions can a program answer?](computability.md#t7-which-questions-can-a-program-answer) | Rice's theorem, and where it does not apply | which of these six questions are decidable? |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/exercises test                                             # gofmt, go vet and every test
./run theory-of-computation/exercises run fa run regular/lake-gate.fa oi ooo           # a word that is right and one that is not
./run theory-of-computation/exercises run cfg words --max 8 context-free/bill.grammar  # the shortest bills
./run theory-of-computation/exercises run tm play computability/night-watch.tm '(00)'  # the watch, step by step
./run theory-of-computation/exercises shell                                            # a shell in the go image
```

To run a command of a text, put what comes after its `$` after `run`: the first word is the tool, `fa`, `cfg` or `tm`,
and the paths are relative to this folder. On Windows PowerShell, use `.\run.ps1` with the same arguments.

In the texts, a line with `⋮` stands for lines of the output that are not shown.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test .`; the tools with `go run github.com/ruanpato/computer-science-studies/theory-of-computation/automata/cmd/fa`, and in the same way `context-free-grammars/cmd/cfg` and `turing-machines/cmd/tm` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | the Linux commands |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ fa equiv regular/multiples-of-5.fa regular/multiples-of-5-backwards.fa
✘ different: 10011 is accepted by regular/multiples-of-5-backwards.fa only

$ cfg ambiguous context-free/lawn.grammar
✘ ambiguous: ooi has 2 parse trees

one tree
  lawn
  ├── "o"
  └── lawn
      ├── "o"
      ├── lawn ─ ε
      ├── "i"
      └── lawn ─ ε

another
  lawn
  ├── "o"
  ├── lawn
  │   ├── "o"
  │   └── lawn ─ ε
  ├── "i"
  └── lawn ─ ε

$ tm run computability/night-watch.tm '(000)' '|000)'
  (000)  ✔ accepted after 31 steps, with (000) on the tape
  |000)  ↻ never halts: the configuration of step 32 comes back at step 62
```

## Concepts

The exercises practise the ideas and do not explain them from the beginning. Three texts do, with other examples:

- [Finite automata](../notes/finite-automata.md), for the first group: DFAs, NFAs and ε-NFAs, the constructions
  between them, regular expressions, closure properties, and the two ways to show that a language is not regular;
- [Context-free grammars and pushdown automata](../notes/context-free-grammars.md), for the second: derivations and
  trees, ambiguity, Chomsky normal form, the CYK algorithm, stacks and the pumping lemma;
- [Turing machines, decidability and the halting problem](../notes/decidability.md), for the third: what it is to
  recognise and to decide, the halting problem, reductions and Rice's theorem.

Three results are in the solutions where they are needed: Arden's rule for equations between languages, in R3, the
construction that skips a symbol, in R6, and the product of an automaton with a stack and a DFA, in C7.

## Tests

```sh
./run theory-of-computation/exercises test
```

- **The texts** (`texts_test.go`): every command of a text runs again and has to print what the text shows. Every
  drawing is made again from the file named in the comment before it, and every file shown is read again. The two
  languages have to have the same sections, commands, drawings and tables. Every link has to lead to a file and a
  section, and every exercise and every file has to be linked.
- **The languages** (`regular_test.go`, `context_free_test.go` and `computability_test.go`): each automaton, grammar and
  machine is compared, on every word up to a length, with a definition of its language written on its own. Most of the
  definitions count letters.
- **The other claims**, in the same files: numbers of states, steps and trees, the stages of the search of T3, the
  tables that the texts fill by hand, and the constructions of R5, R6, T5 and T7, which are applied again and compared
  with the files.
- **The proofs** are about infinitely many words or machines, and a test only has some of them. For R7, R8 and C6 the
  tests take every cut that the pumping lemma allows, for small numbers.

A test that fails on a text prints the block as it should be. When a change is meant, `go test . -update` writes the
blocks of the texts again, and `git diff` shows what changed.

## Limitations

- No program checks the proofs. The tests are about words up to a length and numbers up to a limit, which the texts
  name; a mistake in an argument that is right in those cases would not be found.
- "Never halts" is checked only where a configuration comes back. Where the tape grows for ever, the tool stops after a
  million steps, and the text has the argument.
- It is a selection, and not a course. Moore and Mealy machines, Greibach's normal form, deterministic parsers,
  complexity and other models of computation are not here.
- The drawings have the moves that the files have. A DFA without all its moves has a dead state that is not drawn.
- The states and symbols have English names in the texts of both languages, since the files are the same.
- The tools print to the terminal, and the work has no interface of its own, so there is no `demo`. `run` gives access
  to `fa`, `cfg` and `tm` for the files of the exercises.

## Beyond the assignment

- **A second way, where it teaches something:** equations and elimination of states in R3, two proofs in R7 and in R8,
  and a lemma and a closure in C7.
- **From the case to the general result:** the states of a lawn for any number of capybaras in R1, all the odd numbers
  in R5, and any regular language in R6.
- **Texts that the tests read:** the output of the commands, the drawings and the links are checked, and not copied by
  hand.
- **Drawings from the files:** `mermaid.go` writes automata, automata with a stack, Turing machines and parse trees as
  Mermaid, which GitHub draws.

## References

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- ARDEN, D. N. Delayed-logic and finite-state machines. 2nd Annual Symposium on Switching Circuit Theory and Logical
  Design (SWCT 1961), 1961. DOI 10.1109/FOCS.1961.13.
- LAGARIAS, J. C. The 3x + 1 Problem and its Generalizations. The American Mathematical Monthly, 92(1), 1985. DOI
  10.1080/00029890.1985.11971528.
- RICE, H. G. Classes of recursively enumerable sets and their decision problems. Transactions of the American
  Mathematical Society, 74(2), 1953. DOI 10.1090/S0002-9947-1953-0053041-6.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
