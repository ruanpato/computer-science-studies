**English** · [Português](README.pt-BR.md)

# Programming languages

Functional programming in Haskell, and two languages made with it: small modules on types, guards, algebraic
data types, pattern matching and recursion, loaded in GHCi; an interpreter of a subset of Scheme, with
environments, closures and a session; and a small Prolog, with unification, backtracking and the tree of a search. Each folder below is a work of its own, with its README and its
tests.

| Work | What it shows | Runs in |
|---|---|---|
| [exercises](exercises/README.md) | six Haskell modules, from functions and their types to the natural numbers built from `Zero` and `Suc`, each tried one expression at a time in GHCi | `haskell` |
| [mini-prolog](mini-prolog/README.md) | a reader for facts, rules and queries, unification with the occurs check, and a machine that looks for proofs depth first and shows one solution at a time: the cut, negation as failure, arithmetic, a trace, the resolution tree as text or Mermaid, a limit for rules in a circle, and a family of capybaras and two sets of rules of the expert system as samples | `haskell` |
| [scheme-interpreter](scheme-interpreter/README.md) | a reader, an expander and an evaluator for a subset of Scheme: lexical scope, closures that share state, proper tail calls, exact fractions, a library in the subset itself, errors with the line and a suggestion, and a session with line editing that shows the frames of a closure | `haskell` |

From the root of the repository:

```sh
./run programming-languages/exercises test     # build with ghc -Wall, check ormolu and hlint, run the tests
./run programming-languages/exercises run      # open GHCi with the modules loaded
./run programming-languages/mini-prolog test   # every test of the mini-Prolog
./run programming-languages/mini-prolog run examples/family.pl   # start a session with the family tree
./run programming-languages/mini-prolog demo   # a tour of the mini-Prolog, without input
./run programming-languages/scheme-interpreter test    # every test of the interpreter
./run programming-languages/scheme-interpreter run     # start a session of Scheme
./run programming-languages/scheme-interpreter demo    # a tour of the interpreter, without input
./run --all test                               # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Algebraic data types, pattern matching and recursion](notes/algebraic-data-types-and-recursion.md) | types and type classes, guards, `let` and `where`, sums and products of types, the Peano naturals, pattern matching and its exhaustiveness, recursion with its cost and a proof by induction |
| [Evaluation, scope and closures](notes/evaluation-scope-and-closures.md) | programs as data, environments and the rules of an evaluator, lexical and dynamic scope, closures with state, definitions in a body, derived forms and hygiene, tail calls, and evaluating next to compiling |
| [Unification and resolution](notes/unification-and-resolution.md) | terms and clauses, the most general unifier with an equation followed by hand, the occurs check, SLD resolution and its tree, renaming, rules in a circle, what a program means from the facts up, the cut and negation as failure |

The books and manuals are in the [programming languages references](../docs/references/programming-languages.md).
