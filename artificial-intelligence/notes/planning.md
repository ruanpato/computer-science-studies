**English** · [Português](planning.pt-BR.md)

# Planning

To plan is to choose actions before acting, by thinking about what each one does. A planner is given the actions and the goal as data, and works for any world that can be
described that way. This note follows the oldest of these descriptions, STRIPS, from the agent that needs a plan to the estimates that make the search for one fast.

**Before reading:** sets; breadth-first search and A*, in [heuristic search](heuristic-search.md).
**In this repository:** [strips-planner](../strips-planner/README.md), on the search algorithms of [search-and-games](../search-and-games/README.md).

## The agent that plans

An agent perceives a world, decides and acts. What it needs to know to decide separates one kind from another:

| Agent | Decides by | In this area |
|---|---|---|
| reflex | a rule that goes from what it perceives to an action | the fan of the [fuzzy controller](fuzzy-control.md) |
| with a model | the same, and a memory of what it does not see now | |
| with a goal | looking for actions that end where it wants to be | this note |
| with a utility | comparing how good the possible ends are | the players of [games](game-playing.md) |

An agent with a goal does not need a new rule for each situation: with another goal, the same knowledge of the actions gives another behaviour. What it pays for that is the search.

Classical planning makes the world as simple as possible. It is **fully observable** (the start is known), **deterministic** (an action always does the same), **static** (nothing
changes but by the actions of the agent) and **discrete**, and actions have no duration. Under these assumptions a plan is a sequence of actions, and it can be carried out with closed eyes.

## States, actions and goals in STRIPS

A **fact** is a predicate with objects, such as `on(c, a)`, or with none, such as `hand-empty`. A **state** is the set of the facts that are true. Everything that is not in the set is false: this is the
**closed world assumption**, and it is why a state can be written down.

An **action schema** has parameters and three lists of facts about them: what it **needs**, what it **adds** and what it **deletes**. With objects in the place of the parameters, it is an
action $a$. It can happen in a state $s$ when $\text{needs}(a) \subseteq s$, and then

$$
\text{result}(s, a) = (s \setminus \text{deletes}(a)) \cup \text{adds}(a)
$$

A **goal** is a set of facts $G$, and a state $s$ reaches it when $G \subseteq s$. It says nothing about the facts that are not in it. A **plan** is a sequence of actions that can happen one after the other from the start,
and whose last state reaches the goal.

### Worked example

The blocks world has a table, blocks, and a hand that holds one block. At the start of the Sussman anomaly, `c` is on `a`, and `a` and `b` are on the table:

```text
$ python -m strips show worlds/blocks/sussman.problem
...
  start
  [c]
  [a] [b]
  -----------

  objects  a, b, c
  start    on-table(a), on(c, a), clear(c), on-table(b), clear(b), hand-empty
  goal     on(a, b), on(b, c)
...
```

The schema `unstack(x, y)` needs `on(x, y)`, `clear(x)` and `hand-empty`, adds `holding(x)` and `clear(y)`, and deletes what it needs. With `c` for `x` and `a` for `y`:

| Fact | before | needed | deleted | added | after |
|---|---|---|---|---|---|
| `on(c, a)` | true | yes | yes | | false |
| `clear(c)` | true | yes | yes | | false |
| `hand-empty` | true | yes | yes | | false |
| `holding(c)` | false | | | yes | true |
| `clear(a)` | false | | | yes | true |
| `on-table(a)`, `on-table(b)`, `clear(b)` | true | | | | true |

The last line is the important one. An action says only what changes, and the rest stays. To say in logic what does *not* change, for every action and every fact, is long and easy to get wrong: it is the **frame
problem**, and the two lists of STRIPS are a way around it.

### What the description cannot say

In pure STRIPS a schema needs facts to be true, and never to be false. "Nothing is on x" is therefore a predicate of its own, `clear(x)`, and every action that puts something on `x` or takes it away has to keep it up to date. An
action that forgets to do it is the most common defect of a domain, and no planner can notice: it plans correctly in the wrong world.

### In the code

`apply` in [strips/validate.py](../strips-planner/strips/validate.py) is the formula above, with the sets written as sets. A plan is checked with it and with nothing else, so a defect of the search cannot hide there.

## Grounding

A search needs actions on objects. A schema with $k$ parameters has $n^k$ choices of $n$ objects, and most of them can never happen: `go(piano, letter, lookout)` is one. The work finds the others like this:

```text
known = the facts of the start
repeat until nothing new appears
    for each schema, and each choice of objects whose needs are all in known
        keep the action
        add to known what the action adds
```

Nothing is ever taken out of `known`, so it has every fact that can be true at some moment, and maybe others. An action whose needs are not all there can never happen: the first action of a sequence that could
make it possible would have to be missing too. Three consequences:

- **Constants.** A fact of the start that no kept action adds or deletes is always true, such as `fits(piano, kombi)`. It did its work in choosing the actions, and leaves the states.
- **Hopeless goals.** When a fact of the goal is not in `known`, no plan exists, and no search is needed to say so.
- **The other direction fails.** A goal in `known` may still be impossible, as two blocks on top of each other are. What is deleted matters, and only the search sees it.

With the facts numbered, a state is a whole number with one bit per fact, and the result of an action is `(state & ~deletes) | adds`.

### Cost

With $n$ blocks the four schemas give $2n + 2n^2$ actions and $n^2 + 3n + 1$ facts: 24 and 19 for three blocks, 144 and 89 for eight. Each expanded state compares its bits with every action.

## Forward search

The states and the actions form a graph, and a plan is a path in it. [Breadth-first search](heuristic-search.md) finds a shortest one. The problem is the size of the graph, which is
exponential in the size of the description. For the blocks world it can be counted.

### Worked example

Without a block in the hand, a state is a way of sharing $n$ different blocks among towers. Put the blocks in a row, in one of $n!$ orders, and cut the row into $k$ parts that are not empty, which can be done in $\binom{n-1}{k-1}$ ways. Each part is a tower, and the $k!$ orders
of the towers are the same state. So

$$
t(n) = \sum_{k=1}^{n} \frac{n!}{k!} \binom{n-1}{k-1}
$$

With a block in the hand, there are $n$ choices for it and $t(n-1)$ ways to pile the others. The total is $t(n) + n \cdot t(n-1)$. For three blocks, $t(3) = 6 + 6 + 1 = 13$, $t(2) = 3$, and $13 + 3 \cdot 3 = 22$:

| Blocks | Towers | States |
|---|---|---|
| 3 | 13 | 22 |
| 4 | 73 | 125 |
| 5 | 501 | 866 |
| 6 | 4,051 | 7,057 |
| 7 | 37,633 | 65,990 |
| 8 | 394,353 | 695,417 |
| 10 | 58,941,091 | 104,906,621 |
| 12 | 12,470,162,233 | 22,359,039,925 |

### How hard it is

In general, to decide whether a STRIPS problem has any plan at all is PSPACE-complete (Bylander, 1994): a plan may have to be exponentially long. The blocks world is easier, and shows that the question matters. *Some* plan is always at hand: put every
block on the table and then build the towers of the goal from below, which moves each block at most twice and takes at most $4n$ actions. A *shortest* plan is NP-hard to find (Gupta and Nau, 1992), because it depends on which blocks can go
straight to their place.

## Estimates

A* expands first the state with the smallest $f = g + h$, where $g$ counts the actions done and $h$ estimates those left. When $h$ is never above the true distance it is **admissible**, and the plan is a shortest one. When, besides that, no action makes
$h$ fall by more than one, it is **consistent**, and no state has to be expanded twice.

### Counting goals

The simplest estimate counts the facts of the goal that are missing, $h(s) = \lvert G \setminus s \rvert$. Whether it is admissible depends on the problem:

> Let $m$ be the largest number of missing facts of the goal that one action can make true. If $m \le 1$, the count is consistent. If not, the count divided by $m$ and rounded up is.

An action makes at most $m$ of the missing facts true, so $h(s) \le h(s') + m$ when it leads from $s$ to $s'$. Dividing by $m$ gives $h(s)/m \le h(s')/m + 1$, and rounding both sides up keeps the order. At the goal the estimate is 0, so a path of $d$ actions starts from an
estimate of at most $d$.

In the blocks world, only `stack(x, y)` adds a fact `on`, and it adds one. With goals made of such facts $m = 1$. A goal that also asks for `clear(x)` and `hand-empty` has $m = 3$, since `stack` gives the three at once.

### Worked example

Three things have to go from the kitchen to the sofa. `carry` takes one; `carry-tray` takes three, after `fetch-tray`. Here $m = 3$.

| State | $g$ | things missing | $g$ + count | $g$ + share |
|---|---|---|---|---|
| start | 0 | 3 | 3 | 1 |
| after `carry` | 1 | 2 | 3 | 2 |
| after two `carry` | 2 | 1 | 3 | 3 |
| after three `carry` | 3 | 0 | **3** | 3 |
| after `fetch-tray` | 1 | 3 | 4 | 2 |
| after `fetch-tray`, `carry-tray` | 2 | 0 | 2 | **2** |

With the count, every state on the way of the three trips has sum 3, and the state with the tray has 4: A* reaches the goal with three actions and stops. With the share, the state with the tray has sum 2 and is expanded before
the third trip, and the plan has two actions.

A count that is too high in some states does not always cost the shortest plan. It costs the guarantee.

### Ignoring what is deleted

A better estimate comes from solving an easier problem exactly or nearly so. Take the delete lists away: what is true stays true, so nothing can be undone, and progress is never lost. Any plan of the real problem is also a plan of the **relaxed** one, so the
shortest relaxed plan is never longer than the shortest real one. The relaxed problem can be unrolled in rounds. In each one, everything possible happens at once:

```text
$ python -m strips relax worlds/blocks/sussman.problem
sussman: the Sussman anomaly, with nothing ever deleted

  start    on-table(a), on(c, a), clear(c), on-table(b), clear(b), hand-empty

  round 1
    possible  pick-up(b), unstack(c, a)
    new       holding(b), holding(c), clear(a)

  round 2
    possible  pick-up(a), put-down(b), put-down(c), stack(b, a), stack(b, b), stack(b, c),
              stack(c, a), stack(c, b), stack(c, c)
    new       holding(a), on-table(c), on(b, a), on(b, b), on(b, c), on(c, b), on(c, c)

  round 3
    possible  pick-up(c), put-down(a), unstack(b, a), unstack(b, b), unstack(b, c),
              unstack(c, b), unstack(c, c), stack(a, a), stack(a, b), stack(a, c)
    new       on(a, a), on(a, b), on(a, c)

  The goal is there after 3 rounds: no plan has fewer actions.
  A plan without deletes has 5 actions:
    round 1  unstack(c, a)
    round 1  pick-up(b)
    round 2  stack(b, c)
    round 2  pick-up(a)
    round 3  stack(a, b)
  The shortest plan has 6.
```

Two estimates come from here.

**Rounds.** The number of rounds until the goal is there, 3 in the example. An action needs facts of earlier rounds only, so a plan with $d$ actions has its goal within $d$ rounds. The estimate is admissible, and consistent: one action more is one
round more, at most. It is low when the goal has parts that do not depend on each other, because the rounds count the longest part and not the sum.

**Relaxed plan.** The number of actions of one relaxed plan, 5 in the example. It is built from the last round to the first: each fact that is wanted takes an action that gives it in the round where it appears, and the needs of that action are wanted in turn. A
plan built like this is easy to find, and not always the shortest of the relaxed ones, which are NP-hard to find. So the estimate can be too high.

One case is in the same three blocks. The hand holds `b`, and `a` and `c` are on the table. Three actions are enough: `stack(b, c)`, `pick-up(a)`, `stack(a, b)`. The relaxed plan has four. To pick `a` up, the hand has to be empty, and the extraction takes that from
`put-down(b)`, although `stack(b, c)`, which it takes for `on(b, c)`, gives it too. Of the 22 states of three blocks, this is the only one where the estimate is too high for this goal, and it is too high by one.

The planner FF (Hoffmann and Nebel, 2001) uses an estimate of this kind, with a different search. HSP (Bonet and Geffner, 2001) uses others, also computed without the deletes.

### How good they are

Over the 125 states of four blocks, with a tower to turn upside down as the goal:

```text
$ python -m strips measure worlds/blocks/turn-4.problem
turn-4: turn a tower of 4 blocks upside down
  125 states, 125 of them with a way to the goal
  the farthest is 12 actions from it

  estimate      of the distance  too high  by up to  jumps
  goal-count               29 %         0         0      0
  goal-share               29 %         0         0      0
  rounds                   43 %         0         0      0
  relaxed-plan             67 %         3         1      4

  of the distance: all the estimates added, over all the true distances added
  too high: states whose estimate is above the true distance
  jumps: actions along which the estimate falls by more than one
```

An estimate that sees two thirds of the distance is worth more than it seems, because the states that a search expands tend to grow exponentially with what the estimate does not see. For eight blocks, breadth-first search expands 20,078 states, the count 105, the rounds 382 and the relaxed plan 16. In the
table above the rounds see more of the distance than the count, and they still expand more states of these towers. Being close on average is not all: an estimate also has to tell the good successors of a state from the bad ones.

## Goals that get in each other's way

It is tempting to solve the facts of a goal one at a time. In the Sussman anomaly that gives a longer plan in every order, with three blocks and two facts:

| Order | Actions | What happens |
|---|---|---|
| `on(a, b)`, then `on(b, c)` | 4 + 4 + 2 = 10 | `a` has to leave `b` again, so that `b` can be moved |
| `on(b, c)`, then `on(a, b)` | 2 + 6 + 4 + 2 = 14 | `b` has to leave `c`, which is on `a` |
| both at once | 6 | `c` to the table, `b` on `c`, `a` on `b` |

The plan of six actions interleaves the two: the first two actions are for `on(a, b)`, the next two for `on(b, c)`, and the last two for `on(a, b)` again. A planner that only puts whole plans for each goal one after the other cannot find it. Several planners of the early 1970s did that, and the example,
from the doctoral work of Sussman on a program that learned to solve such problems, showed what it costs. A search in the space of states carries the whole goal in every state, so the order of its facts
means nothing to it.

## Checking a plan

To find a plan is hard, and to check one is easy: apply the actions, look for what each one needs, and look for the goal at the end. The cost is proportional to the length of the plan. It is worth writing the check apart from the search, with the schemas as they are in the file and without the
grounded actions, because then a mistake has to be made twice, in two different ways, to go unnoticed. The check says that a plan is valid, not that it is short. That is checked on small problems, against a search that tries every sequence of actions.

```text
$ python -m strips validate worlds/blocks/sussman.problem tests/problems/greedy.plan
Not a plan for sussman.
  tests/problems/greedy.plan:4: pick-up(a): it needs clear(a)
  The state before it: clear(b), hand-empty, on(b, c), on(c, a), on-table(a)
```

## Common mistakes

- **Forgetting a delete.** Without `deletes clear(y)` in `stack`, two blocks fit on top of one. The planner finds plans, and they are valid in a world that is not the intended one. Look at the states of a plan, and not only at its actions.
- **Reading a goal as a whole state.** `on(a, b), on(b, c)` does not say that `c` is on the table. If that matters, it has to be in the goal.
- **Using A\* with any estimate and calling the plan shortest.** The guarantee is of the estimate, and for the count of goals it depends on the problem.
- **Taking a limit for an answer.** A search that stops because it has seen too many states has not shown that there is no plan.
- **Comparing searches by different counts.** States expanded, generated and stored are three numbers. Compare the same one.

## Check yourself

1. Why is `clear(x)` needed as a predicate, when it follows from the facts `on`? What would `pick-up` have to say without it?
2. Apply `put-down(c)` to the last column of the first table. Which facts change?
3. The goal is `on(a, b), clear(a), hand-empty`, and the hand holds `a` above `b`, which is clear. What does the count of goals say, and what is the true distance?
4. How many rounds and how many actions does the relaxed problem need from the state after `unstack(c, a)` of the Sussman anomaly? Check it: write a problem that starts there and run `relax`.
5. Write a domain for crossing a river with a goat, a cabbage and a wolf. Which predicates do you need, so that no action needs a fact to be false?

## References

- FIKES, R. E.; NILSSON, N. J. Strips: a new approach to the application of theorem proving to problem solving. Artificial Intelligence, 2(3-4), 189-208, 1971. DOI 10.1016/0004-3702(71)90010-5. Where the lists of adds and deletes come from.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. ISBN 978-0-13-604259-4. Chapter 2 for the kinds of agents, and chapter 10 for classical planning and its heuristics.
- SUSSMAN, G. J. A computer model of skill acquisition. American Elsevier, 1975. ISBN 978-0-444-00159-7. The book of the doctoral work where the anomaly is described.
- GUPTA, N.; NAU, D. S. On the complexity of blocks-world planning. Artificial Intelligence, 56(2-3), 223-254, 1992. DOI 10.1016/0004-3702(92)90028-V. Why a shortest plan is hard and another is not.
- BYLANDER, T. The computational complexity of propositional STRIPS planning. Artificial Intelligence, 69(1-2), 165-204, 1994. DOI 10.1016/0004-3702(94)90081-7. How hard planning is, with and without restrictions on the actions.
- BONET, B.; GEFFNER, H. Planning as heuristic search. Artificial Intelligence, 129(1-2), 5-33, 2001. DOI 10.1016/S0004-3702(01)00108-4. Estimates computed from the problem without deletes.
- HOFFMANN, J.; NEBEL, B. The FF planning system: fast plan generation through heuristic search. Journal of Artificial Intelligence Research, 14, 253-302, 2001. DOI 10.1613/jair.855. The relaxed plan as an estimate.

The records of the references are in [docs/references/artificial-intelligence.md](../../docs/references/artificial-intelligence.md).
