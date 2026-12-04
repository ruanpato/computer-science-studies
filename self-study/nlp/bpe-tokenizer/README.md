**English** · [Português](README.pt-BR.md)

# Byte-pair encoding tokenizer

A tokenizer that learns its vocabulary from a text: it starts with the 256 bytes and keeps joining the pair of
neighbours that occurs most often, until common words are one token and rare words are a few. It turns any UTF-8
text into a list of numbers and gives the same text back, character by character. It is the piece that stands
between a text and a language model, and the program shows each step of it.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer, with the standard library only; the results of the library tokenizers, saved; ruff; unittest |
| Runs in | `python` |

Python keeps the two trainings and the encoder short enough to be read beside the explanation of the algorithm.

## What it asks

A study of byte-pair encoding (BPE) on a public corpus in Portuguese.

- learn a vocabulary of a chosen size by counting the adjacent pairs and merging the most frequent one, again and
  again;
- encode a text into ids and decode the ids, without losing anything of any UTF-8 text;
- save the merges in a text format that is written down, and load them;
- show how the size of the vocabulary changes the number of tokens per word on a text that the training did not see;
- compare the result with a reference library trained on the same corpus;
- explain the algorithm step by step, with a short string worked by hand.

## How to run

### The corpus

The corpus is the [Portuguese Bosque treebank](https://github.com/UniversalDependencies/UD_Portuguese-Bosque) of
Universal Dependencies, release r2.19, under the licence CC BY-SA 4.0, the one of the
[n-gram language models](../ngram-models/README.md). The merges are learned from its training file (7,018 sentences,
858,875 bytes of text) and measured on its test file (1,167 sentences, 139,020 bytes). Neither is in the repository:
fetch them once, from the root, with the script that checks their SHA-256 (see
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque ud-portuguese-bosque-test    # or: python3 tools/fetch_dataset.py ...
```

The program reads only the `# text = ...` line of each sentence. Without the corpus, `--sample` learns from the
[sample text](samples/vila-marreca-train.txt) of the work, 40 invented sentences from the radio of a village of
ducks, and measures on [8 others](samples/vila-marreca-test.txt). The demo does that by itself.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/bpe-tokenizer test                                  # ruff and the 69 tests
./run self-study/nlp/bpe-tokenizer demo                                  # eight scenes, each checked
./run self-study/nlp/bpe-tokenizer run                                   # a prompt that colours the tokens of each line
./run self-study/nlp/bpe-tokenizer run show 'O pato desentortou o guarda-chuva.'
./run self-study/nlp/bpe-tokenizer run explain 'papa pata pato'          # the training of a short text, step by step
./run self-study/nlp/bpe-tokenizer run sizes                             # tokens per word by vocabulary size
./run self-study/nlp/bpe-tokenizer run units                             # beside bytes, characters and words
./run self-study/nlp/bpe-tokenizer run reference                         # beside the library tokenizers
./run self-study/nlp/bpe-tokenizer run time                              # training and encoding as the corpus grows
./run self-study/nlp/bpe-tokenizer run train --size 4096 --out build/bosque.bpe
./run self-study/nlp/bpe-tokenizer run encode --model build/bosque.bpe 'O pato nada.'
./run self-study/nlp/bpe-tokenizer run decode --model build/bosque.bpe 79 504 326
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The commands that need a vocabulary learn it when they
start, in about a second, unless `--model` names a file of `train`; `--size` is the number of ids (4,096 by default)
and `--sample` changes the corpus. `encode` and `decode` without arguments read the standard input as it is, so
`encode < text.txt | decode` gives the same bytes back. `train --corpus` reads other `.conllu` or plain text files.
`--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and then a bar separates the
tokens. `python -m bpe --help` lists the commands, and `python -m bpe <command> --help` their options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; ruff for the format and lint checks | `python3 -m bpe demo`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | Python 3.12 or newer, or `uv`, in PowerShell | `uv run --no-project python -m bpe demo` and `uv run --no-project python -m unittest discover -s tests` |

The tests, the demo and every command of this README ran in the container (Python 3.14.10, ruff 0.17.6). On Windows 11,
the demo and the 69 tests also ran natively, with Python 3.12.15. Linux and macOS were not tried natively.

### Example

`show`, with a vocabulary of 4,096 ids learned from the corpus. In a terminal each token has a background of its own:

```text
$ ./run self-study/nlp/bpe-tokenizer run show 'A impermeabilização do guarda-chuva não funcionou.'
A|␣im|per|me|ab|il|ização|␣do|␣gu|arda|-|ch|u|va|␣não|␣funcion|ou|.
65 478 667 613 463 320 688 297 1189 2276 45 1126 117 434 371 1516 341 46
18 tokens for 6 words, 50 characters and 53 bytes, 3.00 per word
```

The newspapers of the corpus write *não* and *do* all the time, so they are one token; *impermeabilização* is not in
their training sentences, and comes out in parts that are: `ização` ends many other words.

## The algorithm on a short string

`explain 'papa pata pato'` prints what follows. `␣` is a space.

1. **Cut the text into pieces.** A word takes the space before it: `papa`, `␣pata` and `␣pato`. No token will cross
   from one piece to the next.
2. **Start with the bytes** of each piece, and count the pairs of neighbours in all of them:

   | Pair | Where | Count |
   |---|---|---|
   | p a | twice in `papa`, once in `␣pata`, once in `␣pato` | **4** |
   | ␣ p | `␣pata`, `␣pato` | 2 |
   | a t | `␣pata`, `␣pato` | 2 |
   | a p | `papa` | 1 |
   | t a | `␣pata` | 1 |
   | t o | `␣pato` | 1 |

3. **Merge the most frequent pair.** `pa` becomes the token 256, the first number after the bytes. The pieces are now
   `pa|pa`, `␣|pa|t|a` and `␣|pa|t|o`.
4. **Count again.** ␣ `pa` and `pa` t occur twice each: a **tie**. The pair with the lowest ids wins, first by its
   left token and then by its right one. The space is the byte 32 and `pa` is 256, so `␣pa` becomes the token 257.
5. **Count again.** `␣pa` t occurs twice and becomes `␣pat`, the token 258.
6. **Stop.** The pieces are `pa|pa`, `␣pat|a` and `␣pat|o`, and no pair occurs twice. With a larger text, the training
   stops at the size of vocabulary asked for.

To **encode** a new text, cut it into pieces and join, in each one, the pair that was *learned first*, until no pair of
neighbours was learned. `pata papai` has the pieces `pata` and `␣papai`:

| Piece | Steps | Ids |
|---|---|---|
| `pata` | p a t a → `pa` t a; there is no space, so `␣pa` does not apply | 256 116 97 |
| `␣papai` | ␣ p a p a i → ␣ `pa` `pa` i → `␣pa` `pa` i | 257 256 105 |

To **decode**, put the bytes of the ids side by side and read them as UTF-8. Since every piece started as its bytes and
merging only moves borders, nothing is lost, also in a text with letters that the training never saw.

## Results

### Tokens per word

`sizes`: the same merges, cut at six sizes, on the test sentences. Words are what blanks separate, and *whole words* is
the share of the words, without their punctuation, that are a single token.

```text
Text: the Bosque treebank
  training   7,018 sentences   136,759 words     858,875 bytes
  test       1,167 sentences    22,072 words     139,020 bytes

vocabulary    tokens  per word  bytes each  whole words
       257   139,020     6.298        1.00         1.5%
       512    67,957     3.079        2.05        35.4%
     1,024    54,617     2.474        2.55        44.8%
     2,048    46,092     2.088        3.02        53.7%
     4,096    39,894     1.807        3.48        64.1%
     8,192    35,301     1.599        3.94        73.9%
```

The first 255 merges halve the sequence, and each doubling after that saves less: 20%, 16%, 13% and 12%. A model pays
for a vocabulary with one vector per id, and for a sequence with time, so the size is a compromise between them.

### Beside other units

`units`, with 4,096 ids:

```text
unit        vocabulary    tokens  per word  not in vocabulary
bytes              256   139,020     6.298              0.00%
characters         114   134,491     6.093              0.00%
BPE tokens       4,096    39,894     1.807              0.00%
words           32,791    22,072     1.000             17.27%
```

Words give the shortest sequence, but their vocabulary is eight times as large and still misses 17% of the words of new
text. Bytes miss nothing and give a sequence six times as long. The tokens are in between, and miss nothing either.

### Beside the library tokenizers

The reference is [tokenizers](https://github.com/huggingface/tokenizers) 0.23.3, of Hugging Face, under the Apache
licence 2.0. It is not in the image: [reference/run_tokenizers.py](reference/run_tokenizers.py) ran once and saved its
results in [reference/tokenizers.json](reference/tokenizers.json), and the tests compute the merges of this work again
and hold them against that file. The first lines of the script have the command that repeats it, which needs the
network and downloads one file of 3.4 MB. `reference` prints:

```text
tokenizers 0.23.3, results saved once
                                               ties in the order of the library             ties in the own order
learned from                           merges            merges and test tokens   merges shared       test tokens
the sample text of Vila Marreca           313                         all equal             275         217 / 216
the Bosque treebank                     7,935                         all equal           7,932   35,301 / 35,301
```

Two things differ between them, and the comparison keeps them apart:

- **The order of the bytes in a tie.** Both give a tie to the lowest pair of ids, but the library numbers the bytes in
  an order of its own, with the space and the control characters after the printable ones. `train` accepts that order
  in `byte_order`, and then every merge is equal, in the same order, as are the tokens of the test sentences and the
  merges of 500 corpora drawn at random. With the order of this work, the first difference on the treebank is merge 23,
  where `␣m` and `ar` both occur 4,837 times. Most ties only swap two neighbours in the list: 7,932 of the 7,935 merges
  are the same at the end. A small text has many more ties among rare pairs, and the sample text ends up with 38 other
  merges and one token more in its test sentences.
- **The cut into pieces.** The library received the pieces of this work. Its own cut separates the English endings
  `'s`, `'t`, `'d` and others, and separates a combining accent from its letter; this one does neither. On the 1,167 test
  sentences the two cuts are the same.

### Time

`time`, on one run in the container, as the corpus doubles. *Recounting* counts every pair of the corpus again at each
merge, and *updating* changes the counts only where the merged pair was; they learn the same merges.

```text
                    different    50 merges    50 merges    4,096 ids   encoding    encoded
  texts      bytes     pieces   recounting     updating     updating            per second
    877     87,050      5,331       0.71 s       0.12 s       0.29 s     0.10 s    0.88 MB
  1,754    177,671      8,914       1.48 s       0.16 s       0.56 s     0.26 s    0.69 MB
  3,509    370,313     14,555       3.36 s       0.36 s       1.00 s     0.30 s    1.24 MB
  7,018    858,875     25,076       4.03 s       0.41 s       1.19 s     0.45 s    1.91 MB
```

Updating learns the whole vocabulary of 4,096 ids in less time than recounting takes for 50 merges. The pieces are
counted once and then trained on as a list of different pieces, which grows more slowly than the text; the encoder keeps
the ids of the pieces it has seen, so it gets faster as they repeat. The numbers change from run to run.

## The file of a tokenizer

`train` writes a text file. For the short string above it is:

```text
bpe 1
special <|endoftext|>
merges 3
p a
\s pa
\spa t
```

- UTF-8, with a line feed at the end of every line, including the last.
- Line 1: the name and the version of the format. The version also fixes how a text is cut into pieces.
- A `special` line for each special token, if there are any.
- `merges` and how many lines follow, so that a file cut short is refused.
- One merge per line, in the order they were learned: the left token, a space and the right token.

A token is written as its text. A space is `\s`, a line feed is `\n`, a backslash is `\\`, and a byte that is not part of
a printable character is `\xNN`, so any sequence of bytes can be written: `\xc3 \xa3` is the merge that makes an `ã`. The
ids are not written, because the order gives them:

| Ids | Token |
|---|---|
| 0 to 255 | the bytes |
| 256 to 255 + $m$ | the $m$ merges, in the order of the file |
| from 256 + $m$ on | the special tokens, in the order of the file |

The default special token is `<|endoftext|>`, which separates two documents in one sequence. Its name inside a text is
text like any other; only `encode(text, special=True)` reads it as the token, so that a document cannot end another one.

From Python, as a language model uses it, such as the [transformer](../transformer/README.md):

```python
from pathlib import Path

from bpe import load

tokenizer = load(Path("build/bosque.bpe"))
ids = [*tokenizer.encode("O pato nada."), tokenizer.end_of_text]
tokenizer.size  # 4096: the rows of the table of embeddings
tokenizer.decode(ids)  # 'O pato nada.<|endoftext|>'
```

## Concepts

- **Subword token.** A unit between a character and a word. A frequent word is one token; a rare one is several, so no
  word is unknown.
- **Byte-pair encoding.** Repeat: count the adjacent pairs, replace the most frequent one with a new token. The list of
  merges, in order, is the whole model.
- **Bytes as the start.** UTF-8 writes `ã` in two bytes and an emoji in four or more. With the 256 bytes as the first
  tokens, every text can be encoded; a token may then be a part of a character.
- **Pieces.** The text is cut before the training, and no merge crosses a cut. Each different piece is counted once and
  weighted by how often it occurs.
- **Recounting.** With $P$ the total length of the different pieces and $M$ the number of merges, $O(P M)$ steps.
- **Updating.** Each pair knows the pieces that have it, and a heap gives the most frequent one. Entries of the heap that
  are out of date are noticed when they come out, because a count only falls after the pair enters the heap.
- **Encoding.** Join the pair that was learned first, until there is none. That is the same as replaying all the merges
  in order, without looking at those that do not apply.

The full explanation, with the examples worked by hand, is in
[Subword tokenization](../../notes/subword-tokenization.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 69
tests of `tests/` with unittest, each named after what it shows. Four tests read the corpus and are skipped when it has
not been fetched.

- `test_pieces.py`: the cut into pieces, and 2,000 random texts that are equal to their pieces side by side;
- `test_train.py`: the pairs and the three merges of `papa pata pato` worked out by hand, the ties, runs of one letter,
  and the two trainings against each other, on the sample text until no pair is left and on 1,500 random corpora;
- `test_tokenizer.py`: the ids of new words by hand, the encoder against a replay of every merge, the round trip of
  accents, combining marks, joined emoji, blanks, line ends, an empty text, a word of 20,000 letters and each of the
  1,112,064 characters that UTF-8 can write, ids cut inside a character, and the special tokens;
- `test_storage.py`: the escapes of every pair of bytes, the file of the short string, and damaged files;
- `test_reference.py`: the comparison with the saved results of the library;
- `test_note.py`: the numbers of the concept note that are not in the other tests;
- `test_treebank.py`: the tables of this README on the corpus, and every test sentence back after saving and loading;
- `test_cli.py`: the interface from end to end, with a text through `encode` and `decode` in two processes, the tables
  against `tests/expected/`, the colours, the errors and the demo.

```sh
./run self-study/nlp/bpe-tokenizer test
```

## Limitations

- The corpus is small: 137 thousand words of newspaper text from Brazil and Portugal. The later merges come from pairs
  seen five to seven times, often names of people, and text of another kind takes more tokens.
- The emoji of the examples take four tokens or more, because the corpus has none.
- The text is not normalised. `ã` as one character and as `a` with a combining accent look the same and get different
  ids, which is the price of giving back exactly what came in. The second form takes more tokens.
- The cut into pieces is made for languages that put spaces between words. A sentence in Chinese or Japanese is one
  piece, and a word at the start of a text, without a space, is another token than the same word in the middle.
- A piece is encoded by looking at all its pairs at each merge. A word of thousands of different letters in a row would
  be slow; a repeated piece is looked up.
- The library does not run in the tests. Its results were computed once and saved, so a change in it would not be
  noticed. Those of the treebank and of the random corpora are saved as SHA-256: they say whether the merges are
  equal, not where they are not.
- The program is written to be read, in Python and in one thread; the library of the comparison is compiled.

## Beyond the assignment

- **A view that colours each token**, with a prompt: `./run self-study/nlp/bpe-tokenizer run`.
- **The training of any short text, step by step**: `./run self-study/nlp/bpe-tokenizer run explain 'três tigres tristes'`.
- **Bytes, characters and words beside the tokens**, by length and by what is missing from the vocabulary: `run units`.
- **Two trainings**, the one of the definition and one that updates its counts, with their times as the corpus grows:
  `run time`.
- **Special tokens** that a text cannot imitate, for the sequences of a language model: `run encode --special`.
- **A scripted demo** in eight scenes, each checked: `./run self-study/nlp/bpe-tokenizer demo`.

## References

- SENNRICH, R.; HADDOW, B.; BIRCH, A. Neural Machine Translation of Rare Words with Subword Units. ACL 2016, 1715–1725.
- WANG, C.; CHO, K.; GU, J. Neural Machine Translation with Byte-Level Subwords. Proceedings of the AAAI Conference on
  Artificial Intelligence, 34(05), 9154–9160, 2020.
- ZOUHAR, V. et al. A Formal Perspective on Byte-Pair Encoding. Findings of the ACL 2023, 598–614.
- YERGEAU, F. RFC 3629: UTF-8, a transformation format of ISO 10646. RFC Editor, 2003.
- HUGGING FACE. tokenizers 0.23.3.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
