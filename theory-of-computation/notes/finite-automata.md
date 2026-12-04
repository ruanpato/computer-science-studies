**English** · [Português](finite-automata.pt-BR.md)

# Finite automata

A finite automaton reads a word one symbol at a time, remembers only which of finitely many states it is
in, and at the end says yes or no. The languages it can recognise are the regular languages, the same ones
regular expressions describe. Lexical analysers, text search and protocol checkers are finite automata,
and the algorithms of this note are how they are built: from an expression to a nondeterministic
automaton, to a deterministic one, to the smallest deterministic one.

**Before reading:** sets, the union and the product of sets; graphs, and breadth-first search; what a
word over an alphabet is.
**In this repository:** the [finite automata toolkit](../automata/README.md), whose command `fa` runs
every example below, and the [visualiser](../automata-visualiser/README.md), a page that draws the automata and
shows the runs one symbol at a time. The file names under `examples/` are those of the toolkit.

## Deterministic finite automata

A deterministic finite automaton (DFA) has a state for each thing worth remembering about the part of the
word read so far, and exactly one way to go on from each state with each symbol.

A DFA is a tuple $M = (Q, \Sigma, \delta, q_0, F)$: a finite set of states $Q$, an alphabet $\Sigma$, a
transition function $\delta : Q \times \Sigma \to Q$, a start state $q_0 \in Q$ and a set of accepting
states $F \subseteq Q$. The function extends to words:

$$
\hat\delta(q, \varepsilon) = q, \qquad \hat\delta(q, wa) = \delta(\hat\delta(q, w), a)
$$

and the language of $M$ is $`L(M) = \{\, w \in \Sigma^* \mid \hat\delta(q_0, w) \in F \,\}`$.

When $\delta$ is partial, a missing move stands for a move to a *dead state* that loops on every symbol and
never accepts. Adding that state makes the DFA *complete*; it accepts the same words.

### How it works

```text
state := q0
for each symbol a of w:
    if δ(state, a) is undefined: reject
    state := δ(state, a)
accept if state ∈ F
```

### Worked example

The espresso machine of `coffee-machine.fa` takes quarters $q$ and half coins $h$ and accepts when they add
up to exactly one real. Each state is the amount paid so far.

```mermaid
flowchart LR
    start(( )) --> broke((broke))
    broke -- q --> c25((c25))
    broke -- h --> c50((c50))
    c25 -- q --> c50
    c25 -- h --> c75((c75))
    c50 -- q --> c75
    c50 -- h --> espresso(((espresso)))
    c75 -- q --> espresso
```

On $qhq$: $\hat\delta(\text{broke}, q) = \text{c25}$, then $\delta(\text{c25}, h) = \text{c75}$, then
$\delta(\text{c75}, q) = \text{espresso} \in F$, so $qhq$ is accepted. On $qhh$ the run reaches c75 and
finds no move on $h$: the word is rejected.

### Cost

One table look-up per symbol: $O(|w|)$ time and $O(1)$ extra space.

### In the code

`(*DFA).Run` and `(*DFA).Accepts` in [simulate.go](../automata/simulate.go). The DFA keeps one map per
state, `Delta[q][a]`, so a missing key is the dead state.

## Nondeterministic finite automata

A nondeterministic finite automaton (NFA) may have several moves, or none, for one state and symbol. It
accepts a word when *some* sequence of choices reads the whole word and ends in an accepting state. Guessing
makes many automata much smaller to write.

The only change to the definition is the transition function, which now returns a set of states:
$\delta : Q \times \Sigma \to 2^Q$. On words,

```math
\hat\delta(q, \varepsilon) = \{q\}, \qquad \hat\delta(q, wa) = \bigcup_{p \in \hat\delta(q, w)} \delta(p, a)
```

and $w \in L(M)$ when $\hat\delta(q_0, w) \cap F \neq \emptyset$.

### How it works

An NFA is run by following every choice at once: keep the set of states the automaton could be in.

```text
S := {q0}
for each symbol a of w:
    S := ⋃ { δ(p, a) : p ∈ S }
accept if S ∩ F ≠ ∅
```

### Worked example

Mingau the cat walks on a keyboard with the keys $m, e, o, w$. The NFA of `cat-on-keyboard.fa` accepts the
walks that type *meow* somewhere: in state idle it guesses, on each $m$, whether the meow starts there.

```mermaid
flowchart LR
    start(( )) --> idle((idle))
    idle -- "m, e, o, w" --> idle
    idle -- m --> m((m))
    m -- e --> me((me))
    me -- o --> meo((meo))
    meo -- w --> meow(((meow)))
    meow -- "m, e, o, w" --> meow
```

On $mmeow$ the sets are $`\{idle\} \xrightarrow{m} \{idle, m\} \xrightarrow{m} \{idle, m\}
\xrightarrow{e} \{idle, me\} \xrightarrow{o} \{idle, meo\} \xrightarrow{w} \{idle, meow\}`$, which
contains meow: accepted. `fa run --trace examples/cat-on-keyboard.fa mmeow` prints these sets.

### Cost

Each step may look at every move of every state of the set: $O(|w| \cdot |Q|^2)$ time and $O(|Q|)$ space.

## ε-moves and the ε-closure

An ε-NFA may also move without reading a symbol, on an ε-move. ε-moves glue automata together: an
optional part is an ε-move around it, a choice is two ε-moves into two automata.

The *ε-closure* $E(S)$ of a set of states is the smallest set that contains $S$ and, with each state $p$,
every state of $\delta(p, \varepsilon)$. A step of an ε-NFA reads a symbol and then closes:

```math
\hat\delta(S, a) = E\Big(\bigcup_{p \in S} \delta(p, a)\Big), \qquad \text{starting from } E(\{q_0\})
```

### How it works

The closure is a graph search that follows ε-edges only.

```text
closure := S; stack := S
while stack is not empty:
    p := pop(stack)
    for each t in δ(p, ε) not in closure:
        add t to closure; push t
return closure
```

### Worked example

Numbers on planet Zorg (`zorg-numbers.fa`) have an optional sign, bits and an optional fraction. The sign
is optional because of one ε-move from begin to sign.

```mermaid
flowchart LR
    start(( )) --> begin((begin))
    begin -- "+, -" --> sign((sign))
    begin -- ε --> sign
    sign -- "0, 1" --> int(((int)))
    int -- "0, 1" --> int
    int -- "." --> point((point))
    point -- "0, 1" --> frac(((frac)))
    frac -- "0, 1" --> frac
```

$`E(\{begin\}) = \{begin, sign\}`$, so the run of $1.$ goes $`\{begin, sign\} \xrightarrow{1} \{int\}
\xrightarrow{.} \{point\}`$ and stops there: point does not accept, and $1.$ is rejected. The run of
$-10.1$ ends in $`\{frac\}`$ and is accepted.

### In the code

`(*NFA).EpsilonClosure`, `Move` and `Trace` in [simulate.go](../automata/simulate.go); ε-moves are stored
under the key `Epsilon`, which is $-1$ and therefore never a symbol. `trace` in
[run.ts](../automata-visualiser/src/run.ts) gives the same sets to the page, which marks the states that only the
closure added apart from the ones that the symbol reached.

## The subset construction

Every ε-NFA has a DFA that accepts the same language. Its states are the sets of NFA states that the run
of the previous sections can be in.

```math
Q_D \subseteq 2^{Q_N}, \quad q_D = E(\{q_0\}), \quad
\delta_D(S, a) = E\Big(\bigcup_{p \in S} \delta_N(p, a)\Big), \quad
F_D = \{\, S \mid S \cap F_N \neq \emptyset \,\}
```

### How it works

Only the sets reachable from the start are built, with a work list:

```text
start := E({q0}); states := [start]
for each set S in states, in order:
    for each symbol a:
        T := E(move(S, a))
        if T is empty: no move              (the dead state)
        if T is not in states: append T     (a new DFA state)
        δD(S, a) := T
```

### Worked example

`fa determinize --trace examples/cat-on-keyboard.fa` lists every step. The first ones:

| DFA state | symbol | move | ε-closure | |
|---|---|---|---|---|
| $`\{idle\}`$ | $e$ | $`\{idle\}`$ | $`\{idle\}`$ | |
| $`\{idle\}`$ | $m$ | $`\{idle, m\}`$ | $`\{idle, m\}`$ | new |
| $`\{idle, m\}`$ | $e$ | $`\{idle, me\}`$ | $`\{idle, me\}`$ | new |
| $`\{idle, me\}`$ | $o$ | $`\{idle, meo\}`$ | $`\{idle, meo\}`$ | new |
| $`\{idle, meo\}`$ | $w$ | $`\{idle, meow\}`$ | $`\{idle, meow\}`$ | new |
| $`\{idle, meow\}`$ | $m$ | $`\{idle, meow, m\}`$ | $`\{idle, meow, m\}`$ | new |

The construction ends with 8 DFA states out of the $2^5 = 32$ possible sets: four before the meow is seen,
and four after it, which still track a meow in progress although it no longer matters. The next section
removes that waste.

### Cost

There can be up to $2^{|Q_N|}$ DFA states, and some languages need them all. The NFA of
`third-from-last.fa` has 4 states and accepts the bit strings whose third symbol from the end is 1. Any DFA
for it needs at least $2^3 = 8$ states: take two different words $x \neq y$ of length 3, and a position
$i$ where they differ, say $x_i = 1$ and $y_i = 0$; then $x0^{i-1}$ is accepted and $y0^{i-1}$ is not, so no
DFA can be in the same state after $x$ and after $y$. Each step of the construction costs
$O(|Q_N|^2)$, so the whole is $O(2^{|Q_N|} \cdot |\Sigma| \cdot |Q_N|^2)$ in the worst case; in practice
the reachable sets are few.

### In the code

`Determinize` and `DeterminizeTrace` in [subset.go](../automata/subset.go). A DFA state is named after its
set, as in `{idle,m}`.

## Minimisation

Two states are *equivalent* when no word tells them apart:

```math
p \equiv q \iff \forall w \in \Sigma^* : \big(\hat\delta(p, w) \in F \iff \hat\delta(q, w) \in F\big)
```

Merging equivalent states, after removing those the start cannot reach, gives the smallest complete DFA for
the language. It is unique up to the names of the states (the Myhill–Nerode theorem), so two automata
accept the same language exactly when their minimal DFAs are the same up to renaming.

### How it works

Moore's partition refinement computes $\equiv$ as the limit of $\equiv_k$, "no word of length $k$ or less
tells them apart":

```math
p \equiv_0 q \iff (p \in F \iff q \in F), \qquad
p \equiv_{k+1} q \iff p \equiv_k q \;\wedge\; \forall a \in \Sigma : \delta(p, a) \equiv_k \delta(q, a)
```

```text
complete the DFA and keep the reachable states
P := { F, Q \ F }
repeat:
    split every block, putting two states together only if,
    on every symbol, they move into the same block
until no block splits
each block is a state of the minimal DFA
```

Each round splits at least one block, so there are at most $|Q|$ rounds.

### Worked example

The 8-state DFA of the cat, with $`A = \{idle\}`$, $`B = \{idle, m\}`$, $`C = \{idle, me\}`$,
$`D = \{idle, meo\}`$ and $E$ to $H$ the four accepting sets (`fa minimize --trace`):

| round | partition | why |
|---|---|---|
| 0 | $`\{A, B, C, D\}\ \{E, F, G, H\}`$ | accepting or not |
| 1 | $`\{A, B, C\}\ \{D\}\ \{E, F, G, H\}`$ | on $w$, $D$ goes into the accepting block and the others do not |
| 2 | $`\{A, B\}\ \{C\}\ \{D\}\ \{E, F, G, H\}`$ | on $o$, $C$ goes to $D$'s block |
| 3 | $`\{A\}\ \{B\}\ \{C\}\ \{D\}\ \{E, F, G, H\}`$ | on $e$, $B$ goes to $C$'s block |

Round 4 splits nothing, so the minimal DFA has 5 states: one for "no part of meow yet", one each for $m$,
$me$ and $meo$, and one for "meow seen". The turnstile of `turnstile.fa` stops after round 0: its four
states make two blocks, $`\{locked, relocked\}`$ and $`\{open, tipped\}`$.

```mermaid
flowchart LR
    start(( )) --> L(("{locked,relocked}"))
    L -- c --> O((("{open,tipped}")))
    L -- p --> L
    O -- c --> O
    O -- p --> L
```

### Cost

A round compares each state's moves: $O(|Q| \cdot |\Sigma|)$ with hashing, for $O(|Q|^2 \cdot |\Sigma|)$
in all. Hopcroft's algorithm splits more cleverly, always processing the smaller half of a split block, and
runs in $O(|\Sigma| \cdot |Q| \log |Q|)$.

### In the code

`Minimize`, `MinimizeComplete` and `MinimizeTrace` in [minimize.go](../automata/minimize.go). The result is
renumbered in breadth-first order from the start, symbols in alphabet order, so equal languages give equal
tables. States with different tags start in different blocks.

## Regular expressions and Thompson's construction

A regular expression describes a language with three operators over symbols, $\varepsilon$ and
$\emptyset$:

```math
L(r \mid s) = L(r) \cup L(s), \qquad L(rs) = \{\, xy \mid x \in L(r),\ y \in L(s) \,\}, \qquad
L(r^*) = \bigcup_{i \ge 0} L(r)^i
```

with $`r^+ = rr^*`$ and $r? = r \mid \varepsilon$. The star binds tightest, then concatenation, then union:
$`ab^* \mid c`$ is $`(a(b^*)) \mid c`$.

### How it works

Thompson's construction builds an ε-NFA by induction on the expression. Every fragment has one entry $i$
and one exit $f$, and no move leaves $f$:

- a symbol $a$: $i \xrightarrow{a} f$; $\varepsilon$: $i \xrightarrow{\varepsilon} f$; $\emptyset$: $i$ and
  $f$ with no move;
- $r \mid s$: $i \xrightarrow{\varepsilon}$ the entries of $r$ and $s$, their exits
  $\xrightarrow{\varepsilon} f$;
- $rs$: the exit of $r$ $\xrightarrow{\varepsilon}$ the entry of $s$;
- $`r^*`$: $i \xrightarrow{\varepsilon}$ the entry of $r$ and $i \xrightarrow{\varepsilon} f$; the exit of $r$
  $\xrightarrow{\varepsilon}$ the entry of $r$ and $\xrightarrow{\varepsilon} f$. $r^+$ leaves out
  $i \to f$, and $r?$ leaves out the way back.

### Worked example

$`(a \mid b)^*`$ gives eight states (`fa regex --table '(a|b)*'`): $q_0, q_7$ for the star, $q_1, q_6$ for the
union, and $q_2 q_3$, $q_4 q_5$ for the symbols.

```mermaid
flowchart LR
    start(( )) --> q0((q0))
    q0 -- ε --> q1((q1))
    q0 -- ε --> q7(((q7)))
    q1 -- ε --> q2((q2))
    q1 -- ε --> q4((q4))
    q2 -- a --> q3((q3))
    q4 -- b --> q5((q5))
    q3 -- ε --> q6((q6))
    q5 -- ε --> q6
    q6 -- ε --> q1
    q6 -- ε --> q7
```

For $`(a \mid b)^*abb`$ the construction gives 14 states, the subset construction 5 and minimisation 4:
`fa regex --to min '(a|b)*abb'`.

### Cost

Each symbol and operator adds at most two states and four moves, so an expression of length $n$ gives an
ε-NFA with $O(n)$ states and moves, in $O(n)$ time.

### In the code

`ParseRegex` (a recursive-descent parser, one function per precedence level) in
[regex.go](../automata/regex.go), and `Thompson` in [thompson.go](../automata/thompson.go).

## Closure properties

Regular languages are closed under union, concatenation, star, complement and intersection: from automata
for $L_1$ and $L_2$ these build an automaton for the result.

- **Union, concatenation, star** use ε-moves, as Thompson's construction does, but on whole automata: a new
  start with ε-moves to both starts; ε-moves from the accepting states of the first to the start of the
  second; a new accepting start, with ε-moves into the automaton and back from its accepting states.
- **Complement** swaps accepting and rejecting states of a *complete* DFA: $F' = Q \setminus F$.
- **Intersection** runs two complete DFAs side by side, the *product construction*:

$$
Q = Q_A \times Q_B, \qquad \delta\big((p, q), a\big) = \big(\delta_A(p, a), \delta_B(q, a)\big), \qquad
F = F_A \times F_B
$$

  Other choices of $F$ give the union ($p \in F_A$ or $q \in F_B$) and the difference ($p \in F_A$ and
  $q \notin F_B$).

### Worked example

The product of the espresso machine and `even-quarters.fa`, which counts quarters modulo 2, starts at
(broke, even); on $q$ it goes to (c25, odd), on $h$ to (c50, even). Its only accepting pair is
(espresso, even). The difference — paid one real with an odd number of quarters — has no accepting pair
at all: $25k + 50m = 100$ forces $k$ to be even. `fa difference examples/coffee-machine.fa
examples/even-quarters.fa --table` shows the 7 pairs and 0 accepting states.

### In the code

`Union`, `Concat`, `Star`, `Complement`, `Intersect`, `Difference` and `Product` in
[ops.go](../automata/ops.go).

## From a DFA back to an expression

State elimination turns a DFA into a regular expression. Label edges with expressions instead of symbols,
add a new start $s$ with $s \xrightarrow{\varepsilon} q_0$ and a new final state $f$ with
$p \xrightarrow{\varepsilon} f$ for every $p \in F$. Then remove the old states one at a time; removing $k$
replaces every path $p \to k \to q$:

```math
R'_{pq} = R_{pq} \;\big|\; R_{pk} \, R_{kk}^* \, R_{kq}
```

When only $s$ and $f$ are left, $R_{sf}$ is the expression.

### Worked example

`even-quarters.fa` has states even (start, accepting) and odd, with $`\text{even} \xrightarrow{q}
\text{odd}`$, $\text{even} \xrightarrow{h} \text{even}$, $\text{odd} \xrightarrow{h} \text{odd}$ and
$\text{odd} \xrightarrow{q} \text{even}$. Removing odd turns the path even → odd → even into $`qh^*q`$, so
$`R_{\text{even},\text{even}} = h \mid qh^*q`$. Removing even turns $s \to \text{even} \to f$ into
$`\varepsilon\,(h \mid qh^*q)^*\,\varepsilon`$:

```math
(h \mid qh^*q)^*
```

which is what `fa toregex examples/even-quarters.fa` prints. The order of removal changes the expression
but not its language; the toolkit removes first the state with the fewest paths through it.

## Equivalence and a witness

Two DFAs accept the same language when no reachable pair of their product has one accepting state and one
rejecting state. A breadth-first search over the pairs finds such a pair, if there is one, by a shortest
word. For $`a^*b^*`$ and $`(ab)^*`$ the pair after $\varepsilon$ accepts on both sides, and after $a$ the first
accepts and the second does not: $a$ is the witness (`fa equiv 're:a*b*' 're:(ab)*'`).

## Where regular languages end

An automaton has finitely many states, so what it remembers about a word is one of finitely many things. A language that
needs more is not regular. There are two ways to turn that into a proof.

**The pumping lemma.** If $L$ is regular, there is a $p$ such that every $w \in L$ with $|w| \geq p$ splits as $w = xyz$,
with $|xy| \leq p$ and $y \neq \varepsilon$, and

```math
xy^iz \in L \quad\text{for every } i \geq 0
```

Take $p$ as the number of states of a DFA for $L$. After each of the first $p$ symbols of $w$, and before the first one,
the DFA is in some state. Those are $p + 1$ moments and $p$ states, so a state comes twice. What was read between the two
moments is $y$: it leads from a state to itself, and can be read any number of times, or none.

To show that a language is *not* regular, suppose that it is, and look for a contradiction: for whatever $p$, a word
$w \in L$ with at least $p$ symbols that no split can save.

**Prefixes to tell apart.** Two words $x$ and $y$ are *told apart* by $z$ when one of $xz$ and $yz$ is in $L$ and the other
is not. Words that lead a DFA to the same state are never told apart, so $n$ words that are told apart two by two need $n$
states, and infinitely many of them leave no DFA. The converse is also true: when there are only finitely many classes of
words that nothing tells apart, the classes are the states of a DFA, and it is the minimal one. That is the theorem of
Myhill and Nerode, and the refinement of [Minimisation](#minimisation) looks for the words $z$ from the shortest on.

### Worked example

A café stacks its cups in squares, so the good numbers of cups are 0, 1, 4, 9 and so on. The language
$`\{\, c^{n^2} \mid n \geq 0 \,\}`$ is not regular.

*With the lemma.* For a number $p$, which is at least 1, take $w = c^{p^2}$. A split gives $y = c^k$ with
$1 \leq k \leq p$, and $xy^2z$ has $p^2 + k$ cups. But

```math
p^2 < p^2 + k \leq p^2 + p < p^2 + 2p + 1 = (p + 1)^2
```

and there is no square between two squares in a row. So $xy^2z$ is not in the language, for any split.

*With prefixes.* Take $c^{m^2}$ and $c^{n^2}$ with $m < n$, and add $2m + 1$ cups to each. The first becomes $(m + 1)^2$, a
square. The second becomes $n^2 + 2m + 1$, which is more than $n^2$ and less than $(n + 1)^2$, and is not. So no two of the
words $\varepsilon, c, c^4, c^9, \dots$ can share a state.

A language can also be shown not to be regular by what it would give: if $L$ were regular, its complement, or its
intersection with a regular language, would be too, and one of those may be known not to be. The
[solved exercises](../exercises/regular-languages.md#r7-a-gate-without-a-limit) have the three ways at work.

## Drawing an automaton

A drawing of an automaton is a graph on a plane, and the same automaton has good and bad ones. A reader follows the
arrows from the start, so a drawing helps when the arrows mostly go the same way, few of them cross, and nothing is on
top of anything else. Drawing in *layers* goes after these one at a time:

1. put each state in a column;
2. order the states of each column;
3. choose a curve for each arrow, and then a place for its label.

The column of a state is its distance from the start, the number of moves on a shortest path from $q_0$ to it:

```math
\text{column}(q) = \min \{\, |w| : w \text{ is a path of moves from } q_0 \text{ to } q \,\}
```

No move skips a column forwards: a move from column $i$ goes at most to column $i + 1$. The moves that go back, the
ones inside a column and the loops are still there, and they need curves.

Only the order inside the columns decides which arrows between two neighbouring columns cross. If $\pi(q)$ is the place
of a state in its column, the arrows $p \to q$ and $p' \to q'$ between the same two columns cross when

```math
\big(\pi(p) - \pi(p')\big) \cdot \big(\pi(q) - \pi(q')\big) < 0
```

### How it works

Trying every order of every column takes a time that grows with the factorials of their sizes. The *barycentre* rule of
Sugiyama, Tagawa and Toda gets a good order fast: a state goes to the mean place of its neighbours in the column beside.
The columns are swept forwards and back, and the best order seen is kept.

```text
column := distance from the start, by breadth-first search
best := the columns in the order of the search
repeat a few times, forwards and back:
    for each column, beside one that was just ordered:
        place(q) := mean of π(p) over the neighbours p of q in that column
        sort the column by place
    if fewer arrows cross than in best: best := the columns
```

The curves are chosen by cost. Each arrow has a short list of them, from the straight line to wide bends, and pays for
bending, for running over a state and for coming close to another arrow. When there is a move in each direction between
two states, each arrow bends to its own left, so the two are never on each other.

### Worked example

In the espresso machine the distances are 0 for broke, 1 for c25 and c50, and 2 for c75 and espresso. Take the last two
columns in the order c25, c50 and espresso, c75. Three moves go between them:

| move | $\pi$ on the left | $\pi$ on the right |
|---|---|---|
| c25 → c75 | 1 | 2 |
| c50 → c75 | 2 | 2 |
| c50 → espresso | 2 | 1 |

The first and the last cross, because $(1 - 2) \cdot (2 - 1) < 0$. Now each state of the last column goes to the mean
place of its neighbours: espresso has only c50, at 2, and c75 has c25 and c50, at $(1 + 2) / 2 = 1.5$. The order becomes
c75, espresso, and nothing crosses. The other moves on $q$, c25 → c50 and c75 → espresso, stay inside their columns, as
vertical arrows.

### Cost

The search looks at each of the $m$ arrows once, and a sweep sorts the columns, in $O(m + |Q| \log |Q|)$. Counting the
crossings by pairs costs $O(m^2)$ for each sweep. The choice of the curves compares each arrow with what is close to it,
which is the slow part for many arrows; by then the drawing is of little help to a reader too, and a table says more.

### In the code

`columnsOf`, `order` and `chooseArrows` in [layout.ts](../automata-visualiser/src/layout.ts). The states that the start
cannot reach go one column before the states they move to. `fa dot` leaves the drawing to Graphviz, which also works in
layers.

## Common mistakes

- **Complementing an incomplete or nondeterministic automaton.** Swapping $F$ in a DFA with missing moves
  forgets the dead state, which should become accepting; in an NFA it does not complement at all. Complete
  and determinise first.
- **Forgetting the ε-closure of the start.** The start set of an ε-NFA is $`E(\{q_0\})`$, not $`\{q_0\}`$; with
  `zorg-numbers.fa` the word $1$ would be rejected.
- **Closing before the move instead of after.** A step is $E(\text{move}(S, a))$. Closing only the old set
  misses the states reached by ε right after reading $a$.
- **Minimising without removing unreachable states.** They may survive as extra blocks.
- **Reading $`ab^*`$ as $`(ab)^*`$.** The star applies to the atom before it.
- **Choosing the split in the pumping lemma.** The word is yours to choose, and the split is not: the argument has to work
  for all of them. And the lemma only goes one way. A language that can be pumped may still not be regular.

## Check yourself

1. Why does the DFA of the cat need 8 states before minimisation and only 5 after? Which information do the
   4 extra states keep?
2. Draw the ε-NFA that Thompson's construction gives for $ab \mid c$, and count its states. Check with
   `fa regex --table 'ab|c'`.
3. Write an NFA for "the second symbol from the end is 1" and predict the size of its minimal DFA. Check
   with `fa minimize --table`.
4. Show that the complement of $`L(a^*)`$ over $`\{a, b\}`$ is $`L((a \mid b)^* b (a \mid b)^*)`$ with
   `fa equiv`, using `fa complement --alphabet ab 're:a*'` saved to a file.
5. Remove the states of `turnstile.fa` by hand in the other order from the one `fa toregex` uses. Is the
   expression the same? Is the language?
6. Put the states of `turnstile.fa` in columns. Why can no two arrows between neighbouring columns cross there, and
   which arrows need a curve? Compare your drawing with the one of the visualiser.

Eight more, solved step by step, are in [Regular languages: solved exercises](../exercises/regular-languages.md).

## References

- MENEZES, P. B. *Linguagens formais e autômatos*. 5. ed. Bookman, 2008. A course text in Portuguese on
  finite automata, regular expressions and their equivalence.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. *Computability, Complexity, and Languages*. 2. ed. Academic Press,
  1994. Regular languages and finite automata within computability theory.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. *Communications of the ACM*,
  11(6), 1968. DOI 10.1145/363347.363387. The construction from expressions to automata.
- HOPCROFT, J. E. An n log n algorithm for minimizing states in a finite automaton. 1971. DOI
  10.1016/B978-0-12-417750-5.50022-1. The faster minimisation mentioned above.
- SUGIYAMA, K.; TAGAWA, S.; TODA, M. Methods for Visual Understanding of Hierarchical System Structures. *IEEE
  Transactions on Systems, Man, and Cybernetics*, 11(2), 1981. DOI 10.1109/TSMC.1981.4308636. Drawing in layers, with
  the barycentre rule.

The full list is in the [theory of computation references](../../docs/references/theory-of-computation.md).
