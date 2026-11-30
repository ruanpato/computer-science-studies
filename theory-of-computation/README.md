**English** · [Português](README.pt-BR.md)

# Theory of computation

Finite automata and regular languages, written as code that runs: a toolkit that reads automata from
text files, runs words through them, converts between the models, minimises, combines and draws them,
and builds them from regular expressions.

| Work | What it shows | Runs in |
|---|---|---|
| [automata](automata/README.md) | `fa` and the Go package `automata`: DFAs, NFAs and ε-NFAs, the ε-closure, the subset construction, minimisation by partition refinement, union, concatenation, star, complement, intersection and difference, Thompson's construction from regular expressions, state elimination back to an expression, equivalence with a shortest distinguishing word, and Graphviz drawings. `fa regex --to min '(a\|b)*abb'` prints the four-state DFA | `go` |

From the root of the repository:

```sh
./run theory-of-computation/automata test                                     # gofmt, go vet and every test
./run theory-of-computation/automata demo                                     # a tour of every command, without input
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq   # run a word through a DFA: accepted
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Go, the language of the track that goes from these automata through
a lexical analyser generator and a compiler to RISC-V; the `automata` package is built to be imported by
the next works of that track.

## Concepts

| Note | What it explains |
|---|---|
| [Finite automata](notes/finite-automata.md) | DFAs, NFAs and ε-NFAs, the ε-closure, the subset construction and its exponential worst case, minimisation by partition refinement, regular expressions and Thompson's construction, closure properties and the product construction, state elimination, and equivalence, with a worked example of each on the sample automata |

The books and papers are in the [theory of computation references](../docs/references/theory-of-computation.md).
