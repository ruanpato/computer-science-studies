**English** · [Português](README.pt-BR.md)

# Text classification with Naive Bayes and logistic regression

Sentiment classifiers that turn each sentence into bag-of-words or TF-IDF features of unigrams and bigrams
and decide between positive and negative with a multinomial Naive Bayes or a logistic regression. The
models are the ones written from scratch in [logistic regression and Naive Bayes](../../machine-learning/logistic-and-naive-bayes/README.md),
run beside scikit-learn on the same sparse matrix. The work measures both against the majority baseline,
lists the terms that weigh most, groups the mistakes by cause and explains, term by term, why a typed
sentence got its label.

| | |
|---|---|
| Area | [Self-study](../../README.md), [natural language processing](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy and SciPy; scikit-learn as the reference of the comparison; ruff; unittest |
| Runs in | `python` |

Python keeps the work next to the models it imports, which are NumPy code, and lets scikit-learn read the
same SciPy matrices, so the comparison changes nothing but the model.

## What it asks

A study of text classification on a public, labelled dataset whose licence is checked.

- fetch the dataset with a script that checks its checksum, and record its licence;
- build bag-of-words and TF-IDF features of unigrams and bigrams;
- train a multinomial Naive Bayes and a logistic regression;
- measure accuracy, precision, recall and F1 on a held-out part and with cross-validation, and beat the
  baseline that always answers the larger class;
- list the most informative features of each class;
- read a sample of the misclassified texts and group them by cause;
- explain the features and both models;
- check the features on short hand-written texts, keep every score reproducible from fixed seeds, and
  compare the implementation with a reference library on the same data.

## How to run

### The dataset

The dataset is the [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences)
of the UCI Machine Learning Repository (DOI 10.24432/C57604): 3,000 sentences taken from reviews of
products on amazon.com, of films on imdb.com and of restaurants on yelp.com, 500 positive and 500 negative
from each site, in English, under the licence CC BY 4.0. It is not in the repository: fetch it once, from the
root, with the script that checks its SHA-256 (see [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py uci-sentiment-labelled-sentences    # or: python3 tools/fetch_dataset.py ...
```

The zip archive of 84,188 bytes lands in `data/uci-sentiment-labelled-sentences/`, which Git ignores; the
program reads it without unpacking it and checks its SHA-256 again. Without it, `--sample` uses the
[sample reviews](samples/vila-marreca-reviews.tsv) of the work: 120 invented reviews, in Portuguese, of the
bakery, the cinema and the inn of Vila Marreca, a village of ducks, 20 positive and 20 negative for each
place. The tests and the demo read only the sample.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/text-classification test                       # ruff and the 63 tests
./run self-study/nlp/text-classification run evaluate --matrices    # both models, both features, the baseline
./run self-study/nlp/text-classification run compare                # this repository's models against scikit-learn
./run self-study/nlp/text-classification run features --top 12      # the terms that weigh most for each class
./run self-study/nlp/text-classification run errors --show 5        # the held-out mistakes, grouped by cause
./run self-study/nlp/text-classification run domains                # train on two sites, test on the third
./run self-study/nlp/text-classification run The food was not good  # classify a sentence and explain it
./run self-study/nlp/text-classification run                        # a prompt that classifies each line
./run self-study/nlp/text-classification demo                       # eight scenes on the sample, each checked
./run self-study/nlp/text-classification shell                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--sample` for the
sample reviews, `--data FILE` for the archive at another path or a `.tsv` of label, source and text (the
variable `TEXTCLASS_DATA` does the same), `--seed` for the splits (74 by default), `--test-fraction` (0.2),
`--folds` (5), `--features` (`counts`, `binary` or `tfidf`), `--max-n` (2 for unigrams and bigrams, 1 for
unigrams only), `--negation` to mark the words after a negation, `--min-df` and `--C` (10). `errors`,
`domains` and `classify` also take `--model` (`nb` or `lr`). `--no-color` (before the command) or the
`NO_COLOR` variable turns the colours off, and `python -m textclass --help` lists the options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy scipy scikit-learn`; ruff for the format and lint checks | `python3 -m textclass evaluate`, `python3 -m textclass demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy --with scipy --with scikit-learn python -m textclass evaluate` and the same with `-m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1,
scikit-learn 1.9.1, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only
through `uv`, without these libraries.

### Example

The evaluation on the dataset, as `./run self-study/nlp/text-classification run evaluate` printed it, in
about half a minute:

```text
Texts: the UCI Sentiment Labelled Sentences, 3,000 in all
  classes  negative 1,500   positive 1,500
  sources  amazon_cells, imdb, yelp
  split    seed 74, 20% held out; 5 folds; 1- to 2-grams

                                       held-out test           5-fold cross-validation
model                               acc      P      R     F1            acc           F1
majority class                     50.0   25.0   50.0   33.3    50.0 ±  0.0  33.3 ±  0.0
Naive Bayes on counts              82.0   82.1   82.0   82.0    83.5 ±  1.4  83.5 ±  1.4
logistic regression on counts      82.2   82.2   82.2   82.2    83.6 ±  1.5  83.6 ±  1.5
Naive Bayes on tfidf               81.3   81.4   81.3   81.3    83.5 ±  1.6  83.5 ±  1.6
logistic regression on tfidf       82.5   82.5   82.5   82.5    84.0 ±  1.3  84.0 ±  1.3

Percentages; P, R and F1 are averaged over the classes. The features are fitted on the training part of each split.
```

What the table shows:

- Every model beats the baseline by more than 30 points, and the four land within one point of each other:
  on 2,400 training sentences of about a dozen words, the words themselves carry most of what can be
  learned, whatever the weighting.
- The standard deviation over the five folds, 1.3 to 1.6 points, is larger than most differences between the
  rows; the held-out split of 600 sentences is one draw among those.
- Bigrams help a little: with `--max-n 1` the four rows fall to 82.5 to 83.4 in cross-validation.
- The penalty matters more for logistic regression than the features do: on TF-IDF, $C = 1$ gives 81.4 in
  cross-validation, $C = 10$ gives 84.0 and $C = 100$ gives 83.9.

`compare` fits each model twice on the same matrix, once from this repository and once from scikit-learn:

```text
model                             acc here   sklearn  same label   largest |Δp|
Naive Bayes on counts                 82.0      82.0      100.0%        2.8e-14
logistic regression on counts         82.2      82.2      100.0%        4.7e-06
Naive Bayes on tfidf                  81.3      81.3      100.0%        7.2e-15
logistic regression on tfidf          82.5      82.5      100.0%        1.1e-06
```

Naive Bayes agrees to rounding error, because both compute the same closed formula. Logistic regression
agrees to the tolerance of the two optimisers: gradient descent with momentum here, L-BFGS there.

The terms with the largest weights (`features`) are the expected ones: *great*, *excellent*, *love*,
*nice* toward positive and *bad*, *worst*, *poor*, *awful*, *waste* toward negative. Logistic regression
puts its largest negative weight on *not* (8.89) and Naive Bayes puts *would not* and *not* among its top
twelve: the word that turns a sentence around is learned as a sign of complaint.

A sentence, with the terms that weighed most:

```text
$ ./run self-study/nlp/text-classification run The food was not good at all
> The food was not good at all
  negative with probability 0.97  (log-odds of positive: -3.52)
    not                            -1.95  ████████████████  negative
    good                           +1.70  ██████████████  positive
    not good                       -1.20  ██████████  negative
    at                             -0.72  ██████  negative
    was not                        -0.47  ████  negative
    at all                         -0.40  ███  negative
    bias -0.30, 7 more terms
```

### Error analysis

`errors` puts each misclassified held-out sentence in the first group whose rule it meets. For logistic
regression on TF-IDF, 105 of the 600 held-out sentences are wrong:

| Group | Rule | Sentences |
|---|---|---|
| negation | a negation word, such as *not*, *never*, *no* or a word in *n't* | 34 |
| contrast | *but*, *however*, *although*, *yet*, *except* | 7 |
| unknown words | at least half of the words never seen in training | 2 |
| short | three words or fewer | 1 |
| weak evidence | a score close to the boundary, $\lvert\text{log-odds}\rvert < 1$ | 44 |
| other | confident and wrong, with none of the above | 17 |

Reading the sentences of each group (`errors --show 40`) showed what the rules cannot:

- **Negation.** Most are a negated word of the other sign: a praise said by denying a complaint, as in "not
  disappointed" or "never had a problem", and complaints that deny a praise. The bag counts *disappointed*
  and *problem* as they are, and *not* itself pulls toward negative. Marking the words after a negation with
  `--negation` turns *disappointed* after *not* into the feature *not_disappointed*: held-out mistakes go
  from 105 to 99 (83.2 accuracy) and cross-validation from 84.0 to 83.9 on TF-IDF and from 83.6 to 84.6 on
  counts. The group barely shrinks (34 to 32), since *not* keeps its own weight: "I was not disappointed" is
  still called negative.
- **Weak evidence.** Of the 40 read, about 17 carry their sentiment in a word that training saw once or
  never: a rare adjective, slang, a compound joined by hyphens. About 16 hold no word of opinion at all and
  state a fact whose sign needs knowledge of the world: a part that is missing, a phone that stopped
  working, the plan to come back. Two turn on a contrast outside the list (*while*, *despite*) and two are
  ironic.
- **Other.** Confident mistakes: irony that uses words of praise to complain, intensifiers and superlatives
  such as *absolutely* and *best* that lean positive in training and appear inside complaints ("far from the
  best"), idioms, and a few labels that read as debatable.
- **Contrast.** The clause after *but* decides the sentence, and the bag weighs both clauses the same.

Training on two sites and testing on the third (`domains`) costs 2 to 5 points against cross-validation
inside one site: 79.0 against 82.4 for amazon, 72.3 against 76.9 for imdb, 78.4 against 80.9 for yelp. Each
site has its own words of opinion, and its own neutral words that the others learn as signs: trained on all
three, *the battery* weighs toward negative, because the phone reviews complain about batteries, and
`run The battery lasts for days` comes out negative with probability 0.93.

## Concepts

- **Bag of words.** A text becomes a vector of counts, one entry per term of the vocabulary, the terms of
  the training texts in alphabetical order; word order is lost except inside bigrams.
- **TF-IDF.** Each count $\mathrm{tf}$ is multiplied by $\mathrm{idf}(t) = \ln\frac{1 + n}{1 + \mathrm{df}(t)} + 1$, where
  $n$ is the number of training texts and $\mathrm{df}(t)$ the number that hold $t$, and each row is divided
  by its Euclidean length. Terms found everywhere count less, and long and short texts count alike.
- **Multinomial Naive Bayes.** $\hat c = \arg\max_c \big[\log P(c) + \sum_t x_t \log P(t \mid c)\big]$, with
  $P(t \mid c) = (N_{ct} + \alpha)/(N_c + \alpha |V|)$, Laplace smoothing for $\alpha = 1$.
- **Logistic regression.** $P(\text{positive} \mid x) = \sigma(w \cdot x + b)$, with $w$ and $b$ that minimise the
  cross-entropy plus $\lVert w\rVert^2 / 2C$.
- **Both are linear.** For two classes, the Naive Bayes log-odds is also $w \cdot x + b$, with
  $w_t = \log P(t \mid +) - \log P(t \mid -)$. So both explain a decision the same way: the contribution of
  term $t$ to a text is $x_t w_t$, and the contributions and $b$ add up to the log-odds.
- **Evaluation.** A stratified held-out split of 20 %, stratified 5-fold cross-validation with the features
  fitted inside each fold, the confusion matrix, and precision, recall and F1 averaged over the classes.
- **Negation marking.** Every word between a negation and the next punctuation mark gets the prefix `not_`.

The full explanation, with a corpus of three texts worked by hand, is in
[Text classification](../../notes/text-classification.md); the models themselves are explained in
[Logistic regression and Naive Bayes](../../notes/logistic-regression-and-naive-bayes.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 63 tests of `tests/` with unittest, each named after what it shows. All but one run without the
dataset; that one reads it when it has been fetched, and is skipped otherwise.

- `test_text.py`: tokens for apostrophes, hyphens, numbers and marks; the scope of a negation, with and
  without the apostrophe; n-grams;
- `test_features.py`: the counts, the idf and a TF-IDF row of the texts "pão bom", "pão ruim" and
  "café bom bom", worked out by hand; then the vocabulary and every entry of the count and TF-IDF matrices
  of the sample against `CountVectorizer` and `TfidfVectorizer` of scikit-learn given the same analyzer,
  with and without `sublinear_tf`, `min_df` and negation marking;
- `test_models.py`: the models are the classes of the other work; Naive Bayes matches scikit-learn to
  $10^{-12}$ on counts, binary and TF-IDF features, and logistic regression reaches the weights of
  scikit-learn to $10^{-5}$ for three penalties; $x \cdot w + b$ is the log-odds of both; the same settings
  give the same predictions;
- `test_evaluate.py`: the folds cover every text once with balanced classes; the seed fixes the split;
  macro precision, recall and F1 of a confusion matrix worked out by hand; every model beats the majority
  baseline; both implementations agree on every label;
- `test_explain.py`: the contributions and the bias add up to the score; the top features point the right
  way; each rule of the error groups on a hand-written sentence, and every mistake in exactly one group;
- `test_note.py`: every number of the worked examples of the concept note;
- `test_data.py`: the sample and the readers, an archive with another checksum refused, and the fetched
  archive, when present;
- `test_cli.py`: every command from end to end on the sample, the prompt with lines piped in, the message
  for a missing dataset, `NO_COLOR`, and the demo.

```sh
./run self-study/nlp/text-classification test
```

## Limitations

- The dataset is in English. The tokens and the list of negations also cover Portuguese, but the only
  Portuguese text is the invented sample, too small to say anything about the language.
- The tokeniser is a regular expression: no stemming or lemmas, so *love*, *loved* and *loves* are three
  terms, and the scope of a negation simply ends at the next punctuation mark.
- 18 sentences appear twice in the dataset, each time with the same label, so at most 18 held-out
  sentences can have their twin in training.
- $C = 10$ was chosen after comparing 1, 10 and 100 on the held-out split, so the held-out score of logistic
  regression is a little optimistic; the 5-fold scores of 10 and 100 differ by 0.1 point. $\alpha$ stays 1.
- The explanations and the error groups need two classes; the models themselves take more.
- The error groups are rules checked in order, and the first match wins: a sentence with a negation and an
  ironic tone counts as negation. The readings in the error analysis are of one split and one model.
- OpenBLAS, which NumPy calls, starts one thread per processor; in a container on a machine with 16 of them
  a dot product took about 4,000 times longer than with one thread. The package sets `OPENBLAS_NUM_THREADS=1`
  unless the variable is already set.

## Beyond the assignment

- **A sentence classified and explained**: `./run self-study/nlp/text-classification run Nice phone, terrible battery`
  shows the label, its probability and the terms that pushed it each way, with bars; `run` alone opens a
  prompt.
- **The from-scratch models against scikit-learn** on the same features: `run compare`.
- **Negation marking**, as an option of every command: `run evaluate --negation`.
- **Training on some sites and testing on another**: `run domains`.
- **The error groups as a command**, with the explanation of each mistake: `run errors --show 5`.
- **A scripted demo** in eight scenes on the sample reviews, each checked: `./run self-study/nlp/text-classification demo`.

## References

- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Chapter 6 for TF-IDF and chapter 13 for Naive Bayes on text.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Section 4.3 for logistic regression.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM,
  18(11), 613–620, 1975.
- SPARCK JONES, K. A statistical interpretation of term specificity and its application in retrieval.
  Journal of Documentation, 28(1), 11–21, 1972.
- PANG, B.; LEE, L.; VAITHYANATHAN, S. Thumbs up? Sentiment classification using machine learning
  techniques. EMNLP 2002, 79–86.
- KOTZIAS, D.; DENIL, M.; DE FREITAS, N.; SMYTH, P. From group to individual labels using deep features.
  KDD 2015, 597–606. The paper the dataset was made for.
- scikit-learn 1.9.1, `sklearn.feature_extraction.text`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
