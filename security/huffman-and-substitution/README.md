**English** · [Português](README.pt-BR.md)

# Huffman coding and a substitution cipher

Two programs that replace the letters of a text with something else, for opposite reasons. Huffman coding
replaces each byte with a string of bits, short for the frequent ones, so that the file gets smaller and
anyone can restore it. The substitution cipher replaces each letter with another letter, so that only someone
with the key can read the text. The same list of counts explains the first and betrays the second.

| | |
|---|---|
| Area | [Security](../README.md) |
| Language and tools | Python 3.11 or newer with the standard library; ruff; unittest |
| Runs in | `python` |

Python keeps the tree, the code table and the cipher in a few lines each, and lets an attack on the cipher
import it and use numerical libraries.

## What it asks

Two exercises on replacing the symbols of a text:

- **Huffman coding.** Count the symbols of a file, build the tree, take the code table from it, encode the
  file with a header that is enough to decode it, and decode it back. Report the code table and the
  compression ratio of a given file.
- **Substitution cipher.** Encrypt and decrypt a text with a key that is a permutation of the alphabet, and
  generate such keys.
- Both work from the command line, and both deal with an empty input, with a text of a single distinct symbol
  and with characters outside the alphabet.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run security/huffman-and-substitution test                                       # ruff and the 60 tests
./run security/huffman-and-substitution demo                                       # eight scenes, each checked
./run security/huffman-and-substitution run report samples/pamonha-affair.txt      # code table and ratio
./run security/huffman-and-substitution run tree --text CAPIVARA                   # the tree in the terminal
./run security/huffman-and-substitution run compress samples/pamonha-affair.txt -o build/affair.huf
./run security/huffman-and-substitution run decompress build/affair.huf -o build/affair.txt
./run security/huffman-and-substitution run keygen --table                         # a random key
./run security/huffman-and-substitution run encrypt samples/pamonha-affair.txt --key pamonhbcdefgijklqrstuvwxyz
./run security/huffman-and-substitution shell                                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. File names are relative to the folder of the
work, and `build/` is ignored by Git.

| Command | What it does |
|---|---|
| `compress FILE [-o OUT]` | writes `FILE.huf`, or `OUT` |
| `decompress FILE.huf [-o OUT]` | restores the original, and refuses a damaged file |
| `report [FILE] [--top N]` | the code table and the sizes; `--top 0` shows every symbol |
| `tree [FILE]` or `tree --text TEXT` | draws the Huffman tree |
| `keygen [--seed N \| --keyword WORD] [--table]` | a key from the random source of the system, from a seed or from a word |
| `encrypt [FILE \| --text TEXT] --key KEY` | encrypts a UTF-8 text; `--accents strip`, `--others drop` or `reject`, and `--groups` say what to do with what is outside the alphabet |
| `decrypt [FILE \| --text TEXT] --key KEY` | decrypts it |

`--key-file FILE` reads the key from a file, and `--alphabet portuguese` uses 38 letters, with the accented
ones. The commands that take an optional `FILE` read the standard input without it. A file that exists is only
replaced with `--force`. `--no-color`, before the command, or the `NO_COLOR` variable turns the colours off.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.11 or newer; ruff for the format and lint checks | `python3 -m coding report samples/pamonha-affair.txt`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | [uv](https://docs.astral.sh/uv/), or Python 3.11 or newer | `uv run --no-project python -m coding report samples/pamonha-affair.txt` and `uv run --no-project python -m unittest discover -s tests` |

The commands were checked in the container (Python 3.14) and on Windows with `uv` (Python 3.12), and not on
macOS.

### Example

```text
$ python -m coding report samples/pamonha-affair.txt --top 5
symbol     count   share  bits  canonical    from the tree
space        356   16.1%     3  000          110
'a'          259   11.7%     3  001          011
'e'          187    8.5%     4  0100         1111
'n'           96    4.3%     4  0101         0001
'o'          158    7.1%     4  0110         1010
... and 51 more symbols (--top 0)

                     bytes  of original
original             2,212       100.0%
Huffman (.huf)       1,329        60.1%
  header                78         3.5%
  payload            1,251        56.6%
gzip -9              1,171        52.9%

compression ratio   1.664 (original / compressed)
average code        4.524 bits per symbol, without the header
entropy             4.487 bits per symbol, the least a code by symbol can do
$ python -m coding encrypt --text 'A pamonha sumiu às 7h.' --key pamonhbcdefgijklqrstuvwxyz
P lpikjcp suidu às 7c.
$ python -m coding decrypt --text 'P lpikjcp suidu às 7c.' --key pamonhbcdefgijklqrstuvwxyz
A pamonha sumiu às 7h.
$ python -m coding encrypt --text 'A pamonha' --key pamonha
error: the key must have each of the 26 letters of the alphabet once; this one lacks b c d e f g i j k l q r s t u v w x y z and repeats a
```

The [sample](samples/pamonha-affair.txt) is an invented report, in Portuguese, of the secret service of the
capybaras on a missing pamonha.

## Concepts

- **Huffman's algorithm.** The two lightest nodes become the children of a new one until a single node is
  left; the path from the root to a symbol is its code. With a heap it takes $O(n \log n)$ for $n$ symbols,
  and no prefix-free code by symbol is shorter.
- **Prefix-free codes.** No code is the beginning of another, so the bits need no separators.
- **Canonical codes.** The codes are numbered again in order, with the same lengths; the header then stores
  only how many codes have each length and the symbols, and the decoder needs no tree.
- **Entropy.** $H = \sum_s p_s \log_2 (1/p_s)$ is the least number of bits per symbol that a code by symbol
  can reach, and a Huffman code stays within 1 bit of it.
- **Substitution cipher.** The key is a permutation $\pi$ of the alphabet; encryption is $c_i = \pi(m_i)$, and
  decryption is $m_i = \pi^{-1}(c_i)$. There are $26! \approx 2^{88}$ keys.
- **What it keeps.** Each letter of the ciphertext appears as many times as the letter it stands for. So a
  text and its ciphertext have Huffman codes of the same size, and that is where an attack starts.

```mermaid
flowchart LR
    F["file"] --> C["counts"] --> T["tree"] --> L["code lengths"] --> K["canonical codes"]
    K --> E["bits"]
    F --> E
    L --> H["header: size, checksum,<br/>codes per length, symbols"]
    H --> O[".huf"]
    E --> O
```

The full explanations, with a word followed step by step, are in [Huffman coding](../notes/huffman-coding.md)
and in [The substitution cipher](../notes/substitution-cipher.md).

### The `.huf` file

| Field | Size | Content |
|---|---|---|
| magic | 4 bytes | `HUF1` |
| size | varint | bytes of the original |
| checksum | 4 bytes | CRC-32 of the original |
| longest | varint | $L$, the length of the longest code |
| per length | $L$ varints | how many codes have 1, 2, …, $L$ bits |
| symbols | 1 byte each | by length of the code, then by value |
| payload | the rest | the codes in sequence, and zeros up to a whole byte |

A varint holds 7 bits in each byte, the lowest first. An empty file ends after the checksum, so it takes 9
bytes. A file with a single distinct symbol gives it the code `0`, one bit each time.

### For other works

The package `coding` has no dependencies and can be imported from its folder: `coding.substitution.Key` is the
cipher, with `Key.generate(seed)`, `encrypt`, `decrypt` and `inverse`, and `prepare` and `strip_accents`
reduce a text to the alphabet. [Breaking the substitution cipher](../breaking-substitution/README.md) imports
them to attack the cipher and to measure how often the attack works.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and
the 60 tests of `tests/` with unittest, each named after what it shows.

- `test_huffman.py`: the tree, the codes and the 20 bits of CAPIVARA, worked out by hand; an empty input and a
  single symbol; and, for random counts, that both tables are prefix-free and complete, that the average is
  between $H$ and $H + 1$, that a more frequent symbol never has a longer code, and that up to 7 symbols no
  set of lengths is cheaper, by exhaustive search;
- `test_container.py`: the bytes of the file of CAPIVARA, by hand; 300 random files that come back, also
  through a second decoder that looks the codes up in a dictionary; and the refusal of every cut and of every
  single bit changed in a file, of random bytes and of tables that are not a code;
- `test_substitution.py`: 500 random texts, with accents, signs and emoji, that come back in both alphabets;
  the keys that are refused and why; the inverse key; every letter equally likely in a random key; and the
  Huffman size that the cipher does not change;
- `test_cli.py`: the interface from end to end, as a program: files compressed, restored, encrypted and
  decrypted byte by byte, the report and the tree against `tests/expected/`, the errors, and the demo.

```sh
./run security/huffman-and-substitution test
```

`UPDATE_EXPECTED=1 sh tests/run-tests.sh` writes the files of `tests/expected/` again.

## Limitations

- Huffman coding works on bytes, so an accented letter in UTF-8 counts as two symbols, and it sees one byte at
  a time: `gzip`, which also finds repeated strings, is smaller on most texts.
- A small file, or one with little to save, grows because of the header: CAPIVARA goes from 8 bytes to 22.
- The whole file is read into memory. The decoder reads one bit at a time in Python: it took about half a
  second for 1 MB of text in the container, against 0.05 s to compress it.
- The checksum detects accidents. It does not detect someone who changes the file on purpose and computes it
  again.
- The cipher is for study and protects nothing: the counts of the letters and of their pairs are enough to
  break it, which the work [Breaking the substitution cipher](../breaking-substitution/README.md) does. A key
  made from a word leaves some letters in their places.
- With the 26-letter alphabet, an accented letter stays as it is and gives itself away, unless
  `--accents strip` takes the accent away, and then the accents are lost. The 38-letter alphabet expects
  composed characters (NFC).
- PowerShell 5.1 may change the encoding of a text sent through a pipe; use files with accents there.

## Beyond the assignment

- **A view of the tree** in the terminal, with the weights and the bits: `run tree --text CAPIVARA`.
- **Canonical codes**, shown beside the ones of the tree, and a header that stores only lengths and symbols:
  `run report samples/pamonha-affair.txt --top 0`.
- **`gzip` beside it** on the same file, with the entropy as the limit of a code by symbol: the same report.
- **Damaged files are refused** by the header, by the checksum and by the bits after the end: scene 5 of the
  demo.
- **Keys from a word**, an **alphabet with the accented letters** of Portuguese, and **groups of five
  letters** as in telegrams: `run keygen --keyword pamonha --table`, `--alphabet portuguese` and
  `encrypt --accents strip --groups`.
- **A scripted demo** in eight scenes, each checked: `./run security/huffman-and-substitution demo`.

## References

- HUFFMAN, D. A. A Method for the Construction of Minimum-Redundancy Codes. Proceedings of the IRE, 40(9),
  1098–1101, 1952.
- SCHWARTZ, E. S.; KALLICK, B. Generating a canonical prefix encoding. Communications of the ACM, 7(3),
  166–169, 1964.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Rio de
  Janeiro: Elsevier, 2012.
- DEUTSCH, P. DEFLATE Compressed Data Format Specification version 1.3. RFC 1951, 1996.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
