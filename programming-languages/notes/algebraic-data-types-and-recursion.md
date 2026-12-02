**English** · [Português](algebraic-data-types-and-recursion.pt-BR.md)

# Algebraic data types, pattern matching and recursion

A functional program is a set of definitions: each function says what its result is, not which steps
change which variables. Three ideas carry most of the work. Algebraic data types say what shapes a value
can have, pattern matching takes a value apart by its shape, and recursion repeats a definition on a
smaller part until it reaches a case it can answer at once. This note explains the three, with types and
guards first, using the Haskell exercises of this area.

**Before reading:** functions in mathematics, $f(x) = 2x$, and how Haskell writes them: `f x = 2 * x`
applies `f` to `x` without brackets.
**In this repository:** the [Haskell exercises](../exercises/README.md).

## Types and type inference

Every Haskell expression has a type, fixed before the program runs. A signature states it:
`double :: Int -> Int` takes an `Int` and gives an `Int`. When there is no signature, GHC infers the most
general type from what the definition uses.

A **type class** names a set of types that share operations. `Num` has `+`, `-` and `*`; `Fractional`
adds `/`; `Floating` adds `pi`, `sqrt` and the other real functions. Each class asks for the one above it:

```mermaid
flowchart LR
    Num --> Fractional --> Floating
```

A type such as `(Floating a) => a -> a` reads "for every type `a` of the class `Floating`, a function from
`a` to `a`". The same `circleArea` then works for `Float` and for `Double`.

### Worked example

`triangleAreaWhere a b c = sqrt (s * (s - a) * (s - b) * (s - c))`, where `s = (a + b + c) / 2`.

1. `+`, `-` and `*` need `Num a`.
2. `/` needs `Fractional a`.
3. `sqrt` needs `Floating a`, which already includes the other two.

So the most general type is `(Floating a) => a -> a -> a -> a`, the signature `Basics.hs` gives it. In
GHCi, `:type` prints the type of any expression:

```text
ghci> :type lengthList'
lengthList' :: Num p => [a] -> p
```

### In the code

`Basics.hs` gives `double` the type `Int -> Int` and `circleArea` the type `(Floating a) => a -> a`.
`averageGrades` in `Basics.hs` is `Fractional`, because it divides, while the one in `ExercisesList.hs`
is fixed to `Double`.

## Guards, `let` and `where`

A **guard** is a condition written after `|`. The guards of an equation are tried from top to bottom, and
the first one that holds gives the result. `otherwise` is just `True`, so it catches every case left.

```haskell
sign n
  | n < 0 = -1
  | n == 0 = 0
  | otherwise = 1
```

`sign (-7)`: `-7 < 0` holds, so the result is `-1` and the other guards are not tried.

`let … in` names a value inside one expression; `where` names values for a whole equation, guards
included. `triangleAreaIn` and `triangleAreaWhere` compute the same area by Heron's formula, one with each:

```math
s = \frac{a + b + c}{2}, \qquad A = \sqrt{s\,(s - a)\,(s - b)\,(s - c)}
```

For sides 3, 4 and 5: $s = 6$ and $A = \sqrt{6 \cdot 3 \cdot 2 \cdot 1} = 6$.

### Worked example

`whereUsage x` names four things in its `where`: $c = 20x$, $a = 3c = 60x$, a function
$f(y) = y + 7c = y + 140x$ and $b = f(2) = 2 + 140x$. The result is

$$
3 + f(x) + f(a) + f(b) = 3 + 141x + 200x + (2 + 280x) = 5 + 621x,
$$

so `whereUsage 1` is 626. The definitions of a `where` can appear in any order: `a` uses `c`, which comes
after it.

## Algebraic data types

A `data` declaration lists the **constructors** of a new type. Each constructor is one alternative, and
each carries a fixed list of fields. Alternatives add up (a **sum**) and fields multiply (a **product**),
which gives the name:

$$
|A + B| = |A| + |B|, \qquad |A \times B| = |A| \cdot |B|
$$

where $|T|$ is the number of values of $T$. `Gender` has three constructors without fields, so it has
three values. A constructor with a `Gender` and a `Bool` would have $3 \cdot 2 = 6$.

```haskell
data Gender = Male | Female | Other
data Person = Person String String Gender
data Client
  = OrgGov String
  | Company String Integer String String
  | Individual Person Bool
```

```mermaid
flowchart TD
    Client --> OrgGov["OrgGov: String"]
    Client --> Company["Company: String, Integer, String, String"]
    Client --> Individual["Individual: Person, Bool"]
    Individual --> Person["Person: String, String, Gender"]
    Person --> Gender["Gender: Male | Female | Other"]
```

`deriving (Show, Eq)` asks GHC to write the functions that print a value as it is written and that compare
two values constructor by constructor.

### Recursive types

A constructor may have a field of the type being declared. `NAT` writes the natural numbers as Peano
did: a natural is zero, or the successor of a natural.

```haskell
data NAT = Zero | Suc NAT
```

The number a `NAT` stands for is the count of `Suc` in it:

```math
[\![\mathtt{Zero}]\!] = 0, \qquad [\![\mathtt{Suc}\ n]\!] = 1 + [\![n]\!]
```

so `Suc (Suc (Suc Zero))` is 3. `natToInteger` is this definition, word for word, and `integerToNat` goes
the other way.

## Pattern matching

A **pattern** describes the shape of a value; matching a value against it either fails or binds the names
in it to the parts of the value. Patterns are constructors with patterns for their fields, names, and `_`,
which matches anything and binds nothing.

```haskell
clientName' client =
  case client of
    OrgGov name -> name
    Company name _ _ _ -> name
    Individual (Person pName pSurname _) _ -> pName ++ " " ++ pSurname
```

### Worked example

`clientName' (Individual (Person "Test" "Potato" Male) True)`:

1. `OrgGov name` fails: the constructor is `Individual`.
2. `Company name _ _ _` fails for the same reason.
3. `Individual (Person pName pSurname _) _` matches: `pName` is `"Test"`, `pSurname` is `"Potato"`, and
   `Male` and `True` go to the two `_`.

The result is `"Test Potato"`.

### Equations and order

A function can also be written as several equations, one pattern each, as in `natIsZero Zero = True` and
`natIsZero _ = False`. The equations, like the alternatives of a `case`, are tried in order, and the first
match wins. `natMul` relies on that: `Suc Zero` comes before `Suc sucFirst`, which would also match it.

Lists have two constructors, `[]` and `:`, so `[]` and `(first : rest)` cover every list. That is how
`lengthList'` and `++++` are written.

### Exhaustiveness

A match that no pattern or guard covers stops the program with an exception. `ghc -Wall` turns on
`-Wincomplete-patterns`, which reports the cases that no pattern covers when it can find them. With only
the guards `n > 0` and `n < 0`, `vAbs` would have nothing for zero, and `vAbs 0` would raise that
exception; `vAbs` has `n >= 0` and `otherwise`, which cover every number. GHC does not work out that conditions such as `n > 0` and `n <= 0`
cover every number between them, so it reports guards like these as incomplete unless the last one is
`otherwise`.

## Recursion

A recursive function calls itself on a smaller argument. It needs at least one **base case**, answered
without a call, and every recursive call has to get closer to it.

$$
0! = 1, \qquad n! = n \cdot (n - 1)! \quad (n > 0)
$$

### Worked example

`factorial 3` is reduced, one step at a time, until no call remains:

```text
factorial 3
= 3 * factorial 2
= 3 * (2 * factorial 1)
= 3 * (2 * (1 * factorial 0))
= 3 * (2 * (1 * 1))
= 6
```

### Arithmetic on Peano naturals

On `NAT`, each operation recurses on one argument until it is `Zero`. With $S$ for `Suc`:

$$
\begin{aligned}
0 + b &= b, & S(a) + b &= S(a + b) \\
0 \cdot b &= 0, & S(a) \cdot b &= b + a \cdot b \\
a \mathbin{\dot{-}} 0 &= a, & a \mathbin{\dot{-}} S(b) &= P(a) \mathbin{\dot{-}} b
\end{aligned}
$$

where $P$ is the predecessor, with $P(0) = 0$ (`removeOneSuc`). The subtraction $\dot{-}$ stops at zero:
`natSub` of 4 and 9 is `Zero`.

`natAdd (Suc (Suc Zero)) (Suc Zero)`, that is $2 + 1$:

```text
natAdd (Suc (Suc Zero)) (Suc Zero)
= Suc (natAdd (Suc Zero) (Suc Zero))
= Suc (Suc (natAdd Zero (Suc Zero)))
= Suc (Suc (Suc Zero))
```

### Proof by induction

Recursion and induction have the same shape, which is how a recursive function is shown to be right.
Claim: $`[\![a + b]\!] = [\![a]\!] + [\![b]\!]`$ for every `a` and `b`. By induction on `a`:

- $a = 0$: $`[\![0 + b]\!] = [\![b]\!] = 0 + [\![b]\!]`$.
- $a = S(a')$: $`[\![S(a') + b]\!] = [\![S(a' + b)]\!] = 1 + [\![a' + b]\!] = 1 + [\![a']\!] + [\![b]\!] = [\![S(a')]\!] + [\![b]\!]`$,
  using the claim for $a'$.

`tests/Properties.hs` checks the same equality, `natAdd is +`, for every pair of naturals from 0 to 12.

### Cost

Each call does a constant amount of work plus its recursive call, so the cost follows the recursion.
`lengthList'` makes one call per element, $T(n) = T(n - 1) + c$, which is $\Theta(n)$. `++++` walks its
first list only, so it costs $\Theta(m)$ for a first list of $m$ elements. `reverse''` appends one element
at the end of a reversed list of $n - 1$ elements, which costs $n - 1$ steps of `++++`:

$$
T(n) = T(n - 1) + \Theta(n) \quad\Rightarrow\quad T(n) = \sum_{k=1}^{n} \Theta(k) = \Theta(n^2)
$$

On `NAT`, `natAdd a b` takes $a$ steps, and `natMul a b` adds `b` to itself $a$ times, about $a \cdot b$
steps: a number costs memory and time in proportion to its value, not to its number of digits.

### In the code

- `Recursion.hs`: `factorial`, `mul` (multiplication as repeated addition, with
  $a \cdot b = -(a \cdot (-b))$ for $b < 0$), `lengthList`, `lengthList'`, `++++` and `reverse''`.
- `NAT.hs`: `natAdd`, `natSub`, `natMul`, `natPow`, the comparisons and their operators `+++`, `-=-`,
  `***`, `^^^`, `>>>` and `<<<`.

## Lists and functions as values

A list is an algebraic data type with a special syntax: `[]` is the empty list, `x : xs` puts `x` in
front of `xs`, and `[1, 2, 3]` is `1 : 2 : 3 : []`. `lengthList` and `lengthList'` count the same
elements, once with `null` and `tail` and once with patterns.

Functions are values: they can be passed to other functions. `filter` keeps the elements for which a
function gives `True`, and `filterContactsNames` passes it a lambda whose argument is a pattern:

```haskell
type Contact = (String, String)

filterContactsNames list specificName = filter (\(contactName, _) -> contactName == specificName) list
```

`type` gives a new name to an existing type, here a pair of name and phone.
`filterContactsNames contacts "Maria"` is `[("Maria","2222")]`.

## Common mistakes

- **A missing base case**, or a call that does not get closer to it. `factorial (-1)` calls
  `factorial (-2)` and never reaches 0, and so does `integerToNat (-1)`.
- **Guards with a gap.** Two conditions such as `n > 0` and `n < 0` miss a value; `ghc -Wall` warns
  about it, and an `otherwise` at the end closes the gap.
- **Patterns in the wrong order.** A general pattern before a specific one hides it: with `Suc sucFirst`
  first, `natMul`'s `Suc Zero` equation would never run.
- **Appending to the end of a list in a loop.** `xs ++ [x]` walks all of `xs`, which makes `reverse''`
  quadratic.
- **Two modules with the same name in scope.** `Basics` and `ExercisesList` both define `averageGrades`;
  with both in scope, GHCi asks for `Basics.averageGrades` or `ExercisesList.averageGrades`.

## Check yourself

1. Why does `circleArea` need `Floating` and not just `Num`?
2. How many values does `data Pair = Pair Gender Bool` have, by the formula for products?
3. Write `natAdd (Suc Zero) (Suc (Suc Zero))` step by step, as in the worked example.
4. Prove by induction on `a` that $`[\![a \cdot b]\!] = [\![a]\!] \cdot [\![b]\!]`$, using the claim for
   addition. Then load `NAT.hs` in GHCi and compare `natToInteger (integerToNat 6 *** integerToNat 7)`
   with `6 * 7`.
5. Write `reverse` with an accumulator, `go acc (x : xs) = go (x : acc) xs`, and compare its cost with
   that of `reverse''`.

## References

- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Data types and functional
  programming languages, compared with the other paradigms.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning,
  2011. Functional programming and data types.
- PRATT, T. W.; ZELKOWITZ, M. V. Programming Languages: Design and Implementation. 4. ed. Prentice Hall,
  2001. Data types and how languages implement them.
- MARLOW, S. (ed.). Haskell 2010 Language Report. Chapter 3 for `case` and patterns, chapter 4 for `data`
  declarations.
- GHC TEAM. GHC User's Guide, 9.14.1. GHCi, and the warnings that `-Wall` turns on.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
