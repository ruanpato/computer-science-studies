**English** · [Português](README.pt-BR.md)

# Inventory

A terminal program that keeps the items of a storeroom: what there is, how many, where and for how much. It
puts the [functions](../c-exercises/functions/README.md) and [structs](../c-exercises/structs/README.md) lists
together in a program of three source files, and its sample storeroom belongs to a villain with too many left
socks.

| | |
|---|---|
| Area | [Programming fundamentals](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

A program with a menu that keeps records and answers questions about them.

- Each item has a code, a name, a quantity, a minimum, a price and a place, which is a shelf and a slot.
- The menu lists the items, adds, finds and removes them, moves units in and out, sorts them by code, name or
  value, and shows the ones below their minimum.
- Two items never have the same code or the same place, and nobody takes out more units than there are.
- The items can be saved in a text file and read back.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/programming-fundamentals run inventory/lair.txt     # the menu, with the sample items
./run algorithms-and-data-structures/programming-fundamentals run                        # the menu, with nothing in it
./run algorithms-and-data-structures/programming-fundamentals demo                       # play a scripted session, without input
./run algorithms-and-data-structures/programming-fundamentals test                       # build and test the area
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The path of the file is relative to the folder
of the area, and option 9 writes in the file that was given: use a copy to keep `lair.txt` as it is.

### Natively

In `algorithms-and-data-structures/programming-fundamentals`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |
| Windows | WSL, with the Linux requirements | `make build/inventory/inventory && build/inventory/inventory inventory/lair.txt` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

`--no-color` and the `NO_COLOR` variable turn the colours off, and `--help` shows the usage.

### Example

Here `printf` types: what is running low, and an attempt to take two buttons out of a stock of one.

```text
$ make -s build/inventory/inventory && printf '8\n5\n4\n2\n0\n' | build/inventory/inventory inventory/lair.txt
Read inventory/lair.txt.

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 8
Code  Name                            Place    Units  Minimum      Price          Value
   2  Banana peel, slippery side up   A2           3       10       0.40           1.20  low
   5  Cue card for monologues         A3          40       60       0.15           6.00  low
   8  Instant coffee, 1 kg            D1           2        6      32.75          65.50  low

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 5
Code: 4
Self-destruct button, units now: 1
How many units? 2
There are not that many units. Nothing was taken out.

8 items, worth 6531.50
  1 list     2 add     3 find           4 receive units   5 withdraw units
  6 remove   7 sort    8 running low    9 save            0 quit
Option: 0
Bye!
```

## Concepts

- **Modules.** `inventory.c` has the records and the rules, and neither reads nor prints; `storage.c` turns
  items into lines and back; `main.c` talks to the user. Each header says what its module offers, and functions
  that only one file uses are `static`.

  ```mermaid
  flowchart LR
      main["main.c: menu, questions, tables"] --> storage["storage.c: text and files"]
      main --> inventory["inventory.c: records and rules"]
      storage --> inventory
      tests["tests/inventory_test.c"] --> storage
      tests --> inventory
  ```

- **Nested records.** `struct inventory` has an array of 100 `struct item` and how many are in use, and each item
  has a `struct place`.
- **Results.** An operation returns an `enum result` that says what happened, and `describe()` puts it in words,
  so the rules stay apart from the messages.
- **Pointers to functions.** Receiving and withdrawing units ask the same questions: `change_units()` gets the
  function to call as an argument.
- **Insertion sort.** Each item moves back past the ones that go after it, in $O(n^2)$ moves of whole records;
  with up to 100 items that is at most $\frac{100 \cdot 99}{2} = 4950$ comparisons.
- **Money in cents.** Prices are whole numbers of cents: a `double` has no exact 0.10.

The full explanation is in [Functions and records](../../notes/functions-and-records.md).

## Tests

- `tests/inventory_test.c` tests the rules and the file format without the menu: a full inventory, repeated codes
  and places, units at their limits, prices and numbers that are not valid, and a file that is written and read
  back.
- `tests/sessions.sh` types recorded inputs (`tests/*.in`) and compares the whole screen with `tests/*.expected`.
  Each session says in one sentence what it shows. It also runs the demo.

Both run under Valgrind when it is installed. A failure prints the line of the check or the difference between
the screens.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- It holds up to 100 items, in an array of fixed size.
- A name has up to 30 bytes, so fewer letters when some have accents. The search and the sort by name treat an
  accented letter as different from its plain one, and its upper case as different from its lower case.
- An item cannot be edited: to change its name, price or place, remove it and add it again.
- There is no undo, and no lock: two programs with the same file overwrite each other.
- Saving writes only the items: comments that were in the file are lost.

## Beyond the assignment

The program itself goes past the two lists. It also has:

- **A file that is easy to read.** One line per item, such as `3;12;4;89.90;B1;Cardboard shark`; a wrong line is
  refused by its number. Try it with `inventory/lair.txt`.
- **A safe save.** The new file is written next to the old one and then takes its place, so a full disk does not
  destroy what was there.
- **Sessions that can be read.** When the input does not come from a keyboard, the program prints what it reads,
  so a recorded session looks like one that someone typed.
- **A demo that checks itself.** `./run algorithms-and-data-structures/programming-fundamentals demo` stops with
  an error when a step does not leave the file as it should.

## References

- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009.

See the [references of the area](../../../docs/references/algorithms-and-data-structures.md).
