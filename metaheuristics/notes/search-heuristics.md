**English** · [Português](search-heuristics.pt-BR.md)

# Search heuristics

Some problems have so many possible answers that nobody can look at all of them, and no known program finds the
best one quickly on every instance. A *heuristic* looks at some of them and returns the best it saw. A
*metaheuristic* is a plan for such a search that does not depend on the problem: how to walk from one answer to the
next, when to accept a worse one, how to combine good ones. This text builds the best-known plans on one problem, the
travelling salesman, and says how to compare them fairly.

**Before reading:** what a graph is, and why NP-hard problems resist exact search:
[NP-completeness, SAT and reductions](../../theory-of-computation/notes/np-completeness.md).
**In this repository:** [search heuristics for the travelling salesman problem](../travelling-salesman/README.md),
whose command `tsp` runs every example below; the file names under `examples/` are those of that work.

## The problem

There are $n$ cities and a distance $d(a, b)$ between every two. A *tour* visits each city once and returns to the
first. Find the shortest.

A tour is a circular order, in either direction, so there are $(n-1)!/2$ of them. For 13 cities that is 239,500,800,
and for 100 cities about $10^{156}$.

The question "is there a tour of length at most $L$?" is NP-complete: a tour is a certificate that is easy to check,
and the Hamiltonian cycle problem reduces to it. Give length 1 to the edges of the graph and 2 to the missing ones,
and ask for a tour of length $n$.

### When the answer can be exact

A path that starts at a fixed city, visits the set $S$ and ends at $c \in S$ has some length. Only the shortest one
matters, however it orders the cities between. Call its length $D(S, c)$:

```math
D(\{c\}, c) = d(\text{start}, c)
\qquad
D(S, c) = \min_{b \in S \setminus \{c\}} D(S \setminus \{c\}, b) + d(b, c)
```

The shortest tour closes the best of the full paths. This is the dynamic programming of Held and Karp, with
$O(n^2 2^n)$ steps and $O(n 2^n)$ numbers to keep: far fewer than $(n-1)!/2$, and still twice as many for each city
more. `tsp exact` stops at 18 cities, and `tsp exact examples/cafes.tsp` finds 3,482.

## Paying for a look

To compare two searches, give them the same amount of work. Time depends on the machine and on the programmer, so the
work is counted: here, the looks at a distance.

Computing a tour from nothing takes $n$ looks, which is *one cost computation*. A small change takes fewer. If the
roads $ab$ and $cd$ leave a tour and $ac$ and $bd$ enter it, the rest stays, and

$$
\Delta = d(a, c) + d(b, d) - d(a, b) - d(c, d)
$$

takes 4 looks, or $4/n$ of a cost computation. With 100 cities, 25 changes cost as much as one tour. That difference
is why the searches below that walk by small steps do so well.

In the program, the techniques cannot see the distances. They ask an object that counts and that ends the search when
the budget is gone. The README of the work has [the exact rules](../travelling-salesman/README.md#the-budget).

## Two ways to begin

**Random search** draws tours and keeps the best. A random tour of 250 cities is about ten times as long as a good one,
and drawing more hardly helps: the lengths of random tours are close together, and the short ones are too rare to be
drawn.

**The nearest neighbour** is a *greedy construction*. It starts in a city, always takes the shortest road to a city that
is left, and goes home at the end. It looks at $n(n-1)/2$ distances. When the distances obey the triangle inequality,
its tour is at most $\frac{1}{2} \lceil \log_2 n \rceil + \frac{1}{2}$ times as long as the shortest, a bound by
Rosenkrantz, Stearns and Lewis. In the experiments of the work, with a try from each city, it is 16% to 18% longer on
the three hardest instances.

### Worked example

On the chessboard of `examples/chessboard.tsp`, the best nearest-neighbour tour has length 7,560, and the shortest has
6,400. `tsp solve examples/chessboard.tsp --with nearest --map` draws it. It is perfect for most of the way and then has
to cross the board for the squares that it passed by: no choice was wrong when it was made, and all of them together
were.

## Local search

### How it works

A *neighbourhood* says which tours are one step away. **2-opt**, by Croes, takes out two roads and puts in the only two
others that give a tour again, which turns around the piece between them:

```mermaid
flowchart LR
    subgraph before
        direction LR
        a1((a)) --> b1((b)) -. piece .-> c1((c)) --> d1((d))
    end
    subgraph after
        direction LR
        a2((a)) --> c2((c)) -. the piece, turned around .-> b2((b)) --> d2((d))
    end
    before ==> after
```

A tour has $n(n-3)/2$ neighbours. **Monotone local search** goes down:

```text
tour = a first tour
while some neighbour is shorter:
    tour = a shorter neighbour
```

It stops at a *local optimum*, which no single exchange improves. That can be far from the shortest tour, so the search
starts again from another first tour until the budget is gone.

### Worked example

Four corners of a square of side 10: 1 at $(0, 0)$, 2 at $(10, 10)$, 3 at $(10, 0)$ and 4 at $(0, 10)$. The tour
1 2 3 4 uses both diagonals, which are 14 after rounding: $14 + 10 + 14 + 10 = 48$. Take out the diagonals, 1–2 and 3–4,
and put in 1–3 and 2–4:

$$
\Delta = 10 + 10 - 14 - 14 = -8
$$

The new tour, 1 3 2 4, has length 40. In the plane, two roads that cross can always be exchanged for a shorter pair, so
a local optimum of 2-opt has no crossings, apart from the effects of rounding.

### Looking in the right places

If a move makes the tour shorter, one of its new roads is shorter than one of the old ones, say $d(a, c) < d(a, b)$ from
the point of view of $a$. So it is enough to keep, for each city, a list of its nearest ones, and to look at it only as
far as the road that would leave. With lists of 20 cities, the work of a step does not grow with the square of $n$. The
price is that moves outside the lists are never seen. On `examples/lakes.tsp`, whose cities are in groups of about
twenty, lists of 10 hide the roads between the groups, and the best tour is 3% longer:

| `neighbours` | best of 20 runs of `annealing` |
|---|---:|
| 10 | 3,588 |
| 20 | 3,486 |

### In the code

`TwoOpt` and `descend`, in [local.cpp](../travelling-salesman/src/local.cpp).

## Getting out of a local optimum

### Tabu search

Make the best move, *even if the tour gets longer*. Alone this would be useless: the best move after a step up is the
step back. So the search has a memory. After a move, the roads that left are forbidden, *tabu*, for some steps. A
forbidden move is allowed all the same when it gives the best tour so far, the *aspiration* rule.

```text
repeat:
    move = the best move that is allowed
    make it, shorter or not
    forbid the roads that it took out for the next t steps
```

A short memory lets the search run in circles, and a long one forbids the good roads. Each step looks at the whole
neighbourhood, so steps are expensive: with lists of 20, up to 122 cost computations.

### Simulated annealing

Try *one random move* and look at $\Delta$. If it is not positive, accept it. Otherwise accept it with probability

$$
P(\Delta) = e^{-\Delta / T}
$$

$T$ is the *temperature*. The rule is the one by Metropolis and others for simulating a substance at that temperature,
and Kirkpatrick, Gelatt and Vecchi took it to optimisation: cool it slowly, and it settles in a state of low energy.

| $\Delta$ | $T = 20$ | $T = 2$ |
|---:|---:|---:|
| 1 | 0.951 | 0.607 |
| 10 | 0.607 | 0.0067 |
| 50 | 0.082 | $1.4 \cdot 10^{-11}$ |

Hot, it walks almost anywhere; cold, it is a local search. Between them, it settles the large shape of the tour first
and the details later. In the work, the temperature falls from $T_0$ to $T_1$ by the same factor in equal parts of the
budget: after the part $p$ of it, $T = T_0 (T_1 / T_0)^p$.

A step costs 4 looks, the least of all, and the temperature has to fit the budget. Cooled too fast, annealing freezes in
a bad tour. `tsp tune examples/lakes.tsp --with annealing --set hot=0.05,0.2,1,5 --set cold=0.005,0.05` shows it.

### In the code

`tabu_search` and `simulated_annealing`, in [local.cpp](../travelling-salesman/src/local.cpp).

## Many tours at once

### Ant colonies

Ants find short ways together without talking: each leaves *pheromone* on its way, and prefers ways that smell of it.
Short ways are walked more often, and smell more.

An artificial ant builds a tour road by road. In city $a$, it goes to $b$, among the cities that are left, with
probability

```math
p_{ab} = \frac{\tau_{ab}^{\alpha} \, \eta_{ab}^{\beta}}{\sum_{c} \tau_{ac}^{\alpha} \, \eta_{ac}^{\beta}}
\qquad \eta_{ab} = \frac{1}{d(a, b)}
```

where $\tau$ is the pheromone, what the colony learned, and $\eta$ is what one ant can see. With $\alpha = 0$ the ants
learn nothing, and with $\beta = 0$ they are blind. After each iteration,

```math
\tau_{ab} \leftarrow (1 - \rho) \, \tau_{ab} + \begin{cases} 1 / L & \text{if } ab \text{ is in the chosen tour, of length } L \\ 0 & \text{otherwise} \end{cases}
```

The evaporation $\rho$ forgets. In the *MAX-MIN ant system*, by Stützle and Hoos, only one tour leaves pheromone, and
$\tau$ stays between two limits, here

```math
\tau_{\max} = \frac{1}{\rho \, L_{\text{best}}} \qquad \tau_{\min} = \frac{\tau_{\max}}{2n}
```

so that no road is ever impossible and none is certain. All the pheromone begins at the maximum.

**Worked example.** In some city, two roads are left: $ab$ with length 10 and pheromone 1, and $ac$ with length 20 and
pheromone 4. With $\alpha = 1$ and $\beta = 2$ the weights are $1 / 100$ and $4 / 400$. They are the same, so the ant
goes either way with probability one half. The pheromone makes up for twice the distance.

### Evolution

An **evolutionary algorithm** keeps a population of tours. Better ones are more often parents, a *recombination* makes a
child of two parents, a *mutation* changes it a little, and the child takes the place of a worse tour.

A child should have what its parents share. For tours, that is roads, and not positions: 1 2 3 4 and 2 3 4 1 are the
same tour. **Edge recombination** puts the roads of both parents in one table, walks from city to city along them, and
goes first to the neighbour with the fewest roads left, which would otherwise be stranded.

**Worked example.** The mother is 1 2 3 4 5 6, and the father 2 4 3 1 6 5.

| City | Roads of the parents |
|---|---|
| 1 | 2, 6, 3 |
| 2 | 1, 3, 4, 5 |
| 3 | 2, 4, 1 |
| 4 | 3, 5, 2 |
| 5 | 4, 6, 2 |
| 6 | 5, 1 |

1. Start in 1, and cross it out of every list. Its neighbours have left: 2 has 3, 4, 5; 6 has 5; 3 has 2, 4. Go to 6,
   with one road.
2. From 6, the only road goes to 5.
3. From 5: 4 has 3, 2 left, and 2 has 3, 4. A tie; say 2.
4. From 2: 3 has 4 left, and 4 has 3. A tie; say 3, and from there 4.

The child is 1 6 5 2 3 4. The roads 1–6, 6–5, 5–2, 2–3 and 3–4 come from the parents. The one that closes it, 4–1, comes
from neither: that happens, and it is a mutation that nobody asked for.

**Memetic algorithms** send children through a local search. The recombination jumps to a new place between two good
tours, and the local search goes down from there. Each does what the other cannot: without the local search, evolution
is far behind the searches that use 2-opt; with it on one child in ten, it is the best or close to it.

### In the code

`ant_colony`, `recombine_edges`, `recombine_order` and `evolutionary_algorithm`, in
[population.cpp](../travelling-salesman/src/population.cpp).

## How good is a tour?

A search returns a length, and not its distance from the best. Without the shortest tour, a **lower bound** says how
much is left to win at most.

Take away one city. What is left of a tour is a path through all the others, which is a tree. So

```math
\text{shortest tour} \;\geq\; \text{smallest spanning tree of the others} + \text{two shortest roads of the city taken away}
```

The right side is a *1-tree*, and takes $O(n^2)$ steps. It is a weak bound, since a tree may have cities with one road and
others with five. Held and Karp made it strong. Give each city a price $\pi_a$ and make a road cost
$d(a, b) + \pi_a + \pi_b$. Every tour gets longer by the same $2 \sum \pi_a$, because it has two roads at each city, so
the order of the tours stays. The smallest 1-tree changes:

```math
\text{shortest tour} \;\geq\; w_\pi(\text{smallest 1-tree}) - 2 \sum_a \pi_a \qquad \text{for any prices } \pi
```

Raise the price of the cities with more than two roads, lower that of the ends, and repeat. The tree looks more and more
like a tour, and if it becomes one, that is the shortest.

### Worked example

For `examples/lakes.tsp`, `tsp bound` says 3,486. Some runs of annealing and of the memetic algorithm find a tour of
length 3,486. Nothing is shorter, so it is the shortest, although no search promised to find it.

### In the code

`lower_bound` and `solve_exactly`, in [reference.cpp](../travelling-salesman/src/reference.cpp).

## Comparing fairly

- **The same budget, counted in the same way.** Iterations are not a budget: one of tabu search costs thousands of
  times as much as one of annealing.
- **Many runs.** A run is a throw of dice. Compare medians and spreads, and use a statistical test before saying that one
  technique is better: [Comparing heuristics](comparing-heuristics.md).
- **Other instances for tuning.** Parameters that were chosen on the instances of the final table make that table a
  table of who was tuned most.
- **The whole curve.** Who is first after a tenth of the budget is often not the first at the end.
- **No champion for every problem.** The *no free lunch* theorems, by Wolpert and Macready, say that, averaged over all
  possible problems, all search methods do equally well. What makes one better is what it knows about the problem: here,
  that short tours are made of short roads, and that a small change is cheap to evaluate.

## Common mistakes

- Computing the whole length of each neighbour. It gives the same search, $n/4$ times as expensive.
- Comparing techniques with different numbers of looks, or counting an exchange and a whole tour as the same.
- Returning the current tour of tabu search or annealing, and not the best one that was seen.
- A tabu list that forbids tours and not roads: the search walks around the forbidden tour through tours that are almost
  the same.
- A temperature that ignores the unit of the distances. The same instance in metres and in kilometres needs other
  temperatures, and so it is better to measure them in mean roads.
- Crossing two tours as if they were strings, by cutting and gluing. The child visits some cities twice and others never.
- Distances without the rounding of the instance. A tour that is "shorter than the published optimum" is almost always
  a tour of another instance.

## Check yourself

1. How many neighbours does a tour of 100 cities have by 2-opt? How many cost computations does it take to look at all
   of them?
2. Run `tsp solve examples/chessboard.tsp --with nearest --map` with `local` in the place of `nearest`. What did the
   exchanges repair?
3. What does annealing become when $T$ is always 0? And when it is always very high?
4. In the worked example of the ants, what are the probabilities after an evaporation of $\rho = 0.5$ in which only $ab$
   gets new pheromone, of 1?
5. Recombine the parents of the worked example again, starting in 4. Does the child have a road of neither parent?
6. Why is the smallest spanning tree of *all* the cities a lower bound too? Why is the 1-tree a better one?
7. `tsp tune examples/lakes.tsp --with local --set neighbours=5,10,20,40` tries lists of different lengths. Why is more
   not always better?

## References

- BLUM, C.; ROLI, A. Metaheuristics in combinatorial optimization. *ACM Computing Surveys*, 35(3), 2003. DOI
  10.1145/937503.937505. An overview of the plans and of what they have in common.
- EIBEN, A. E.; SMITH, J. E. Introduction to Evolutionary Computing. 2. ed. Springer, 2015. Evolutionary algorithms,
  recombination of permutations and memetic algorithms.
- CROES, G. A. A Method for Solving Traveling-Salesman Problems. *Operations Research*, 6(6), 1958. DOI
  10.1287/opre.6.6.791. The exchange of two roads.
- ROSENKRANTZ, D. J.; STEARNS, R. E.; LEWIS, P. M. An Analysis of Several Heuristics for the Traveling Salesman Problem.
  *SIAM Journal on Computing*, 6(3), 1977. DOI 10.1137/0206041. How bad the nearest neighbour can be.
- BENTLEY, J. J. Fast Algorithms for Geometric Traveling Salesman Problems. *ORSA Journal on Computing*, 4(4), 1992. DOI
  10.1287/ijoc.4.4.387. Lists of near cities and the queue of cities to look at.
- GLOVER, F. Tabu Search—Part I. *ORSA Journal on Computing*, 1(3), 1989. DOI 10.1287/ijoc.1.3.190. The memory and the
  aspiration.
- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. *The Journal of Chemical Physics*,
  21(6), 1953. DOI 10.1063/1.1699114. The rule of acceptance.
- KIRKPATRICK, S.; GELATT, C. D.; VECCHI, M. P. Optimization by Simulated Annealing. *Science*, 220(4598), 1983. DOI
  10.1126/science.220.4598.671. The cooling.
- DORIGO, M.; MANIEZZO, V.; COLORNI, A. Ant system: optimization by a colony of cooperating agents. *IEEE Transactions on
  Systems, Man, and Cybernetics, Part B*, 26(1), 1996. DOI 10.1109/3477.484436. The ants.
- STÜTZLE, T.; HOOS, H. H. MAX–MIN Ant System. *Future Generation Computer Systems*, 16(8), 2000. DOI
  10.1016/S0167-739X(00)00043-1. The limits of the pheromone.
- HELD, M.; KARP, R. M. A Dynamic Programming Approach to Sequencing Problems. *Journal of the Society for Industrial and
  Applied Mathematics*, 10(1), 1962. DOI 10.1137/0110015. The exact solution.
- HELD, M.; KARP, R. M. The Traveling-Salesman Problem and Minimum Spanning Trees. *Operations Research*, 18(6), 1970, DOI
  10.1287/opre.18.6.1138, and *Part II*, *Mathematical Programming*, 1(1), 1971, DOI 10.1007/BF01584070. The lower bound
  and its ascent.
- WOLPERT, D. H.; MACREADY, W. G. No free lunch theorems for optimization. *IEEE Transactions on Evolutionary Computation*,
  1(1), 1997. DOI 10.1109/4235.585893. Why there is no best search for everything.
