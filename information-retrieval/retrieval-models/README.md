**English** · [Português](README.pt-BR.md)

# Retrieval models and effectiveness metrics

Three ways of answering a query over the same index, and how to tell which one is better: Boolean expressions,
TF-IDF with cosine similarity, and BM25, measured with precision, recall, MAP and nDCG on JurisTCU, a public test
collection in Portuguese with 150 queries and 2,250 judged documents. A search prompt shows the results with the
matches marked and explains any score.

| | |
|---|---|
| Area | [Information retrieval](../README.md) |
| Language and tools | Python 3.12 or newer, standard library only, on the [inverted index](../inverted-index/README.md) of this area; NumPy and scikit-learn as references in the tests; ruff; unittest |
| Runs in | `python` |

It is written in Python because the index it runs on is a Python package.

## What it asks

Retrieval models on top of an inverted index, and measures of how well they do.

- check the licence of a test collection, keep it out of the repository and fetch it with a script that checks its
  checksum;
- answer Boolean queries with AND, OR and NOT from the posting lists;
- rank with TF-IDF weights and cosine similarity;
- rank with BM25, with its parameters $k_1$ and $b$;
- compute precision, recall, precision at $k$, MAP and nDCG;
- run the three models on the queries and judgements of the collection and report a table;
- explain each model and each metric with its formula;
- check the metrics on rankings worked out by hand, the scores on a tiny collection with known values, and keep the
  whole run reproducible.

## How to run

### The data

Five files are fetched once, from the root of the repository, with the script that checks their SHA-256. Three are
the ones of the inverted index:

```sh
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements rslp-portuguese portuguese-stopwords
```

| Name | What it is | Bytes | Licence |
|---|---|---:|---|
| `juristcu-queries` | `query.csv` of JurisTCU: 50 queries of the search log of the Brazilian Federal Court of Accounts, 50 expressions and 50 questions written with a language model | 12,573 | CC BY 4.0 |
| `juristcu-judgements` | `qrel.csv`: 15 documents per query with a degree of relevance, from 0 to 3 | 74,290 | CC BY 4.0 |

They land in `data/`, which Git ignores, and the program checks the SHA-256 again before reading them.
[Datasets](../../docs/datasets.md) has the sources and the terms. The documents are public decisions that name real
people, so this repository shows only numbers about them.

Without the files, `--sample` uses the [gazette of Brejo](../inverted-index/samples/brejo-gazette.csv), with
[eight invented queries](samples/queries.csv) and [their judgements](samples/judgements.csv). The tests and the demo
need nothing else.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run information-retrieval/retrieval-models test                # ruff and every test
./run information-retrieval/retrieval-models demo                # seven scenes, without input
./run information-retrieval/retrieval-models run index           # once: both indexes, in data/
./run information-retrieval/retrieval-models run search          # the search prompt
./run information-retrieval/retrieval-models run search "fiscalizacao de contratos" --show 3
./run information-retrieval/retrieval-models run search --model boolean 'licitação AND NOT (obra OR "registro de preços")'
./run information-retrieval/retrieval-models run compare         # the three models on the 150 queries
./run information-retrieval/retrieval-models run curves          # precision and recall, with a chart
./run information-retrieval/retrieval-models run sweep           # BM25 with other k1 and b, with a chart
./run information-retrieval/retrieval-models run analysis        # BM25 without some steps of the analysis
./run information-retrieval/retrieval-models shell               # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--sample` uses the gazette, `--field both` the index
with the excerpts, `--relevant 2` or `3` a higher degree for what counts as relevant, and `--no-color` before the name
of the command (or the `NO_COLOR` variable) turns the colours off. `python -m retrieval --help` lists everything.

### Natively

The work imports `ptindex`, so the folder of the [inverted index](../inverted-index/README.md) has to be in
`PYTHONPATH`; the `work.toml` does the same in the container.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn` for the comparisons of the tests; ruff for the format and lint checks | `export PYTHONPATH=../inverted-index`, then `python3 -m retrieval index`, `python3 -m retrieval search`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `$env:PYTHONPATH = "..\inverted-index"`, then `uv run --no-project python -m retrieval search` and the same with `-m unittest discover -s tests -v` |

Every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5 and scikit-learn 1.9.1, ruff 0.17.6). On
Windows the tests also ran natively with `uv` and Python 3.12, without NumPy and scikit-learn, so the two comparisons
with them were skipped. Linux and macOS were not tried natively.

### Example

The prompt on the gazette (`run search --sample`):

```text
14 documents. :help lists the commands.
> fiscal contrato
6 documents, bm25, 0 ms
  1. B-10  3.682
     [Contrato]: O [fiscal] do [contrato] mediu 82 decibéis de aplausos e 3 de tosse. O pagamento aos cantores far-se-á em até 30 dias, em dó maior
  2. B-12  2.563
     Relatório: O [contrato] de manutenção do elevador venceu em 2004, e o elevador, em 2005. A comissão sobe de escada e [fiscaliza] os degraus
> :why 1
  fiscal           in      5 documents, idf  1.00,   2 times here:   1.386
  contrat          in      3 documents, idf  1.46,   3 times here:   2.296
  sum                                                          3.682
> :model boolean
model: boolean
> capivara AND NOT (lago OU avenida)
1 document, in the order of the collection, 0 ms
  1. B-09
     Voto: A [capivara] nomeada não tomou posse: tomou banho. O contrato foi anulado, mas a comissão elogiou a sua calma diante da imprensa
```

The results after the second one are not shown here.

## The models

With $N$ documents, $`\mathrm{df}_t`$ of them with the term $`t`$, $`\mathrm{tf}_{t,d}`$ occurrences of it in the document
$d$, and $|d|$ the indexed tokens of $d$:

- **Boolean**: a document matches the expression or not. NOT binds tighter than AND, and AND tighter than OR; two
  words side by side have an AND between them. The operators are written in capitals, in English or Portuguese (E,
  OU, NÃO). Each one is a pass over two sorted lists.
- **TF-IDF and cosine**: the weight of a term is
  $w = (1 + \ln \mathrm{tf}_{t,d}) \cdot \ln(N / \mathrm{df}_t)$, in the document and in the query, and the score is

```math
\mathrm{score}(q, d) = \frac{\sum_t w_{t,q} \, w_{t,d}}{\lVert w_q \rVert \, \lVert w_d \rVert}
```

- **BM25**, with $k_1 = 1.2$ and $b = 0.75$ unless the sweep says otherwise:

```math
\mathrm{score}(q, d) = \sum_{t \in q} \ln\left(1 + \frac{N - \mathrm{df}_t + 0.5}{\mathrm{df}_t + 0.5}\right)
\cdot \frac{\mathrm{tf}_{t,d} \, (k_1 + 1)}{\mathrm{tf}_{t,d} + k_1 \left(1 - b + b \, |d| / \overline{|d|}\right)}
```

Equal scores keep the order of the collection, so a query always gives the same list.

## The metrics

With $R$ relevant documents, $\mathrm{rel}_i$ equal to 1 when the document in place $i$ is relevant, $P@i$ the
precision of the first $i$ places, and $g_i$ the degree of relevance in place $i$:

| Metric | Formula | What it says |
|---|---|---|
| Precision | relevant retrieved / retrieved | how much of the answer is good |
| Recall | relevant retrieved / $R$ | how much of what is good was found |
| P@k | $\frac{1}{k} \sum_{i \le k} \mathrm{rel}_i$ | how much of the first page is good |
| MRR@10 | mean of 1 / the place of the first relevant | how far the first good document is |
| AP, and MAP as its mean | $\frac{1}{R} \sum_i \mathrm{rel}_i \cdot P@i$ | how high all the relevant ones are |
| nDCG@k | $\mathrm{DCG} / \mathrm{ideal\ DCG}$, with $\mathrm{DCG} = \sum_{i \le k} g_i / \log_2(i + 1)$ | the same, with degrees of relevance |
| bpref | see the [concept note](../notes/ranking-and-measuring.md) | the order of the judged documents alone |
| judged@10 | judged documents among the first ten / 10 | how much the other numbers know |

A document counts as relevant with a degree of 1 or more, which is the definition of the paper of the collection. A
document that nobody judged counts as irrelevant, except in bpref.

## Results

All the numbers are means over the queries, computed in the container by `run compare`, `run sweep`, `run curves` and
`run analysis`. They are the same in every run.

### The three models

On the statements of the 16,045 documents, 150 queries:

| Model | P@10 | R@10 | MRR@10 | nDCG@10 | MAP | bpref | judged@10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Boolean, every word | 0.179 | 0.148 | 0.508 | 0.258 | 0.150 | 0.301 | 0.477 |
| TF-IDF, cosine | 0.362 | 0.308 | 0.734 | 0.449 | 0.332 | 0.885 | 0.363 |
| BM25 | **0.445** | **0.378** | **0.827** | **0.543** | **0.408** | **0.891** | 0.446 |

nDCG@10 by the kind of query:

| Model | Search log, 3.5 words on average | Expressions, 6.5 words | Questions, 16.5 words |
|---|---:|---:|---:|
| Boolean, every word | 0.262 | 0.437 | 0.074 |
| TF-IDF, cosine | 0.285 | 0.546 | 0.515 |
| BM25 | 0.351 | 0.652 | 0.627 |

- BM25 is better than TF-IDF in 112 queries and worse in 22, with a mean difference of 0.095 in nDCG@10 and
  $p = 0.0001$, the smallest value that the 10,000 rounds of the randomisation test can give.
- The Boolean model has no order, so its documents are read in the order of the collection. With every word
  required, it returns 31 documents per query on average, almost half of them relevant, and has nothing for 39
  of the 50 questions. On the short expressions, whose words come from one document, its first document is nearly always
  a good one.
- The three can be compared as sets too. Up to 1,000 documents, BM25 finds 92% of the relevant ones with a precision
  of 0.015; the Boolean model finds 30% of them with a precision of 0.483.

### Against the paper of the collection

The paper reports BM25 with $k_1 = 1.2$ and $b = 0.75$ on both fields. With the same fields, parameters and definition
of relevance (`run compare --field both`):

| Queries | P@10 here | P@10 in the paper | R@10 here | R@10 in the paper | MRR@10 here | MRR@10 in the paper | nDCG@10 here | nDCG@10 in the paper |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Search log | 23.2 | 23.8 | 19.1 | 19.7 | 47.8 | 53.9 | 26.2 | 27.5 |
| Expressions | 37.6 | 37.8 | 31.5 | 31.8 | 82.7 | 86.7 | 50.0 | 51.1 |
| Questions | 40.2 | 38.8 | 35.6 | 34.5 | 88.5 | 91.8 | 53.6 | 53.3 |

Both columns are percentages. The numbers are close and not equal. The paper does not say how it cuts, stems or
filters the words, nor how it computes the gain of nDCG, so the differences cannot be traced to a cause.

The index of the statements alone is much better than the one with the excerpts: nDCG@10 of 0.543 against 0.433 for
BM25, and of 0.449 against 0.282 for TF-IDF. The statement is a summary written to be found. With the excerpt, a
document is 16 times longer, and most of it is about the rest of the case.

### The parameters of BM25

nDCG@10 on the statements (`run sweep`, which also writes `build/bm25-sweep.svg`):

| | $k_1 = 0$ | 0.3 | 0.6 | 0.9 | 1.2 | 1.6 | 2 | 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $b = 1$ | 0.523 | 0.548 | 0.538 | 0.517 | 0.503 | 0.482 | 0.464 | 0.431 |
| $b = 0.75$ | 0.523 | 0.563 | 0.554 | 0.550 | 0.543 | 0.530 | 0.519 | 0.504 |
| $b = 0.5$ | 0.523 | **0.569** | 0.566 | 0.563 | 0.559 | 0.553 | 0.547 | 0.536 |
| $b = 0.25$ | 0.523 | 0.566 | 0.564 | 0.560 | 0.555 | 0.548 | 0.543 | 0.531 |
| $b = 0$ | 0.523 | 0.542 | 0.538 | 0.530 | 0.521 | 0.508 | 0.503 | 0.483 |

A statement is short and says each thing once, so repetitions mean little and a low $k_1$ wins. The best pair was chosen
on the queries that measure it. Choosing on one half of the queries and measuring on the other gives 0.558, still above
the 0.543 of the usual values. On both fields the best pair is $k_1 = 1.6$, $b = 0.5$, with 0.437, and the same procedure
gives 0.419, below the 0.433 of the usual values: there the sweep does not help.

### The curves

`run curves` writes `build/precision-recall.svg`. Interpolated precision at some levels of recall:

| Recall | Boolean | TF-IDF | BM25 |
|---:|---:|---:|---:|
| 0.0 | 0.536 | 0.772 | 0.861 |
| 0.2 | 0.258 | 0.555 | 0.654 |
| 0.4 | 0.155 | 0.390 | 0.506 |
| 0.6 | 0.074 | 0.269 | 0.344 |
| 0.8 | 0.031 | 0.148 | 0.177 |
| 1.0 | 0.009 | 0.030 | 0.037 |

### The steps of the analysis

BM25 on the statements, with indexes that skip a step (`run analysis`):

| Analysis | Terms | Postings | P@10 | nDCG@10 | MAP |
|---|---:|---:|---:|---:|---:|
| stopwords, RSLP, accents restored | 6,694 | 410,692 | 0.445 | 0.543 | 0.408 |
| without restoring the accents | 6,694 | 410,692 | 0.441 | 0.538 | 0.403 |
| without the stemmer | 15,949 | 423,325 | 0.407 | 0.519 | 0.377 |
| without the stopword list | 6,739 | 583,341 | 0.441 | 0.545 | 0.413 |
| only lower case, without accents | 16,070 | 604,111 | 0.410 | 0.528 | 0.385 |

The stemmer is the step that helps most. The stopword list saves 30% of the postings and makes no difference to the
results: BM25 already gives almost nothing to a word that is everywhere. Only 3 of the 150 queries get an accent back,
so restoring them changes little on average.

## Concepts

- **Boolean model**: expressions answered with passes over sorted lists; a set, without an order.
- **Vector space model**: documents and queries as vectors of TF-IDF weights, compared by their angle.
- **BM25**: the same evidence with a bound on repetitions ($k_1$) and a discount for length ($b$).
- **Test collection**: documents, queries and judgements of relevance, with which models are compared.
- **Incomplete judgements**: most documents were never judged, and the numbers depend on which ones were.

The full explanation is in [Retrieval models and how to measure them](../notes/ranking-and-measuring.md), with worked
examples that a test checks.

## Tests

`run test` runs ruff and the tests of `tests/` with unittest:

- `test_boolean.py`: how expressions are read, their errors, and 2,000 random expressions compared with the sets of
  Python;
- `test_models.py`: the scores of TF-IDF and BM25 worked out by hand on four documents, and on 40 random collections
  compared with the same formulas over the whole matrix in NumPy;
- `test_metrics.py`: a ranking worked out by hand for every metric, limits, the randomisation test on a case that can be
  counted, and nDCG and average precision compared with scikit-learn on 300 random rankings;
- `test_experiment.py`: means, groups, the sweep and the held-out choice, and, when the data was fetched, the table of
  the three models above, to three decimals;
- `test_search.py`: the prompt, the passages, the commands, the charts and the whole demo;
- `test_note.py`: the worked examples of the concept note, in both languages, and its numbers of JurisTCU when the
  index was built.

Without the fetched files, the two tests that read them are skipped and the rest passes.

```sh
./run information-retrieval/retrieval-models test
```

A failure prints the output of the check that failed; `build/unit.txt` keeps the last run of the tests.

## Limitations

- Each query has 15 judged documents of 16,045. In the first ten results of BM25, 4.5 were judged on average. The
  absolute values are low for that reason, and they say how a model compares with others on this collection and nothing
  more.
- The judged documents were chosen with the help of a BM25 and of a neural reranker, so the collection favours systems
  that agree with them, and BM25 is one of them.
- The degrees of relevance were given by a language model and reviewed by a person, and 100 of the 150 queries were
  written with a language model too. The results of the 50 real queries are the ones that look most like people's use.
- The Boolean model is measured with one fixed expression, an AND of every word. A person would write a better one.
- A query is a bag of words: BM25 and TF-IDF ignore the order and the distance of the words, and phrases exist only in
  the Boolean model.
- Words with the same meaning and different stems do not meet. The [dense
  retrieval](../../self-study/nlp/dense-retrieval/README.md) adds vectors to the BM25 of this work, on the same queries.
- The models read the words and nothing else. The work on [Markov
  chains](../../self-study/bayesian-and-stochastic/markov-chains/README.md) adds a signal from links, PageRank, to the
  BM25 of this one.
- The sweep of $k_1$ and $b$ is on documents of many words. The [search over news headlines](../headline-search/README.md)
  runs the same models on documents of one line, where almost no word is repeated.
- The randomisation test takes the 150 queries as a sample of all queries, which the synthetic ones are not.
- The charts are drawn for at most three systems.

## Beyond the assignment

- A search prompt with three models, marked matches and the parts of each score: `run search`, then `:help`.
- The sweep of BM25 with a chart, and its parameters chosen on one half of the queries and measured on the other:
  `run sweep`.
- Precision-recall curves of the three models, with a chart: `run curves`.
- The effect of each step of the text analysis on the results: `run analysis`.
- MRR, bpref and the share of judged documents, for a collection with few judgements: `run compare`.
- A randomisation test of the differences: `run compare`.
- The numbers of BM25 next to the ones of the paper of the collection.

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- BAEZA-YATES, Ricardo; RIBEIRO-NETO, Berthier. Modern Information Retrieval: the concepts and technology behind search.
  2. ed. New York: Addison Wesley, 2011.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 and 809–840, 2000.
- JÄRVELIN, Kalervo; KEKÄLÄINEN, Jaana. Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information
  Systems, 20(4), 422–446, 2002.
- BUCKLEY, Chris; VOORHEES, Ellen M. Retrieval evaluation with incomplete information. In: SIGIR '04, 25–32. ACM, 2004.
- SMUCKER, Mark D.; ALLAN, James; CARTERETTE, Ben. A comparison of statistical significance tests for information
  retrieval evaluation. In: CIKM '07, 623–632. ACM, 2007.
- FERNANDES, Leandro Carísio et al. JurisTCU: a Brazilian Portuguese information retrieval dataset with query relevance
  judgments. Language Resources and Evaluation, 60(1), 2026.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
