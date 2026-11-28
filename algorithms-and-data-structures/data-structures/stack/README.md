**English** · [Português](README.pt-BR.md)

# Stacks

Two stacks kept in arrays: one of characters that reverses the words of a sentence, and one of products with a
menu to push, pop and list.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `reverse_words.c` | Reads a sentence and reverses each word in place: it pushes the letters of a word and pops them back over it at the next space. |
| `product_stack.c` | A stack of products (code, name, price) with a capacity read at the start, and a menu to push, pop and list from the top down. |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures test     # build and test the area
./run algorithms-and-data-structures/data-structures shell    # a shell in the image
```

In that shell, each command of the examples below builds one program and runs it.

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/stack/reverse_words && build/stack/reverse_words` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/stack/reverse_words && build/stack/reverse_words` |
| Windows | WSL, with the Linux requirements | `make build/stack/reverse_words && build/stack/reverse_words` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`reverse_words.c`:

```text
$ make -s build/stack/reverse_words && echo "hello stack world" | build/stack/reverse_words
Sentence:
olleh kcats dlrow
```

`product_stack.c`:

```text
$ make -s build/stack/product_stack && build/stack/product_stack < tests/stack/product_stack/push-pop-list.in | sed -n '/(Top)/,/(base)/p' | head -n 11
-------------(Top)--------------
-Product 1:
-Code: 20
-Name: Infinite coffee
-Price: 9.99
--------------------------------
-Product 0:
-Code: 10
-Name: Rubber duck
-Price: 3.50
-------------(base)-------------
```

## Concepts

A stack gives back the last element it received first. In an array it needs only the index of the top: a push
writes at `top + 1` and moves the top up, and a pop reads at `top` and moves it down; `top = -1` means an
empty stack. Reversing a word is pushing its letters and popping them, since they come out in the opposite
order.

```mermaid
flowchart TB
    top["top = 2"] --> s2
    subgraph stack ["items (array)"]
        s2["items[2] (pushed last)"] --- s1["items[1]"] --- s0["items[0] (pushed first)"]
    end
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Push | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Pop | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| List the $n$ products | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Reverse the words of a sentence of $n$ characters | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ |

$n$ is the number of elements. The stack of products takes space for its whole capacity when it starts, and
the stack of characters has room for the 1123 characters of the sentence.

The full explanation is in [Linear structures](../../notes/linear-structures.md), with the word reversal as
its worked example of a stack.

## Tests

Each case runs the program on a recorded input in `tests/stack/`, compares what it prints with the recorded
output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `reverse_words/reverse-words`: reverses the three words of a sentence.
- `reverse_words/one-word`: reverses a sentence of one word.
- `reverse_words/long-word`: reverses a word of 151 letters.
- `product_stack/push-pop-list`: pushes two products into a stack of two, is refused a third, lists, pops
  until empty and is refused one more pop.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- `reverse_words.c` reverses a word when a space or the end of the line follows it, so the last word of a
  sentence without a final newline stays as it is.
- `product_stack.c` keeps the newline that `fgets` reads at the end of each name.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
