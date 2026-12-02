**English** · [Português](huffman-coding.pt-BR.md)

# Huffman coding

Huffman coding writes the frequent symbols of a file with few bits and the rare ones with many, and no other
code that gives each symbol its own string of bits makes the file shorter. This note builds the code by hand,
shows why it cannot be beaten and by how much the text itself limits it, and explains the canonical form that
compressed files store.

**Before reading:** binary trees, the heap as a priority queue, and $\log_2$.
**In this repository:** [Huffman coding and a substitution cipher](../huffman-and-substitution/README.md).

## Codes without separators

ASCII gives every letter 8 bits, so a decoder cuts the file every 8 bits. When the codes have different
lengths, the decoder needs another way to know where each one ends. With $a = 0$, $b = 1$ and $c = 01$, the
bits 01 are $ab$ or $c$, and nobody can tell.

A **prefix-free** code solves it: no code is the beginning of another. The decoder reads bit by bit, and the
first time that what it read is a code, it is that symbol and no other. Such a code is a binary tree: each
edge is a bit, each symbol is a leaf, and a leaf has nothing below it.

The lengths $\ell_1, \dots, \ell_n$ of a prefix-free code are not free. A leaf at depth $\ell$ takes the part
$2^{-\ell}$ of the tree, and the parts do not overlap, so

$$
\sum_{i=1}^{n} 2^{-\ell_i} \le 1 .
$$

This is the **Kraft inequality**, and it also works the other way: any lengths that satisfy it belong to some
prefix-free code. When the sum is exactly 1, the tree has no empty place and the code is **complete**.

## Huffman's algorithm

### How it works

With the number of times $w_s$ that each symbol $s$ appears, build the tree from the leaves to the root:

```text
HUFFMAN(w)
    Q = a priority queue with one leaf of weight w[s] for each symbol s
    while Q has more than one node
        x = take the lightest node of Q
        y = take the lightest node of Q
        put in Q a node of weight x.weight + y.weight, with children x (bit 0) and y (bit 1)
    return the node left in Q
```

The code of a symbol is the path from the root to its leaf. The choice is greedy: the two lightest nodes will
be the deepest leaves, where a long code costs the least.

### Worked example

The word CAPIVARA has 8 letters: A three times, and C, I, P, R and V once each. Ties are broken as the program
does: leaves first, in the order of the alphabet, and then the older nodes.

| Step | Lightest two | New node | Queue after the step |
|---|---|---|---|
| 1 | C (1), I (1) | CI (2) | P 1, R 1, V 1, CI 2, A 3 |
| 2 | P (1), R (1) | PR (2) | V 1, CI 2, PR 2, A 3 |
| 3 | V (1), CI (2) | VCI (3) | PR 2, A 3, VCI 3 |
| 4 | PR (2), A (3) | PRA (5) | VCI 3, PRA 5 |
| 5 | VCI (3), PRA (5) | root (8) | root 8 |

```mermaid
flowchart TD
    root((8)) -->|0| vci((3))
    root -->|1| pra((5))
    vci -->|0| V["V 1"]
    vci -->|1| ci((2))
    ci -->|0| C["C 1"]
    ci -->|1| I["I 1"]
    pra -->|0| pr((2))
    pra -->|1| A["A 3"]
    pr -->|0| P["P 1"]
    pr -->|1| R["R 1"]
```

| Symbol | Count | Code | Bits spent |
|---|---:|---|---:|
| A | 3 | 11 | 6 |
| V | 1 | 00 | 2 |
| C | 1 | 010 | 3 |
| I | 1 | 011 | 3 |
| P | 1 | 100 | 3 |
| R | 1 | 101 | 3 |
| total | 8 | | 20 |

In ASCII the word takes 64 bits, and with 3 bits for each of the 6 letters it takes 24. The total is also the
sum of the weights of the new nodes, $2 + 2 + 3 + 5 + 8 = 20$: a leaf at depth $\ell$ is inside $\ell$ of
them.

Other ways to break the ties give other trees, and all of them take 20 bits.

### Why nothing is shorter

Two facts about an optimal tree are enough:

1. **The two lightest symbols can be sisters at the deepest level.** The deepest leaf has a sister, because a
   node with one child could be removed to shorten the codes below it. If those two leaves are not the two
   lightest symbols, exchange them. The exchange takes a light symbol down and a heavy one up, so the total
   does not grow.
2. **Joining them leaves a smaller problem of the same kind.** Let $x$ and $y$ be the two lightest symbols,
   and replace them with one symbol $z$ of weight $w_x + w_y$. Any tree for the new problem becomes a tree for
   the old one when $z$ gets $x$ and $y$ as children, and its total grows by exactly $w_x + w_y$, whatever the
   tree. So the best tree for the new problem gives the best tree for the old one.

By induction on the number of symbols, the algorithm gives an optimal tree. The tests of the work check the
same thing by force: for up to 7 symbols, they try every set of lengths that satisfies the Kraft inequality,
and none is cheaper.

### Cost

With $n$ different symbols there are $n - 1$ steps, each with three operations on a heap of at most $n$ nodes:
$O(n \log n)$. Counting and encoding are linear in the size of the file. For bytes $n \le 256$, so the tree
costs almost nothing beside the rest.

### In the code

`build_tree` in [`huffman.py`](../huffman-and-substitution/coding/huffman.py) is the pseudocode, with the
order of creation as the second key of the heap, so that the same counts always give the same tree:

```python
while len(heap) > 1:
    weight0, _, zero = heapq.heappop(heap)
    weight1, _, one = heapq.heappop(heap)
    weight = weight0 + weight1
    heapq.heappush(heap, (weight, order, Branch(weight, zero, one)))
    order += 1
```

Two inputs need a rule of their own. An empty file has no tree. A file with a single symbol has a tree that is
one leaf, whose path is empty; the program gives it the code 0, so each symbol takes one bit.

## The limit: entropy

If the symbol $s$ is a share $p_s$ of the file, the **entropy** of these shares is

$$
H = \sum_s p_s \log_2 \frac{1}{p_s} \quad \text{bits per symbol.}
$$

Shannon showed that the average length $L = \sum_s p_s \ell_s$ of a prefix-free code is never below $H$. A
Huffman code, with two symbols or more, satisfies

$$
H \le L < H + 1 .
$$

The two are equal when every share is a power of $\tfrac12$: the ideal length $\log_2 (1/p_s)$ is then a whole
number. In `aaaabbcd` the shares are $\tfrac12, \tfrac14, \tfrac18, \tfrac18$, the codes have 1, 2, 3 and 3
bits, and $L = H = 1.75$. In CAPIVARA,
$H = \tfrac38 \log_2 \tfrac83 + 5 \cdot \tfrac18 \log_2 8 \approx 2.406$, and $L = 20/8 = 2.5$.

The limit holds for codes that see one symbol at a time. `gzip` goes below it because it first replaces
repeated strings with references to the earlier ones, and only then applies Huffman codes. In the sample
report of the work, the Huffman code takes 4.524 bits per byte, the entropy is 4.487, and `gzip` takes 4.235,
header included.

## Canonical codes

A decoder needs the code table, and the table has to travel in the file. Storing the tree or the counts works,
but there is something smaller. Only the **lengths** decide the size of the file, so the codes themselves can
be replaced by any others of the same lengths. The canonical code is the choice that needs nothing else to be
written again.

### How it works

1. Sort the symbols by length, and by value among equal lengths.
2. The first code is all zeros.
3. Each next code is the one before it plus 1, with zeros added to the right when the length grows.

### Worked example

In CAPIVARA the lengths are A 2, V 2, C 3, I 3, P 3 and R 3:

| Symbol | Length | Computation | Canonical code |
|---|---:|---|---|
| A | 2 | start | 00 |
| V | 2 | $00 + 1$ | 01 |
| C | 3 | $01 + 1 = 10$, one zero to the right | 100 |
| I | 3 | $100 + 1$ | 101 |
| P | 3 | $101 + 1$ | 110 |
| R | 3 | $110 + 1$ | 111 |

The word becomes `100 00 110 101 01 00 111 00`, 20 bits that fill 3 bytes with four zeros at the end.

### What the file stores

The `.huf` file of the work writes how many codes have each length, 0 of 1 bit, 2 of 2 bits and 4 of 3 bits,
and then the symbols in canonical order, `AVCIPR`. The decoder needs no tree either. The codes of one length
are consecutive numbers, so it reads bits into a number and asks, at each length, whether the number is below
the first code of that length plus how many there are. If it is, the distance from the first code is the
position of the symbol in the list.

For the bits 110: at length 1 there is no code; at length 2 the codes are 0 and 1, and $11_2 = 3$ is past
them; at length 3 they are 4 to 7, and $110_2 = 6$ is the one at position 2, after the two symbols of length
2: P.

The DEFLATE format, which `gzip` and PNG use, stores its Huffman codes by their lengths too, with the same two
rules of order.

## Common mistakes

- **Forgetting the header when comparing.** A code table costs bytes. CAPIVARA needs 3 bytes of payload and 19
  of header, so the file grows. Compare whole files.
- **Not storing how many symbols there are.** The payload ends in the middle of a byte, and the zeros that
  fill it look like codes. The file has to say the size of the original.
- **Losing the single symbol.** A tree with one leaf gives the empty code, and 4,096 letters Z become nothing.
- **Expecting gains from random or already compressed data.** When all the bytes are about as frequent, every
  code has about 8 bits, and the header makes the file larger.
- **Breaking ties in a way that changes between runs.** If the decoder rebuilds the tree from the counts, it
  has to break the ties like the encoder. A canonical code removes the problem.
- **Taking it for encryption.** The table is in the file: anyone can decode it.

## Check yourself

1. Build the tree of `BANANA` by hand, with the ties broken as above. How many bits does the word take?
   (Answer:
   9. Check with `./run security/huffman-and-substitution run tree --text BANANA`.)
2. Why is a symbol with more than half of the weight always a child of the root?
3. The lengths of a code are 1, 2, 3 and 3. Write its canonical code. Is it complete?
4. With counts 1, 1, 2, 3, 5 and 8, how long is the longest code? Why are the Fibonacci numbers the worst
   case?
5. Take the canonical table of CAPIVARA and decode `100 00 110 00` without the spaces.

## References

- HUFFMAN, D. A. A Method for the Construction of Minimum-Redundancy Codes. Proceedings of the IRE, 40(9),
  1098–1101, 1952. The algorithm and how it is derived, in four pages.
- SHANNON, C. E. A Mathematical Theory of Communication. Bell System Technical Journal, 27(3), 379–423, 1948.
  Entropy, and why it is the limit.
- SCHWARTZ, E. S.; KALLICK, B. Generating a canonical prefix encoding. Communications of the ACM, 7(3),
  166–169,
  1964. The canonical form.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Rio de
  Janeiro: Elsevier, 2012. Huffman codes as an example of a greedy algorithm.
- COVER, T. M.; THOMAS, J. A. Elements of Information Theory. 2. ed. Wiley, 2006. The Kraft inequality, the
  entropy bound and Huffman codes in full.
- DEUTSCH, P. DEFLATE Compressed Data Format Specification version 1.3. RFC 1951, 1996. Section 3.2.2 rebuilds
  the codes from their lengths.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
