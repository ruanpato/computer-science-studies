**English** · [Português](README.pt-BR.md)

# Part-of-speech tagging

A tagger that gives each word of a Portuguese sentence its grammatical class, built as a hidden Markov model:
the words are seen, the tags are hidden, and Viterbi finds the best sequence. It learns from the Bosque
treebank, guesses the tags of words it has never seen from their endings and shapes, and tags 94.94% of the
words of the test file right, against 86.27% for the most frequent tag of each word. A prompt tags and colours
what one types.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with NumPy; the decoder of the [hidden Markov models](../../bayesian-and-stochastic/hidden-markov-models/README.md) work; NLTK as the reference; ruff; unittest |
| Runs in | `python` |

Python is the language of the hidden Markov models that this work reuses, and NumPy keeps the tables of
probabilities as plain arrays.

## What it asks

A study of part-of-speech tagging for Portuguese with a hidden Markov model.

- read a public annotated corpus, with its licence recorded, in training and held-out sentences;
- estimate the transitions between tags and the emissions of words, with smoothing;
- handle words that are not in the training text by their suffix and their capital letters;
- decode with Viterbi in log space;
- report the accuracy on all words and on unknown words, with the confusion matrix of the tags;
- compare with the tagger that always gives a word its most frequent tag;
- check Viterbi against every sequence of tags on short sentences, and compare with a reference library.

## How to run

### The corpus

The corpus is the [Portuguese Bosque treebank](https://github.com/UniversalDependencies/UD_Portuguese-Bosque)
of Universal Dependencies, release r2.19, under the licence CC BY-SA 4.0: newspaper text from Brazil and
Portugal, split into syntactic words, each with one of the 17 universal tags. Its three files are used as the
treebank divides them: 7,018 sentences to count, 1,172 to choose the settings and 1,167 to measure. They are
not in the repository: fetch them once, from the root, with the script that checks their SHA-256 (see
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque ud-portuguese-bosque-dev ud-portuguese-bosque-test
```

With Python 3.11 or newer, `python3 tools/fetch_dataset.py` works the same way. The files land in `data/`, which
Git ignores. Without them, `--sample` uses the sample text of the work, 45 invented and hand-tagged sentences
about a village of ducks [to learn from](samples/vila-marreca-train.txt) and
[12 to measure on](samples/vila-marreca-test.txt). The demo uses only that text, and the two tests that read
the treebank are skipped when it is not there.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/pos-tagging test                                # ruff and the 54 tests
./run self-study/nlp/pos-tagging run                                 # a prompt that tags each sentence
./run self-study/nlp/pos-tagging run tag "O canto do sapo é horrível, mas eu canto."   # one sentence, word by word
./run self-study/nlp/pos-tagging run evaluate                        # accuracy, confusion matrix and mistakes
./run self-study/nlp/pos-tagging run compare --nltk                  # each addition to the model, and NLTK
./run self-study/nlp/pos-tagging run tune                            # other settings on the development file
./run self-study/nlp/pos-tagging demo                                # six scenes, each checked
./run self-study/nlp/pos-tagging shell                               # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--sample` for the sample
text; `tag`, `evaluate` and `tune` take `--order 2` for bigrams of tags instead of trigrams, and `evaluate` and
`compare` take `--part dev` to measure on the development file. `--no-color` (before the command) or the
`NO_COLOR` variable turns the colours off, and `python -m postag --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install nltk` for the comparison; ruff for the format and lint checks; the whole repository, because the decoder is in another folder | `python3 -m postag`, `python3 -m postag evaluate`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m postag` and `uv run --no-project --with numpy --with nltk python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, NLTK 3.10.4, ruff
0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without
NumPy.

### Example

A sentence with invented words, tagged by the trigram model trained on the treebank. *Na* and *da* become *em
a* and *de a*, as in the corpus, and the last column of numbers is the probability of the tag given the whole
sentence:

```text
$ ./run self-study/nlp/pos-tagging run tag "O marrecólogo Anacleto quaquejou calmamente na inauguração da patolândia."
O/DET marrecólogo/NOUN Anacleto/PROPN quaquejou/VERB calmamente/ADV em/ADP a/DET inauguração/NOUN de/ADP a/DET patolândia/NOUN ./PUNCT

word         tag    meaning                     P(tag)
O            DET    determiner or article        1.000
marrecólogo  NOUN   noun                         0.963  new word
Anacleto     PROPN  proper noun                  0.877  new word
quaquejou    VERB   verb                         0.998  new word
calmamente   ADV    adverb                       1.000
em           ADP    preposition                  0.991
a            DET    determiner or article        1.000
inauguração  NOUN   noun                         1.000
de           ADP    preposition                  0.994
a            DET    determiner or article        0.997
patolândia   NOUN   noun                         0.984  new word
.            PUNCT  punctuation                  1.000
```

The comparison on the test file, with each addition to the model in its own row:

```text
$ ./run self-study/nlp/pos-tagging run compare --nltk
Text: the Bosque treebank
  training  7,018 sentences  171,776 words
  test      1,167 sentences   27,604 words

tagger                      all words      known    unknown  sentences
most frequent tag              86.27%     92.08%     27.82%     11.91%
bigram, rare words only        92.08%     95.08%     61.92%     27.93%
bigram, with the shape         93.49%     95.10%     77.35%     34.36%
bigram, with the suffix        93.71%     95.23%     78.44%     35.48%
bigram, with both              94.55%     95.34%     86.57%     39.59%
trigram, with both             94.94%     95.55%     88.78%     43.19%
NLTK, bigram HMM               89.66%     94.21%     43.85%     18.17%
NLTK, TnT trigrams             93.90%     94.97%     83.05%     34.62%
```

`evaluate` prints the confusion matrix of the 16 tags of the test file, the precision, recall and F1 of each
tag, and the mistakes with the words they happen on:

```text
Most frequent mistakes:
real   given   times  seen most in
SCONJ  PRON      107  que, se, a
PRON   SCONJ      92  que, se, a, uns
NOUN   PROPN      75  união, e-mail, justiça, prioridade
NOUN   ADJ        74  alvo, antitruste, cliente, palestinianos
ADJ    VERB       72  feito, previsto, rápidas, abertos
```

## Concepts

- **The model.** $`P(w, t) = \prod_i P(t_i \mid t_{i-1})\, P(w_i \mid t_i) \cdot P(\text{end} \mid t_n)`$: the tags
  are the states and the words the symbols. The training sentences have their tags, so learning is counting.
- **One smoothing for everything.** $`\hat p_k = (n_k + s\,p_k)/(n + s)`$, counts plus a prior worth $s$ imagined
  observations. The prior of a trigram is the bigram, that of a bigram the share of each tag, and that of a
  word its form.
- **Words by Bayes' rule.** $P(w \mid t) \propto P(t \mid w)/P(t)$, so that a word never seen only needs
  $P(t \mid w)$.
- **Unknown words.** $P(t \mid w)$ comes from the rare words of the training text with the same shape (capital,
  digits, first word) and the same ending, from no letter up to eight.
- **Trigrams as pairs.** A state is a pair of tags, 306 of them, and the same Viterbi runs on it.
- **Confidence.** Forward and backward give the probability of each tag given the whole sentence.

The full explanation, with three sentences worked by hand, is in
[Part-of-speech tagging](../../notes/part-of-speech-tagging.md), and the algorithms are in
[Hidden Markov models](../../notes/hidden-markov-models.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 54 tests of `tests/` with unittest, each named after what it shows:

- `test_tagger.py`: the tags of Viterbi and their probabilities against the score of every sequence of tags,
  from the definition, for bigrams and trigrams: 2,197 sequences for the first three words of each of 12
  sentences and 28,561 for *Eu canto o canto*; and what the tables of transitions add up to;
- `test_reference.py`: the same tables given to `nltk.tag.hmm` give the same tags and the same score for every
  held-out sentence of the sample, and the estimates without smoothing are those of its supervised training;
- `test_lexicon.py`: the estimate with a prior, also against the Beta-Binomial posterior, the shapes, and the
  guesses for words never seen;
- `test_evaluate.py`: the measures on four words counted by hand, and every model above the baseline on the
  sample;
- `test_corpus.py` and `test_text.py`: the two readers, with the contractions, and typed sentences;
- `test_note.py`: every number of the worked example of the concept note;
- `test_cli.py`: the interface from end to end, against `tests/expected/`, the prompt with lines piped in, the
  message for a missing corpus, and the demo;
- `test_treebank.py`: the sizes of the three files and the accuracies of this README, to four decimal places.
  These two tests run only when the corpus has been fetched.

```sh
./run self-study/nlp/pos-tagging test
```

## Limitations

- The words come already split in the treebank, and the accuracies are measured on that split. For a typed
  sentence, the contractions are undone by a table of what the training text does most often, so *nos* is
  always *em os*, and the tokeniser is a regular expression.
- The context is one or two tags. *Que* as a conjunction or as a pronoun needs the structure of the sentence,
  and is the largest group of mistakes.
- The treebank is newspaper text, 3,855 of its 7,018 training sentences from Portugal and the others from
  Brazil. The training file never has *nada* as a verb, so *O pato não nada nada* comes out wrong with it, and
  right with the sample text.
- $P(w \mid t)$ is used without the factor $P(w)$, which does not change the best tags. The score of a sentence
  is therefore not its probability, and cannot be compared between sentences.
- The sample text is small, and its 12 held-out sentences were written by the same hand as the other 45: its
  accuracies show that the program works and say nothing about Portuguese.
- The decoder of trigrams goes through all pairs of states, possible or not: the test file takes about three
  seconds.
- The settings were chosen one at a time on the development file, not by a full search.

## Beyond the assignment

- **Trigrams beside bigrams**, with the same decoder: `run evaluate --order 2` and `run evaluate`.
- **A prompt that tags and colours** each typed sentence, with the contractions undone: `run`.
- **The probability of each tag**, in red below 0.9, and a mark on each new word: `run tag "..."`.
- **What each addition is worth**, shape, suffix and context, and two taggers of NLTK on the same files:
  `run compare --nltk`.
- **The search for the settings** on the development file: `run tune`.
- **A scripted demo** in six scenes, each checked, without the corpus: `demo`.

## References

- BRANTS, T. TnT: a statistical part-of-speech tagger. Proceedings of the Sixth Conference on Applied Natural
  Language Processing, 224–231, 2000.
- DE MARNEFFE, M.-C. et al. Universal Dependencies. Computational Linguistics, 47(2), 255–308, 2021.
- RADEMAKER, A. et al. Universal Dependencies for Portuguese. Depling 2017, 197–206, 2017.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- NLTK 3.10, `nltk.tag.hmm` and `nltk.tag.tnt`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
