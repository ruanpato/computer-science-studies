**English** · [Português](README.pt-BR.md)

# Word embeddings from scratch

word2vec written with NumPy: skip-gram and CBOW with negative sampling learn a vector for each word of a Portuguese
text, from nothing but the words around it. A prompt answers with the neighbours of a word and with analogies, each
measure stands beside a baseline, and everything is compared with gensim. Trained on 19
million words of Wikipedia, the vectors put 42.0% of 1,414 analogies right, where the baseline puts 4.9%.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with NumPy; matplotlib for the charts; the tokeniser of the [n-gram models](../ngram-models/README.md) and the principal components of [clustering and mixtures](../../machine-learning/clustering-and-mixtures/README.md); scikit-learn in the tests; measures of gensim, saved; ruff; unittest |
| Runs in | `python` |

It is written in Python because the tokeniser and the principal components that it reuses are Python packages.

## What it asks

A study of how words become vectors, with the model of word2vec written by hand.

- take a public corpus, with its licence recorded, and fetch it with a script that checks its checksum;
- build the vocabulary, the subsampling of frequent words and the table that negative words are drawn from;
- write skip-gram with negative sampling and stochastic gradient descent in NumPy;
- check the gradients against finite differences on a tiny vocabulary;
- find the neighbours of a word by cosine, and solve analogies;
- project chosen words on two principal components and draw them;
- show that words planted in groups end up close, and compare with a reference library on the same text.

## How to run

### The text

The text is the first part of the articles of the [Portuguese Wikipedia](https://pt.wikipedia.org/) in the database dump of
20 April 2022, kept by the [Internet Archive](https://archive.org/details/ptwiki-20220420) under the licence CC BY-SA 3.0: a
file of 166 MB with the oldest pages, which are those of countries, cities, sciences and arts. It is not in the repository:
fetch it once, from the root, with the script that checks its SHA-256 (see [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ptwiki-articles-1
```

With Python 3.11 or newer, `python3 tools/fetch_dataset.py` works the same way. The first training takes the markup away
(templates, tables, references, lists and the closing sections) and keeps the first 20 million words in `build/`, as
sentences in lower case without numbers and punctuation.

Two other texts can take its place with `--corpus`. `village` is invented by [village.py](wordvec/village.py) and needs no
file: the gossip of Vila Marreca, with four groups of words and eight animals with their young planted in it. The demo and the
tests use it. `bosque` is the treebank of the n-gram models, with 107 thousand words: it shows what a small text gives.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/word-embeddings test                               # ruff and the 57 tests
./run self-study/nlp/word-embeddings demo                               # seven scenes, each checked, without the dataset
./run self-study/nlp/word-embeddings run train                          # skip-gram on Wikipedia, about 10 minutes
./run self-study/nlp/word-embeddings run                                # a prompt for neighbours and analogies
./run self-study/nlp/word-embeddings run neighbours física              # the closest words
./run self-study/nlp/word-embeddings run analogy frança paris itália    # france is to paris as italy is to...
./run self-study/nlp/word-embeddings run evaluate                       # analogies and groups, beside baselines
./run self-study/nlp/word-embeddings run plot                           # the map and the curves, in build/plots/
./run self-study/nlp/word-embeddings run train --model cbow             # the other model
./run self-study/nlp/word-embeddings run gensim                         # both models beside gensim
./run self-study/nlp/word-embeddings run gradients                      # finite differences
./run self-study/nlp/word-embeddings shell                              # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--corpus village` (nothing to fetch, and
the vectors are learned on the spot), `--model cbow` and `--vectors FILE`, for any file in the format below. `train` takes the
settings: `--words`, `--min-count`, `--size`, `--window`, `--negatives`, `--epochs`, `--subsample`, `--rate` and `--seed`.
`--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and `python -m wordvec --help` lists the
commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install matplotlib` for the charts; `pip install scikit-learn` for the tests; ruff for the format and lint checks; the whole repository, because the tokeniser and the PCA are in other folders | `python3 -m wordvec`, `python3 -m wordvec demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m wordvec demo` and `uv run --no-project --with numpy --with matplotlib --with scikit-learn python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, ruff 0.17.6). Nothing was run
natively: the Windows machine of this work has Python only through `uv`, without NumPy.

### Example

The prompt and the commands print the answers as they come out, right or wrong. Of these three, the second is wrong:

```text
$ ./run self-study/nlp/word-embeddings run analogy japão tóquio china --top 4
japão is to tóquio as china is to:
  1  pequim   0.768  ███████████████
  2  seul     0.743  ███████████████
  3  xangai   0.734  ███████████████
  4  osaka    0.710  ██████████████

$ ./run self-study/nlp/word-embeddings run analogy frança paris itália --top 4
frança is to paris as itália is to:
  1  munique    0.754  ███████████████
  2  milão      0.747  ███████████████
  3  viena      0.729  ███████████████
  4  florença   0.718  ██████████████

$ ./run self-study/nlp/word-embeddings run analogy rio rios montanha --top 4
rio is to rios as montanha is to:
  1  montanhas    0.704  ██████████████
  2  montanhosa   0.665  █████████████
  3  colinas      0.654  █████████████
  4  morros       0.649  █████████████
```

## Results

### On Wikipedia

19,039,476 words of text after the rare ones were dropped, a vocabulary of 34,358 words, vectors of 100 numbers, a window of 5, 5
negative words, the threshold $10^{-4}$, three epochs and a learning rate from 0.025: 135.7 million examples in 607 seconds on one
core of a machine that was also running other things. The questions are in [analogies.txt](samples/analogies.txt) and the groups
in [word-groups.txt](samples/word-groups.txt), both written for this work before anything was measured with them on this text.
*Solved* means that the answer is the first of 34,355 candidates, and the *baseline* answers with the word closest to the third
one, whatever the relation is:

```text
$ ./run self-study/nlp/word-embeddings run evaluate
wikipedia-skipgram.txt: 34,358 words

relation                                    questions   solved  in the top 5  baseline
country and capital                        462 of 462    47.4%         66.9%      0.0%
Brazilian state and capital                  90 of 90    38.9%         61.1%      0.0%
singular and plural                        380 of 380    38.2%         56.1%      5.0%
infinitive and third person of the past    240 of 240    41.7%         56.7%      0.0%
adjective and its opposite                 110 of 110    40.0%         58.2%     45.5%
verb and noun of the action                132 of 132    38.6%         53.0%      0.0%
all                                    1,414 of 1,414    42.0%         59.9%      4.9%

56 words of 7 groups (months, colours, animals, instruments, sciences, countries, parts of the body)
  mean cosine in a group      0.70
  mean cosine across groups   0.24
  nearest word in the same group: 98.2%, by chance 12.7%
```

The opposites are the warning of the table. The baseline solves more of them than the vectors do. In five of the eleven pairs
(*superior* and *inferior*, *rápido* and *lento*, *maior* and *menor*...) the opposite is already the closest word, and adding the
difference of another pair sometimes gets in the way; in the other six the analogy solves 3
questions of 60. For the other five relations, nearly all that is solved
comes from the relation.

The size of the text matters more than anything else. Skip-gram on less text:

| Text | Words | Vocabulary | Analogies solved | Baseline |
|---|---:|---:|---:|---:|
| `--corpus bosque` (10 epochs, words seen 5 times, threshold $10^{-3}$) | 107,243 | 3,416 | 1.3% of 314 | 0.0% |
| `--words 5000000` | 4,548,408 | 14,006 | 15.5% of 1,254 | 1.6% |
| the default, `--words 20000000` | 19,039,476 | 34,358 | 42.0% of 1,414 | 4.9% |

With the Bosque, the words closest to *cidade* are *zona*, *sexta-feira* and *volta*; with Wikipedia, they are names of towns.

`run plot` writes the map of the groups beside the arrows from each country to its capital, and the curves of the training. On the
map, the first two components keep 36% of the variance: months, countries, sciences and instruments stand apart, while colours,
animals and parts of the body overlap. The arrows of the countries are close to parallel. The loss dips three times, once per epoch:
the dips are the articles about towns, which repeat the same few sentences and are easy to predict.

### Beside gensim

gensim trained on the same sentences with the same settings. It is not in the image and has no package for its Python 3.14, so
[reference/run_gensim.py](reference/run_gensim.py) ran outside the tests, in the image of Python 3.13, and its measures are saved in
[reference/gensim.json](reference/gensim.json). The first lines of the script have the command that repeats it, which needs the
network.

```text
$ ./run self-study/nlp/word-embeddings run gensim
gensim 4.4.0 and this work on the corpus 'wikipedia'

vectors                  seconds  analogies   top 5  baseline  same group  neighbours
gensim, skipgram              40      38.2%   60.0%      5.0%       98.2%
this work, skipgram          607      42.0%   59.9%      4.9%       98.2%   7.5 of 10
gensim, cbow                  14      28.4%   47.9%      3.5%       96.4%
this work, cbow              240      34.2%   54.0%      6.2%       98.2%   5.2 of 10

same group: the words whose nearest word, among those of the groups, is of their group
neighbours: how many of the ten nearest words are also those of gensim, on average
```

Each row is one run. gensim on four threads is not the same twice: another run with the same settings solved 38.5% with skip-gram
and 26.2% with CBOW. In skip-gram the two are close: the same share of answers in the first five, the same mean cosines in the
groups (0.70 and 0.24), and three quarters of the neighbours of eight words in common. This work solves four points more at the
first answer; one run of it does not say why. gensim is 15 times faster, on four threads of compiled code. On the invented text
both solve 56 of 56 analogies, and the tests check it. gensim also reads the file of vectors of this work, and this work reads the
one of gensim, with every number equal.

CBOW is not the same algorithm in the two. The derivative of the mean of the neighbours divides the gradient among them, and this
work does that, as the finite differences check. gensim, like the original program, gives the whole gradient to each neighbour. With
the correct gradient the rate 0.025 is too low and solves 10.3% of the analogies. The rate 0.2 was the best of eight on 5 million
words, by the same analogies that are reported here, while the rate of gensim is its default. The last two rows therefore do not say
that one is better than the other.

## Concepts

- **The task.** For each pair (centre, neighbour) of the text, draw $k$ other words and train $k + 1$ logistic regressions to
  tell the true neighbour from them: $\ell = -\ln \sigma(u_o \cdot h) - \sum_{i=1}^{k} \ln \sigma(-u_{n_i} \cdot h)$.
- **Two models.** In skip-gram $h$ is the vector of the centre; in CBOW it is the mean of the vectors of the neighbours, and the
  centre is predicted.
- **Gradients.** With the error $e_i = \sigma(u_i \cdot h) - t_i$, they are $e_i h$ for each $u_i$ and $\sum_i e_i u_i$ for $h$.
  Only $k + 2$ vectors change per pair, whatever the vocabulary.
- **Frequent words.** Each occurrence stays with probability $\sqrt{t/f}$, and the negative words come from the counts raised
  to $3/4$, drawn in constant time from an alias table.
- **What is learned.** With enough dimensions, $u_o \cdot v_c$ tends to the mutual information of the two words minus $\ln k$:
  the vectors are a compressed table of who meets whom.
- **Questions.** Neighbours by cosine, and analogies by the word closest to $b - a + c$, beside the word closest to $c$ alone.

The full explanation, with the derivation and a step worked by hand, is in [Word embeddings](../../notes/word-embeddings.md).

## The file of vectors, for other works

`train` writes `build/<corpus>-<model>.txt` in the text format of word2vec, which gensim also reads and writes:

- the first line has the number of words and the number of dimensions, separated by one space;
- each other line has a word and its numbers, all separated by one space. A word never holds a space;
- the file is in UTF-8 with LF line endings, and the words go from the most to the least frequent;
- the numbers are those of 32-bit floats with nine significant digits, which bring them back exactly.

```text
3 2
de 0.25 -1.5
pato 0.100000001 2
lagoa -0.75 0.5
```

Only the input vectors are saved, as they come out of the training and not divided by their length. Next to the file, a JSON
file of the same name keeps the settings, the curve of the loss and the analogies solved along the way; a reader of vectors can
ignore it. To start from the vectors in another work (the [transformer](../transformer/README.md) learns its own):

```python
import sys
from pathlib import Path

sys.path.insert(0, "/work/self-study/nlp/word-embeddings")
from wordvec.vectors import Vectors

vectors = Vectors.load(
    Path("/work/self-study/nlp/word-embeddings/build/village-skipgram.txt")
)
vectors["patinho"]  # 30 numbers
vectors.matrix  # every vector, one per row: an initial embedding layer
vectors.index["patinho"]  # the row of a word
vectors.neighbours("patinho", 5), vectors.analogy("gato", "gatinho", "pato")
```

`run train --corpus village` writes that file in a few seconds. `Vectors.save` writes the format for any matrix with one row per
word, and `Vectors.load` says which line is wrong when a file is not in it.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the
57 tests of `tests/` with unittest, each named after what it shows:

- `test_model.py`: every entry of both gradients against finite differences, for both models and five seeds, with repeated words
  in the batch; the loss against `log_loss` of scikit-learn; and the products of the vectors tending to the shifted mutual
  information on a known table of pairs;
- `test_training.py`: the examples of an epoch against slow loops; on the invented text, words of a group closer than words of
  different groups and 56 of 56 planted analogies, while the baseline solves none; the same seed giving the same vectors;
- `test_vocabulary.py`: the counts, the subsampling, and the table of negative words against its distribution;
- `test_vectors.py`: the neighbours of scikit-learn, the analogies one by one and in batches, the file of vectors and its
  mistakes, and the measures on vectors made by hand;
- `test_wikitext.py`: an invented article with every kind of markup, a small dump, and the first 200 thousand words of the real
  one, which only run when it has been fetched;
- `test_note.py`: every number of the worked examples of the concept note;
- `test_cli.py`: the interface from end to end, the prompt with lines piped in, the charts, the messages, the demo, and the
  comparison with the saved run of gensim on the invented text.

```sh
./run self-study/nlp/word-embeddings test
```

## Limitations

- **The vectors learn the prejudices of the text.** Wikipedia has its gaps and its points of view, and whatever the articles say
  more often about a group of people ends up in the geometry, as the literature has measured for other corpora. This work does
  not measure it and does not correct it, and its files of words have no groups of people. Vectors like these should not rank or
  classify people.
- The analogies are 1,414 questions made from 91 pairs of words, so one word that the text uses oddly spoils dozens of them. The
  pairs were chosen by hand and are common words. The share of a run says nothing about other relations.
- One run of each setting was measured. How much the shares change with the seed was not.
- The rate of CBOW was chosen with the same analogies that measure it.
- The vocabulary is fixed: a word seen fewer than 25 times has no vector, and nothing is built from its letters.
- A word has one vector for all its senses. *Manga* is a sleeve and a mango, and here its neighbours are all fruits: *melancia*,
  *maracujá*, *goiaba*.
- The tokeniser is a regular expression. Names of two words are two words, so that *São Paulo* and *Rio de Janeiro* are not in
  the analogies; numbers are dropped, and dates leave holes.
- The examples of a batch of 512 use the same vectors and their gradients are added, while the original program updates after each
  pair. With a rate of 0.6, CBOW diverged. A negative word may be the word to predict, as in the formula; the original program
  skips it.
- The training uses one core, and is far slower than the compiled loops of gensim.
- Another computer may give slightly different vectors with the same seed, because the sums of NumPy depend on the processor.

## Beyond the assignment

- **CBOW beside skip-gram**, with its own gradients checked: `run train --model cbow`, `run evaluate --model cbow`.
- **gensim on the same text with the same settings**: `run gensim`.
- **The analogies and the loss along the training**, measured ten times: `run plot`.
- **A baseline for the analogies**, which ignores the relation, and the share of words whose nearest word is of their group,
  beside chance: `run evaluate`.
- **An invented text with planted answers**, for the tests and for a first try without a download: `--corpus village`.
- **A reader of wiki markup**, with no library: [wikitext.py](wordvec/wikitext.py).
- **A scripted demo** of seven scenes, each checked: `demo`.

## References

- MIKOLOV, T.; CHEN, K.; CORRADO, G.; DEAN, J. Efficient Estimation of Word Representations in Vector Space. arXiv, 2013.
- MIKOLOV, T.; SUTSKEVER, I.; CHEN, K.; CORRADO, G.; DEAN, J. Distributed Representations of Words and Phrases and their
  Compositionality. arXiv, 2013.
- GOLDBERG, Y.; LEVY, O. word2vec Explained: deriving Mikolov et al.'s negative-sampling word-embedding method. arXiv, 2014.
- LEVY, O.; GOLDBERG, Y.; DAGAN, I. Improving Distributional Similarity with Lessons Learned from Word Embeddings.
  Transactions of the Association for Computational Linguistics, 3, 211–225, 2015.
- LINZEN, T. Issues in evaluating semantic spaces using word analogies. Proceedings of the 1st Workshop on Evaluating
  Vector-Space Representations for NLP, 13–18, 2016.
- IRSOY, O.; BENTON, A.; STRATOS, K. Corrected CBOW Performs as well as Skip-gram. Proceedings of the Second Workshop on Insights
  from Negative Results in NLP, 1–8, 2021.
- CALISKAN, A.; BRYSON, J. J.; NARAYANAN, A. Semantics derived automatically from language corpora contain human-like biases.
  Science, 356(6334), 183–186, 2017.
- WALKER, A. J. An Efficient Method for Generating Discrete Random Variables with General Distributions. ACM Transactions on
  Mathematical Software, 3(3), 253–256, 1977.
- gensim 4.4.0, `gensim.models.Word2Vec`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
