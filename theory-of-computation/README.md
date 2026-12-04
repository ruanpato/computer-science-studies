**English** · [Português](README.pt-BR.md)

# Theory of computation

Automata, grammars and the languages they describe, written as code that runs: a toolkit that reads finite
automata from text files, runs words through them, converts between the models, minimises, combines and draws
them, and builds them from regular expressions; a page that draws an automaton and animates the reading of a
word; a lexical analyser generator that puts the toolkit to work on the tokens of a programming language; a
toolkit for context-free grammars and pushdown automata; a simulator of Turing machines, with a universal one
among them; a SAT solver with reductions between NP-complete problems; and exercises solved step by step, whose
automata, grammars and machines those tools read.

| Work | What it shows | Runs in |
|---|---|---|
| [automata](automata/README.md) | `fa` and the Go package `automata`: DFAs, NFAs and ε-NFAs, the ε-closure, the subset construction, minimisation by partition refinement, union, concatenation, star, complement, intersection and difference, Thompson's construction from regular expressions, state elimination back to an expression, equivalence with a shortest distinguishing word, and Graphviz drawings. `fa regex --to min '(a\|b)*abb'` prints the four-state DFA | `go` |
| [automata-visualiser](automata-visualiser/README.md) | a page that reads the text format of `automata`, draws the states and the moves as SVG with a layout in layers, and animates a word one symbol at a time, with the set of states where an NFA or an ε-NFA can be; the sample automata in a list, the DFA, the minimal DFA and the transition table of each, automata from regular expressions, the keyboard, and each step told in words. It is three files that open from the disk or from any static host | `node` |
| [lexer-generator](lexer-generator/README.md) | `lexgen` and the Go package `lexgen`: token specifications with definitions, rules and priorities, one minimal DFA for all the rules by tagged Thompson automata, the subset construction and minimisation, character classes, the longest match with line and column for each token and error, warnings for rules that never win, and the lexer written out as a table, as a Go file or as JSON. It is the lexer of Tatu, the language of the compiler track; `lexgen tokens examples/tatu.lex examples/fibonacci.tatu` prints 130 tokens | `go` |
| [context-free-grammars](context-free-grammars/README.md) | `cfg` and the Go package `cfg`: grammars in the format of the compiler's front end, the removal of direct, indirect and hidden left recursion, Chomsky normal form stage by stage, the CYK table with a parse tree, counts of parse trees and the search for ambiguous words, and pushdown automata that accept by final state or by empty stack, with conversions between grammars and automata in both directions. `cfg cyk examples/arithmetic.grammar 'x+x*x'` prints the table and the tree | `go` |
| [turing-machines](turing-machines/README.md) | `tm` and the Go package `turing`: machines with one tape or more in text files, every configuration of a run, an animated tape, a limit of steps and the endless runs in which a configuration comes back, the addition in unary, the copy of a word with one tape and with two, the recognition of aⁿbⁿcⁿ, busy beavers, the code of a machine over 0 and 1, a universal machine that runs it, and the diagonal argument on real codes. `tm universal examples/unary-addition.tm 11+1` runs a machine directly and by the universal one | `go` |
| [sat-and-reductions](sat-and-reductions/README.md) | `sat` and the Go package `sat`: formulas and graphs in the DIMACS formats, a DPLL solver with unit propagation, pure literals and three branching rules, every step of a search, the reductions from SAT to 3-SAT to clique to vertex cover with the functions that turn a solution of one problem into one of the other, graph colouring and sudoku as formulas, and the cost of the search on random formulas and on the pigeonhole principle. `sat chain examples/breakfast.cnf` solves the four problems and brings the last solution back to the first | `go` |
| [exercises](exercises/README.md) | twenty-two exercises on regular languages, context-free languages and computability, each solved step by step: automata and grammars with their proofs, closure properties, both pumping lemmas, the CYK table by hand, machines that decide and that only recognise, reductions, and questions that Rice's theorem answers or does not. The tests run the commands of the texts, draw the diagrams from the files and compare each automaton, grammar and machine with a definition of its language | `go` |

From the root of the repository:

```sh
./run theory-of-computation/automata test                                     # gofmt, go vet and every test
./run theory-of-computation/automata demo                                     # a tour of every command, without input
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq   # run a word through a DFA: accepted
./run theory-of-computation/automata-visualiser test                          # every test of the page, in Chromium too
./run theory-of-computation/automata-visualiser demo                          # a session in the page, without input
./run theory-of-computation/lexer-generator test                              # every test of the generator
./run theory-of-computation/lexer-generator demo                              # a tour of lexgen, without input
./run theory-of-computation/context-free-grammars test                        # every test of the grammar toolkit
./run theory-of-computation/context-free-grammars demo                        # a tour of cfg, without input
./run theory-of-computation/turing-machines test                              # every test of the simulator
./run theory-of-computation/turing-machines demo                              # a tour of tm, without input
./run theory-of-computation/sat-and-reductions test                           # every test of the solver and of the reductions
./run theory-of-computation/sat-and-reductions demo                           # a tour of sat, without input
./run theory-of-computation/exercises test                                    # the solutions against the tools
./run theory-of-computation/exercises run fa run regular/lake-gate.fa oi ooo  # a word of an exercise through its DFA
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Go, except for the page, which is in TypeScript. Go is the language of
the track that goes from these automata through a lexical analyser generator and a compiler to RISC-V; the
`automata` package is built to be imported by the next works of that track.

## Concepts

| Note | What it explains |
|---|---|
| [Finite automata](notes/finite-automata.md) | DFAs, NFAs and ε-NFAs, the ε-closure, the subset construction and its exponential worst case, minimisation by partition refinement, regular expressions and Thompson's construction, closure properties and the product construction, state elimination, equivalence, the pumping lemma and the prefixes that a DFA has to tell apart, and the drawing of an automaton in layers, with a worked example of each on the sample automata |
| [Lexical analysis with finite automata](notes/lexical-analysis.md) | tokens and specifications, one DFA for all the rules with the smallest tag as priority, minimisation that keeps rules apart, the longest match and its scanning loop with its quadratic worst case, character classes, lexical errors, rules that never win, and a table, generated code or a hand-written lexer, with a worked example of each on the sample specifications |
| [Context-free grammars and pushdown automata](notes/context-free-grammars.md) | derivations and parse trees, ambiguity and the Catalan numbers, left recursion and how to remove it, Chomsky normal form, the CYK algorithm, pushdown automata with their two ways of accepting, why grammars and automata describe the same languages, and the pumping lemma, with a worked example of each on the sample files |
| [Turing machines, decidability and the halting problem](notes/decidability.md) | configurations and verdicts, machines with more tapes, the code of a machine and the universal machine, recognisable and decidable languages, the diagonal argument, the halting problem and what a simulator can do about it, busy beavers, reductions and Rice's theorem, with a worked example on the sample machines |
| [NP-completeness, SAT and reductions](notes/np-completeness.md) | P, NP and certificates, the DPLL search with unit propagation and pure literals, polynomial reductions and Cook's theorem, the proofs of the reductions from SAT to 3-SAT to clique to vertex cover, with the solutions in both directions, and where the hard formulas are, with a worked example of each on the sample files |

The books and papers are in the [theory of computation references](../docs/references/theory-of-computation.md).
