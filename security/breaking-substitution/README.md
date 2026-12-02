**English** · [Português](README.pt-BR.md)

# Breaking the substitution cipher by frequency analysis

A program that reads a Portuguese text enciphered with the [substitution
cipher](../huffman-and-substitution/README.md) of this area, without the key. It counts letters and pairs of
letters in a public corpus, makes a first key from the frequencies, and improves it by hill climbing until the
pairs of the decrypted text look like Portuguese. With the spaces kept, it read 97 of 100 messages of 200
letters, each in a fraction of a second.

| | |
|---|---|
| Area | [Security](../README.md) |
| Language and tools | Python 3.11 or newer with NumPy; ruff; unittest |
| Runs in | `python` |

It is in Python like the cipher, which it imports, and NumPy evaluates the 325 exchanges of each step with two
matrix products.

## What it asks

An attack that knows only the ciphertext and the language of the message:

- take the letter and bigram frequencies from a public corpus in Portuguese, fetched by a script that checks
  its checksum, after checking its licence;
- make a first key by matching the frequencies of the letters;
- refine it by hill climbing on a bigram score, with random restarts from a fixed seed;
- report the best key, the decrypted text and the score;
- measure the success against the length of the ciphertext.

## How to run

### The corpus

The frequencies come from the training file of the [Portuguese Bosque
treebank](https://github.com/UniversalDependencies/UD_Portuguese-Bosque) of Universal Dependencies, release
r2.19: 7,018 sentences of newspaper text from Brazil and Portugal, 11,291,250 bytes, under the licence CC
BY-SA 4.0. It is the corpus of the [n-gram language models](../../self-study/nlp/ngram-models/README.md). It
is not in the repository: fetch it once, from the root, with the script that checks its SHA-256 (see
[datasets](../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque    # or: python3 tools/fetch_dataset.py ud-portuguese-bosque
```

The file lands in `data/ud-portuguese-bosque/`, which Git ignores. The program reads only the `# text = ...`
line of each sentence, and holds out one block of 50 sentences in every ten: the frequencies come from the
rest, and the measurements attack passages of the blocks held out.

Without the corpus, the program says so and counts the [pocket text](samples/pocket-corpus.txt) of the work,
an invented chronicle, in Portuguese, of a village whose mayor is an anteater, with about three thousand
letters. `--model pocket` asks for it, and the tests use it.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run security/breaking-substitution test                     # ruff and the 42 tests
./run security/breaking-substitution demo                     # seven scenes, each checked
./run security/breaking-substitution run tables               # frequencies of letters and pairs
./run security/breaking-substitution run measure              # success against length; takes a minute
./run security/breaking-substitution shell                    # a shell in the python image
```

To encrypt a message and attack it, from the root:

```sh
KEY=$(./run security/huffman-and-substitution run keygen)
./run security/huffman-and-substitution run encrypt samples/pamonha-affair.txt --accents strip --key "$KEY" > secret.txt
./run security/breaking-substitution run attack --trace < secret.txt
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. PowerShell has no `<`, so put the file inside
the folder of the work, in `build/`, and give its name:
`.\run.ps1 security/breaking-substitution run attack build/secret.txt`.

| Command | What it does |
|---|---|
| `tables [--top N]` | the frequencies of the letters, the N most frequent pairs, and the letters that a ciphertext needs |
| `attack [FILE \| --text TEXT]` | finds the key and the text; reads the standard input without a file |
| `measure [--lengths N ...] [--trials N]` | encrypts held-out passages with random keys, attacks them and counts the letters right |
| `demo` | the scripted session |

`attack` and `measure` take `--restarts` (30 by default) and `--seed`. `attack` also takes `--trace`, to show
each step of the climb; `--pairs-only`, to stop before the triples; `--spaces yes` or `no`, when the automatic
choice is wrong; and `--check-key KEY`, to count the letters right when the key is known. `--no-color`, before
the command, or the `NO_COLOR` variable turns the colours off.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.11 or newer and `pip install numpy`; ruff for the format and lint checks | `python3 -m breaker attack FILE`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or [uv](https://docs.astral.sh/uv/) | `uv run --no-project --with numpy python -m breaker attack FILE` and `uv run --no-project --with numpy python -m unittest discover -s tests` |

The commands were checked in the container (Python 3.14, NumPy 2.5.5) and on Windows with `uv` (Python 3.12,
NumPy 2.5.5), and not on macOS.

### Example

A message of 143 letters, intercepted, with the steps of the climb shortened here:

```text
$ python -m breaker attack build/note.txt --trace
step  exchange per       score  text
   0  start    pair     -7.282  Fivowfr, favoiv Crtrnvg: a jfhrosf mrq uqgif or mrnor cf
   1  h <> l   pair     -6.475  Aivowar, afvoiv Crtrnvg: a jahrosa mrq uqgia or mrnor ca
   5  g <> x   pair     -4.510  Avirwao, afirvi Cotonig: a jahorsa moe uegva ro monro ca
  11  b <> w   pair     -3.745  Atendao, afente Couores: a jahonga moi vista no morno ca
  16  e <> n   pair     -3.499  Atendao, afente Couores: a pamonha goi vista no gorno ca
  21  l <> n   pair     -3.270  Atencao, agente Dolores: a pamonha foi vista no forno da
  24  d <> p   triple   -2.944  Atencao, agente Dolores: a pamonha foi vista no forno da

model       the Bosque corpus, 603,604 letters
ciphertext  143 letters, read with the spaces of the words
key         hdrujnlemvxtzifkcqobgwspya
not seen    a s v y (their places are a guess)
score       -2.944 bits per triple
in clear    -2.799, the score of the text of the model
climbs      2 of 31 ended at the best pair score

Atencao, agente Dolores: a pamonha foi vista no forno da cobinha velha, atras do cluxe. Va sobinha, leve um guardanapo e nao confie no quati. Assinado: um amigo que prefere cankica.
```

Agent Dolores can read it. Only z, b and j, which appear once or twice in the message, were taken for b, x and
k. The whole [report of the cipher work](../huffman-and-substitution/samples/pamonha-affair.txt), with 1,734
letters, comes out without a mistake.

## How often it works

`./run security/breaking-substitution run measure --trials 100 --lengths 25 50 75 100 150 200 400 800 1600`
printed the numbers below, in about two minutes. Each line has 100 passages held out of the corpus, each with
its own random key, and each attack has 31 climbs: one from the first guess and 30 from random keys. "Right"
is the mean share of letters decrypted correctly, and "read" is the share of the passages with at least 95% of
them right, which a person can read and mend.

With the spaces of the words:

| Letters | First guess, right | Pairs, right | Pairs, read | Triples, right | Triples, read |
|---:|---:|---:|---:|---:|---:|
| 25 | 15.7% | 33.7% | 0% | 42.2% | 3% |
| 50 | 19.5% | 55.8% | 1% | 73.0% | 22% |
| 75 | 21.3% | 77.4% | 14% | 90.6% | 57% |
| 100 | 23.4% | 85.5% | 32% | 95.1% | 75% |
| 150 | 27.4% | 93.0% | 55% | 98.1% | 88% |
| 200 | 28.1% | 96.0% | 77% | 99.2% | 97% |
| 400 | 36.9% | 98.9% | 99% | 99.8% | 100% |
| 800 | 46.7% | 99.6% | 100% | 99.9% | 100% |
| 1,600 | 54.1% | 99.9% | 100% | 100.0% | 100% |

Without the spaces, as in a telegram:

| Letters | First guess, right | Pairs, right | Pairs, read | Triples, right | Triples, read |
|---:|---:|---:|---:|---:|---:|
| 25 | 15.7% | 24.5% | 0% | 23.4% | 1% |
| 50 | 19.5% | 36.1% | 0% | 48.0% | 2% |
| 75 | 21.3% | 54.9% | 3% | 76.0% | 31% |
| 100 | 23.4% | 69.7% | 14% | 86.7% | 53% |
| 150 | 27.4% | 86.0% | 33% | 96.7% | 77% |
| 200 | 28.1% | 92.3% | 60% | 98.8% | 96% |
| 400 | 36.9% | 97.8% | 89% | 99.6% | 100% |
| 800 | 46.7% | 99.2% | 98% | 99.8% | 100% |
| 1,600 | 54.1% | 99.7% | 100% | 99.9% | 100% |

```mermaid
xychart-beta
    title "Messages read with the triples (%), with the spaces (above) and without them (below)"
    x-axis "letters" [25, 50, 75, 100, 150, 200, 400, 800]
    y-axis "read" 0 --> 100
    line [3, 22, 57, 75, 88, 97, 100, 100]
    line [1, 2, 31, 53, 77, 96, 100, 100]
```

What the tables show:

- The frequencies of the letters alone never read a message. They are only the first of the places to start
  from.
- The triples read with about half of the text that the pairs need.
- The spaces help short messages, because they show which letters begin and end words, and stop mattering at
  about 200 letters.
- The estimate of `tables` for a single likely solution, 72 letters without the spaces, falls where the attack
  begins to work.

## Concepts

- **First guess.** The letters of the ciphertext and those of the language, both sorted by frequency, are
  matched in order.
- **Pair score.** $S(p) = \sum_{xy} N_{xy} \log_2 P(p(y) \mid p(x))$: the logarithm of the probability of the
  decrypted text in a bigram model of letters. It needs only the table $N$ of the pairs of the ciphertext.
- **Hill climbing.** Each step takes the best of the $\binom{26}{2} = 325$ exchanges of two letters, until
  none improves the score. The gains of all of them come from two products of $27 \times 27$ matrices.
- **Random restarts.** A climb may end at a local maximum, so there are many, from keys drawn with a seed.
- **Triples.** The five best ends climb again with $P(c \mid ab)$, smoothed with the pairs.
- **Unicity distance.** $`\log_2 26! \,/\, (\log_2 26 - H)`$ letters: below that, several keys give likely
  texts.

```mermaid
flowchart LR
    C["corpus"] --> M["letters, pairs, triples"]
    T["ciphertext"] --> N["table of pairs"]
    M --> F["first guess"]
    N --> F
    F --> H["climb on the pairs"]
    R["30 random keys"] --> H
    H --> B["5 best ends"] --> D["climb on the triples"] --> K["key and text"]
```

The full explanation, with a score worked by hand and the gain of an exchange, is in [Frequency
analysis](../notes/frequency-analysis.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and
the 42 tests of `tests/` with unittest, each named after what it shows.

- `test_model.py`: how a text becomes numbers, the counts against a plain counter, the probabilities of "aba
  ab" by hand, every distribution summing to one, and the pairs against the add-$`k`$ letter bigrams of the
  [n-gram work](../../self-study/nlp/ngram-models/README.md), equal to 12 decimal places;
- `test_attack.py`: the gain of every exchange against the difference of two scores, for pairs and triples;
  that a climb never goes down and ends where nothing improves; a ciphertext without letters, with two letters
  and with its accents kept; and the share of letters right: the 1,734 letters of the report, with 20 random
  keys, with and without spaces, must come out above 97%, with the pocket text as the model;
- `test_corpus.py`: the size of the corpus and its most and least frequent letters; and 20 held-out passages
  of 800 letters, with and without spaces, above 98% right on average;
- `test_cli.py`: the interface from end to end: `coding encrypt`, `breaker attack` and `coding decrypt` with
  the key found, against `tests/expected/`; a telegram with its climb; the errors; and the demo.

Four tests of `test_corpus.py` need the corpus and are skipped without it.

```sh
./run security/breaking-substitution test
```

`UPDATE_EXPECTED=1 sh tests/run-tests.sh` writes the files of `tests/expected/` again.

## Limitations

- The message has to be in Portuguese, and the more it looks like the text that was counted, the better. The
  corpus is newspaper text; chats, verse and slang were not tested.
- Below about a hundred letters the attack often ends at a text that is more likely than the real one, and a
  better search would not help: the last scene of the demo shows one.
- The letters that appear once or twice, such as z, j and x, are the last to be right, and those that never
  appear are in arbitrary places of the key. The program lists them.
- An accent that the ciphertext kept is a clue that the attack ignores: it only does not count the pairs
  around it. The 38-letter alphabet of the cipher is not attacked.
- A telegram comes out without its spaces. The program does not find the words again.
- The spaces are ignored when all the groups have the same size. For any other disguise of the spaces,
  `--spaces no` has to be given.
- The restarts run one after the other. With 30 of them, an attack on the report takes about 0.05 s, after
  about 0.3 s to count the corpus.

## Beyond the assignment

- **Each step in the terminal**, with the letters that changed in colour: `run attack --trace`.
- **Triples after the pairs**, compared with the pairs alone in the same measurements:
  `run attack --pairs-only` and `run measure`.
- **Ciphertexts without spaces**, recognised by their groups of one size.
- **An estimate of how much text is needed**, from the redundancy of the corpus: `run tables`.
- **A model without the corpus**, from an invented text of three thousand letters, which is enough to read the
  report of the cipher work: `run attack --model pocket`.
- **A scripted demo** in seven scenes, each checked: `./run security/breaking-substitution demo`.

## References

- JAKOBSEN, T. A fast method for cryptanalysis of substitution ciphers. Cryptologia, 19(3), 265–274, 1995.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
