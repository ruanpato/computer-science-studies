**English** · [Português](dynamic-programming-and-greedy.pt-BR.md)

# Dynamic programming, greedy choices and divide and conquer

Three ways to build the answer of a problem from the answers of smaller ones. They differ in how many smaller problems there
are and in how many of them have to be solved: all the parts, each repeated part once, or only the one that a rule picks.

**Before reading:** [Analysis of algorithms](algorithm-analysis.md), for $\Theta$ and the recurrences.
**In this repository:** the lists of [advanced programming techniques](../advanced-programming-techniques/README.md),
[list 4](../advanced-programming-techniques/list-04/README.md) and
[list 5](../advanced-programming-techniques/list-05/README.md) above all.

## Divide and conquer

Split the input into parts that do not depend on each other, solve each one the same way, and join the answers. Merge sort
splits by position and works when it joins; quick sort works when it splits. Both are in
[Sorting and searching](sorting-and-searching.md).

### Worked example

A bitmap can be written as a tree: a region whose bits are all equal is that bit, and any other is a `D` followed by its four
quarters, where an odd row or column goes to the first quarters. Take three rows of four bits:

```text
0 0 1 1
0 0 1 1
0 1 0 0
```

```mermaid
graph TD
    all["whole: D"] --> a["top left: 0"]
    all --> b["top right: 1"]
    all --> c["bottom left: D"]
    all --> d["bottom right: 0"]
    c --> e["0"]
    c --> f["1"]
```

The bottom left quarter is the row `0 1`, which has no lower half, so it has two parts and not four. Reading the tree from the
top, each vertex before its parts, gives `D01D010`.

### Cost

To find out whether a region is uniform, the solution looks at its $n$ bits, and then at each quarter:

$$
T(n) = 4 T(n/4) + \Theta(n) = \Theta(n \log n)
$$

Each level of the division looks at every bit once, and there are about $\log_4 n$ levels.

### In the code

[`uva_183.cpp`](../advanced-programming-techniques/list-04/uva_183.cpp): `quarters` is the division, and it is the same for
`compress`, which writes the tree, and for `expand`, which reads it. The division is the only place that knows about odd
sizes and empty quarters.

## Dynamic programming

Sometimes the parts repeat. The fewest coins of 1, 3 and 4 that make 6 come from the fewest that make 5, 3 or 2, and 2 is
needed again for 3 and for 5:

```mermaid
graph LR
    6 --> 5
    6 --> 3
    6 --> 2
    5 --> 4
    5 --> 2
    5 --> 1
    3 --> 2
    3 --> 0
    4 --> 3
    4 --> 1
    4 --> 0
    2 --> 1
    1 --> 0
```

A recursion that follows every arrow solves the same amounts again and again, and the number of calls grows exponentially.
There are only seven amounts, though. **Dynamic programming** solves each one once, in an order in which what it needs is
ready, and writes the answer in a table:

| amount | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| fewest coins | 0 | 1 | 2 | 1 | 1 | 2 | 2 |

It needs two things. The best answer has to contain best answers of its parts: if the 3 inside the best 6 could be made with
fewer coins, so could the 6. And the parts, which are the **states**, have to be few. To find the states, ask what the rest of
the solution needs to know about the choices already made. Here it is only the amount that is left.

### Worked example

The **edit distance** between two words is the fewest insertions, removals and changes of a letter that turn one into the
other. Look at the end of both: either the last letter of $x$ goes away, or the last one of $y$ was inserted, or the two are
matched, for free if they are equal. So the states are the beginnings of the two words. Let $D(i, j)$ be the distance between
the first $i$ letters of $x$ and the first $j$ of $y$:

$$
D(i, j) = \min(D(i-1, j) + 1, \quad D(i, j-1) + 1, \quad D(i-1, j-1) + [x_i \neq y_j])
$$

with $D(i, 0) = i$ and $D(0, j) = j$. The bracket is 1 when the letters differ and 0 when they do not. From `casa` to `asas`:

| | | a | s | a | s |
|---|---|---|---|---|---|
| | **0** | 1 | 2 | 3 | 4 |
| c | **1** | 1 | 2 | 3 | 4 |
| a | 2 | **1** | 2 | 2 | 3 |
| s | 3 | 2 | **1** | 2 | 2 |
| a | 4 | 3 | 2 | **1** | **2** |

The answer is the last cell, 2. The cells in bold are a way back from it, which tells the edits: remove the `c`, keep `asa`,
insert an `s`. A comparison position by position would say 4, because it never moves one word along the other.

### Cost

The time is the number of states times the work of each one: $\Theta(nm)$ for words of $n$ and $m$ letters. Each row needs
only the row above it, so the memory can be one row, unless the edits themselves are wanted.

### Fewer states

With two words of 100,000 letters the table has $10^{10}$ cells. URI 2017 asks for the distance only when it is at most
$k \leq 100$, and there are two ways to use that. Number the diagonals of the table by $j - i$.

- **A band.** Each step away from the main diagonal is an insertion or a removal, so a cell more than $k$ diagonals away has
  more than $k$ edits. Keep $2k + 1$ cells in each row: $\Theta(kn)$.
- **Diagonals as states.** Along a diagonal the distance never goes down, so it is enough to know how far each diagonal gets
  with $0$ edits, with $1$, and so on. From each place, equal letters are free. For `casa` and `asas`: with no edit the main
  diagonal does not leave the start; with one, the removal of `c` takes diagonal $-1$ through `asa`, to the end of `casa`;
  with two, the insertion of `s` gets to the last cell. Three useful numbers, and not 25 cells. It is $O(kn)$ as well, and it
  stops at the answer.

### In the code

[`uri_2017_band.cpp`](../advanced-programming-techniques/list-05/uri_2017_band.cpp) is the band, and
[`uri_2017.cpp`](../advanced-programming-techniques/list-05/uri_2017.cpp) goes by diagonals: `reach[d]` is how many letters of
$x$ diagonal `d` has taken. On the same input of 100,000 letters, with $k = 100$, the first took 1.75 s and the second 0.04 s,
on a busy laptop.

## Greedy choices

A greedy algorithm makes the choice that looks best now and never goes back, so it solves one smaller problem, and not all of
them. It is short and fast, and often wrong: with the coins of 1, 3 and 4, to take the largest coin that fits makes 6 as
$4 + 1 + 1$, and $3 + 3$ has one coin less. It needs a proof.

### The exchange argument

Take any solution that does not follow the rule, change it in one small place so that it follows the rule a bit more, and show
that it did not get worse. If that can be repeated until the solution is the one of the algorithm, then that one is as good as
any.

A shoemaker has jobs, does one at a time, and pays for each day that a job waits to start. Job $i$ takes $T_i$ days and costs
$S_i$ cents for each day of wait. In which order should they be done? Take two neighbours in some order, $i$ and then $j$, that
start after $w$ days. Swapping them changes the wait of no other job. The two pay

$$
w S_i + (w + T_i) S_j \quad \text{in this order, and} \quad w S_j + (w + T_j) S_i \quad \text{swapped.}
$$

The difference is $T_i S_j$ against $T_j S_i$: $i$ should come first when $T_i / S_i < T_j / S_j$. An order with two neighbours
against this rule gets better with the swap, so the best order goes by $T / S$.

### Worked example

| Job | $T$ (days) | $S$ (cents a day) | $T / S$ |
|---|---|---|---|
| A | 3 | 9 | 0.33 |
| B | 1 | 1 | 1 |
| C | 2 | 8 | 0.25 |

| Rule | Order | Fine |
|---|---|---|
| shortest job first | B, C, A | $1 \times 8 + 3 \times 9 = 35$ |
| highest fine first | A, C, B | $3 \times 8 + 5 \times 1 = 29$ |
| smallest $T / S$ first | C, A, B | $2 \times 9 + 5 \times 1 = 23$ |

All three rules sound right. The argument says which one is, and 23 is in fact the lowest of the six orders.

### In the code

[`uva_10026.cpp`](../advanced-programming-techniques/list-04/uva_10026.cpp) is a sort by $T_i S_j < T_j S_i$. It multiplies
because a division would round, and two equal ratios could come out different. The sort is stable, because the problem asks
for the first order among the tied ones.

Other greedy algorithms of this area have their own proofs: Dijkstra's takes the closest vertex
([Shortest paths](shortest-paths.md)), and Prim's and Kruskal's the lightest edge of a cut ([Graphs](graphs.md)).

## Which one

| Question | Answer | Technique |
|---|---|---|
| Are the parts independent, and each one different? | yes | divide and conquer |
| Do the parts repeat, and are the different ones few? | yes | dynamic programming |
| Is there a rule for the next choice, with a proof? | yes | greedy |
| None of these? | | an exhaustive search, with as much cut from it as possible |

When a rule seems right and the proof does not come, ask a computer for a counterexample. Write the slowest program that is
certainly right, which tries everything, and compare the two on thousands of small random inputs. Small ones are enough: the
coins above fail at 6. That is what
[`tests/stress.py`](../advanced-programming-techniques/tests/stress.py) does with the solutions of the lists. It can refute a
rule and cannot prove one.

## Common mistakes

- **A state that forgets something.** If the same state can be reached by two choices that leave different options open, the
  table mixes them. Add what is missing to the state, such as the last element taken or the uses left.
- **An order in which a cell is not ready.** Each state has to come after the ones it reads. A single row is the usual trap:
  the cell above, the one to the left and the one in the diagonal are three different moments of the same vector.
- **Zero in place of "impossible".** A state with no solution needs a value that loses every comparison, and that does not
  overflow when 1 is added to it.
- **A greedy rule that was only tested on the examples.** Two or three examples agree with many wrong rules.
- **Comparing ratios with a division.** Multiply, and check that the product fits in the type.

## Check yourself

1. The distance from `ab` to `ba` is 2. How many ways back are there from the last cell of its table, and which edits does each
   one mean?
2. With the coins of 1, 5, 10 and 25, the largest coin first is right. Where does the argument fail for 1, 3 and 4?
3. Change `uva_10026.cpp` to sort by the highest fine, build it with `make`, and run
   `python3 tests/stress.py list-04/uva_10026.cpp`. How large is the input that shows the mistake?
4. The check of a uniform region of the bitmap can be made in constant time after the sums from the corner are ready. What
   does the recurrence become, and what is its answer?
5. What should a cell of the edit distance keep so that the program can print the edits, and why does one row not do?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Divide and conquer, dynamic programming and greedy algorithms, each with a chapter of its own.
- WAGNER, R. A.; FISCHER, M. J. The string-to-string correction problem. Journal of the ACM, 21(1), 1974. The table of the edit distance.
- UKKONEN, E. Algorithms for approximate string matching. Information and Control, 64(1-3), 1985. The band and the diagonals.
- SMITH, W. E. Various optimizers for single-stage production. Naval Research Logistics Quarterly, 3(1-2), 1956. The order by the ratio, for jobs with different weights.

The DOI or ISBN of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
