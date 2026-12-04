**English** · [Português](regular-languages.pt-BR.md)

# Regular languages: solved exercises

Eight exercises on finite automata and regular expressions, from building an automaton to showing that there is
none. The ideas are explained in [Finite automata](../notes/finite-automata.md). The blocks that begin with `$`
show commands of the [finite automata toolkit](../automata/README.md) and what they print; the
[index](README.md#how-to-run) says how to run them. In the drawings, the arrow from the small empty
circle leads to the start state, and a double circle is an accepting state.

## R1. The gate between the lake and the lawn

The gate of the Parque das Capivaras writes one letter each time a capybara goes by: $o$ when it goes out to the
lawn, and $i$ when it comes back in to the lake. The lawn has room for two. The day begins with everybody in the
lake, and has to end that way. Build a DFA for the records that a day can have, prove that it is right, and show
that no smaller one will do. How many states does a lawn for $k$ capybaras need?

### Solution

**What to remember.** The past matters only through how many capybaras are on the lawn. That is a number from 0 to
2, and there is one state for each.

<!-- drawing: regular/lake-gate.fa -->
```mermaid
flowchart LR
    start(( )) --> none((("none")))
    one(("one"))
    two(("two"))
    none -- "o" --> one
    one -- "i" --> none
    one -- "o" --> two
    two -- "i" --> one
```

A missing arrow, such as $i$ with nobody on the lawn, stands for a move to a dead state that never accepts.

**Why it is right.** For a word $w$, let $d(w)$ be the number of $o$ minus the number of $i$. A record is possible
when $0 \leq d(u) \leq 2$ for each prefix $u$ of $w$, and $d(w) = 0$. The automaton keeps this promise:

> after reading $w$, it is in the state of the number $n$ if and only if every prefix $u$ of $w$ has
> $0 \leq d(u) \leq 2$, and $d(w) = n$.

The proof is by induction on the length of $w$. For $\varepsilon$, the start state is the one of 0, and
$d(\varepsilon) = 0$. Suppose it for $w$, and read one more symbol. On $o$ the state goes from $n$ to $n + 1$, and
$d(wo) = d(w) + 1$. With $n = 2$ the arrow is missing, and it has to be: $d(wo) = 3$. On $i$ it is the same, one
down, and the arrow is missing for $n = 0$. Only the state of 0 accepts, so a word is accepted exactly when it is a
possible record.

**Why no smaller one will do.** If two words $x$ and $y$ lead a DFA to the same state, then $xz$ and $yz$ also do,
for every $z$, and both are accepted or both are rejected. So, when some $z$ has $xz$ accepted and $yz$ rejected,
$x$ and $y$ need different states. For the words $\varepsilon$, $o$, $oo$ and $ooo$:

| | $o$ | $oo$ | $ooo$ |
|---|---|---|---|
| $\varepsilon$ | $\varepsilon$ | $\varepsilon$ | $\varepsilon$ |
| $o$ | | $i$ | $i$ |
| $oo$ | | | $ii$ |

Each cell has a $z$ that tells its row and its column apart: $o \cdot i$ is accepted, and $oo \cdot i$ is not. The
four words need four states: the three of the drawing and the dead one. For a lawn with room for $k$, the same
argument with $\varepsilon, o, o^2, \dots, o^{k+1}$ and $z = i^n$ gives $k + 2$ states, with the dead one counted,
and the automaton that counts up to $k$ has that many.

### With the tools

The file is [regular/lake-gate.fa](regular/lake-gate.fa).

```text
$ fa run regular/lake-gate.fa '' oi ooiioi ooo oii oio
  ε       ✔ accepted
  oi      ✔ accepted
  ooiioi  ✔ accepted
  ooo     ✘ rejected
  oii     ✘ rejected
  oio     ✘ rejected

$ fa minimize --trace regular/lake-gate.fa
round 0: {none} {dead,one,two}
round 1: {none} {dead,two} {one}
round 2: {none} {dead} {one} {two}
no block splits any further: each block is one state of the minimal DFA
⋮
```

The refinement of the partition finds the same differences: round 0 puts apart what $\varepsilon$ tells apart,
round 1 what one symbol tells apart, and round 2 what $ii$ does. No two states are left together.

## R2. The alarm of the macaws

The macaws of the park say $a$ or $r$, all day long. An alarm goes off when somebody says the same thing twice in a
row, and it stays on. Write an NFA for the words that set it off, turn it into a DFA with the subset construction,
and minimise the DFA.

### Solution

**The NFA**, in [regular/alarm.fa](regular/alarm.fa), waits in *calm* and guesses, at some cry, that it is the first of
two equal ones.

<!-- drawing: regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> calm(("calm"))
    s2(("heard-a"))
    s3(("heard-r"))
    alarm((("alarm")))
    calm -- "a, r" --> calm
    calm -- "a" --> s2
    calm -- "r" --> s3
    s2 -- "a" --> alarm
    s3 -- "r" --> alarm
    alarm -- "a, r" --> alarm
```

**The subset construction** follows all the guesses at once. Each state of the DFA is the set of states where the
NFA can be. From $`\{calm\}`$, the symbol $a$ leads to $`\{calm, heard\text{-}a\}`$. From there, another $a$ goes
from *calm* to *calm* and *heard-a*, and from *heard-a* to *alarm*: three states in one set. The symbol $r$ goes
from *calm* to *calm* and *heard-r*, and from *heard-a* nowhere. The same steps for each new set end with five:

```text
$ fa determinize --trace regular/alarm.fa
start: ε-closure({calm}) = {calm}
⋮
```

<!-- drawing: dfa regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> s0(("{calm}"))
    s1(("{calm,heard-a}"))
    s2(("{calm,heard-r}"))
    s3((("{calm,alarm,heard-a}")))
    s4((("{calm,alarm,heard-r}")))
    s0 -- "a" --> s1
    s0 -- "r" --> s2
    s1 -- "a" --> s3
    s1 -- "r" --> s2
    s2 -- "a" --> s1
    s2 -- "r" --> s4
    s3 -- "a" --> s3
    s3 -- "r" --> s4
    s4 -- "a" --> s3
    s4 -- "r" --> s4
```

**The minimisation** begins with two blocks, the sets that accept and the others. The two sets with *alarm* never
leave their block, with any symbol, so nothing tells them apart. The other three split in the first round: $a$
takes only $`\{calm, heard\text{-}a\}`$ to the accepting block, and $r$ takes only $`\{calm, heard\text{-}r\}`$.

```text
$ fa minimize --trace regular/alarm.fa
round 0: {{calm},{calm,heard-a},{calm,heard-r}} {{calm,alarm,heard-a},{calm,alarm,heard-r}}
round 1: {{calm}} {{calm,heard-a}} {{calm,heard-r}} {{calm,alarm,heard-a},{calm,alarm,heard-r}}
no block splits any further: each block is one state of the minimal DFA

kind     dfa
alphabet a r
states   {calm} {calm,heard-a} {calm,heard-r} {calm,alarm,heard-a}+1
start    {calm}
accept   {calm,alarm,heard-a}+1
{calm}                 a -> {calm,heard-a}
{calm}                 r -> {calm,heard-r}
{calm,heard-a}         a -> {calm,alarm,heard-a}+1
{calm,heard-a}         r -> {calm,heard-r}
{calm,heard-r}         a -> {calm,heard-a}
{calm,heard-r}         r -> {calm,alarm,heard-a}+1
{calm,alarm,heard-a}+1 a -> {calm,alarm,heard-a}+1
{calm,alarm,heard-a}+1 r -> {calm,alarm,heard-a}+1
```

<!-- drawing: min regular/alarm.fa -->
```mermaid
flowchart LR
    start(( )) --> q0(("q0"))
    q1(("q1"))
    q2(("q2"))
    q3((("q3")))
    q0 -- "a" --> q1
    q0 -- "r" --> q2
    q1 -- "a" --> q3
    q1 -- "r" --> q2
    q2 -- "a" --> q1
    q2 -- "r" --> q3
    q3 -- "a, r" --> q3
```

The four states say what matters about the past: no cry yet, the last one was $a$, the last one was $r$, and the
alarm is on. The five sets of the construction remembered the last cry also after the alarm, when nobody asks any
more.

**An expression for the same words** comes from the NFA, read as a path: anything, two equal cries, anything.

```text
$ fa equiv regular/alarm.fa 're:(a|r)*(aa|rr)(a|r)*'
✔ equivalent: both accept the same words
```

## R3. Coffees with and without milk

At Café Quântico the orders of a morning are written in a row: $c$ for a coffee, and $cm$ for a coffee with milk. The
expression is $`(c \mid cm)^*`$. Go from it to the minimal DFA, one construction at a time. Then go back from the DFA
to an expression with equations, instead of the elimination of states.

### Solution

**From the expression to an ε-NFA.** Thompson's construction gives two states to each symbol, two to the union and
two to the star, and one ε-move to the concatenation: ten states.

<!-- drawing: regex '(c|cm)*' -->
```mermaid
flowchart LR
    start(( )) --> q0(("q0"))
    q1(("q1"))
    q9((("q9")))
    q2(("q2"))
    q4(("q4"))
    q3(("q3"))
    q5(("q5"))
    q8(("q8"))
    q6(("q6"))
    q7(("q7"))
    q0 -- "ε" --> q1
    q0 -- "ε" --> q9
    q1 -- "ε" --> q2
    q1 -- "ε" --> q4
    q2 -- "c" --> q3
    q4 -- "c" --> q5
    q3 -- "ε" --> q8
    q5 -- "ε" --> q6
    q8 -- "ε" --> q1
    q8 -- "ε" --> q9
    q6 -- "m" --> q7
    q7 -- "ε" --> q8
```

**From the ε-NFA to a DFA.** The ε-closure of $q_0$ is $`\{q_0, q_1, q_2, q_4, q_9\}`$: the beginning of each
order, and the end. Three sets are enough.

```text
$ fa regex --to dfa --table '(c|cm)*'
dfa · 3 states, 3 accepting · alphabet {c, m}

  state                        │ c                           m
  ─────────────────────────────┼────────────────────────────────────────────────
  →* {q0,q1,q2,q4,q9}          │ {q1,q2,q3,q4,q5,q6,q8,q9}   ·
   * {q1,q2,q3,q4,q5,q6,q8,q9} │ {q1,q2,q3,q4,q5,q6,q8,q9}   {q1,q2,q4,q7,q8,q9}
   * {q1,q2,q4,q7,q8,q9}       │ {q1,q2,q3,q4,q5,q6,q8,q9}   ·
```

After a $c$ the automaton is at two places, the end of a coffee and the middle of a coffee with milk. The next
symbol says which.

**From the DFA to the minimal one.** All three sets accept. What makes a difference is the missing arrow: the second
set has a move on $m$, and the other two have none. These two also agree on $c$, so they are one state.

<!-- drawing: regular/coffee-and-milk.fa -->
```mermaid
flowchart LR
    start(( )) --> fresh((("fresh")))
    poured((("poured")))
    fresh -- "c" --> poured
    poured -- "c" --> poured
    poured -- "m" --> fresh
```

**Back, with equations.** Let $F$ be the words that lead from *fresh* to an accepting state, and $P$ those that lead
there from *poured*. Each arrow is a term: from *fresh* the word is $c$ and then a word of $P$, or it is
$\varepsilon$, since *fresh* accepts.

```math
F = cP \mid \varepsilon \qquad\qquad P = cP \mid mF \mid \varepsilon
```

To solve them, one rule is enough. **Arden's rule**: if $\varepsilon \notin A$, the only solution of
$X = AX \mid B$ is $`X = A^*B`$.

- It is a solution: $`A^*B = AA^*B \mid B`$, since a word of $`A^*`$ is empty or begins with a word of $A$.
- Any solution $X$ has every word of $`A^*B`$: it has those of $B$, and, with those of $A^nB$, it has those of
  $A^{n+1}B$.
- No solution $X$ has other words. Take a shortest word $w \in X$ that is not in $`A^*B`$. It is not in $B$, so
  $w = ax$ with $a \in A$ and $x \in X$. As $a$ is not empty, $x$ is shorter than $w$, so $`x \in A^*B`$, and then
  $`w \in A^*B`$ too.

In the equation of $P$, take $A = c$ and $B = mF \mid \varepsilon$:

```math
P = c^*(mF \mid \varepsilon)
```

Put it in the equation of $F$, and write $c^+$ for $`cc^*`$:

```math
F = cc^*(mF \mid \varepsilon) \mid \varepsilon = c^+mF \mid c^+ \mid \varepsilon = c^+mF \mid c^*
```

Now $A = c^+m$ and $`B = c^*`$, and the rule gives

```math
F = (c^+m)^* c^*
```

Read it again: the morning is cut after each coffee with milk, and what is left at the end is black.

### With the tools

The file is [regular/coffee-and-milk.fa](regular/coffee-and-milk.fa). `fa toregex` eliminates states, and gets to
the same expression.

```text
$ fa equiv regular/coffee-and-milk.fa 're:(c|cm)*'
✔ equivalent: both accept the same words

$ fa equiv regular/coffee-and-milk.fa 're:(c+m)*c*'
✔ equivalent: both accept the same words

$ fa toregex regular/coffee-and-milk.fa
(c+m)*c*
```

## R4. The secret knock

The armadillos open the burrow to those who know the knock, a word of knocks $k$ and pauses $p$. It begins with a
knock and ends with a knock, and it never has two pauses in a row, or the armadillo at the door falls asleep. Build
the automaton from one automaton for each rule.

### Solution

**The first rule** is easy to say with a DFA. A word is right while the last symbol is $k$.

<!-- drawing: regular/knock-to-knock.fa -->
```mermaid
flowchart LR
    start(( )) --> silence(("silence"))
    knock((("knock")))
    pause(("pause"))
    silence -- "k" --> knock
    knock -- "k" --> knock
    knock -- "p" --> pause
    pause -- "k" --> knock
    pause -- "p" --> pause
```

**The second rule** is easier to say backwards: an NFA finds the words that *have* two pauses in a row.

<!-- drawing: regular/long-pause.fa -->
```mermaid
flowchart LR
    start(( )) --> listen(("listen"))
    yawn(("yawn"))
    asleep((("asleep")))
    listen -- "k, p" --> listen
    listen -- "p" --> yawn
    yawn -- "p" --> asleep
    asleep -- "k, p" --> asleep
```

What is needed is the complement, and here is a trap. Exchanging the accepting states of this NFA gives an automaton
that accepts *listen* and *yawn*. The run that stays in *listen* reads any word, so that automaton accepts
everything, $pp$ included. An NFA accepts when *some* run does, and "some run does not accept" is not the opposite of
"some run accepts". In a complete DFA there is one run for each word, and there the exchange is right. So: first the
subset construction, then the exchange.

```text
$ fa complement --table regular/long-pause.fa
dfa · 4 states, 2 accepting · alphabet {k, p}

  state                   │ k                 p
  ────────────────────────┼───────────────────────────────────────
  →* {listen}             │ {listen}          {listen,yawn}
   * {listen,yawn}        │ {listen}          {listen,asleep,yawn}
     {listen,asleep,yawn} │ {listen,asleep}   {listen,asleep,yawn}
     {listen,asleep}      │ {listen,asleep}   {listen,asleep,yawn}
```

Two pauses lead to $`\{listen, asleep, yawn\}`$, and from there no state accepts. Without these two states, and with
shorter names, it is [regular/no-long-pause.fa](regular/no-long-pause.fa):

<!-- drawing: regular/no-long-pause.fa -->
```mermaid
flowchart LR
    start(( )) --> awake((("awake")))
    yawn((("yawn")))
    awake -- "k" --> awake
    awake -- "p" --> yawn
    yawn -- "k" --> awake
```

**Both rules at once** are the product. A state is a pair, with one state of each automaton, the dead ones included,
and it accepts when both do. There are $4 \cdot 3 = 12$ pairs, and eight can be reached.

```text
$ fa intersect --table regular/knock-to-knock.fa regular/no-long-pause.fa
dfa · 8 states, 1 accepting · alphabet {k, p}

  state              │ k               p
  ───────────────────┼─────────────────────────────
  →  (silence,awake) │ (knock,awake)   (dead,yawn)
   * (knock,awake)   │ (knock,awake)   (pause,yawn)
     (dead,yawn)     │ (dead,awake)    (dead,dead)
     (pause,yawn)    │ (knock,awake)   (pause,dead)
     (dead,awake)    │ (dead,awake)    (dead,yawn)
     (dead,dead)     │ (dead,dead)     (dead,dead)
     (pause,dead)    │ (knock,dead)    (pause,dead)
     (knock,dead)    │ (knock,dead)    (pause,dead)
```

Five of the eight lead nowhere: a word that began with a pause, or that had two in a row, has no cure. Three are
left: (silence, awake), (knock, awake) and (pause, yawn). The first and the last wait for a knock and take nothing
else, so they are the same state.

<!-- drawing: regular/secret-knock.fa -->
```mermaid
flowchart LR
    start(( )) --> wait(("wait"))
    knock((("knock")))
    wait -- "k" --> knock
    knock -- "k" --> knock
    knock -- "p" --> wait
```

The file is [regular/secret-knock.fa](regular/secret-knock.fa), and the expression can be read from the drawing: a
knock, and then knocks with one pause or none before each, $`k(p?k)^*`$.

### With the tools

```text
$ fa equiv regular/secret-knock.fa 're:k(p?k)*'
✔ equivalent: both accept the same words

$ fa run regular/secret-knock.fa k kpk kkpkk kppk pk ''
  k      ✔ accepted
  kpk    ✔ accepted
  kkpkk  ✔ accepted
  kppk   ✘ rejected
  pk     ✘ rejected
  ε      ✘ rejected
```

The first rule is in [regular/knock-to-knock.fa](regular/knock-to-knock.fa) and the opposite of the second in
[regular/long-pause.fa](regular/long-pause.fa).

## R5. The numbers of Zorg, read backwards

On planet Zorg the numbers are in binary, and nobody agreed on the side from which to read them. The queue at the
clinic calls the multiples of 3, and no one ever complained. The queue at the bank calls the multiples of 5, and
there are fights every day. Explain with automata.

### Solution

**The multiples, from left to right.** If the bits read so far are the number $n$, one more bit $b$ makes it
$2n + b$. Only the remainder matters, so the DFA for the multiples of $m$ has the states $0, \dots, m - 1$, which the
files call *r0*, *r1* and so on, and the moves

```math
\delta(r, b) = (2r + b) \bmod m
```

and the state 0 is the start and the only one that accepts. For $m = 3$:

<!-- drawing: regular/multiples-of-3.fa -->
```mermaid
flowchart LR
    start(( )) --> r0((("r0")))
    r1(("r1"))
    r2(("r2"))
    r0 -- "0" --> r0
    r0 -- "1" --> r1
    r1 -- "0" --> r2
    r1 -- "1" --> r0
    r2 -- "0" --> r1
    r2 -- "1" --> r2
```

**The same words, from right to left.** Turn each arrow around, and exchange the start with the accepting state. In
general that gives an NFA, since many arrows with the same symbol can arrive at a state. Here it does not: for odd
$m$, two different remainders never have the same double, so one arrow with each bit arrives at each state. Let
$h$ be the half of 1, the number with $2h \equiv 1 \pmod m$. The arrow with $b$ that arrives at $s$ comes from the
$r$ with $2r + b \equiv s$:

```math
r = h(s - b) \bmod m
```

**For $m = 3$,** the half of 1 is 2, since $2 \cdot 2 = 4 \equiv 1$. So $r = 2(s - b) = 2s - 2b \equiv 2s + b$. That
is $\delta(s, b)$ again: with its arrows turned around, the automaton is itself. In the drawing, each arrow from one
state to another has one with the same bit that comes back. A number is a multiple of 3 exactly when it is one read
backwards, and the clinic has peace.

**For $m = 5$,** the half of 1 is 3, and $r = 3(s - b) \equiv 3s + 2b$. This is not $2s + b$.

| state $s$ | on 0, $2s$ | on 1, $2s + 1$ | on 0, $3s$ | on 1, $3s + 2$ |
|---|---|---|---|---|
| 0 | 0 | 1 | 0 | 2 |
| 1 | 2 | 3 | 3 | 0 |
| 2 | 4 | 0 | 1 | 3 |
| 3 | 1 | 2 | 4 | 1 |
| 4 | 3 | 4 | 2 | 4 |

The first two columns of moves are [regular/multiples-of-5.fa](regular/multiples-of-5.fa), and the last two
[regular/multiples-of-5-backwards.fa](regular/multiples-of-5-backwards.fa). Different tables could still have the
same words, so the question goes to the product of the two.

```text
$ fa equiv regular/multiples-of-5.fa regular/multiples-of-5-backwards.fa
✘ different: 10011 is accepted by regular/multiples-of-5-backwards.fa only

$ fa run --trace regular/multiples-of-5.fa 11001 10011
  11001  ✔ accepted
      start    {r0}
      read 1   {r1}
      read 1   {r3}
      read 0   {r1}
      read 0   {r2}
      read 1   {r0}
  10011  ✘ rejected
      start    {r0}
      read 1   {r1}
      read 0   {r2}
      read 0   {r4}
      read 1   {r4}
      read 1   {r4}
```

The shortest word with a fight is $10011$: 19 from one side, and $11001$, 25, from the other.

**And for the other odd numbers?** Only 1 and 3 have peace. Say that the last bit of a number is in place 0, so a 1
in place $i$ is worth $2^i$. Read backwards, in a word of $n$ bits, it is worth $2^{n-1-i} \equiv 2^{n-1}h^i$. All
the places have the factor $2^{n-1}$, which has an inverse, so the number read backwards is a multiple of $m$ exactly
when the sum of the $h^i$ is. Some power of 2 has $2^t \equiv 1$. Take the number with a 1 in place 1 and a 1 in each
of the places $t, 2t, \dots, (m - 2)t$:

```math
2 + (m - 2) \equiv 0 \pmod m \qquad\text{but, backwards,}\qquad h + (m - 2) \equiv h - 2 \pmod m
```

The second is 0 only if $h \equiv 2$, that is, $1 \equiv 2h \equiv 4$, and that happens only when $m$ divides 3.

### With the tools

```text
$ fa run regular/multiples-of-3.fa 110 011 1001 10101 111
  110    ✔ accepted
  011    ✔ accepted
  1001   ✔ accepted
  10101  ✔ accepted
  111    ✘ rejected
```

The tests build the automata of all the odd numbers up to 41, turn them around and compare. The clinic uses
[regular/multiples-of-3.fa](regular/multiples-of-3.fa).

## R6. The stained ticket

A ticket of the little train of the park has holes and dots in turn, $hd$ once or more. Somebody spilled coffee on
one, and *one* symbol cannot be read, not even that it was there. Write an automaton for the words that a ticket with
one stain can show. Do it in a way that works for any regular language $L$ in the place of the tickets.

### Solution

The new language is

```math
S(L) = \{\, xy \mid xay \in L \text{ for some symbol } a \,\}
```

**The construction.** Take a DFA for $L$ and make a copy of it, with a prime on each name. The automaton begins in
the original, where nothing was skipped yet. For each move $q \xrightarrow{a} r$, add an ε-move from $q$ to $r'$: it
does what $a$ would do, without reading it, and goes to the copy. From the copy there is no way back, and only there
the states accept.

For the tickets, the DFA is [regular/ticket.fa](regular/ticket.fa):

<!-- drawing: regular/ticket.fa -->
```mermaid
flowchart LR
    start(( )) --> blank(("blank"))
    hole(("hole"))
    dot((("dot")))
    blank -- "h" --> hole
    hole -- "d" --> dot
    dot -- "h" --> hole
```

and the result is [regular/stained-ticket.fa](regular/stained-ticket.fa), without the state *blank'*, which no arrow
reaches:

<!-- drawing: regular/stained-ticket.fa -->
```mermaid
flowchart LR
    start(( )) --> blank(("blank"))
    s4(("hole'"))
    hole(("hole"))
    s1((("dot'")))
    dot(("dot"))
    blank -- "ε" --> s4
    blank -- "h" --> hole
    s4 -- "d" --> s1
    hole -- "ε" --> s1
    hole -- "d" --> dot
    s1 -- "h" --> s4
    dot -- "ε" --> s4
    dot -- "h" --> hole
```

**Why it is right.** Suppose that $xay \in L$. The original reads $x$ and arrives at some $q$, with
$q \xrightarrow{a} r$. The ε-move goes to $r'$, and the copy reads $y$ as the original would, up to an accepting
state. So $xy$ is accepted. Now suppose that a word is accepted. Its run goes from the original to the copy exactly
once, by an ε-move that exists because of some $q \xrightarrow{a} r$. Let $x$ be what was read before and $y$ what
was read after. The same states, without the prime, are a run of the DFA on $xay$ that accepts.

So the regular languages are closed under stains, and the automaton has at most twice the states.

**A check by hand.** A stain on a ticket takes away an $h$ or a $d$ from one of the pairs, and leaves the other one
alone between whole pairs: $`(hd)^*(h \mid d)(hd)^*`$.

### With the tools

```text
$ fa equiv regular/stained-ticket.fa 're:(hd)*(h|d)(hd)*'
✔ equivalent: both accept the same words

$ fa run --trace regular/stained-ticket.fa hdd
  hdd  ✔ accepted
      start    {blank,hole'}
      read h   {dot',hole}
      read d   {dot,hole'}
      read d   {dot'}

$ fa minimize --table --rename regular/stained-ticket.fa
dfa · 4 states, 2 accepting · alphabet {d, h}

  state │ d    h
  ──────┼────────
  →  q0 │ q1   q2
   * q1 │ ·    q3
   * q2 │ q0   q3
     q3 │ q1   ·
```

In the run of $hdd$, the first set already has *hole'*: the first symbol may be the one under the coffee. The tests
apply the construction to other automata of this page and compare the result with the definition.

## R7. A gate without a limit

Another park has a lawn as large as one can wish. The gate still writes $o$ and $i$, the day begins and ends with
everybody in the lake, and nobody comes back who did not go out. Show that no finite automaton can check the records
of this park, in two ways.

### Solution

Let $G$ be this language: the words with $d(u) \geq 0$ for each prefix $u$, and $d(w) = 0$ at the end. In the
solution of R1 the number of states grew with the room on the lawn. That suggests the answer, and is not a proof yet.

**First way: the pumping lemma.** Suppose that a DFA with $p$ states accepts $G$. On a word of $p$ symbols or more it
has been in $p + 1$ states, counting the start, after the first $p$ symbols, so some state came twice. Cut the word
there: $w = xyz$, with $|xy| \leq p$ and $y \neq \varepsilon$, where $y$ is a loop. The loop can be taken any number
of times, so $xy^tz \in G$ for each $t \geq 0$.

Now choose $w = o^p i^p$, which is in $G$. Whatever the cut is, $y$ is in the first $p$ symbols, so $y = o^k$ with
$1 \leq k \leq p$. With the loop taken twice, the word is

```math
xy^2z = o^{p+k} i^p
```

where $k$ capybaras sleep on the lawn. It is not in $G$, and the DFA does not exist.

The choice of the word is ours, and the choice of the cut is not. With $w = (oi)^p$ the argument would fail: when
$p \geq 2$, the cut may be $y = oi$, and $(oi)^{p+1}$ is in $G$, so there is no contradiction.

**Second way: too many prefixes to tell apart.** As in R1, two words need different states when some $z$ completes
one and not the other. Take $o^m$ and $o^n$ with $m \neq n$, and $z = i^m$: $o^m i^m \in G$, and $o^n i^m \notin G$.
So $\varepsilon, o, oo, ooo, \dots$ need a state each, and there are infinitely many of them.

The second way says more. It shows what the automaton would have to remember, a number without a limit. It also works
in both directions: a language is regular exactly when finitely many states are enough to tell the prefixes apart.

### With the tools

This is a proof about every automaton, and no program checks it. The tests check what it says for small numbers: for
each $p$ up to 12, each of the $p(p+1)/2$ cuts of $o^p i^p$ leaves $G$ when the loop is taken twice. A stack is what
the gate needs, and the next group begins there: [context-free languages](context-free-languages.md).

## R8. As many out as in, or not

In a third park the gate is broken, and lets anybody in at any moment. The keeper is curious about the days in which
the numbers of $o$ and of $i$ are *different*, in any order of the letters. Show that this language $D$ is not
regular.

### Solution

**With closure properties.** Suppose that $D$ is regular. Then its complement $\overline{D}$ is too, and so is the
intersection of the complement with a regular language. Choose the one that puts the letters in order:

```math
\overline{D} \cap L(o^*i^*) = \{\, o^n i^n \mid n \geq 0 \,\}
```

The first way of R7 shows that this language is not regular: the word $o^p i^p$ is in it, and $o^{p+k} i^p$ is not.
So $D$ is not regular either.

**With the pumping lemma alone.** It can be done, and it shows why the other way is worth knowing. A word of $D$ has
different counts, and repeating a part has to make them *equal*, whatever the length $k$ of that part is. Only a
careful word does it:

```math
w = o^p i^{p + p!}
```

The cut gives $y = o^k$ with $1 \leq k \leq p$. Every such $k$ divides $p!$, so $t = 1 + p!/k$ is a whole number, and

```math
xy^tz = o^{p + (t - 1)k} i^{p + p!} = o^{p + p!} i^{p + p!} \notin D
```

**Which one to use?** The lemma needs one word that works against every cut. When the language says that something
is *different*, or *not* of some form, such a word is hard to find, and the complement says that something is equal.
Go to the complement, take what is out of order away with a regular language, and use the lemma, or a language
already known not to be regular, on what is left.

### With the tools

Again there is no program for "every automaton". The tests take each cut of the word above for $p$ up to 6, where the
word already has 732 letters, and find equal counts every time.
