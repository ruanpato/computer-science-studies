**English** · [Português](README.pt-BR.md)

# Data structures

Programs in C on pointers and dynamic allocation, stacks, queues, linked lists, sorting, searching, hashing,
heaps and trees, most of them with a menu or commands in the terminal.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C11, and Python for the charts; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## Contents

The README of each folder explains its structure with a diagram, gives the complexity of each operation,
shows each program run on a recorded input and says what its tests cover.

| Folder | File | What it does |
|---|---|---|
| [pointers-and-dynamic-allocation](pointers-and-dynamic-allocation/) | `character_addresses.c` | reads characters into an allocated array and prints each position, address and value |
| | `student_records.c` | allocates an array of student records (name, address, number) and prints each with its address |
| | `growing_array.c` | grows an array of integers with `realloc` until a 0 is typed |
| | `join_arrays.c` | reads two arrays of integers and joins them in a third |
| [stack](stack/) | `reverse_words.c` | reverses each word of a sentence with a stack of characters |
| | `product_stack.c` | a stack of products in an array, with a menu to push, pop and list |
| [singly-linked-list](singly-linked-list/) | `sorted_integers.c` | a sorted list of integers: insert values, then remove some, then print |
| | `product_list.c` | a list of products, with a menu to insert, remove and list |
| [doubly-linked-list](doubly-linked-list/) | `doubly_linked_list.c` | a doubly linked list of products, with a menu to insert, remove and list |
| [circular-linked-list](circular-linked-list/) | `circular_list.c` | a circular list of integers: insertion, removal and printing of a fixed set of values |
| [queue-and-deque](queue-and-deque/) | `queues.c` | a queue and a deque of names on circular arrays, drawn after each command; the structures are in `circular_array.c`, `queue.c` and `deque.c` |
| [heap](heap/) | `priority_queue.c` | a to-do list on a binary min-heap, drawn as a tree after each command; the heap and the heapsort are in `heap.c` |
| | `heap_costs.c` | counts the comparisons of each operation of the heap |
| [sorting](sorting/) | `product_sorting.c` | a doubly linked list of products, typed or filled at random, sorted by insertion or selection sort on code or price, then searched by binary search |
| [sorting-bench](sorting-bench/) | `sorting_bench.c` | [counts the comparisons and takes the times](sorting-bench/README.md) of nine sorts on growing inputs of four kinds, and `charts.py` draws them; insertion, selection, merge and quick sort are in `sorts.c` |
| [binary-search](binary-search/) | `binary_search.c` | reads ten values, keeps them sorted by insertion, and finds the position of a value by binary search |
| [hashing](hashing/) | `hash_table.c` | a hash table of integers with eight buckets and chaining, with a menu to insert, search and list |
| [binary-search-tree](binary-search-tree/) | `binary_search_tree.c` | a binary search tree: insert, remove, insert at random and print in, pre and post order |
| [avl-tree](avl-tree/) | `avl_tree.c` | an AVL tree: insert, delete and print each node with its balance factor |
| [red-black-tree](red-black-tree/) | `red_black_set.c` | a set of whole numbers in a red-black tree, drawn after each command; the tree is in `red_black_tree.c` |
| | `tree_comparison.c` | compares the heights and the rotations of the AVL tree, the red-black tree and the B-tree for the same keys |
| [b-tree](b-tree/) | `b_tree_index.c` | an index on a B-tree, with its nodes shown level by level after each command; the tree is in `b_tree.c` |
| [domino-game](domino-game/) | `main.c`, `domino.c`, `piece_list.c` | [a game of dominoes against the computer](domino-game/README.md), with the pieces in doubly linked lists |

[common](common/) has what the command programs share: reading commands, colours and the drawing of a tree.

The full explanation is in five texts: [Linear structures](../notes/linear-structures.md), on arrays, stacks
and linked lists; [Queues and heaps](../notes/queues-and-heaps.md), on circular arrays, heaps and heapsort;
[Sorting and searching](../notes/sorting-and-searching.md), on four sorts, binary search and hashing;
[Search trees](../notes/search-trees.md), on binary search trees and AVL trees; and
[Balanced trees](../notes/balanced-trees.md), on red-black trees and B-trees.

## How to run

The folder is one work. `make` builds every program into `build/` with `-Wall -Wextra -Wpedantic` and stops
on any warning, and `make test` runs the tests described below.

In a container, from the root of the repository:

```sh
./run algorithms-and-data-structures/data-structures test     # build everything and run the tests
./run algorithms-and-data-structures/data-structures demo     # play the sessions of demo.sh, without input
./run algorithms-and-data-structures/data-structures run      # measure the sorts and draw the charts
```

`demo` plays the structures with a command program and a short run of the sorting bench, says what each step
shows and stops at the first step that does not print what it should. One program by hand, in this folder: `make build/hashing/hash_table && build/hashing/hash_table`.

Natively, in this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make`, `python3` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Tests

[run-tests.sh](run-tests.sh) runs each program on every input in `tests/<program>/` and compares what it
prints with the recorded output next to it: `tests/stack/reverse_words/long-word.in` is an input of
`build/stack/reverse_words`, and `long-word.expected` what it prints. There are 53 cases. A failure shows
the case, the exit status or the first lines of the difference.

The queue, the deque, the heap, the red-black tree, the B-tree and the sorts of the bench also have unit tests,
in the `tests` folder of each one, described in its README. `make test` runs them after the cases, under
Valgrind when it is installed, and then the end-to-end tests of the sorting bench and the demo.

- The programs run with `TERM=dumb`, where clearing the screen prints nothing.
- The sorting program, the tree that inserts at random and the domino game seed `rand()` with the clock.
  [tests/fixed-time.c](tests/fixed-time.c), loaded with `LD_PRELOAD`, makes `time()` return the same
  moment, so they draw the same numbers on every run.
- The addresses printed by the pointer programs are written as `0xADDRESS`.
- When Valgrind is installed, each case also runs under it with the leak check, and fails on any memory
  error or leak.

`tests/known-warnings.txt` and `tests/known-memory-errors.txt` list files that are allowed to build with
warnings or to fail under Valgrind; both are empty.

```sh
./run algorithms-and-data-structures/data-structures test
sh run-tests.sh --record    # in this folder, after make: write the .expected files from the programs
```

## Limitations

- `circular_list.c` makes one pass of swaps after each insertion, so the list it prints is not sorted
  (`37 559 13 5591 2 1123 1`). Its removal cannot remove the head of a list with more than one node.
- `join_arrays.c` writes the second array after the first and keeps repeated values.
- In `avl_tree.c` the field `bf` holds the height of each node, and not its balance factor. A value that is
  already in the tree is not inserted again.
- `product_sorting.c` lists quick sort and merge sort in its menu, but they are not implemented. The search
  by price reads a whole number, so it finds only products with a whole price. The names of the products
  it generates are in Portuguese: `Nº1 gerado "aleatoriamente".`
- `hash_table.c` prints the values already in a bucket before it adds a new one to it.
- The names of products are read with `fgets` into fixed sizes (20 characters in the doubly linked list and
  in the sorting program); a longer name is cut, and the rest of the line is read as the next answer.
- `reverse_words.c` reverses a word when a space or the end of the line follows it, so the last word of a
  sentence without a final newline stays as it is.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense, and a menu waits for input that never comes.
- The menus clear the screen with an ANSI sequence, which a terminal without ANSI support prints as text.
- On macOS, `LD_PRELOAD` does not apply, so the cases that draw random numbers give other numbers and fail.

## Credits

- `avl-tree/avl_tree.c`: The starter code came with the assignment.
- `binary-search-tree/binary_search_tree.c`: The starter code came with the assignment.
- The domino game lists its own credits in [its README](domino-game/README.md).

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
