**English** · [Português](README.pt-BR.md)

# Domino on linked lists

A game of dominoes against the computer, in the terminal. Every group of pieces (each hand, the line on the
table and the pile to draw from) is a doubly linked list, so the game is an exercise in inserting, removing
and walking list nodes.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11, Make |
| Runs in | `c-cpp` |

## What it asks

A two-player domino game in which the pieces are kept in linked lists.

- The set has the 28 pieces from double blank to double six; each player starts with seven pieces.
- A piece goes on the table only at an end whose number it matches.
- A player who cannot play draws from the pile, or passes when the pile is empty.
- The game ends when a player has no pieces left, or when nobody can play; then the smaller hand wins.

## How to run

### In a container

From the root of the repository:

```sh
./run algorithms-and-data-structures/data-structures build    # builds every program of the area
./run algorithms-and-data-structures/data-structures shell    # a shell in the image, in the area folder
build/domino-game/domino                                       # inside that shell: play
```

### Natively

In `algorithms-and-data-structures/data-structures`, with GCC (or Clang) and Make:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/domino-game/domino && build/domino-game/domino` |
| macOS | Xcode Command Line Tools | `make build/domino-game/domino && build/domino-game/domino` |
| Windows | WSL, with the Linux requirements | `make build/domino-game/domino && build/domino-game/domino` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Playing

At each turn the screen shows the table, your pieces and how many pieces the computer holds. Type the two
numbers of a piece to play it, `-1 -1` to draw from the pile and `-2 -2` to pass.

## Concepts

- **Doubly linked list.** Each piece is a node with pointers to the previous and the next one
  (`piece_list.h`). The table grows at both ends, which is what a doubly linked list does in constant time.
- **Moving nodes between lists.** Drawing and playing take a node out of one list and link it into another.
- **The computer's move** (`domino.c`): it ranks the numbers by how often they appear in the pieces it
  cannot see (your hand and the pile), plays the first of its pieces that fits the table in that order, and
  draws when none fits.

The full explanation is in [Linear structures](../../notes/linear-structures.md), which covers the doubly
linked lists the pieces are kept in.

## Tests

Two recorded games run with the tests of the area, with the clock fixed so that the pieces are dealt the
same way every time (see the [README of the area](../README.md#tests)): in `draw-everything` you draw
until the pile is empty and lose, and in `play-then-pass` you play one piece and then pass while the
computer plays. Both also run under Valgrind.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The game ends as soon as the pile is empty after a move of the computer, even when a player could still
  play; the smaller hand then wins.
- When the computer plays its last piece while the pile still has pieces, the game goes on until the pile
  is empty.
- The screen is cleared with an ANSI sequence, which a terminal without ANSI support prints as text.
- Invalid input, such as a letter where a number is expected, is not handled.
- The tests are two whole games; no test checks a rule on its own.

## Credits

- Henrique Muniz
- Ruan Pato

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
