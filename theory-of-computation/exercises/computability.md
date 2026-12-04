**English** · [Português](computability.pt-BR.md)

# Computability: solved exercises

Seven exercises on Turing machines, on what they decide and recognise, and on questions that no machine answers. The
ideas are explained in [Turing machines, decidability and the halting problem](../notes/decidability.md). The blocks
that begin with `$` show commands of the [Turing machine simulator](../turing-machines/README.md) and what they
print; the [index](README.md#how-to-run) says how to run them.

In the drawings, an arrow `c → X R` reads $c$, writes $X$ and moves to the right, `c R` leaves the $c$ as it is, and
`any` stands for the symbols that have no other arrow there. The small empty circle points to the start state, the
double circle accepts, and a symbol without an arrow stops the machine, which rejects. As in the text of concepts,
$\langle M, w \rangle$ is a machine and a word written as one word, and an algorithm in words is enough to say that a
machine exists.

## T1. The price of a combo

The combos of Café Quântico, $`K = \{\, c^i b^j m^{i \cdot j} \mid i, j \geq 0 \,\}`$, are too much for a grammar, as
[C6](context-free-languages.md#c6-the-combo) shows. Write a Turing machine with one tape that decides $K$, say why it
stops on every word, and how many steps it takes.

### Solution

**The idea.** A product is a loop inside a loop. For each coffee, go over the biscuits, and for each biscuit cross out
one coin. If the coins end exactly when the coffees do, the price is right.

```
while there is a c:
    cross it out, as X
    for each b:
        mark it, as B, and cross out one m, as M      # without an m left: reject
    turn each B into b again
accept if only b, and then only M, are left
```

The marks take the place of the variables. $X$ says where the outer loop is, $B$ where the inner one is, and $M$ how
many coins were used.

<!-- drawing: computability/combo.tm -->
```mermaid
flowchart LR
    start(( )) --> coffee(("coffee"))
    biscuit(("biscuit"))
    check(("check"))
    rest(("rest"))
    done((("done")))
    coin(("coin"))
    restore(("restore"))
    back(("back"))
    coffee -- "c → X R" --> biscuit
    coffee -- "b R" --> check
    coffee -- "M R" --> rest
    coffee -- "_ S" --> done
    biscuit -- "c R" --> biscuit
    biscuit -- "b → B R" --> coin
    biscuit -- "M L<br/>_ L" --> restore
    check -- "b R" --> check
    check -- "M R" --> rest
    check -- "_ S" --> done
    rest -- "M R" --> rest
    rest -- "_ S" --> done
    coin -- "b R<br/>M R" --> coin
    coin -- "m → M L" --> back
    restore -- "B → b L<br/>c L" --> restore
    restore -- "X R" --> coffee
    back -- "B R" --> biscuit
    back -- "any L" --> back
```

- *coffee* begins a round, or goes to the last look when there is no $c$ left;
- *biscuit* looks for the next $b$ of the round, *coin* for the next $m$, and *back* returns to the last $B$;
- *restore* ends a round;
- *check* and *rest* make the last look: first every $b$ and then every $M$, up to the end of the word.

The order of the letters has no state of its own. A letter out of place meets a state without a rule for it, at the
latest in *check* or *rest*. With $cbmb$, for example, the product is right, and *rest* stops at the last $b$.

**It stops on every word.** Each round turns one $c$ into an $X$, and nothing turns an $X$ back. Inside a round, each
visit to *coin* comes after a $b$ that became a $B$, and only the end of the round turns it back. Every other state
walks in one direction, and so it gets to something that changes its state. Nothing can go on for ever, so the machine
*decides* $K$.

**The steps.** For a word of $n$ letters, each coin costs a walk to it and back, with at most $2n$ steps. There are
fewer than $n$ coins, so that is $O(n^2)$. A round has one walk over the biscuits and back, and there are at most $n$
rounds: $O(n^2)$ again.

### With the tools

The file is [computability/combo.tm](computability/combo.tm).

```text
$ tm run --trace computability/combo.tm cbbmm
   step  state    tape
      0  coffee   [c]b b m m _
      1  biscuit   X[b]b m m _
      2  coin      X B[b]m m _
      3  coin      X B b[m]m _
      4  back      X B[b]M m _
      5  back      X[B]b M m _
      6  biscuit   X B[b]M m _
      7  coin      X B B[M]m _
      8  coin      X B B M[m]_
      9  back      X B B[M]M _
     10  back      X B[B]M M _
     11  biscuit   X B B[M]M _
     12  restore   X B[B]M M _
     13  restore   X[B]b M M _
     14  restore  [X]b b M M _
     15  coffee    X[b]b M M _
     16  check     X b[b]M M _
     17  check     X b b[M]M _
     18  rest      X b b M[M]_
     19  rest      X b b M M[_]
     20  done      X b b M M[_]
  cbbmm  ✔ accepted after 20 steps, with XbbMM on the tape

$ tm run computability/combo.tm ccbbbmmmmmm cbmm cbmb cc bbb ''
  ccbbbmmmmmm  ✔ accepted after 84 steps, with XXbbbMMMMMM on the tape
  cbmm         ✘ rejected after 9 steps, in state rest, which has no rule for m
  cbmb         ✘ rejected after 9 steps, in state rest, which has no rule for b
  cc           ✔ accepted after 9 steps, with XX on the tape
  bbb          ✔ accepted after 4 steps, with bbb on the tape
  ε            ✔ accepted after 1 step, with ε on the tape
```

The tests run the machine on every word of up to 9 letters.

## T2. The jar of beans

The owner of Café Quântico follows a rule every morning. With an even number $n$ of beans in the jar, half of them go
to the grinder. With an odd number, the owner buys beans until there are $(3n + 1)/2$. On the day when one bean is
left, the café closes. Let $H$ be the language of the words $1^n$, with $n$ beans, for which that day comes.

1. Write a machine that recognises $H$. Does it decide $H$?
2. Let $Q$ be the language of the $1^n$ such that the day comes for *every* number from 1 to $n$. Show that $Q$ is
   decidable.

### Solution

**1. The machine** has two tapes. It goes over the beans and puts a mark on the second tape for each pair.

- If $n = 2k$, the second tape has $k$ marks. Take one bean away for each mark, and $k$ are left.
- If $n = 2k + 1$, add one bean, and one more for each mark. There are $2k + 1 + 1 + k = 3k + 2$, and
  $(3(2k + 1) + 1)/2 = 3k + 2$.
- If $n = 1$, there is one bean and no mark. Stop and accept.

<!-- file: computability/beans.tm -->
```text
alphabet  1
tapes     2
states    pair half odd add take home last
start     pair
accept    last
pair 1 _ -> half 1 _ R S
half 1 _ -> pair 1 1 R R
pair _ _ -> take _ _ L L
half _ _ -> odd  _ _ S L
odd  _ _ -> last _ _ S S
odd  _ 1 -> add  1 1 R S
add  _ 1 -> add  1 _ R L
add  _ _ -> home _ _ L R
take 1 1 -> take _ _ L L
take * _ -> home * _ S R
home 1 _ -> home 1 _ L S
home _ _ -> pair _ _ R S
```

With $1^7$, the jar goes through 7, 11, 17, 26, 13, 20, 10, 5, 8, 4, 2 and 1.

```text
$ tm run computability/beans.tm 1 11 111 1111111 ''
  1        ✔ accepted after 3 steps, with 1 on the tape
  11       ✔ accepted after 10 steps, with 1 on the tape
  111      ✔ accepted after 72 steps, with 1 on the tape
  1111111  ✔ accepted after 340 steps, with 1 on the tape
  ε        ↻ never halts: the configuration of step 4 comes back at step 7
```

With no beans, half of them is none, and the simulator sees the same configuration come back. For $n \geq 1$, does the
machine stop on every word? **Nobody knows.** The rule is the one of the *Collatz conjecture*, which says that it
gets to 1 from every number. It was checked for a great many numbers and has no proof. So this machine recognises
$H$, and whether it decides the words other than the empty one is an open question of mathematics.

That does not make $H$ undecidable. Undecidable means that there is *no* machine for the language, and all that is
known here is that nobody can vouch for *this* one. If the conjecture is true, $H$ is every word but the empty one,
and a machine that looks at one symbol decides it.

**2. The second language** looks harder and is easy. There are two cases:

- the day comes for every number: then $Q$ has all the words, $`Q = 1^*`$;
- there are numbers for which it does not: then let $N$ be the smallest, and $`Q = \{\, 1^n \mid n < N \,\}`$, which
  is finite.

In both cases $Q$ is regular, so it is decidable. The proof gives no machine: it gives a list of candidates, shows that
one of them is right, and does not say which. *Decidable* asks whether a machine exists, and not whether somebody can
point at it. A question with a single answer, yes or no, is always decidable in this sense. The interesting questions
have infinitely many cases.

### With the tools

The file is [computability/beans.tm](computability/beans.tm). The tests compare the beans at the beginning of each
round with the rule, for up to 60 beans, and follow the rule itself for each number up to 100,000.

## T3. Did anybody wake up?

The biologists of the park have a machine $M$ and want to know whether it accepts *some* word. Show that

```math
W = \{\, \langle M \rangle \mid M \text{ accepts at least one word} \,\}
```

is recognisable. The example is the sloth of [computability/sloth.tm](computability/sloth.tm), which reads a word of
naps, $z$.

### Solution

**What does not work.** Run $M$ on the first word, then on the second, and so on, until one is accepted. The sloth
shows the problem:

<!-- drawing: computability/sloth.tm -->
```mermaid
flowchart LR
    start(( )) --> zero(("zero"))
    one(("one"))
    two(("two"))
    three(("three"))
    back(("back"))
    awake((("awake")))
    zero -- "z R" --> one
    zero -- "_ R" --> zero
    one -- "z R" --> two
    one -- "_ R" --> one
    two -- "z R" --> three
    two -- "_ R" --> two
    three -- "_ L" --> back
    back -- "z L" --> back
    back -- "_ R" --> awake
```

With fewer than three naps it walks to the right for ever, looking for one more. The run on $\varepsilon$ never ends,
and the word that the sloth accepts, $zzz$, never has its turn. There is no general way to know that it is time
to give up on a word, because that would be to solve the halting problem.

**What works** is to give each word a little time, and to come back with more. Put the words in a list,
$w_1, w_2, w_3, \dots$, the shorter ones first.

```
for t := 1, 2, 3, ...:
    for each of the first t words:
        run M on it from the beginning, for t steps
        if M accepted, accept
```

Each stage ends, since it has $t$ runs of $t$ steps at most. If $M$ accepts the word $w_k$ in $s$ steps, the stage
$t = \max(k, s)$ finds it, or an earlier one finds another word. If $M$ accepts no word, the search never ends, which
a recogniser may do. So $W$ is recognisable.

**For the sloth,** the word $zzz$ is the fourth one, and takes 8 steps. The stages that matter are these, with the
steps that each run took:

| stage | $\varepsilon$ | $z$ | $zz$ | $zzz$ | $zzzz$ | $z^5$ | $z^6$ | steps of the stage |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | | | | | | | 1 |
| 2 | 2 | 2 | | | | | | 4 |
| 3 | 3 | 3 | 3 | | | | | 9 |
| 4 | 4 | 4 | 4 | 4 | | | | 16 |
| 5 | 5 | 5 | 5 | 5 | 3, no | | | 23 |
| 6 | 6 | 6 | 6 | 6 | 3, no | 3, no | | 30 |
| 7 | 7 | 7 | 7 | 7 | 3, no | 3, no | 3, no | 37 |
| 8 | 8 | 8 | 8 | **8, yes** | | | | 32 |

That is 152 steps to find a run of 8. Running each word again from the beginning wastes time, and a machine that kept
all the configurations would waste less. For the question of what *can* be done, the waste does not matter.

**And is $W$ decidable?** No, by Rice's theorem, since to accept something is a property of the language of the
machine that some have and some do not. As $W$ is recognisable and not decidable, its complement is not recognisable:
there is no method that, for each machine that accepts nothing, says so some day.

### With the tools

```text
$ tm run computability/sloth.tm '' z zz zzz zzzz
  ε     ? no verdict after 1,000,000 steps: it may halt later, or never
  z     ? no verdict after 1,000,000 steps: it may halt later, or never
  zz    ? no verdict after 1,000,000 steps: it may halt later, or never
  zzz   ✔ accepted after 8 steps, with zzz on the tape
  zzzz  ✘ rejected after 3 steps, in state three, which has no rule for z

$ tm run --trace computability/sloth.tm zzz
   step  state  tape
      0  zero    _[z]z z _
      1  one     _ z[z]z _
      2  two     _ z z[z]_
      3  three   _ z z z[_]
      4  back    _ z z[z]_
      5  back    _ z[z]z _
      6  back    _[z]z z _
      7  back   [_]z z z _
      8  awake   _[z]z z _
  zzz  ✔ accepted after 8 steps, with zzz on the tape
```

The tests run the stages and find the same numbers.

## T4. A scanner that forgives

The little train of the park buys scanners for its tickets. A ticket may have a coffee stain, as in
[R6](regular-languages.md#r6-the-stained-ticket): one symbol is missing. The park has the DFA $D$ of the tickets and
the DFA $E$ of a scanner, and wants to know whether the scanner accepts every ticket with one stain. Show that this
question is decidable for any two automata:

```math
F = \{\, \langle D, E \rangle \mid S(L(D)) \subseteq L(E) \,\}
```

### Solution

There are infinitely many tickets, and trying them one by one never ends with a yes. The way out is to work with the
automata and not with the words. Each of these steps is an algorithm that always ends:

1. From $D$, build the ε-NFA for $S(L(D))$, with the two copies of R6.
2. Turn it into a DFA $D'$, with the subset construction.
3. Build the product of $D'$ and $E$ that accepts the words of the first that the second rejects,
   $L(D') \setminus L(E)$.
4. Look for a path from its start to an accepting state. If there is none, accept $\langle D, E \rangle$; if there is
   one, reject.

There is no such path exactly when $L(D') \setminus L(E) = \emptyset$, that is, when $S(L(D)) \subseteq L(E)$. Each
step ends, so the whole is a decider. $\blacksquare$

And it is a useful one. When the answer is no, the path is a word: a stained ticket that the scanner refuses.

**Two scanners.** The first accepts the words with an odd number of symbols. Every ticket is even, so a stain makes it
odd, and this scanner forgives them all. The second accepts whatever begins with a hole.

```text
$ fa difference --table --rename regular/stained-ticket.fa 're:(h|d)((h|d)(h|d))*'
dfa · 11 states, 0 accepting · alphabet {d, h}

  state  │ d    h
  ───────┼─────────
  →  q0  │ q1   q2
     q1  │ q3   q4
     q2  │ q5   q4
     q3  │ q6   q7
     q4  │ q8   q7
     q5  │ q8   q9
     q6  │ q3   q10
     q7  │ q3   q10
     q8  │ q3   q4
     q9  │ q5   q4
     q10 │ q6   q7

$ fa difference --table --rename regular/stained-ticket.fa 're:h(h|d)*'
dfa · 11 states, 1 accepting · alphabet {d, h}

  state  │ d     h
  ───────┼─────────
  →  q0  │ q1    q2
   * q1  │ q3    q4
     q2  │ q5    q6
     q3  │ q3    q3
     q4  │ q1    q3
     q5  │ q7    q8
     q6  │ q7    q9
     q7  │ q10   q6
     q8  │ q5    q6
     q9  │ q10   q9
     q10 │ q10   q9
```

In the first table nothing accepts. In the second, the state *q1* does, and the path to it is $d$: a ticket $hd$ with
the stain on the hole.

The same plan, "build an automaton for the bad cases and ask whether it accepts anything", decides many questions about
finite automata. For Turing machines the last step is not there: whether a machine accepts anything is the $W$ of T3.

## T5. The machine that may spill

Robô Zé prints what a machine writes on its tape, and the printer spills ink all over the floor when it gets the
symbol $\sim$. Before running $M$ on $w$, Zé would like to know whether that will happen:

```math
\mathrm{SPILL} = \{\, \langle M, w \rangle \mid M, \text{ on } w, \text{ writes } \sim \text{ at some moment} \,\}
```

Show that $\mathrm{SPILL}$ is recognisable and not decidable. What about its complement, the machines that are safe?

### Solution

**Recognisable.** Run $M$ on $w$ and watch. When it writes $\sim$, accept.

**Not decidable.** The undecidable language $`A_{TM} = \{\, \langle M, w \rangle \mid M \text{ accepts } w \,\}`$ is
reduced to $\mathrm{SPILL}$. The plan is to turn the question "does $M$ accept?" into "does this other machine spill?".
From $M$, write $M_\sim$ in this way:

1. If $\sim$ is a symbol of $M$, give that symbol another name, in the rules and in the word $w$.
2. Let the accepting state of $M$ be a common state, with a single rule: whatever is under the head, write $\sim$ and
   go to a new state, the one that accepts.

Nothing in $M_\sim$ writes $\sim$ but the new rule, and the machine gets to it exactly when $M$ accepts. So

```math
\langle M, w \rangle \in A_{TM} \iff \langle M_\sim, w \rangle \in \mathrm{SPILL}
```

If a machine $R$ decided $\mathrm{SPILL}$, this would decide $A_{TM}$: on $\langle M, w \rangle$, write the code of
$M_\sim$, and answer what $R$ answers on $\langle M_\sim, w \rangle$. Nothing decides $A_{TM}$, so there is no $R$.
$\blacksquare$

The construction changes the text of a machine and never runs it. Here are the lines that change:

```
accept    done            ⇝        accept    spill
                                   done    * -> spill   ~ S
```

[computability/combo-spill.tm](computability/combo-spill.tm) is the machine of T1 after it. Asking whether it spills on
a bill is the same as asking whether the price is right:

```text
$ tm run computability/combo-spill.tm ccbbmmmm ccbbmmm
  ccbbmmmm  ✔ accepted after 48 steps, with XXbbMMMM~ on the tape
  ccbbmmm   ✘ rejected after 31 steps, in state coin, which has no rule for _
```

That pair has an easy answer, since the machine of T1 always stops. With the machine of T2 in its place, the same
question, for all the numbers of beans, is the Collatz conjecture.

**The safe machines are not recognisable.** If they were, $\mathrm{SPILL}$ and its complement would both be, and then
$\mathrm{SPILL}$ would be decidable: run the two recognisers side by side, and one of them answers. So "it has not
spilled yet" is all that one can say, in general, about a machine that is safe.

### With the tools

The tests apply the construction to the machine of T1 and compare the result with the file. On every word of up to 7
letters, the new machine writes $\sim$ exactly when the old one accepts.

## T6. The night watch

In the corridor of the park each cell of a word is a place, and the machine is the night watch. The question is whether
the watch ever leaves the corridor:

```math
\mathrm{OUT} = \{\, \langle M, w \rangle \mid \text{the head of } M, \text{ on } w, \text{ is at some moment outside the cells of } w \,\}
```

It looks like $\mathrm{SPILL}$, since both ask whether something ever happens in a run. Show that $\mathrm{OUT}$ is
*decidable*.

### Solution

**Why it is different.** While the watch is inside, everything that can change is inside: the state, the place of the
head and the symbols of the $n$ cells. There are finitely many combinations,

```math
N = |Q| \cdot n \cdot |\Gamma|^n
```

with $Q$ the states and $\Gamma$ the symbols of the tape. A run that stays inside for $N$ steps has gone through
$N + 1$ configurations, so one of them came twice. From there the machine does again what it did, for ever, and will
never leave.

**The decider.** On $\langle M, w \rangle$:

```
if w is the empty word, accept                 # there is no cell to be in
run M on w for N steps
    if the head leaves the cells of w, accept
    if M stops, reject
reject                                         # a configuration came back
```

It ends after $N$ steps at the most, and the answer is always right. $\blacksquare$

In $\mathrm{SPILL}$ there is no $N$. A machine that has not spilled yet may be walking to new cells, where no
configuration ever comes back, like the sloth of T3.

**Is the limit exaggerated?** It is exponential in the length of the word, and some machines do take exponential time
to leave. The watch of [computability/night-watch.tm](computability/night-watch.tm) walks between two gates and has
lamps on the way, 1 for on and 0 for off. In each round it adds one, in binary, to the number that the lamps show. When
they are all on, the sum turns them all off and takes the watch to the gate on the left. If the gate is open, `(`, the
watch goes home. If it is closed, `|`, everything starts again.

<!-- drawing: computability/night-watch.tm -->
```mermaid
flowchart LR
    start(( )) --> east(("east"))
    add(("add"))
    home((("home")))
    east -- ") L" --> add
    east -- "_ S" --> home
    east -- "any R" --> east
    add -- "1 → 0 L" --> add
    add -- "0 → 1 R<br/>| R" --> east
    add -- "( L" --> home
```

With $n$ lamps the watch leaves after $2^{n+2} - 1$ steps. It sees every number that the lamps can show, so one lamp
more takes twice the time.

```text
$ tm run computability/night-watch.tm '(0)' '(00)' '(000)' '(0000)' '|000)'
  (0)     ✔ accepted after 7 steps, with (0) on the tape
  (00)    ✔ accepted after 15 steps, with (00) on the tape
  (000)   ✔ accepted after 31 steps, with (000) on the tape
  (0000)  ✔ accepted after 63 steps, with (0000) on the tape
  |000)   ↻ never halts: the configuration of step 32 comes back at step 62

$ tm run --trace computability/night-watch.tm '(00)'
   step  state  tape
      0  east    _[(]0 0 )
      1  east    _ ([0]0 )
      2  east    _ ( 0[0])
      3  east    _ ( 0 0[)]
      4  add     _ ( 0[0])
      5  east    _ ( 0 1[)]
      6  add     _ ( 0[1])
      7  add     _ ([0]0 )
      8  east    _ ( 1[0])
      9  east    _ ( 1 0[)]
     10  add     _ ( 1[0])
     11  east    _ ( 1 1[)]
     12  add     _ ( 1[1])
     13  add     _ ([1]0 )
     14  add     _[(]0 0 )
     15  home   [_]( 0 0 )
  (00)  ✔ accepted after 15 steps, with (00) on the tape
```

For the last word of the first command, the corridor has 5 cells. The machine has 3 states and 6 symbols with the
blank, so $N = 3 \cdot 5 \cdot 6^5 = 116{,}640$. The simulator found the repeated configuration much earlier, after 62
steps.

### With the tools

The tests have this decider. They run it on the watch, with up to four lamps, and on the machines of T1 and T3.

## T7. Which questions can a program answer?

Each of these is a question about any machine $M$ that somebody brings. Say which ones are decidable.

1. Does $M$ accept every combo of T1?
2. Does $M$ have a rule that moves the head to the left?
3. Does $M$ accept some word?
4. Does $M$ stop on the empty word within a thousand steps?
5. Is there a machine that recognises the same language as $M$?
6. Does $M$ stop on every word?

For question 1, build the machines of the proof in a case where the answer is yes and in one where it is no.

### Solution

**Rice's theorem** needs two things. The question has to be about the *language* of $M$: two machines with the same
language get the same answer. And the answer has to be yes for some machines and no for others. Then the question is
undecidable.

| Question | About the language? | Yes and no? | Answer |
|---|---|---|---|
| 1. every combo | yes | yes: the machine of T1, and one that rejects everything | undecidable, by Rice |
| 2. a rule to the left | no: about the text | | decidable: read the rules |
| 3. some word | yes | yes: the same two machines | undecidable, by Rice |
| 4. a thousand steps | no: about a part of a run | | decidable: run it for a thousand steps |
| 5. the same language | yes | no: always yes, and $M$ itself is one | decidable: accept |
| 6. every word | no: about the runs | | the theorem does not say |

**Question 6** is the trap. A machine that rejects a word and one that never stops on it may have the same language, and
get different answers. So the theorem does not apply, and that *is not* a proof that the question is decidable. A
direct reduction shows that it is not. From $\langle M, w \rangle$, write a machine that erases its word, whatever it
is, writes $w$ and does what $M$ does. It stops on every word if $M$ stops on $w$, and on none if $M$ does not. To
decide question 6 would be to decide the halting problem.

**The machines of question 1.** Given $\langle M, w \rangle$, the proof of the theorem writes this machine $M'$, with
the machine of T1 as $T$:

```
M', on x:
    run M on w
    if M accepts w, run T on x and answer what it answers
```

If $M$ accepts $w$, the language of $M'$ is $K$, with every combo. If not, $M'$ accepts nothing, and $K$ is not empty.
So a program for question 1, with $M'$ as its input, would say whether $M$ accepts $w$.

To build it, use two tapes: $x$ waits on the first while $M$ works on the second. A few states write $w$ on the second
tape and go back to its beginning. Then come the rules of $M$, which look at the second tape only. The accepting state
of $M$ leads to the start of $T$, whose rules look at the first tape only. Let $M$ be the armadillo of
[the simulator](../turing-machines/examples/coffee.tm), which walks to the right until it smells coffee, $c$, and walks
for ever when there is none.

- With the corridor `.c` there is coffee: [computability/after-coffee.tm](computability/after-coffee.tm) has the
  language of the combos.
- With the corridor `..` there is none: [computability/after-no-coffee.tm](computability/after-no-coffee.tm) has the
  same rules, except for one symbol that it writes, and accepts nothing.

```text
$ tm run computability/after-coffee.tm cbm cbmm
  cbm   ✔ accepted after 19 steps, with XbM on the tape
  cbmm  ✘ rejected after 18 steps, in state T.rest, which has no rule for m c

$ tm run computability/after-no-coffee.tm cbm
  cbm  ? no verdict after 1,000,000 steps: it may halt later, or never
```

The two files differ in one letter, and telling which of them accepts a combo is to tell whether the armadillo finds
its coffee.

### With the tools

The last command gives up after a million steps, and that is no proof that the machine never accepts. The proof is the
one about the armadillo: it moves to the right at each step and there is nothing to find. The tests build both files
again from the rules of the two machines. They compare the first with the definition of the combos, on every word of up
to 6 letters.
