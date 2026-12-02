**English** · [Português](linear-structures.pt-BR.md)

# Linear structures: arrays, stacks and linked lists

Arrays, stacks and linked lists all keep elements in a row, one after the other. They differ in how the row
is stored in memory, and that decides which operations are cheap: reaching the element at a position,
adding or removing at an end, or adding or removing in the middle.

**Before reading:** C pointers and `struct`, from [functions and records](functions-and-records.md), and the
[programming fundamentals](../programming-fundamentals/README.md) lists.
**In this repository:** [pointers and dynamic allocation](../data-structures/pointers-and-dynamic-allocation/README.md),
[stack](../data-structures/stack/README.md), [singly linked list](../data-structures/singly-linked-list/README.md),
[doubly linked list](../data-structures/doubly-linked-list/README.md),
[circular linked list](../data-structures/circular-linked-list/README.md) and the
[domino game](../data-structures/domino-game/README.md).

$n$ is the number of elements in the structure.

## Arrays and dynamic allocation

An array is one block of memory holding its elements next to each other. In C, the name of an array is the
address of its first element, so `v + i` is the address of element `i` and `*(v + i)`, the same as `v[i]`, its
value. Reaching any position is one addition, whatever the position.

`malloc` gives a block whose size is chosen when the program runs. An array that has to grow asks `realloc`
for a larger block: when the memory after the block is free, the block grows in place; when it is not,
`realloc` takes a new block, copies the old elements into it and frees the old one. Either way, the address
of the array can change.

### How it works

`growing_array.c` starts with room for 5 integers and adds 5 more each time it is full:

```text
capacity = 5; v = malloc(capacity integers); i = 0
repeat:
    if i == capacity:
        capacity = capacity + 5
        v = realloc(v, capacity integers)
    read v[i]; i = i + 1
until the value read is 0
```

### Worked example

The test `grows-past-five` types 1, 2, 3, 4, 5, 6, 7 and 0. The sixth value finds the array full:

```mermaid
flowchart LR
    subgraph s1 ["after 1 to 5: capacity 5, full"]
        a1["1"] --- a2["2"] --- a3["3"] --- a4["4"] --- a5["5"]
    end
    subgraph s2 ["realloc to 10, then 6, 7 and 0"]
        b1["1"] --- b2["2"] --- b3["3"] --- b4["4"] --- b5["5"] --- b6["6"] --- b7["7"] --- b8["0"] --- b9[" "] --- b10[" "]
    end
    s1 -->|"i == capacity"| s2
```

The program prints `|-------------Realloc-------------|` once, between the fifth and the sixth value, and
then the seven values, without the 0.

### Cost

Reading or writing a position is $`\Theta(1)`$. Growth is where the cost hides: when every `realloc` copies,
growing by a fixed 5 copies $5 + 10 + 15 + \dots$ elements, about

$$
\sum_{k=1}^{n/5} 5k \approx \frac{n^2}{10},
$$

so reading $n$ values can take $\Theta(n^2)$. Doubling the capacity instead copies
$1 + 2 + 4 + \dots + n < 2n$ elements in all, so each value costs $`\Theta(1)`$ on average over the whole run
(amortised $`\Theta(1)`$).

### In the code

`growing_array.c` checks `if (i == capacity)` before each read, and `student_records.c` allocates an array of
records with one `malloc`. The pointer programs print each address next to its value, and the addresses of
neighbouring elements differ by the size of one element.

## Stacks

A stack gives back first the element it received last: last in, first out. A pile of plates works like
this, and so does a function call, whose local variables live on top of those of its caller until it
returns.

### How it works

In an array, a stack needs only the index of its top element; `top = -1` means that it is empty.

```text
push(x):  if top + 1 < capacity: top = top + 1; items[top] = x
pop():    if top >= 0: x = items[top]; top = top - 1; return x
```

### Worked example

`reverse_words.c` pushes the letters of each word and, at the space or the newline after it, pops them back
over the word. For `hello`:

```mermaid
flowchart LR
    subgraph push ["after pushing h, e, l, l, o"]
        p4["o (top = 4)"] --- p3["l"] --- p2["l"] --- p1["e"] --- p0["h"]
    end
    subgraph pop ["popping five times"]
        q["o, l, l, e, h"]
    end
    push --> pop
```

The test `reverse-words` types `hello stack world` and the program prints `olleh kcats dlrow`.

### Cost

Push and pop change the top and one cell: $`\Theta(1)`$ each. An array stack takes the space of its whole
capacity from the start; a stack in a linked list takes the space of the elements it holds, plus one pointer
each.

### In the code

`product_stack.c` allocates room for the number of products typed at the start and refuses a push when
`stack->top + 1 < count` is false. `reverse_words.c` keeps its stack in a `char items[1123]` and writes with
`p->items[++p->top] = c`, which moves the top first and then writes.

Queues, where the first one in is the first one out, are in [Queues and heaps](queues-and-heaps.md).

## Singly linked lists

A linked list keeps each element in a node of its own, allocated apart, and each node holds the address of the
next one. The list is the address of its first node, the head, and the last node points to `NULL`. Reaching
position $i$ means following $i$ pointers, but adding or removing a node, once the place is found, changes
only one or two pointers, and nothing is copied.

### How it works

`sorted_integers.c` keeps its list sorted. To insert, it walks from the head while the values are smaller,
keeping the node before the current one:

```text
insert(list, x):
    previous = NULL; current = list
    while current != NULL and current.value < x:
        previous = current; current = current.next
    node = new node with x
    if previous == NULL: node.next = current; return node     (new head)
    node.next = previous.next; previous.next = node; return list
```

Removing walks in the same way to the node with the value, and then links `previous` past it.

### Worked example

The test `insert-and-remove` inserts 5, 3, 8 and 1, then removes 3 and 42. Inserting 1, the last value, goes
in at the head; removing 3 links 1 to 5:

```mermaid
flowchart LR
    subgraph ins ["insert 1 into 3, 5, 8: previous stays NULL"]
        i0["1"] -->|"new head"| i1["3"] --> i2["5"] --> i3["8"] --> in["NULL"]
    end
    subgraph rem ["remove 3: previous is 1"]
        r0["1"] -->|"was 3, now 5"| r2["5"] --> r3["8"] --> rn["NULL"]
        r1["3, freed"]
    end
    ins --> rem
```

42 is not in the list, so the walk reaches `NULL` and nothing changes. The program prints `1 5 8`.

### Cost

Inserting or removing at the head is $`\Theta(1)`$. Anywhere else, the walk to the place is $O(n)$: $\Theta(n)$
in the worst case, when the place is at the end or the value is missing. Each node costs the space of one
value and one pointer.

### In the code

`insert()` in `sorted_integers.c` stops at `cur->value < value`, so equal values go before the ones already
there. `erase()` handles the head apart: it returns the second node as the new head and frees the first.
`product_list.c` always inserts at the head, in $`\Theta(1)`$.

## Doubly linked lists

Each node also points to the one before it, and the list keeps the address of its last node. The list can be
walked both ways, a node can be unlinked from the pointers it holds, and the end of the list is one pointer
away.

### How it works

Unlinking a node `x` that was found makes its two neighbours point to each other. A neighbour that does not
exist is an end of the list, so there are four cases:

| Case | Changes |
|---|---|
| the only node | `first = last = NULL` |
| the first node | `x.next.prev = NULL`; `first = x.next` |
| the last node | `x.prev.next = NULL`; `last = x.prev` |
| a node in the middle | `x.prev.next = x.next`; `x.next.prev = x.prev` |

### Worked example

The test `insert-remove-list` inserts Rubber duck (code 1), Coffee (2) and Tea (3) at the end, then removes
code 2, a node in the middle:

```mermaid
flowchart LR
    subgraph before ["before"]
        a["1"] <--> b["2"] <--> c["3"]
    end
    subgraph after ["after removing 2"]
        a2["1"] <--> c2["3"]
    end
    before --> after
```

The list then holds Rubber duck and Tea; removing code 1, the first node, leaves only Tea.

### Cost

Linking a node at the end and unlinking a node that was found are $`\Theta(1)`$. Finding it is still a walk,
$O(n)$. Each node holds two pointers.

### In the code

`push()` in `doubly_linked_list.c` links the new node after `list->last`, and `pop()` has one branch for each
case of the table. The [domino game](../data-structures/domino-game/README.md) keeps the hands, the pile and
the table in doubly linked lists, and plays at both ends of the table.

## Circular linked lists

The last node points back to the first, so no node points to `NULL`. A walk starts at the head and stops
when it comes back to it, which is a `do ... while` loop, since the head is also where it stops. Programs
that take turns in a cycle, such as players around a table, use one.

### Worked example

`circular_list.c` inserts 2, 1, 13, 37, 559, 5591 and 1123, and then removes 5 and 5591:

```mermaid
flowchart LR
    head["head"] --> a["37"] --> b["559"] --> c["13"] --> d["5591"] --> e["2"] --> f["1123"] --> g["1"]
    g -->|"back to the head"| a
```

5 is not in the list, and removing 5591 links 13 to 2, so the program prints `37 559 13 2 1123 1`. After
each insertion it swaps neighbouring values once, from the head, so the order it prints is not sorted.

### Cost

With only the head, inserting at the end walks the whole circle: $\Theta(n)$. A pointer to the last node
instead of the head reaches both ends, since the head is `last.next`, and makes that insertion
$`\Theta(1)`$.

### In the code

`print_list()` is the `do ... while` loop, and `erase()` starts at the node after the head and stops when it
comes back to it, so it never removes the head of a list with more than one node.

## Arrays or lists

| Operation | Array | Singly linked list | Doubly linked list |
|---|---|---|---|
| Reach position $i$ | $`\Theta(1)`$ | $\Theta(i)$ | $\Theta(i)$ |
| Insert or remove at the start | $\Theta(n)$, shifting | $`\Theta(1)`$ | $`\Theta(1)`$ |
| Insert at the end | amortised $`\Theta(1)`$, doubling | $\Theta(n)$, or $`\Theta(1)`$ with a pointer to the last node | $`\Theta(1)`$ |
| Insert or remove after a known node | $\Theta(n)$, shifting | $`\Theta(1)`$ | $`\Theta(1)`$ |
| Find a value | $\Theta(n)$, or $\Theta(\log n)$ if sorted | $\Theta(n)$ | $\Theta(n)$ |
| Extra space per element | none | one pointer | two pointers |

An array also keeps its elements next to each other, and a processor reads neighbouring memory faster than
scattered nodes, so a walk over an array is faster than one over a list of the same length.

## Common mistakes

- **Linking in the wrong order.** To insert `node` after `previous`, write `node.next = previous.next` before
  `previous.next = node`; the other order makes the node point to itself and loses the rest of the list.
- **Reading a node after freeing it.** Keep `next = x.next` before `free(x)`, and walk on from `next`. The
  removal of `product_sorting.c` read a freed node until a fix in this repository, and Valgrind finds the
  mistake: run the tests of the area.
- **Forgetting the head.** Inserting before the first node, or removing it, changes the address of the list
  itself, so the function has to return the new head or take a pointer to it.
- **Assigning `realloc` to the only pointer.** When `realloc` fails it returns `NULL` and keeps the old block,
  so `v = realloc(v, ...)` loses it. Keep the result in another pointer and check it first.
- **Off by one at the top of a stack.** With `top = -1` for an empty stack, the stack is full when
  `top + 1 == capacity`, not when `top == capacity`.

## Check yourself

1. `growing_array.c` grows by 5. How many times does it call `realloc` to read 100 values, and how many
   would it call if it doubled the capacity, starting from 5?
2. Why does a stack in an array not need to shift elements, when removing the first element of an array
   does?
3. In a doubly linked list with only the node `x`, what would the branch for a node in the middle do, and
   why does the program need a branch of its own for this case?
4. Change the order of the two assignments at the end of `insert()` in `sorted_integers.c`, build it with
   `make build/singly-linked-list/sorted_integers` and run it on `tests/singly-linked-list/sorted_integers/insert-and-remove.in`.
   What happens, and why?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Arrays, stacks and linked lists, with their operations and costs.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Lists and stacks, with code in C.

The ISBN of each book is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
