**English** · [Português](heuristic-search.pt-BR.md)

# Heuristic search

Many problems can be written as states joined by actions, and solving them is finding a path. Blind searches
look in every direction; a heuristic, an estimate of how much is left to do, tells the search where to look
first. A* uses that estimate and still guarantees a cheapest path, as long as the estimate never exaggerates.

**Before reading:** graphs, breadth-first search, queues and heaps.
**In this repository:** [search-and-games](../search-and-games/README.md), where the board of the
[minesweeper](../../computer-organization/mips/README.md) is the problem.

## A problem as a state space

A search problem has five parts: the **start** state, the **actions** of each state with the state each one
leads to, the **goal test**, and the **cost** of each action. The states and the actions form a graph that
is usually too large to write down, so a search builds it as it goes.

In the work, a sapper has to disarm every bomb of a minefield whose bombs are known:

- a state is the cell of the sapper and the set of live bombs;
- the actions are the moves up, down, left and right to a cell without a live bomb, and disarming a live bomb
  on one of those four sides;
- a goal is a state without live bombs;
- an action costs 1. In a second model, `nerves`, a move costs 1 plus the live bombs around the cell entered.

With $n \times n$ cells and $b$ bombs there are at most $n^2 \cdot 2^b$ states: 49 · 128 = 6272 for a 7x7 field
with 7 bombs, and 81 · 512 = 41,472 for a 9x9 field with 9.

### Worked example

In this field (`fields/lettuce-patch.txt`) the sapper `S` is at row 1, column 1, and the bombs are at (1,2),
(2,2) and (3,1):

```text
S * .
. * .
* . .
```

```mermaid
flowchart LR
    A["at (1,1)<br/>3 bombs"] -->|disarm right| B["at (1,1)<br/>(2,2) (3,1) live"]
    A -->|down| C["at (2,1)<br/>3 bombs"]
    B -->|down| D["at (2,1)<br/>(2,2) (3,1) live"]
    D -->|disarm down| E["at (2,1)<br/>(2,2) live"]
    E -->|disarm right| F["at (2,1)<br/>no bombs: goal"]
    C -->|disarm down| G["at (2,1)<br/>(1,2) (2,2) live"]
    G -->|disarm right| H["at (2,1)<br/>(1,2) live"]
    H -->|up, then disarm right| I["at (1,1)<br/>no bombs: goal"]
```

The upper path has four actions and the lower one five: going down first means coming back.

## Breadth-first and uniform-cost search

A search keeps a **frontier** of states it has reached and not yet expanded. To **expand** a state is to take it
from the frontier and compute its successors. What distinguishes one search from another is the state it takes.

- **Breadth-first search** takes the state with the fewest actions from the start, with a queue. Its path
  has the fewest actions, which is the cheapest path only when all actions cost the same.
- **Uniform-cost search**, which is Dijkstra's algorithm on a graph built as needed, takes the state with the
  smallest cost $g$ from the start, with a heap. Its path is always a cheapest one, for costs that are not
  negative.

### How it works

```text
search(problem):
    frontier <- { start }, g(start) <- 0
    while the frontier is not empty:
        s <- the state of the frontier that comes first in the order of this search
        if s is a goal: return the path to s
        expand s: for each action from s to t with cost c
            if t is new, or g(s) + c < g(t):
                g(t) <- g(s) + c, parent(t) <- s
                put t in the frontier
    there is no solution
```

The goal test comes when the state **leaves** the frontier. A goal that has only been generated may still be
reached by a cheaper path, so stopping there would be wrong for uniform cost and for A*. Breadth-first search
could stop earlier, at generation; the work tests at the same moment in every search, so that the number of
expanded states means the same in all of them.

### Worked example

On the field above, with every action costing 1, breadth-first search expands 26 of the 54 states that can be
reached before a goal leaves the queue. Uniform cost expands states in the same layers of $g$, and the
cheapest path costs 4.

### Cost

Both keep every state they reach. With branching factor $b$ and the goal at depth $d$, breadth-first search
reaches $O(b^d)$ states in time and memory. On a finite graph that is bounded by the graph: $O(V + E)$ for
the queue, and $O((V + E) \log V)$ with the heap.

## A*

A* orders the frontier by

$$
f(s) = g(s) + h(s)
$$

where $g(s)$ is the cost of the best path known from the start to $s$ and the **heuristic** $h(s)$ estimates
the cost from $s$ to the nearest goal. So $f(s)$ estimates the cost of a whole path through $s$. With $h = 0$
it is uniform-cost search.

### When the answer is a cheapest path

Let $`h^*(s)`$ be the exact cost from $s$ to the nearest goal and $`C^*`$ the cost of a cheapest solution.

- $h$ is **admissible** when $`0 \le h(s) \le h^*(s)`$ for every state: it never overestimates.
- $h$ is **consistent** when $h(s) \le c(s, t) + h(t)$ for every action from $s$ to $t$, and $h$ is 0 at the
  goals. A consistent heuristic is also admissible: add the inequality along a cheapest path to a goal.

With an admissible $h$, A* returns a path of cost $`C^*`$. Suppose a goal $t$ with $`g(t) > C^*`$ were about to
leave the frontier. Some state $s$ of a cheapest path is in the frontier with its best $g$, because the start
was, and each state of that path enters when the one before it is expanded. Then

```math
f(s) = g(s) + h(s) \le g(s) + h^*(s) = C^* < g(t) = f(t)
```

so $s$ leaves first, not $t$.

With a consistent $h$, $f$ never decreases along a path, so the first time a state leaves the frontier its $g$
is already the best, and no state is expanded twice. With an $h$ that is admissible but not consistent, a
state may have to be expanded again when a cheaper path turns up, and the code allows for it.

### Designing heuristics

A good way to get an admissible heuristic is to **relax** the problem: drop some of its rules and compute the
exact cost of what is left. Dropping rules only adds solutions, so the relaxed cost cannot be larger.

For the minefield, let $L$ be the live bombs, $|L|$ their number, $d(x, y)$ the Manhattan distance between two
cells and $p$ the cell of the sapper. Two facts hold whatever the field:

1. every live bomb takes one action of its own, of cost 1;
2. a move changes the Manhattan distance to any cell by at most 1 and costs at least 1, and a bomb is disarmed
   from a cell at distance 1. So reaching the side of bomb $x$ takes at least $d(p, x) - 1$ moves, and going from
   the side of bomb $x$ to the side of bomb $y$ takes at least $\max(0, d(x, y) - 2)$.

They give these heuristics, all 0 when $L$ is empty:

| Name | $h(p, L)$ | What was relaxed |
|---|---|---|
| `count` | $\lvert L\rvert$ | moving is free |
| `farthest` | $\lvert L\rvert + \max_{x \in L} (d(p, x) - 1)$ | only the walk to the farthest bomb counts |
| `tree` | $\lvert L\rvert + \min_{x \in L} (d(p, x) - 1) + \mathrm{MST}(L)$ | the walk becomes a tree |
| `both` | $\max(\text{farthest}, \text{tree})$ | |

$\mathrm{MST}(L)$ is the weight of a minimum spanning tree over the bombs, with weight
$\max(0, d(x, y) - 2)$ on the edge between $x$ and $y$. A solution visits the bombs in some order
$x_1, x_2, \dots, x_k$, so by fact 2 it has at least $(d(p, x_1) - 1) + \sum_i \max(0, d(x_i, x_{i+1}) - 2)$
moves. The first term is at least the minimum over the bombs. The sum is the weight of a path through all the
bombs, which is one of their spanning trees, so it is at least the weight of the minimum one. Adding fact 1 gives
`tree` $`\le h^*`$.

`both` is admissible because the larger of two numbers that are at most $`h^*`$ is at most $`h^*`$.

All four are consistent too. Moving changes $\lvert L\rvert$ by 0 and each distance from $p$ by at most 1, so $h$ falls
by at most 1, and the move costs at least 1. Disarming $y$ costs 1, and $\lvert L\rvert$ falls by 1. The rest must not
fall: for `farthest`, $y$ is at distance 1, so its term was 0 and the maximum over the others is the same or 0 as
before. For `tree`, the minimum was 0, because of $y$. Joining $y$ to the tree of the other bombs by its
cheapest edge gives a spanning tree, so

```math
\mathrm{MST}(L) \le \mathrm{MST}(L \setminus \{y\}) + \min_{x \ne y} \max(0, d(x, y) - 2)
\le \mathrm{MST}(L \setminus \{y\}) + \min_{x \ne y} (d(p, x) - 1)
```

where the last step uses $d(x, y) \le d(p, x) + 1$ and $d(p, x) \ge 1$. The right side is the same part of $h$
after the action.

A tempting one that fails is `sum`, $\lvert L\rvert + \sum_{x \in L} (d(p, x) - 1)$. It counts the walk to each bomb as if
the sapper came back to $p$ every time. On the field above it gives $3 + (0 + 1 + 1) = 5$ at the start, and the
exact cost is 4.

### Worked example

A* with `both` on the same field. At the start `count` is 3, `farthest` is $3 + 1 = 4$, and `tree` is
$3 + 0 + 0 = 3$, because neighbouring bombs are joined at no cost. So `both` is 4, which happens to be exact.

| Step | State that leaves the frontier | $g$ | $h$ | $f$ | Entered the frontier, with $f$ |
|---|---|---|---|---|---|
| 1 | at (1,1), three bombs | 0 | 4 | 4 | down: 5; disarm (1,2): 4 |
| 2 | at (1,1), live (2,2) (3,1) | 1 | 3 | 4 | down: 4; right: 6 |
| 3 | at (2,1), live (2,2) (3,1) | 2 | 2 | 4 | disarm (3,1): 4; disarm (2,2): 4 |
| 4 | at (2,1), live (2,2) | 3 | 1 | 4 | disarm (2,2): 4; up: 6; down: 6 |
| 5 | at (2,1), no bombs | 4 | 0 | 4 | it is a goal |

Four states are expanded, where breadth-first search expanded 26. With `sum` the search takes the lower path of
the diagram and returns a cost of 5.

### Cost

A* expands every state with $`f(s) < C^*`$ that it can reach through such states, and some of those with
$`f(s) = C^*`$. The closer $h$ is to $`h^*`$, the fewer they are. If $h_1 \le h_2$ everywhere and both are consistent, A*
with $h_2$ expands no more states than with $h_1$, except for ties at $`f = C^*`$. In the worst case the number is
still exponential in the length of the solution, and so is the memory. A better heuristic takes longer to
compute; the work keeps the spanning tree of each set of bombs, so each is computed once.

On 100 fields of each size, with unit costs (`python -m searchgames compare --boards 100`):

| Mean of expanded states | 5x5 | 7x7 | 9x9 |
|---|---|---|---|
| breadth-first | 346.9 | 3274.0 | 24387.9 |
| A*, `count` | 144.6 | 1439.1 | 11636.8 |
| A*, `farthest` | 24.6 | 161.2 | 1000.6 |
| A*, `tree` | 36.1 | 189.4 | 699.1 |
| A*, `both` | 18.5 | 96.1 | 425.0 |

`farthest` is better on small fields and `tree` on large ones, where the walk between the bombs weighs more.

### In the code

`searchgames/search.py` has `breadth_first` and `a_star`, which know nothing about minefields, and
`exact_costs`, which computes $`h^*`$ for every state of a small problem by running Dijkstra's algorithm backwards
from the goals. `searchgames/minefield.py` has the problem and the heuristics. The tests compare each heuristic
with $`h^*`$ on every state of 36 small fields, and check consistency on every action.

## Giving up the cheapest path

**Weighted A\*** orders the frontier by $`g(s) + w\,h(s)`$ with $w > 1$, and so trusts the estimate more than the
cost already paid. With an admissible $h$ its answer costs at most $`w\,C^*`$. The argument is the one above: the
state $s$ of a cheapest path in the frontier has
$`g(s) + w\,h(s) \le w\,(g(s) + h^*(s)) = w\,C^*`$, so no goal of a larger cost leaves before it.

`python -m searchgames solve --costs nerves --weight 3` finds a path of cost 27 and expands 96 states.

## Common mistakes

- **Testing for the goal when a state is generated**, in A* or uniform cost. The first path to a goal need not be the
  cheapest one.
- **Using an inadmissible heuristic without noticing.** The search still returns a path, only a dearer one.
  Compare the costs with uniform cost on small problems, as the tests do.
- **Never updating a state that was already expanded** when the heuristic is admissible but not consistent.
- **Comparing numbers that count different things**: states generated, states expanded, and entries of the heap
  are not the same.
- **Using breadth-first search with different costs.** On 100 fields of 7x7 with the `nerves` costs, its path was
  a cheapest one on 15.

## Check yourself

1. Why is $\lvert L\rvert + d(p, x) - 1$ admissible for the farthest bomb $x$, and not for the sum over all bombs?
2. Add diagonal moves of cost 1. Is `farthest` still admissible? Which distance would fix it?
3. Two bombs are at distance 5. How many moves are needed between disarming one and the other, at least?
4. Run `python -m searchgames admissible --size 6`. Which heuristic is the closest to the exact cost, and why
   does it not expand the fewest states in `compare`?

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. State spaces,
  uninformed search, A* and how to design heuristics.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. State space search and heuristic search, with many small examples.
- COPPIN, B. Inteligência artificial. LTC, 2010. Search methods, in Portuguese.
- HART, P. E.; NILSSON, N. J.; RAPHAEL, B. A formal basis for the heuristic determination of minimum cost paths.
  IEEE Transactions on Systems Science and Cybernetics, 4(2), 100-107, 1968. DOI 10.1109/TSSC.1968.300136. The
  paper that introduced A*, with the proof that it finds a cheapest path.

See the [artificial intelligence references](../../docs/references/artificial-intelligence.md).
