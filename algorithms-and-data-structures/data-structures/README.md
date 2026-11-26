**English** · [Português](README.pt-BR.md)

# Data structures

Programs in C on pointers and dynamic allocation, stacks, linked lists, sorting, searching, hashing and
trees, most of them with a menu in the terminal.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C (GNU C11), GCC and Make |
| Runs in | `c-cpp` |

## Contents

| Folder | File | What it does |
|---|---|---|
| [pointers-and-dynamic-allocation](pointers-and-dynamic-allocation/) | `T2_Exercicio1.c` | reads characters into an allocated array and prints each position, address and value |
| | `T2_Exercicio2.c` | allocates an array of student records (name, address, number) and prints each with its address |
| | `T2_Exercicio3.c` | grows an array of integers with `realloc` until a 0 is typed |
| | `T2_Exercicio4.c` | reads two arrays of integers and builds their union in a third |
| [stack](stack/) | `Pilhas.c` | reverses each word of a sentence with a stack of characters |
| | `stack.c` | a stack of products in an array, with a menu to push, pop and list |
| [singly-linked-list](singly-linked-list/) | `Aula4.c` | a sorted list of integers: insert values, then remove some, then print |
| | `simpleList.c` | a list of products, with a menu to insert, remove and list |
| [doubly-linked-list](doubly-linked-list/) | `doubleList.c` | a doubly linked list of products, with a menu to insert, remove and list |
| [circular-linked-list](circular-linked-list/) | `ListaCircular.c` | a circular list of integers: insertion, removal and printing of a fixed set of values |
| [sorting](sorting/) | `T6.c` | a list of products filled at random, sorted by insertion or selection sort on code or price, then searched by binary search |
| [binary-search](binary-search/) | `T7_BuscaBinaria.c` | reads ten values, keeps them sorted by insertion, and finds the position of a value by binary search |
| [hashing](hashing/) | `Hash.c` | a hash table of integers with eight buckets and chaining, with a menu to insert, search and list |
| [binary-search-tree](binary-search-tree/) | `arvBin.c` | a binary search tree: insert, remove, insert at random and print in, pre and post order |
| (this folder) | `ArvoreAVL-EDII-Trabalho.c` | an AVL tree: insert, delete and print each node with its balance factor |
| [domino-game](domino-game/) | `main.c`, `domino.c`, `lista.c` | [a game of dominoes against the computer](domino-game/README.md), with the pieces in doubly linked lists |

## How to run

The whole folder is one work: `make` builds every program into `build/`, with warnings on, and `make test`
also runs each program once with a small input that walks its menu to the exit, and checks that it
finishes. The domino game is built and not run.

In a container, from the root of the repository:

```sh
./run algorithms-and-data-structures/data-structures test
```

Natively, in this folder, with GCC (or Clang) and Make installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

- Every program builds, but nine of them with compiler warnings, among them `sorting/T6.c` (9),
  `ArvoreAVL-EDII-Trabalho.c` (6) and `singly-linked-list/simpleList.c` (6).
- `sorting/T6.c` lists quick sort and merge sort in its menu, but they are not implemented.
- Several programs clear the screen with `system("clear")` or `system("cls")`, and the menus loop forever
  when the input ends without the exit option.
- `make test` checks that each program finishes, not what it prints.
