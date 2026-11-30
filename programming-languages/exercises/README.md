**English** · [Português](README.pt-BR.md)

# Haskell exercises

Six small Haskell modules, each about one idea of functional programming: functions and their types,
guards and local definitions, algebraic data types, pattern matching, recursion, and the natural numbers
built from zero and successor. They are meant to be loaded in GHCi and tried one expression at a time.

| | |
|---|---|
| Area | [Programming languages](../README.md) |
| Language and tools | Haskell, GHC 9.14.1 and GHCi, ormolu, hlint |
| Runs in | `haskell` |

## What it asks

A set of exercises that each define a few functions and try them in the interpreter. In the order to
read them:

| Module | What it practises |
|---|---|
| [`Basics.hs`](Basics.hs) | functions with type signatures, type classes (`Num`, `Fractional`, `Floating`), guards, `let` and `where`: doubling and quadrupling, the area of a circle, absolute value and sign, an average of three values, an electricity bill with a discount, and the area of a triangle by Heron's formula |
| [`ExercisesList.hs`](ExercisesList.hs) | a list of short problems: a salary with a raise of 10% and a deduction of 7%, whether three lengths make a triangle, a weighted average turned into a letter from A to E, and filtering a contact list by name |
| [`ADT.hs`](ADT.hs) | algebraic data types: a `Client` that is a government body, a company or an individual, with a `Person` and a `Gender` |
| [`PatternMatching.hs`](PatternMatching.hs) | `case` on the constructors of `Client`, with nested patterns, to get the name of any client |
| [`Recursion.hs`](Recursion.hs) | recursion on numbers and lists: factorial, multiplication as repeated addition, the length of a list, concatenation and reversal |
| [`NAT.hs`](NAT.hs) | the natural numbers as `Zero` and `Suc`, with conversion to and from `Integer`, addition, subtraction that stops at zero, multiplication, powers, comparisons and an operator for each |

- every function has a type signature;
- each module loads on its own in GHCi;
- the tests record what each function gives for a set of inputs.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run programming-languages/exercises test     # build with ghc -Wall, check ormolu and hlint, run the tests
./run programming-languages/exercises run      # open GHCi with the six modules loaded
./run programming-languages/exercises shell    # open a shell in the haskell image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

`run` loads every module but puts none of them in scope. In GHCi, bring in the ones to try:

```text
ghci> :module + NAT Recursion PatternMatching ExercisesList ADT
```

`Basics` and `ExercisesList` both define `averageGrades`; with both in scope, write `Basics.averageGrades`
or `ExercisesList.averageGrades`. To load a single module with it in scope, open the shell and give GHCi
that file: `ghci NAT.hs`.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | GHC 9.14 from [GHCup](https://www.haskell.org/ghcup/); `ormolu` and `hlint` for the tests | `ghci NAT.hs` (or any other module), and `sh tests/run-tests.sh` |
| macOS | GHC 9.14 from GHCup, with the same command as on Linux | `ghci NAT.hs` |
| Windows | GHC 9.14 from GHCup, installed from PowerShell | `ghci NAT.hs` |

The commands were checked on Linux, inside the container, and not on macOS or Windows. The tests compare
the warnings of GHC 9.14.1, and another version may print others.

### Example

```text
$ ./run programming-languages/exercises run
GHCi, version 9.14.1: https://www.haskell.org/ghc/  :? for help
[1 of 6] Compiling ADT              ( ADT.hs, interpreted )[main]
[2 of 6] Compiling Basics           ( Basics.hs, interpreted )[main]
[3 of 6] Compiling ExercisesList    ( ExercisesList.hs, interpreted )[main]
[4 of 6] Compiling NAT              ( NAT.hs, interpreted )[main]
[5 of 6] Compiling PatternMatching  ( PatternMatching.hs, interpreted )[main]
[6 of 6] Compiling Recursion        ( Recursion.hs, interpreted )[main]
Ok, six modules loaded.
ghci> :module + NAT Recursion PatternMatching ExercisesList ADT
ghci> factorial 20
2432902008176640000
ghci> natToInteger (integerToNat 3 *** integerToNat 4)
12
ghci> integerToNat 3
Suc (Suc (Suc Zero))
ghci> clientName' (Individual (Person "Test" "Potato" Male) True)
"Test Potato"
ghci> triangle 1 1 10
False
ghci> :type lengthList'
lengthList' :: Num p => [a] -> p
ghci> reverse'' [1,2,3]
[3,2,1]
ghci> mul 3 (-4)
-12
ghci> :quit
Leaving GHCi.
```

## Concepts

- **Types and type classes.** Every expression has a type, and GHC infers the most general one when there
  is no signature. A constraint such as `(Floating a) =>` lets `circleArea` work for every type with `pi`
  and `*`.
- **Guards, `let` and `where`.** Guards choose a result by the first condition that holds, from top to
  bottom; `let` and `where` name the parts of a formula, as $s = \frac{a + b + c}{2}$ in Heron's
  $A = \sqrt{s(s - a)(s - b)(s - c)}$.
- **Algebraic data types.** A type is a sum of constructors, each a product of fields. `NAT` is recursive:
  `Zero` or `Suc` of another `NAT`, so `Suc (Suc (Suc Zero))` is 3.
- **Pattern matching.** A function takes a value apart by its constructor, in `case` or in equations,
  tried in order. `ghc -Wall` reports a match that does not cover every case.
- **Recursion.** A base case and a call on a smaller argument: $0! = 1$ and $n! = n \cdot (n - 1)!$. The
  cost follows the calls: `lengthList'` is $\Theta(n)$ and `reverse''` is $\Theta(n^2)$, and the
  arithmetic of `NAT` takes as many steps as the value of its arguments.

The full explanation, with worked examples and a proof by induction, is in
[algebraic data types, pattern matching and recursion](../notes/algebraic-data-types-and-recursion.md).

## Tests

`tests/run-tests.sh`, which `./run … test` runs, makes ten checks and compares each with its file in
`tests/expected/`:

- `build`: `ghc -Wall` compiles every module with no warning;
- `format`: the modules and `tests/Properties.hs` follow ormolu;
- `lint`: hlint has no hint for them;
- `ADT`, `Basics`, `ExercisesList`, `NAT`, `PatternMatching` and `Recursion`: GHCi evaluates each line of
  `tests/cases/<Module>.ghci` with that module loaded, and what it prints is compared with
  `tests/expected/<Module>.txt`;
- `properties`: `tests/Properties.hs` checks one property of each function over a small range of values,
  against the Prelude where it has the same function (`natAdd` against `+`, `reverse''` against
  `reverse`), and a few examples.

```sh
./run programming-languages/exercises test
```

A failed check prints the difference between the expected file and what was printed; a failed property
prints the first value that breaks it. The tests use `ghc` directly, without Cabal, so that they need no
network.

## Limitations

- `factorial` and `integerToNat` never reach their base case for a negative argument, so they do not end.
- `NAT` has no division: `natDiv` is left in `NAT.hs` as a comment.
- `natSub` stops at `Zero`: 4 minus 9 is `Zero`.
- The numbers of `NAT` are unary: `natMul a b` takes about $a \cdot b$ steps, and each number takes memory
  in proportion to its value.
- `studentGradeAsConcept` checks the upper bound of 10 only for `'A'`: an average above 10 gives `'B'`.
- `reverse''` appends to the end of a list at every step, which makes it quadratic.
- `run` puts no module in scope: each one has to be brought in with `:module +`.
- There is no `demo`: the modules are meant to be tried in GHCi.

## References

- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011.
- PRATT, T. W.; ZELKOWITZ, M. V. Programming Languages: Design and Implementation. 4. ed. Prentice Hall, 2001.
- Haskell 2010 Language Report and the GHC User's Guide, 9.14.1, for the language and GHCi.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
