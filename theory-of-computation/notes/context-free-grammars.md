**English** · [Português](context-free-grammars.pt-BR.md)

# Context-free grammars and pushdown automata

A finite automaton cannot count: it has no state for each number of open parentheses. A context-free grammar
can, because a rule may use itself, and so can an automaton with a stack. Both describe the same languages,
the context-free ones, which are where the syntax of programming languages lives. This note follows a
grammar from its definition to a table that decides any word, and then the same language from the side of
the automaton.

**Before reading:** [Finite automata](finite-automata.md), for words, languages and nondeterminism.
**In this repository:** the [context-free grammar toolkit](../context-free-grammars/README.md), whose
command `cfg` runs every example below; the file names under `examples/` are those of the toolkit.
[Bottom-up parsing](../../compilers/notes/bottom-up-parsing.md) takes grammars on to a parser in linear
time.

## Grammars, derivations and trees

A *context-free grammar* is $G = (N, \Sigma, P, S)$: a set $N$ of non-terminals, a set $\Sigma$ of
terminals, a start symbol $S \in N$, and a set $P$ of productions $A \to \alpha$, where $A \in N$ and
$`\alpha \in (N \cup \Sigma)^*`$. A production replaces $A$ wherever it stands, whatever is around it, which
is what *context-free* means.

One step, $\beta A \gamma \Rightarrow \beta \alpha \gamma$, uses a production $A \to \alpha$;
$`\Rightarrow^*`$ is any number of steps. The strings of symbols on the way are *sentential forms*, and the
language of the grammar is

```math
L(G) = \{\, w \in \Sigma^* \mid S \Rightarrow^* w \,\}
```

### Worked example

In `examples/balanced.grammar`, `(` digs a tunnel and `)` fills it in:

```math
S \to ( \; S \; ) \; S \mid \varepsilon
```

The *leftmost* derivation of `()()` always replaces the leftmost non-terminal:

$$
S \Rightarrow (S)S \Rightarrow ()S \Rightarrow ()(S)S \Rightarrow ()()S \Rightarrow ()()
$$

A *parse tree* forgets the order of the steps and keeps the productions: the children of a node are the
right side that replaced it. Each tree has exactly one leftmost derivation, and `cfg tree --derivation`
prints both.

```mermaid
flowchart TD
    S1[S] --> a1["("]
    S1 --> S2[S] --> e1[ε]
    S1 --> b1[")"]
    S1 --> S3[S]
    S3 --> a2["("]
    S3 --> S4[S] --> e2[ε]
    S3 --> b2[")"]
    S3 --> S5[S] --> e3[ε]
```

### In the code

[cfg.go](../context-free-grammars/cfg.go) has `Grammar` and `Production`, and
[tree.go](../context-free-grammars/tree.go) the trees. `Language`, in
[language.go](../context-free-grammars/language.go), lists the words up to a length by applying the
productions to the words already found, until nothing is new.

## Ambiguity

A grammar is *ambiguous* when some word has two parse trees. The word is in the language either way; what
changes is its structure, and a compiler gives meaning to the structure.

### Worked example

`examples/arithmetic-ambiguous.grammar` has one rule, $`E \to E + E \mid E * E \mid (E) \mid x`$, and two
trees for `x+x*x`: one adds last, the other multiplies last.

```mermaid
flowchart TD
    subgraph one["adds last"]
        A1[E] --> A2[E] --> A3[x]
        A1 --> A4[+]
        A1 --> A5[E]
        A5 --> A6[E] --> A7[x]
        A5 --> A8["*"]
        A5 --> A9[E] --> A10[x]
    end
    subgraph two["multiplies last"]
        B1[E] --> B2[E]
        B2 --> B3[E] --> B4[x]
        B2 --> B5[+]
        B2 --> B6[E] --> B7[x]
        B1 --> B8["*"]
        B1 --> B9[E] --> B10[x]
    end
```

With $n$ operators there are as many trees as ways to put the parentheses, the Catalan number

$$
C_n = \frac{1}{n+1} \binom{2n}{n}: \qquad 1, 1, 2, 5, 14, 42, 132, 429, \dots
$$

The cure is a grammar that says which operator comes first. `examples/arithmetic.grammar` has one level per
precedence: an expression $E$ is a sum of terms, a term $T$ a product of factors, a factor $F$ an $x$ or an
expression in parentheses.

```math
E \to E + T \mid T \qquad T \to T * F \mid F \qquad F \to ( E ) \mid x
```

It has the same words and one tree for each. A grammar can also have infinitely many trees for one word,
when some $A \Rightarrow^+ A$: with $`S \to S\,S \mid \varepsilon`$, an $S$ can always become two and one of
them vanish.

No algorithm decides whether a grammar is ambiguous. `cfg ambiguous` tries the words up to a length, so it
can prove ambiguity and never its absence.

### In the code

`Chart`, in [chart.go](../context-free-grammars/chart.go), finds every way in which each symbol derives each
part of a word, with the grammar as written. `Count` multiplies and adds those ways, and answers "infinitely
many" when a part depends on itself. `Trees` builds one tree and changes the choice at one node to get
another.

## Left recursion

A non-terminal is *left-recursive* when $A \Rightarrow^+ A\alpha$. A parser that works from the top down and
expands the leftmost symbol first would replace $A$ by $A\alpha$, then by $A\alpha\alpha$, and never read
anything. The recursion can be

- **direct**: a production $A \to A\alpha$;
- **indirect**: through others, as in $A \to B\alpha$ and $B \to A\beta$;
- **hidden**: behind a symbol that derives $\varepsilon$, as in $A \to B A \alpha$ with
  $`B \Rightarrow^* \varepsilon`$.

### How it works

Direct recursion turns around. The rule $A \to A\alpha \mid \beta$ derives $\beta\alpha\alpha\cdots\alpha$,
a $\beta$ and then any number of $\alpha$. Say just that, with a new symbol for the tail:

$$
A \to A\alpha \mid \beta \qquad\leadsto\qquad A \to \beta A' \qquad A' \to \alpha A' \mid \varepsilon
$$

Indirect recursion becomes direct by substitution. Take the non-terminals in an order $A_1, \dots, A_n$:

```text
remove the ε-productions, and the cycles A ⇒+ A, if there are any
for i := 1 to n:
    for j := 1 to i-1:
        replace each Aᵢ → Aⱼ γ by Aᵢ → δ γ, for every Aⱼ → δ
    turn around the direct recursion of Aᵢ
```

After round $i$, whatever $A_i$ begins with is a terminal or comes later in the order, so no loop can close.
The first line is needed because $\varepsilon$ hides recursion and a cycle $A \to A$ has an empty $\alpha$.

### Worked example

`examples/gossip.grammar` is how a rumour grows in a queue:

$$
\begin{aligned}
\text{rumour} &\to \text{tale allegedly} \mid \text{psst} \\
\text{tale} &\to \text{rumour says who} \mid \text{tale and} \mid \text{apparently}
\end{aligned}
$$

1. $i = 1$: rumour does not begin with itself. Nothing to do.
2. $i = 2$, $j = 1$: tale → rumour says who becomes tale → tale allegedly says who and tale → psst says who.
3. Now tale has two recursive alternatives, with the tails *allegedly says who* and *and*, and two others.
   Turned around:

$$
\begin{aligned}
\text{tale} &\to \text{psst says who tale}' \mid \text{apparently tale}' \\
\text{tale}' &\to \text{allegedly says who tale}' \mid \text{and tale}' \mid \varepsilon
\end{aligned}
$$

`cfg unleft --trace examples/gossip.grammar` prints the productions that each step removes and adds.

### Cost

The substitutions can multiply the alternatives at each round, up to a grammar of exponential size. The
toolkit substitutes only inside a group of non-terminals that reach each other, which leaves the usual
grammars nearly as they were: the grammar of Tatu, the language of the compiler, goes from 59 productions to 69.

The words stay and the trees change. $E \to E + T$ groups `x+x+x` to the left; $E' \to + T E'$ hangs the
same terms from the right, and whoever builds a syntax tree from it has to group them to the left again.

### In the code

[leftrec.go](../context-free-grammars/leftrec.go): `LeftRecursions` searches the graph of first symbols for
the shortest cycle of each non-terminal, and `RemoveLeftRecursion` runs the algorithm.

## Chomsky normal form

In *Chomsky normal form* every production is $A \to BC$ or $A \to a$, and only the start symbol, which no
right side has, may have $S \to \varepsilon$. Every context-free grammar has one. Two things follow at once:
a tree is binary above its last level, and a word of length $n \geq 1$ takes exactly $2n - 1$ steps to
derive, $n - 1$ to grow and $n$ to write the terminals.

### How it works

| Stage | What it does | Why the words stay |
|---|---|---|
| START | a new start symbol $S_0 \to S$, if $S$ is in a right side | $S_0$ derives what $S$ derives |
| TERM | in right sides of two symbols or more, $a$ becomes $[a]$, with $[a] \to a$ | $[a]$ derives only $a$ |
| BIN | $A \to X_1 X_2 \cdots X_k$ becomes $A \to X_1 A_1$, $A_1 \to X_2 A_2$, …, $A_{k-2} \to X_{k-1} X_k$ | each $A_i$ derives what is still to come |
| DEL | for each nullable $B$, a copy of each production without it; then no $A \to \varepsilon$ but at the start | the copy stands for the $B$ that derived $\varepsilon$ |
| UNIT | each $A \to B$ becomes $A \to \gamma$ for every $B \to \gamma$ that is not a unit production | $A \Rightarrow B \Rightarrow \gamma$ in one step |

A symbol is *nullable* when it derives $\varepsilon$: when it has an alternative made only of nullable
symbols, the empty one included. The set grows from nothing until no production adds to it.

The order matters. A right side of $k$ nullable symbols has $2^k$ copies in DEL; after BIN no right side has
more than two symbols, so there are at most four. UNIT comes after DEL, which makes new unit productions.
START comes first, so that $S_0 \to \varepsilon$ can say that the empty word is in the language without
letting $\varepsilon$ back into the middle of a word.

### Worked example

`examples/orders.grammar` is an order at Café Quântico, where the size is optional:

$$
\begin{aligned}
\text{order} &\to \text{size drink extras} & \text{size} &\to \text{big} \mid \varepsilon \\
\text{drink} &\to \text{espresso} \mid \text{tea} & \text{tea} &\to \text{mate} \\
\text{extras} &\to \text{extras and extra} \mid \varepsilon & \text{extra} &\to \text{foam} \mid \text{doubt}
\end{aligned}
$$

1. START: order is in no right side. Nothing to do.
2. TERM: extras → extras [and] extra, with [and] → and.
3. BIN: order → size order.1 and order.1 → drink extras; extras → extras extras.1 and extras.1 → [and]
   extra.
4. DEL: size and extras are nullable. Each gives a copy without it: order → order.1, order.1 → drink, extras
   → extras.1. Then size → ε and extras → ε go.
5. UNIT: order.1 → drink and drink → tea become the words they lead to, and order → order.1 takes the
   alternatives of order.1.

Ten productions became sixteen:

```text
order    -> size order.1 | drink extras | "espresso" | "mate"
order.1  -> drink extras | "espresso" | "mate"
size     -> "big"
drink    -> "espresso" | "mate"
extras   -> extras extras.1 | [and] extra
extras.1 -> [and] extra
extra    -> "foam" | "doubt"
[and]    -> "and"
```

The empty word is not an order. In `examples/palindromes.grammar`,
$P \to aPa \mid rPr \mid a \mid r \mid \varepsilon$, it is a word, and $P$ is in its own right sides. START
adds $P_0 \to P$, and the result has $P_0 \to \varepsilon$ and no other $\varepsilon$.

### Cost

TERM, BIN and DEL multiply the size of the grammar by a constant. UNIT can square it: $n$ symbols in a chain
of unit productions may each take the alternatives of all those after them.

### In the code

[cnf.go](../context-free-grammars/cnf.go) has the stages in order, and
[clean.go](../context-free-grammars/clean.go) the sets and the removal of ε-productions, unit productions
and symbols of no use. `cfg cnf --trace` prints each stage.

## The algorithm of Cocke, Younger and Kasami

Does a grammar generate a word? In Chomsky normal form, a symbol derives a word of two terminals or more
only through $A \to BC$, with $B$ deriving a beginning of the word and $C$ the rest. All the parts of the
word are shorter words, so a table of them answers.

### How it works

Let $T[i, \ell]$ be the set of non-terminals that derive the $\ell$ terminals from position $i$ on:

```math
T[i, 1] = \{ A \mid A \to w_i \} \qquad
T[i, \ell] = \{ A \mid A \to BC,\; B \in T[i, s],\; C \in T[i+s, \ell-s],\; 1 \leq s < \ell \}
```

```text
for ℓ := 1 to n:
    for i := 1 to n-ℓ+1:
        fill T[i, ℓ] from the cells of smaller ℓ
accept if S ∈ T[1, n]
```

The empty word has no cell; it is accepted when the grammar has $S \to \varepsilon$. A cell that keeps, with
each $A$, the production and the split that put it there gives a parse tree, read from $T[1, n]$ down.

### Worked example

`cfg cyk examples/arithmetic.grammar 'x+x*x'`. Each column is where a part begins and each row its length:

```text
  length  x         +    x         *    x
  ──────────────────────────────────────────────
  1       E0 E T F  [+]  E0 E T F  [*]  E0 E T F
  2       ·         E.1  ·         T.1
  3       E0 E      ·    E0 E T
  4       ·         E.1
  5       E0 E
```

- Row 2: `+x` is E.1, by E.1 → [+] T. `x+` is nothing.
- Row 3: `x+x` is E, by E → E E.1, and not T: a sum is no term. `x*x` is T, by T → T T.1, and so also E.
- Row 5: `x+x*x` is E, as `x` and then `+x*x`, the E.1 of row 4. The other split, `x+x` and `*x`, would take
  a T in the place of `x+x`, and there is none. That is how the grammar keeps the product together.

### Cost

There are $n(n+1)/2$ cells, with up to $n - 1$ splits each and a look at every binary production for each
split:

$$
O(n^3 \cdot |G|) \text{ time} \qquad O(n^2 \cdot |N|) \text{ space}
$$

For every context-free language that is a polynomial guarantee, and it is too much for a compiler: a file of
100,000 tokens would take some $10^{14}$ steps per production. LR parsers read the words of most programming
languages in linear time, and reject the grammars they cannot handle.

### In the code

`(*CYK).Run` and `(*Table).Tree`, in [cyk.go](../context-free-grammars/cyk.go). `cfg cyk` also reads Tatu
programs: the 202 tokens of `burrows.tatu` are one word of the grammar of Tatu.

## Pushdown automata

A *pushdown automaton* is a finite automaton with a stack, where it can put any number of symbols and see
only the top one. It is $M = (Q, \Sigma, \Gamma, \delta, q_0, Z, F)$, with a stack alphabet $\Gamma$ and a
symbol $Z \in \Gamma$ that is alone on the stack at the start. A move $(p, \gamma) \in \delta(q, a, X)$ goes
from $q$ to $p$, reads $a$, or nothing when $a = \varepsilon$, and puts the string $\gamma$ in the place of
the top symbol $X$.

A *configuration* $(q, w, \gamma)$ is the state, what is still to read and the stack, top first. A move is a
step between configurations:

$$
(q, aw, X\beta) \vdash (p, w, \gamma\beta) \quad\text{when } (p, \gamma) \in \delta(q, a, X)
$$

There are two ways to accept, both after the whole word:

```math
L(M) = \{ w \mid (q_0, w, Z) \vdash^* (f, \varepsilon, \gamma),\; f \in F \} \qquad
N(M) = \{ w \mid (q_0, w, Z) \vdash^* (q, \varepsilon, \varepsilon) \}
```

by *final state* and by *empty stack*. One automaton has a language of each kind, and they can differ, but
the two ways describe the same languages. To go from final state to empty stack, put a new symbol under the
bottom, so that the stack does not empty too soon, and let each accepting state go to a state that empties
it. To go back, put a new symbol under the bottom and accept when it comes to the top.

### Worked example

The macaws of `examples/palindromes.pda` repeat palindromes over $a$ and $r$. The first half of a word goes
on the stack, and the second half must match what comes off it. Nothing marks the middle, so the automaton
guesses it:

```mermaid
flowchart LR
    start(( )) --> first((first))
    first -- "a, X / A X<br/>r, X / R X" --> first
    first -- "ε, X / X<br/>a, X / X<br/>r, X / X" --> second((second))
    second -- "a, A / ε<br/>r, R / ε" --> second
    second -- "ε, Z / Z" --> done(((done)))
```

An edge `a, X / A X` reads $a$ with $X$ on the top and puts $A$ over it; here $X$ stands for any of $Z$, $A$
and $R$. On `arara`, one guess works:

$$
(\text{first}, arara, Z) \vdash (\text{first}, rara, AZ) \vdash (\text{first}, ara, RAZ) \vdash (\text{second}, ra, RAZ)
\vdash (\text{second}, a, AZ) \vdash (\text{second}, \varepsilon, Z) \vdash (\text{done}, \varepsilon, Z)
$$

Guessing is needed here. With finite automata the subset construction removes every choice; with a stack it
cannot, because two choices can leave two different stacks. The *deterministic* context-free languages are
fewer, and the palindromes are not one of them. The expressions are: `examples/arithmetic.pda` never has two
moves to choose from.

### Cost

A search that visits each configuration once, breadth first, finds a shortest accepting computation when
there is one. When there is none it may not end: an ε-move that puts something on the stack can repeat for
ever, and each turn is a new configuration. So a simulator of nondeterministic pushdown automata that
answers for every word has to do something else, and the next section has it.

### In the code

`(*PDA).Run`, in [simulate.go](../context-free-grammars/simulate.go), is the search, with a limit; stacks
share their tails, so a configuration takes constant space. `cfg run --trace` prints the computation.

## Grammars and automata describe the same languages

**From a grammar to an automaton.** One state is enough. The stack holds what is still to be derived, $S$ at
the start; a non-terminal on the top gives way to one of its alternatives, without reading, and a terminal
on the top is read:

```math
\delta(q, \varepsilon, A) = \{ (q, \alpha) \mid A \to \alpha \} \qquad \delta(q, a, a) = \{ (q, \varepsilon) \}
```

The computations that empty the stack are the leftmost derivations. This is the skeleton of a top-down
parser, with the choice of the alternative still to be made, and it shows what left recursion does:
$E \to E + T$ turns $E$ into $E + T$ on the stack, again and again, without reading. `cfg topda` writes this
automaton. For `x+`, which is no expression, the search passes any limit; after `cfg unleft` it ends in
fourteen configurations.

**From an automaton to a grammar.** Take one that accepts by empty stack. The symbol $[p, X, q]$ derives the
words that take the automaton from state $p$ to state $q$ while it removes $X$ from the stack. A move from
$p$ to $r$ that reads $a$ and puts $Y_1 \cdots Y_k$ in the place of $X$ has to remove each $Y_i$ after that,
passing through some states:

```math
[p, X, r_k] \to a\,[r, Y_1, r_1]\,[r_1, Y_2, r_2] \cdots [r_{k-1}, Y_k, r_k] \quad\text{for all } r_1, \dots, r_k \in Q
```

and the start symbol derives $[q_0, Z, q]$ for every $q$. This is the *triple construction*. There can be
$|Q|^k$ productions for one move, so the toolkit writes only the triples that derive some word and that the
start symbol reaches.

### Worked example

`cfg togrammar examples/balanced.pda`. The automaton has one state, dig, and puts an O on the stack for each
`(`:

```text
S           -> [dig,Z,dig]
[dig,Z,dig] -> ( [dig,O,dig] [dig,Z,dig]
             | ε
[dig,O,dig] -> ( [dig,O,dig] [dig,O,dig]
             | )
```

The triple of Z derives balanced words; the triple of O derives everything up to the `)` that closes one
tunnel, that one included.

### In the code

[convert.go](../context-free-grammars/convert.go) has the four conversions. `(*PDA).Decide` puts them to
work: when the search passes its limit, it turns the automaton into a grammar and asks CYK, which answers
for every word.

## Where context-free languages end

Long words have tall trees, and in a tall tree some non-terminal is above itself. The part of the tree
between the two can be repeated or removed. That is the **pumping lemma**: for each context-free language
$L$ there is a $p$ such that every $z \in L$ with $|z| \geq p$ splits as $z = uvwxy$, with $|vwx| \leq p$
and $vx \neq \varepsilon$, and

$$
u v^i w x^i y \in L \quad\text{for every } i \geq 0
$$

**Example.** $`L = \{ a^n b^n c^n \mid n \geq 0 \}`$ is not context-free. Take $z = a^p b^p c^p$. The part
$vwx$ has at most $p$ symbols, so it cannot have both an $a$ and a $c$. Then $uv^2wx^2y$ has more of one or
two letters and no more of a third: it is not in $L$, for any split.

A stack can compare two counts, and comparing them spends one of them. What recognises $a^n b^n c^n$ is a
machine that can go back and read what it wrote: a [Turing machine](decidability.md), the next step of the hierarchy.

| Question about context-free languages | |
|---|---|
| is $w \in L(G)$? | decidable: CYK |
| is $L(G)$ empty? finite? | decidable: is the start symbol productive; is there a loop in the normal form |
| is $L(G_1) = L(G_2)$? is $`L(G) = \Sigma^*`$? is $G$ ambiguous? | undecidable |

## Common mistakes

- Removing $A \to \varepsilon$ and forgetting the copies: without order → order.1, an order with no size is
  no longer a word.
- Dropping the empty word from a language in the conversion to the normal form. Check with `cfg equiv`.
- Removing left recursion in a grammar with $\varepsilon$-productions as if they were not there: the
  recursion that hides behind a nullable symbol stays. `cfg info` shows it.
- Expecting the tree of the normal form to be the tree of the grammar. The words are the same and the trees
  are not.
- Accepting a word in a final state before the end of the word, or with the stack empty before it.
- Taking "two leftmost derivations" for "two derivations". Every word with two non-terminals on the way has
  many derivations; ambiguity is about two *trees*.

## Check yourself

1. Give the two trees of `x+x*x` in `examples/arithmetic-ambiguous.grammar`, then check with
   `cfg tree examples/arithmetic-ambiguous.grammar 'x+x*x'`. How many trees has `x+x*x+x`?
2. Remove the left recursion of $A \to B a \mid c$, $B \to A b \mid B d \mid e$ by hand, and check with
   `cfg unleft --trace`.
3. In the table of `x+x*x`, why is T in the cell of `x*x` and not in the cell of `x+x`?
4. Convert $S \to a S b S \mid \varepsilon$ to Chomsky normal form. How many productions does DEL add to a
   right side of two nullable symbols?
5. Write an automaton for $`\{ a^n b^{2n} \}`$ and run it with `cfg run --trace`. Then make it accept in the
   other way with `cfg toempty` or `cfg tofinal`.
6. Use the pumping lemma on $`\{ ww \mid w \in \{a, b\}^* \}`$, with $z = a^p b^p a^p b^p$.

Seven more, solved step by step, are in
[Context-free languages: solved exercises](../exercises/context-free-languages.md).

## References

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008. Context-free grammars, normal forms
  and pushdown automata, in Portuguese.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
  Context-free languages and pushdown automata, with proofs.
- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. Left recursion and ambiguity, from the side of the parser.
- CHOMSKY, N. On certain formal properties of grammars. *Information and Control*, 2(2), 1959. DOI
  10.1016/S0019-9958(59)90362-6. The hierarchy of grammars and the normal form.
- YOUNGER, D. H. Recognition and parsing of context-free languages in time n³. *Information and Control*,
  10(2), 1967. DOI 10.1016/S0019-9958(67)80007-X. The algorithm of the table.
- CANTOR, D. G. On the ambiguity problem of Backus systems. *Journal of the ACM*, 9(4), 1962. DOI
  10.1145/321138.321145. Why no algorithm decides ambiguity.
