**English** · [Português](README.pt-BR.md)

# N-gram language models

Language models that give the probability of the next word from the $n - 1$ words before it, counted in a
Portuguese corpus with sentence boundary markers, smoothed by Laplace (add-one), add-$`k`$ and Kneser-Ney,
measured by their perplexity on held-out text, and used to write sentences from a seed and to suggest the
next word. The same models also run on letters instead of words.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with the standard library and NumPy; NLTK as the reference of the tests; ruff; unittest |
| Runs in | `python` |

Python and NumPy keep each formula visible in a few lines of code, and NumPy holds the distribution over the
whole vocabulary when the program draws or ranks words.

## What it asks

A study of n-gram language models on a public corpus in Portuguese.

- tokenise a corpus, split it into training, validation and held-out parts, and record its licence;
- count unigrams, bigrams and trigrams with markers for the start and the end of each sentence;
- smooth the counts with Laplace and with interpolated Kneser-Ney;
- compute the perplexity of the held-out part for each order and each smoothing method;
- generate text by sampling from a model with a seed;
- explain the models and both smoothing methods with formulas;
- check the probabilities against values computed by hand on a tiny corpus, check that they sum to one in
  every context, and compare the implementation with a reference library on the same data.

## How to run

### The corpus

The corpus is the training file of the [Portuguese Bosque treebank](https://github.com/UniversalDependencies/UD_Portuguese-Bosque)
of Universal Dependencies, release r2.19: 7,018 sentences of newspaper text from Brazil and Portugal,
11,291,250 bytes, under the licence CC BY-SA 4.0. It is not in the repository: fetch it once, from the root,
with the script that checks its SHA-256 (see [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque    # or: python3 tools/fetch_dataset.py ud-portuguese-bosque
```

The file lands in `data/ud-portuguese-bosque/`, which Git ignores. The program reads only the `# text = ...`
line of each sentence and tokenises it itself. Without the corpus, `--sample` uses the
[sample text](samples/vila-marreca.txt) of the work, 30 invented sentences about a village of ducks; the
tests read only that text and the tiny corpus written in them.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/ngram-models test                                  # ruff and the 63 tests
./run self-study/nlp/ngram-models run compare                           # perplexity per order and method
./run self-study/nlp/ngram-models run generate --order 3 --seed 2026    # three sentences from a trigram model
./run self-study/nlp/ngram-models run suggest não há                    # the most likely words after "não há"
./run self-study/nlp/ngram-models run                                   # a prompt that suggests the next word
./run self-study/nlp/ngram-models run counts --order 3 --top 15         # the most frequent trigrams
./run self-study/nlp/ngram-models demo                                  # seven scenes, each checked
./run self-study/nlp/ngram-models shell                                 # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--sample` for the
sample text, `--corpus FILE` for another `.conllu` or plain text file (the variable `NGRAM_CORPUS` does the
same), `--unit letters` for letter models, `--seed` for the split and `--min-count` for the rarest word kept
(2 by default). `generate` and `suggest` take `--order`, `--method` (`mle`, `laplace`, `add-k`, `kn`,
`kn-backoff`) and `--parameter` ($`k`$ or $d$). `--no-color` (before the command) or the `NO_COLOR` variable
turns the colours off, and `python -m ngram --help` lists the options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install nltk` for the comparison tests; ruff for the format and lint checks | `python3 -m ngram compare`, `python3 -m ngram demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m ngram compare` and `uv run --no-project --with numpy --with nltk python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, ruff 0.17.6).
Nothing was run natively: the Windows machine of this work has Python only through `uv`, without NumPy.

### Example

The comparison on the corpus, as `./run self-study/nlp/ngram-models run compare` printed it, coloured green
on the lowest test perplexity of each order:

```text
Text: the corpus pt_bosque-ud-train.conllu
  training      5,614 sentences   133,191 tokens
  validation      702 sentences    17,657 tokens
  test            702 sentences    16,845 tokens
  vocabulary    8,000 targets (with </s> and <unk>)

order  method          chosen       validation        test
    1  MLE                               308.8       321.6
    1  Laplace         k = 1             314.2       326.8
    1  add-k           k = 0.001         308.8       321.6
    1  KN interpolated d = 0.5           308.8       321.6
    1  KN backoff      d = 0.5           308.8       321.6
    2  MLE                                 inf         inf
    2  Laplace         k = 1             848.2       892.8
    2  add-k           k = 0.005         282.1       307.8
    2  KN interpolated d = 0.75          137.6       146.5
    2  KN backoff      d = 0.6           140.0       149.1
    3  MLE                                 inf         inf
    3  Laplace         k = 1           3,570.6     3,634.2
    3  add-k           k = 0.002       1,241.4     1,300.7
    3  KN interpolated d = 0.85          129.5       136.4
    3  KN backoff      d = 0.7           137.6       144.4

Perplexity per token; k and d were chosen on the validation part. Lower is better.
```

What the table shows:

- Without smoothing, one bigram of the test part never seen in training gives the whole text probability
  zero, and the perplexity is infinite.
- Laplace gets worse as the order grows: adding one to each of the $|V| = 8{,}000$ followers of a context
  that was seen a few times hands almost all the probability to words that never followed it. A small $`k`$,
  chosen on the validation part, helps, but not enough.
- Kneser-Ney gets better from bigrams to trigrams (146.5 to 136.4), and interpolation beats backoff at
  every order. With `--orders 1 2 3 4` the 4-gram model gives 137.2: on 133 thousand tokens, three words of
  context are already too rare to help.

The prompt on the sample text, two lines piped into it:

```text
$ printf 'O pato\nA pata Gertrudes\n\n' | ./run self-study/nlp/ngram-models run --sample
> O pato
  quincas 0.969   . 0.003   e 0.002   o 0.002   da 0.001
> A pata Gertrudes
  nada 0.095   reclama 0.093   . 0.030   e 0.023   o 0.018
```

## Concepts

- **N-gram model.** The chain rule writes $P(w_1 \dots w_m)$ as a product of $P(w_i \mid w_1 \dots w_{i-1})$;
  an n-gram model keeps only the last $n - 1$ words of each history. Each sentence is padded with $n - 1$
  start markers `<s>` and one end marker `</s>`, which is predicted like a word.
- **Vocabulary.** Words seen at least `--min-count` times, plus `</s>` and `<unk>`, which stands for every
  other word, so that held-out text never meets a word the model cannot score. The
  [byte-pair encoding tokenizer](../bpe-tokenizer/README.md) cuts rare words into parts instead, and needs no `<unk>`.
- **Maximum likelihood.** $`P(w \mid h) = c(h\,w)/c(h)`$: every unseen n-gram gets zero.
- **Laplace and add-$`k`$.** $`P(w \mid h) = (c(h\,w) + k)/(c(h) + k|V|)`$; Laplace is $k = 1$.
- **Kneser-Ney.** Subtracts a discount $d$ from every count and gives the mass taken to a lower order,
  whose counts are *continuation counts*: in how many different contexts a word appears, not how often.
  The interpolated form always mixes the lower order in; the backoff form uses it only for unseen n-grams.
- **Perplexity.** $`\mathrm{PP} = \exp\!\big(-\frac{1}{N}\sum_i \ln P(w_i \mid h_i)\big)`$ over the $N$ tokens of the
  held-out text: the number of equally likely words the model is choosing among, on average.
- **Generation.** Each word is drawn from $P(\cdot \mid h)$ with `numpy.random.default_rng(seed)`, until `</s>`.

The full explanation, with the formulas in LaTeX and a corpus of three sentences worked by hand, is in
[N-gram language models](../../notes/ngram-language-models.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 63 tests of `tests/` with unittest, each named after what it shows. None of them needs the corpus.

- `test_text.py`: tokens for clitics, numbers and punctuation, the sentence splitter, the plain text and
  CoNLL-U readers, and letters;
- `test_counts.py`: the vocabulary, the padding, and the raw and continuation counts of the corpus
  'o gato come', 'o pato come', 'o gato dorme', checked by hand;
- `test_models.py`: on that corpus, the probabilities of MLE, Laplace, add-$`k`$ and Kneser-Ney (interpolated,
  backoff, and with the unigram level that NLTK uses) and the perplexity of 'o pato dorme', against
  fractions worked out by hand;
- `test_properties.py`: on the sample text and on 25 corpora drawn at random, every distribution of every
  smoothed model of orders 1 to 4 sums to one and has no zero, in seen and unseen contexts; a huge $`k`$
  gives the perplexity $|V|$ of the uniform model; the split and the perplexity are reproducible; the
  same seed gives the same sentences; MLE only writes trigrams it has seen; and sampled frequencies follow
  the distribution;
- `test_reference.py`: the comparison with NLTK's `nltk.lm` (`MLE`, `Laplace`, `KneserNeyInterpolated`) on
  the same n-grams of the sample text: every probability, in seen and unseen contexts, of orders 1 to 3
  for MLE and Laplace and 2 to 4 for Kneser-Ney, and the perplexity of held-out sentences, to 12 decimal
  places;
- `test_cli.py`: the interface from end to end, the comparison table and the generated sentences against
  `tests/expected/`, the prompt with lines piped in, the message for a missing corpus, and the demo.

The comparison with NLTK 3.10.4 sets two definitions to NLTK's: its $|V|$ also counts `<s>` and `<UNK>`,
and its `KneserNeyInterpolated` ends in the unigram continuation distribution $`N_{1+}(\cdot\,w)/N_{1+}(\cdot\,\cdot)`$
itself, without a discount and without the uniform distribution beneath, so a word never seen after another
word gets probability 0. Both are options of the models here (`vocab_size` and `lowest="plain"`).

```sh
./run self-study/nlp/ngram-models test
```

## Limitations

- Words are folded to lower case, so the generated text has no proper nouns in capitals, and the
  tokeniser is a regular expression: it does not split contractions such as "do" into "de o", as the
  treebank does.
- The sentence splitter of plain text only cuts at `.`, `!` or `?` before a capital letter; abbreviations
  such as "Sr. Quincas" are cut in two. The corpus comes already split into sentences.
- Only the training file of Bosque is fetched, and the program splits it into its own three parts; the
  development and test files of the treebank are not used.
- The counts live in Python dictionaries: the trigram model of the corpus takes a few seconds to build, and
  the whole comparison about 25 seconds. A corpus of millions of sentences would need arrays or a trie.
- The discount $d$ is one number for every order and count; modified Kneser-Ney, with three discounts per
  order, is not implemented.
- `<unk>` is not suggested, and is generated only by a model without smoothing that saw nothing else after
  a context; the generated sentences show how little a trigram model
  remembers, and often stop in the middle of a thought. The [transformer](../transformer/README.md) looks further
  back, and is compared with these models on the same tokens.

## Beyond the assignment

- **A comparison table** of every order and method, with $`k`$ and $d$ chosen on the validation part:
  `./run self-study/nlp/ngram-models run compare --orders 1 2 3 4`.
- **Backoff beside interpolation**: Kneser-Ney in both forms, with the backoff weight $\alpha(h)$ computed so
  that every distribution sums to one.
- **A prompt that suggests the next word**: `./run self-study/nlp/ngram-models run`, or
  `run suggest não é`.
- **Letter models** with `--unit letters`: the same counts and smoothing over characters, with `_` between
  words. Letter and letter-bigram frequencies are the simplest of these models, and the scorer that
  [breaking a substitution cipher](../../../security/breaking-substitution/README.md) uses.
- **A scripted demo** in seven scenes, each checked: `./run self-study/nlp/ngram-models demo`.

## References

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- KNESER, R.; NEY, H. Improved backing-off for M-gram language modeling. ICASSP 1995, vol. 1, 181–184.
- CHEN, S. F.; GOODMAN, J. An empirical study of smoothing techniques for language modeling. Computer
  Speech & Language, 13(4), 359–393, 1999.
- NLTK 3.10, `nltk.lm`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
