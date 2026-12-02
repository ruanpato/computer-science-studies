**English** · [Português](language-definition.pt-BR.md)

# Defining a language: tokens, grammar and meaning

A compiler answers every question about a language somehow. A definition answers them before the compiler does:
which texts are programs, and what each program does. It comes in layers, characters to tokens, tokens to trees,
trees to valid programs, valid programs to behaviour, and each layer only has to speak about what the one before
it accepted.

**Before reading:** [Lexical analysis](../../theory-of-computation/notes/lexical-analysis.md), for regular
definitions and the longest match; [Bottom-up parsing](bottom-up-parsing.md), for grammars and derivations;
[Semantic analysis](semantic-analysis.md), for scopes and types.
**In this repository:** [Tatu: language reference and sample programs](../tatu-language/README.md), whose
reference follows the layers of this note.

## The layers of a definition

| Layer | Question | Written as | A text it refuses |
|---|---|---|---|
| lexical | which characters form each token? | regular expressions | `int água = 1;` |
| syntactic | which tokens form a program? | a context-free grammar | `1 < 2 < 3` |
| static semantics | which trees make sense? | rules on names and types | `int x = true;` |
| dynamic semantics | what does a run do? | rules on values and state | division by 0, while it runs |

Each layer uses the least powerful tool that does the job. Regular expressions cannot match nested braces, so
blocks are left to the grammar; a context-free grammar cannot say that a name was declared before, so names are
left to the static semantics; and no analysis decides in general whether a divisor will be 0, so that is left to
the run.

### Worked example

`int naps = 3 + x;` goes through the four:

1. Tokens: `INT`, `IDENT` naps, `=`, `NUMBER` 3, `+`, `IDENT` x, `;`. The spaces are gone.
2. Tree: a local declaration whose value is a sum.
3. Static: `x` must mean a variable in some scope around it, and be an `int`, as `+` asks. Then the sum is an `int`,
   which is what `naps` needs.
4. Dynamic: read `x`, add 3 in 32 bits, make a new variable `naps` with the result.

## Decisions at the edge of tokens

Regular expressions say what may be a token, and not how to cut a text into tokens. Two more rules are needed, and
they belong in the reference because they change what programs mean:

- **Longest match.** `a<=b` could be `a`, `<`, `=`, `b`. The longest token wins, so it is `a`, `<=`, `b`.
- **The first rule on a tie.** `while` matches the rule of keywords and the rule of names. The keyword is written
  first, so it wins; and since the longest match comes before, `whiles` is a name.

A consequence that surprises: an unclosed `/* …` does not match the expression of comments, so the longest match at
that place is `/`, and the error appears in the parser, as an unexpected `/`. A definition can make that a lexical
error with one more rule; Tatu does not have it, and its reference says what happens.

## Precedence and associativity in the grammar

$`E \to E + E \mid E * E \mid \mathit{num}`$ generates every sum and product, but gives `2 + 3 * 4` two trees, and so two
values. One way to settle it is to write the order into the grammar, with one non-terminal for each level:

```math
\mathit{sum} \to \mathit{sum} + \mathit{product} \mid \mathit{product} \qquad
\mathit{product} \to \mathit{product} * \mathit{unary} \mid \mathit{unary}
```

- **Precedence** is depth. A `sum` is made of products, so a `*` is always below a `+` in the tree, and what is
  below is computed first.
- **Associativity** is the side of the recursion. `sum → sum + product` can only grow at its left, so `1 - 2 - 3` has
  the tree of `(1 - 2) - 3`. The other side would give `1 - (2 - 3)`, which is 2 and not -4.
- **No associativity** is no recursion. `relation → sum < sum` has no `relation` at its right, so `a < b < c` is not in
  the language. That is a choice: with a `bool` on one side and an `int` on the other, it would mean nothing in Tatu.

```mermaid
flowchart TD
    A["sum"] --> B["sum"]
    A --> P["+"]
    A --> C["product"]
    B --> B1["product → … → 2"]
    C --> D["product → … → 3"]
    C --> M["*"]
    C --> F["unary → … → 4"]
```

The **dangling else** is the same kind of problem with statements: in `if (a) if (b) x; else y;`, whose is the `else`?
Tatu asks for braces around every body, so the question cannot be written.

### In the code

[tatu.grammar](../front-end/examples/tatu.grammar) has the seven levels, from `expr` to `unary`. `TestPrecedence`, in
[reference_test.go](../tatu-language/reference/reference_test.go), parses `a op₁ b op₂ c` for the 169 pairs of
operators and compares the tree with the table of the reference.

## Static semantics as rules

The rules on types can be written as inferences: what is above the line must hold for what is below to hold.
$\Gamma \vdash e : \tau$ reads "with the declarations $\Gamma$, the expression $e$ has type $\tau$":

```math
\frac{x : \tau \in \Gamma}{\Gamma \vdash x : \tau}
\qquad
\frac{\Gamma \vdash a : \mathtt{int} \quad \Gamma \vdash b : \mathtt{int}}{\Gamma \vdash a < b : \mathtt{bool}}
\qquad
\frac{\Gamma \vdash a : \tau \quad \Gamma \vdash b : \tau \quad \tau \in \{\mathtt{int}, \mathtt{bool}\}}{\Gamma \vdash a == b : \mathtt{bool}}
```

A program is typed when a tree of such rules can be built for each of its expressions. `1 < 2 == true` has one: both
sides of `==` are `bool`. `1 < (2 == true)` has none, because `2 == true` would need one $\tau$ for both sides.

**Scope** is what $\Gamma$ holds at each place. Entering a block extends it, leaving restores it, and a new
declaration hides an older one of the same name. A definition has to say when a name starts to exist. In Tatu, a
local starts after its own declaration, and the functions and globals exist everywhere, which is what allows two
functions to call each other.

## Dynamic semantics: what the grammar does not decide

Two compilers can agree on every tree and still give different results. These are the questions a reference has to
answer, with what Tatu says:

| Question | Answer | A program that shows it |
|---|---|---|
| In which order are operands computed? | from the left to the right | `crumbs + eat(1) + crumbs`, when `eat` changes `crumbs` |
| Is the right side of `&&` always computed? | only when the left is true | `false && bite()` does not call `bite` |
| What if a result does not fit? | the lowest 32 bits stay | `65536 * 65536` is 0 |
| Where does `/` round to? | toward zero | `-7 / 2` is -3, and `-7 % 2` is -1 |
| What does a variable without a value hold? | 0, each time its declaration runs | `int n;` inside a loop |
| How are arguments passed? | by value | changing a parameter changes nothing outside |

Some languages leave answers open, so that each compiler can pick the fastest: in C, the order of evaluation of the
operands of `+` is not specified, and the overflow of a signed sum has no meaning at all. The price is that a
program may work with one compiler and not with another. Tatu decides everything, and its back end has to obey: for
`crumbs + eat(1)`, it loads the global before the call and keeps the old value in a saved register.

The rules can be written as a step from one state to another. With a state $\sigma$ that gives a value to each
variable, $\langle e, \sigma \rangle \Downarrow (v, \sigma')$ reads "in the state $\sigma$, $e$ gives $v$ and leaves the
state $\sigma'$":

```math
\frac{\langle a, \sigma \rangle \Downarrow (m, \sigma') \quad \langle b, \sigma' \rangle \Downarrow (n, \sigma'')}
     {\langle a + b, \sigma \rangle \Downarrow (m + n \bmod 2^{32}, \sigma'')}
\qquad
\frac{\langle a, \sigma \rangle \Downarrow (\mathtt{false}, \sigma')}
     {\langle a \mathbin{\&\&} b, \sigma \rangle \Downarrow (\mathtt{false}, \sigma')}
```

The order of evaluation is in the states: $b$ starts in $\sigma'$, where $a$ ended. The short circuit is in what is
missing: the second rule never looks at $b$. The result of the first is read as a signed number.

### Worked example

With $\mathtt{crumbs} = 6$ and `eat(n)` that subtracts `n` from `crumbs` and returns `n`, follow
`crumbs + eat(1) + crumbs`, which is `(crumbs + eat(1)) + crumbs`:

| Step | Value | `crumbs` after it |
|---|---:|---:|
| `crumbs` | 6 | 6 |
| `eat(1)` | 1 | 5 |
| `6 + 1` | 7 | 5 |
| `crumbs` | 5 | 5 |
| `7 + 5` | 12 | 5 |

From the right to the left, the same text gives 5 + 1 + 6 in other steps, and the same 12; but `crumbs * 100 + eat(1)`
gives 601 in one order and 501 in the other.

## Keeping a definition true

A reference in prose and a compiler drift apart. What keeps them together is to make the reference something a
machine can check:

- one source for the tokens and the grammar, read by the tools that build the lexer and the parser;
- examples that run, with their outputs;
- a second implementation that shares little with the first, such as an interpreter, so that a mistake in one shows
  as a difference.

The reference of Tatu does the three: its blocks of tokens and productions are compared with the files that the
compiler is built from, and each example runs compiled, compiled without the optimiser and interpreted.

## Common mistakes

- Reading "higher precedence" as "evaluated first in time". Precedence decides the tree. In `f() + g() * h()`, `f` is
  still called first in Tatu.
- Taking the order of the rules of a lexer as decoration. It decides every tie.
- Describing only the programs that work. A definition also says which texts are refused, and by which layer.
- Thinking that static checks remove run-time errors. They remove some kinds: in Tatu no run meets a value of the
  wrong type, and a division by 0 still can happen.

## Check yourself

1. Is `a = b = 1;` in Tatu? Which rule of the grammar decides? Check with `tatu run --text`.
2. Draw the tree of `!a == b && c < d + 1`.
3. Change one rule of the grammar so that `-` groups from the right. What would `10 - 4 - 3` be?
4. Write the inference rule of `while (c) { … }`: what must `c` be?
5. Write the two rules of $\Downarrow$ for `a || b`.
6. `x * 100 + f()` and `f() + x * 100`, where `f` changes the global `x`: for which of the two does the order of
   evaluation matter? Check with `tatu run`.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed. Pearson
  Addison Wesley, 2008. Chapter 1, on scopes and the passing of parameters; chapter 3, on tokens and regular
  definitions; chapter 4, on grammars, precedence and the dangling else; chapter 6, on types.

The full list is in the [compilers references](../../docs/references/compilers.md).
