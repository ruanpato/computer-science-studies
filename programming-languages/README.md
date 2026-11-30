**English** · [Português](README.pt-BR.md)

# Programming languages

Functional programming in Haskell: small modules on types, guards, algebraic data types, pattern
matching and recursion, loaded in GHCi. The folder below is a work of its own, with its README and its
tests.

| Work | What it shows | Runs in |
|---|---|---|
| [exercises](exercises/README.md) | six Haskell modules, from functions and their types to the natural numbers built from `Zero` and `Suc`, each tried one expression at a time in GHCi | `haskell` |

From the root of the repository:

```sh
./run programming-languages/exercises test     # build with ghc -Wall, check ormolu and hlint, run the tests
./run programming-languages/exercises run      # open GHCi with the modules loaded
./run --all test                               # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Algebraic data types, pattern matching and recursion](notes/algebraic-data-types-and-recursion.md) | types and type classes, guards, `let` and `where`, sums and products of types, the Peano naturals, pattern matching and its exhaustiveness, recursion with its cost and a proof by induction |

The books and manuals are in the [programming languages references](../docs/references/programming-languages.md).
