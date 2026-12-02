**English** · [Português](game-playing.pt-BR.md)

# Game playing: minimax and alpha-beta

In a game against someone, a plan is not a path: the other player chooses every second step. Minimax assumes
that they choose well and finds the move whose worst outcome is the best. Alpha-beta pruning finds the same
move without looking at all the replies, and an evaluation function allows the search to stop before the end.

**Before reading:** recursion, trees, and [heuristic search](heuristic-search.md) for the counting of expanded states.
**In this repository:** [search-and-games](../search-and-games/README.md), which plays the dominoes of
[domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.md).

## Minimax

Take a game of two players where what one wins the other loses. Call the player who is choosing Max and the
other one Min. Every finished game has a value for Max: here 100 for a win, 0 for a draw and −100 for a defeat.
The value of any other position is what Max gets when both play as well as possible from there:

$$
V(s) =
\begin{cases}
\text{result}(s) & \text{if the game is over} \\
\max_{a} V(s \cdot a) & \text{if it is Max's turn} \\
\min_{a} V(s \cdot a) & \text{if it is Min's turn}
\end{cases}
$$

where $s \cdot a$ is the position after the move $a$.

### How it works

```text
value(s, depth):
    if s is over: return its result for Max
    if depth = 0: return evaluate(s)
    if it is Max's turn: return the largest  value(s . a, depth - 1) over the moves a
    else:                return the smallest value(s . a, depth - 1) over the moves a
```

Whose turn it is comes from the position, not from the depth. In dominoes a player who draws a piece moves
again, so two levels in a row may belong to the same player.

### Worked example

Dominoes without a pile. The ends of the line are 0 and 6. Max holds 0-2 and 5-6, and Min holds 0-4 and 1-5.

```mermaid
flowchart TD
    S["Max to play, ends 0 and 6<br/><b>100</b>"] -->|0-2| A["Min to play, ends 2 and 6<br/><b>100</b>"]
    S -->|5-6| B["Min to play, ends 0 and 5<br/><b>-100</b>"]
    A -->|passes| A1["Max to play, ends 2 and 6<br/><b>100</b>"]
    A1 -->|5-6| A2["Max has no pieces<br/>100"]
    B -->|0-4| B1["Max to play, ends 4 and 5<br/><b>-100</b>"]
    B -->|1-5| B2["Max to play, ends 0 and 1<br/><b>100</b>"]
    B1 -->|passes| B3["Min to play, ends 4 and 5<br/><b>-100</b>"]
    B3 -->|1-5| B4["Min has no pieces<br/>-100"]
    B2 -->|0-2| B5["Max has no pieces<br/>100"]
```

Playing 5-6 wins if Min answers 1-5 and loses if Min answers 0-4. Min picks the second, so the move is worth
−100. Playing 0-2 leaves ends that Min cannot match, and Max wins. The value of the position is
$\max(100, -100) = 100$, and the move is 0-2.

### Cost

With $b$ moves per position and $m$ moves until the end, minimax visits $O(b^m)$ positions, and keeps only the
current line of play: $O(m)$ positions in memory. A whole tree of tic-tac-toe, without using symmetry, has
549,946 positions, which a test of the work counts.

### In the code

`minimax` in `searchgames/adversarial.py` works for any game with `turn`, `moves`, `play`, `is_over` and `result`.
`searchgames/domino.py` is one such game; the tests add two more, a tree written as nested tuples and
tic-tac-toe.

## Evaluation functions

A whole game is usually too long, so the search stops at a depth limit and guesses. An **evaluation function**
gives a number to an unfinished position: larger when it looks better for Max. It has to be cheap, because it runs
at most of the leaves, and its guesses have to stay strictly between defeat and victory, so that a certain win is
preferred to a promising position.

For dominoes, where the smaller hand wins, with $m$ and $t$ the hands of Max and of Min:

| Name | Value for Max |
|---|---|
| `pieces` | $\lvert t\rvert - \lvert m\rvert$ |
| `pips` | (pips in $t$ − pips in $m$) / 10 |
| `mobility` | `pieces` + (pieces of $m$ that fit the ends − pieces of $t$ that fit them) / 2 |
| `zero` | 0 |

The value of a depth-limited search is only as good as these guesses. A tournament is a way to compare them; the
README of the work has one.

## Alpha-beta pruning

Minimax computes values that cannot matter. In the example above, once 0-2 is known to be worth 100, and Min is
found to have a reply to 5-6 that gives −100, the second reply is irrelevant: whatever its value, Min can already
hold 5-6 to −100 or less, and Max will not play it.

Alpha-beta carries two numbers down the tree:

- $\alpha$: the value that Max is already sure of, from the choices above;
- $\beta$: the value that Min is already sure of, in the same sense.

When $\alpha \ge \beta$ at a position, play will not get there, and its remaining moves are skipped.

### How it works

```text
value(s, depth, alpha, beta):
    if s is over: return its result for Max
    if depth = 0: return evaluate(s)
    if it is Max's turn:
        best <- -infinity
        for each move a:
            best  <- max(best, value(s . a, depth - 1, alpha, beta))
            alpha <- max(alpha, best)
            if alpha >= beta: stop            # Min has something better above
        return best
    else:
        best <- +infinity
        for each move a:
            best <- min(best, value(s . a, depth - 1, alpha, beta))
            beta <- min(beta, best)
            if alpha >= beta: stop            # Max has something better above
        return best
```

The call at the root has $\alpha = -\infty$ and $\beta = +\infty$, and its value is exactly that of minimax. Inside the tree
the returned number is the exact value only when it falls between the $\alpha$ and $\beta$ of the call. When it does
not, it is a bound that is enough to discard the position.

### Worked example

Max picks one of three branches and then Min picks a leaf; the leaves are visited from left to right.

```mermaid
flowchart TD
    R["Max<br/><b>4</b>"] --> A["Min: <b>4</b>"]
    R --> B["Min: at most 2"]
    R --> C["Min: at most 1"]
    A --> a1["4"]
    A --> a2["7"]
    A --> a3["9"]
    B --> b1["2"]
    B -.-> b2["8 skipped"]
    B -.-> b3["6 skipped"]
    C --> c1["5"]
    C --> c2["1"]
    C -.-> c3["3 skipped"]
```

| Leaf | What is known after it |
|---|---|
| 4, 7, 9 | the first branch is worth 4, so $\alpha = 4$ |
| 2 | the second branch is worth at most 2: $\beta = 2 \le \alpha$, so 8 and 6 are skipped |
| 5 | the third branch is worth at most 5, which could still beat 4 |
| 1 | now at most 1: 3 is skipped |

Six of the nine leaves are visited. Had the 1 come before the 5, only five would be: the order of the moves
decides how much is pruned.

### Cost

With the best move always first, alpha-beta visits about $`2\,b^{m/2}`$ leaves instead of $b^m$ (Knuth and Moore give
the exact number), so the same work reaches about twice the depth. With the worst order it skips nothing. Hence the
two usual additions:

- **Move ordering.** Try the promising moves first. For dominoes, the pieces that leave the other player the fewest
  replies.
- **Iterative deepening.** Search to depth 1, then 2, then 3, and so on, and try the best line of each pass first in the
  next one. The early passes are small compared with the last one when the tree branches a lot, and there is
  always a move ready if the time runs out.

On 100 positions of dominoes, mean of the positions expanded (`python -m searchgames think --depth 10 --deals 50`):

| Depth | Minimax | Alpha-beta | With ordering | Iterative deepening |
|---|---|---|---|---|
| 4 | 50.1 | 31.1 | 22.5 | 40.5 |
| 6 | 284.6 | 106.6 | 55.6 | 129.6 |
| 8 | 1180.6 | 287.1 | 118.9 | 315.8 |
| 10 | 3508.8 | 605.5 | 197.8 | 638.0 |

In dominoes most positions have one or two moves, so the passes of iterative deepening cost more than the better
order saves. What it brings here is the early stop: when a pass reaches the end of every line it needs, the game
is solved and the next ones are not run.

## Hidden pieces

Minimax needs to know the position, and at a table of dominoes nobody does. There are three honest ways out:

1. **Play with the pieces face up.** The value is then that of another game, where both players see both hands and
   the pile. The player `open` does this. It is not a fair opponent.
2. **Look only at what is known**, as the computer player of the game in C does: it looks at the table and at its own
   hand, and leaves at the ends the numbers that show least in the pieces it cannot see.
3. **Imagine the rest.** Draw many whole positions that agree with what is known, search each with alpha-beta,
   and play the move with the best total. The player `fair` does this. It knows how many pieces the other hand has
   and remembers that a player who drew or passed had none of the two numbers at the ends.

The third has a known flaw. In each imagined position the search plays as if every piece were visible, so it
believes it can choose different moves in situations that it will not be able to tell apart. Frank and Basin
study this, which they call strategy fusion, in the play of bridge. It also never values hiding what it holds.

## Common mistakes

- **Alternating Max and Min by depth** in a game where a player may move twice in a row.
- **Reading a pruned value as exact.** Below the root a value may be a bound. Keep the best move from the root, and
  compare moves there with a strict inequality.
- **An evaluation as large as a victory.** The search may then prefer a position that looks good to a won game.
- **Evaluating from the wrong side.** The number has to be for the same player at every leaf. A test that the
  evaluation for one player is minus that for the other catches it.
- **Believing that a deeper search is always better.** With a poor evaluation it need not be.

## Check yourself

1. In the tree of alpha-beta, put the leaves of each branch in the order that prunes the most. How many are visited?
2. Why does alpha-beta give the same value for any order of the moves, but not always the same move?
3. Add 2-6 to the hand of Max in the example of dominoes. Which of the moves win?
4. Run `python -m searchgames match open fair --seed 3`. Which numbers could the other player be sure that Dona
   Zuleide did not hold after turn 12, and why?

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Adversarial search:
  minimax, alpha-beta, evaluation functions and games where part of the state is hidden.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. Heuristics in games, minimax to a fixed depth and alpha-beta.
- COPPIN, B. Inteligência artificial. LTC, 2010. Game playing, in Portuguese.
- KNUTH, D. E.; MOORE, R. W. An analysis of alpha-beta pruning. Artificial Intelligence, 6(4), 293-326, 1975.
  DOI 10.1016/0004-3702(75)90019-3. Why it is correct, and how much it can save.
- FRANK, I.; BASIN, D. Search in games with incomplete information: a case study using Bridge card play. Artificial
  Intelligence, 100(1-2), 87-123, 1998. DOI 10.1016/S0004-3702(97)00082-9. What goes wrong when the hidden cards are
  imagined one deal at a time.

See the [artificial intelligence references](../../docs/references/artificial-intelligence.md).
