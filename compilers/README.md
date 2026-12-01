**English** · [Português](README.pt-BR.md)

# Compilers

A compiler for Tatu, the small language of the track that starts with the finite automata of the
[theory of computation](../theory-of-computation/README.md): its lexer comes from the lexical analyser
generator there, its front end builds the LR(0) automaton and the SLR(1) table of a grammar and parses
programs into syntax trees, and its semantic analysis evaluates a translation scheme over those trees into
an annotated syntax tree.

| Work | What it shows | Runs in |
|---|---|---|
| [front-end](front-end/README.md) | `slr` and the Go packages `grammar`, `lr`, `parser` and `tatu`: grammar files with labels and lists, nullable symbols, FIRST and FOLLOW, the canonical collection of LR(0) item sets, the SLR(1) table with each conflict and its items, LALR(1) and canonical LR(1) for comparison, a table-driven parser with a trace of its stack, syntax errors with line, column and the expected tokens, the parse tree and the abstract syntax tree, and the LR(0) automaton for Graphviz. The grammar of Tatu has 60 productions and an SLR(1) table of 111 states with no conflicts | `go` |
| [semantic-analysis](semantic-analysis/README.md) | `sema` and the Go packages `sema`, `symtab`, `types`, `annotated` and `interp`: the attributes of each grammar symbol and the semantic rules of each of the 60 productions of Tatu, printed as a translation scheme, their dependency graphs and a check that the definition is L-attributed; an evaluator that visits the parse tree in two passes, a symbol table with nested scopes and slots, type checking of expressions, assignments, conditions, calls and returns, semantic errors with line and column, constant folding in 32 bits, the annotated parse tree, a trace of the evaluation, the annotated syntax tree that the back end reads, also for Graphviz, and an interpreter that runs it | `go` |

From the root of the repository:

```sh
./run compilers/front-end test                                                  # gofmt, go vet and every test
./run compilers/front-end demo                                                  # a tour of every command, without input
./run compilers/front-end run table examples/expr.grammar                       # the SLR(1) table of the textbook grammar
./run compilers/front-end run parse examples/tatu.grammar examples/burrows.tatu # a Tatu program, as a tree
./run compilers/semantic-analysis test                                         # every test of the semantic analysis
./run compilers/semantic-analysis demo                                         # a tour of the analysis, without input
./run compilers/semantic-analysis run tree examples/winter.tatu                 # the annotated syntax tree
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Go, like the automata toolkit and the lexer generator, so that each
stage of the compiler imports the one before it as a package.

## Concepts

| Note | What it explains |
|---|---|
| [Bottom-up parsing: LR(0) items and SLR tables](notes/bottom-up-parsing.md) | grammars and rightmost derivations, nullable symbols, FIRST and FOLLOW, LR(0) items, closure and goto, the canonical collection, the SLR(1) table and the parsing loop, shift/reduce and reduce/reduce conflicts, LR(1) items and LALR(1), the expected tokens of a syntax error, and the abstract syntax tree, with a worked example of each on the sample grammars |
| [Semantic analysis: attributes, translation schemes and type checking](notes/semantic-analysis.md) | synthesized and inherited attributes, the annotated parse tree, syntax-directed definitions and translation schemes, S- and L-attributed definitions, dependency graphs and orders of evaluation, symbol tables with nested scopes, type rules, the error type, paths that return and constant folding in 32 bits, with a worked example of each on Tatu |

The books and papers are in the [compilers references](../docs/references/compilers.md).
