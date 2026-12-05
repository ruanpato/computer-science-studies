**English** · [Português](README.pt-BR.md)

# Dense retrieval and answers from passages

A search that compares meanings instead of words, beside the BM25 of the [information
retrieval](../../../information-retrieval/README.md) area, and a small language model that answers from what was found and shows
the passages it read. On JurisTCU, with 150 queries in Portuguese, BM25 beats the dense search (nDCG@10 of 0.543 against 0.461),
and the two together beat BM25 (0.595). The language model is the [transformer](../transformer/README.md) of this area with four
parts exchanged and published weights.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with NumPy, PyTorch and ONNX Runtime; the index, BM25 and the measures of [inverted-index](../../../information-retrieval/inverted-index/README.md) and [retrieval-models](../../../information-retrieval/retrieval-models/README.md); the vectors of [word-embeddings](../word-embeddings/README.md), the attention of the [transformer](../transformer/README.md) and the k-means of [clustering and mixtures](../../machine-learning/clustering-and-mixtures/README.md); scikit-learn in the tests; results of transformers and tokenizers, saved; ruff; unittest |
| Runs in | `python` |

It is written in Python because the five works that it joins are Python packages.

## What it asks

A study of search by vectors and of answers that stand on a search.

- give each passage a vector in two ways: the mean of the word vectors, and a model trained for sentences;
- find the closest ones by cosine, checked against a search by the definition, and time it against an approximate index;
- compare with BM25 on the same collection, with the same queries and measures, and join the two;
- answer questions with a small language model and return the passages that it used;
- ask questions with known answers with and without the search, and report what goes wrong;
- say when meaning beats words and when it does not, with cases of the collection;
- run the tests and a demo without any of the large files.

## How to run

### The files

There are three collections, and the smallest needs nothing:

| `--collection` | Passages | What it needs |
|---|---|---|
| `village` | the 16 notices of the board of Vila Marreca, in [samples](samples/notice-board.csv) | nothing: its word vectors are learned in a few seconds |
| `gazette` | the 14 acts of the invented gazette of Brejo, from the [inverted index](../../../information-retrieval/inverted-index/README.md) | the two models |
| `juristcu` | the 16,045 statements of JurisTCU, decisions of the Brazilian Federal Court of Accounts | the two models, the collection and, for `compare` and `costs`, the word vectors |

Fetch the models and the collection once, from the root, with the script that checks their SHA-256 (see
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py granite-embedding-model granite-embedding-tokenizer                  # 415 MB, the vectors
uv run tools/fetch_dataset.py qwen2-5-instruct-model qwen2-5-instruct-tokenizer                    # 995 MB, the answers
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements              # 95 MB, the collection
uv run tools/fetch_dataset.py rslp-portuguese portuguese-stopwords                                 # the stemmer and the stopwords
```

With Python 3.11 or newer, `python3 tools/fetch_dataset.py` works the same way. The models are [Granite Embedding 97M Multilingual
R2](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2), of IBM, and
[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), of Alibaba Cloud, both under the Apache License 2.0.
The word vectors are those that `./run self-study/nlp/word-embeddings run train` writes.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/dense-retrieval test                                       # ruff and the 75 tests
./run self-study/nlp/dense-retrieval demo                                       # six scenes, each checked, without any file
./run self-study/nlp/dense-retrieval run                                        # a prompt for questions about the gazette
./run self-study/nlp/dense-retrieval run ask "Desde que ano existe o buraco da Rua das Flores?"
./run self-study/nlp/dense-retrieval run ask --collection village --reader sentence "Quanto custa o martelo?"   # no file
./run self-study/nlp/dense-retrieval run search --by sentences "Quem cuida das aves da praça?"
./run self-study/nlp/dense-retrieval run compare                                # every search on the 150 queries
./run self-study/nlp/dense-retrieval run cases                                  # where the two searches differ the most
./run self-study/nlp/dense-retrieval run approximate                            # the search in groups
./run self-study/nlp/dense-retrieval run costs                                  # size and time of each search
./run self-study/nlp/dense-retrieval run questions                              # known answers, with and without passages
./run self-study/nlp/dense-retrieval run questions --collection juristcu
./run self-study/nlp/dense-retrieval run check                                  # beside the published libraries
./run self-study/nlp/dense-retrieval shell                                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `ask` and `search` take `--by terms`, `words`, `idf`, `sentences`
or `both`, and `ask` takes `--reader sentence`, which answers with the closest sentence instead of the language model, and
`--passages N`, where 0 asks the model without any passage. The first command that needs the vectors of JurisTCU makes them, which
took 15 minutes on four threads, and keeps them in `build/`. `--no-color` (before the command) or the `NO_COLOR` variable turns
the colours off, and `python -m dense --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy torch onnxruntime regex`; `pip install scikit-learn` for the tests; ruff for the format and lint checks; the whole repository, because the other works are in other folders | `python3 -m dense`, `python3 -m dense demo`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy --with torch --with onnxruntime --with regex python -m dense demo` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 for the processor,
ONNX Runtime 1.32.0, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`,
without those libraries.

### Example

```text
$ ./run self-study/nlp/dense-retrieval run ask "Desde que ano existe o buraco da Rua das Flores?"
Reading the language model, 494 million numbers.
1987
Passages used, 1.5 s:
  [1] B-04
      O buraco da Rua das Flores passa a ser patrimônio histórico do município. Decreto: O buraco existe desde
      1987 e já tem nome, torcida e bloco de carnaval. Tapá-lo-ão somente depois da festa do seu aniversário.
  [2] B-10
      O contrato do coral municipal inclui aplausos, desde que medidos por fiscal. Contrato: O fiscal do
      contrato mediu 82 decibéis de aplausos e 3 de tosse. O pagamento aos cantores far-se-á em até 30 dias,
      em dó maior.
  [3] B-05
      O guarda-chuva esquecido na prefeitura por mais de 90 dias pertence ao setor de guarda-chuvas. Voto: O
      setor tem 214 guarda-chuvas, 3 galochas e nenhum funcionário. Pede-se aos donos que os busquem em dia de
      sol, quando a fila é menor.
```

The answer is in the first passage, and the other two are only the next closest. Asked for the name of the appointed capybara,
which no act gives, the model answers *capivara*, in the same tone.

## Results

On a laptop with a 13th-generation Intel i7, four threads, that was also doing other things. The times are only an order of size.

### Words, vectors and both

The collection, the index, BM25, the queries, the judgements and the measures are those of the [retrieval
models](../../../information-retrieval/retrieval-models/README.md), and the row of BM25 is equal to the one there. The vector of a
statement comes from the mean of the [word vectors](../word-embeddings/README.md) trained on Wikipedia, from the same mean with
each word weighted by its idf, or from the sentence model:

```text
$ ./run self-study/nlp/dense-retrieval run compare
16,045 passages, 150 queries

                            P@10   R@10  MRR@10  nDCG@10    MAP  bpref  judged@10
-------------------------  -----  -----  ------  -------  -----  -----  ---------
BM25                       0.445  0.378   0.827    0.543  0.408  0.891      0.446
mean of word vectors       0.123  0.105   0.340    0.157  0.091  0.502      0.126
mean of word vectors, idf  0.144  0.125   0.384    0.185  0.114  0.546      0.145
sentence model             0.364  0.308   0.756    0.461  0.327  0.821      0.365
both, by the places        0.466  0.393   0.851    0.569  0.442  0.905      0.469
both, by the scores        0.493  0.417   0.871    0.595  0.466  0.911      0.495

Differences in nDCG@10, query by query

  sentence model - BM25: -0.083, better in 57, worse in 88, p = 0.0001
  mean of word vectors, idf - BM25: -0.359, better in 9, worse in 136, p = 0.0001
  both, by the places - BM25: +0.026, better in 94, worse in 52, p = 0.0934
  both, by the scores - BM25: +0.052, better in 104, worse in 35, p = 0.0001
  both, by the scores - both, by the places: +0.026, better in 80, worse in 55, p = 0.0022
```

- **The mean of the word vectors is far behind.** A statement has some forty words, and their mean is close to the mean of any
  other text of the court. Weighting by the idf helps and is not enough.
- **The sentence model is close to BM25 and below it:** better in 57 queries and worse in 88. Part of the difference may be
  silence: 36% of its first ten passages were judged by somebody, against 45% of those of BM25, and the others count as
  irrelevant. On the judged ones alone, bpref says 0.821 against 0.891.
- **Together they beat both.** The scores scaled and added, half and half, gain 0.052 over BM25 and win in 104 queries of 139
  where the two differ. Adding the places gains half as much, which may still be chance (p = 0.09). The half was not chosen on
  these queries; the best weight of one half of the queries, measured on the other half, gives 0.594 (`compare` also prints the
  table of the weights and one by the kind of query, which are not copied here).
- **The short queries of the search log are the hardest for all.** There BM25 has 0.351, the sentence model 0.272 and both
  together 0.421. On the expressions made for the collection the three have 0.652, 0.538 and 0.692, and on its questions 0.627,
  0.572 and 0.674.

### When meaning wins, and when it does not

`run cases` lists the queries where the two differ the most. The documents name real people, so it shows only numbers about them.

| Query | BM25 | vectors | What happens |
|---|---:|---:|---|
| *independência das instâncias* | 0.39 | 0.83 | The two words are everywhere in a court, where *instância* has several senses. The model takes the expression as one idea, that administrative, civil and criminal liability are judged apart. |
| *pesquisa de mercado orçamento fornecedores* | 0.48 | 0.93 | A list of words about estimating prices. The statements say it in many ways, and the model gathers them. |
| *planilha de custos e formação de preços* | 0.32 | 0.65 | Both lists are about those spreadsheets. Of the first five passages of BM25 nobody judged three, and of the five of the model one, so part of this gain is the silence of the judgements. |
| *licitações e contratos* | 0.00 | 0.38 | Words so common in the collection that BM25 cannot choose among hundreds. |
| *parcelas de maior relevância e valor significativo* | 0.85 | 0.00 | A fixed expression of the law. BM25 finds the statements that have it, and the model finds others about values and instalments. None of its ten was judged. |
| *despesa sem cobertura contratual* | 0.87 | 0.15 | The same, with another expression. |

So: vectors when the person does not know the words of the collection, or asks with a whole sentence, or uses only common words;
words when the query is a name, a number, or a formula that means one thing. In the village the two extremes are easy to see:
*alicate enferrujado* has no word in common with the workshop that mends drills and saws, and *processo 1987* is a number that no
vector knows. A collection that has both kinds of query wants both searches.

### Exact and approximate

The exact search is a product of matrices, checked against the definition with loops and against scikit-learn. The approximate one
groups the vectors with k-means, made in 6 seconds, and looks only into the groups closest to the query:

```text
$ ./run self-study/nlp/dense-retrieval run approximate
128 groups of 16,045 passages, made in 6 s; 150 queries

search     passages compared  of the 10 closest  ms per query
---------  -----------------  -----------------  ------------
exact                 100.0%             100.0%          0.65
1 group                 0.8%              43.7%          0.02
2 groups                1.7%              58.4%          0.03
4 groups                3.4%              70.1%          0.04
8 groups                7.1%              83.5%          0.06
16 groups              14.1%              93.3%          0.10
32 groups              27.8%              97.3%          0.20
64 groups              53.9%              99.6%          0.39
```

With 16 groups of 128 it finds 93% of the ten closest passages six times faster. For this collection that is not worth the
trouble: the exact search takes less than a millisecond, and reading the query with the model takes five.

### What each search costs

```text
$ ./run self-study/nlp/dense-retrieval run costs
                           index, MB  reading the query, ms  searching, ms
-------------------------  ---------  ---------------------  -------------
BM25                             0.9                   0.04           0.76
mean of word vectors             6.4                   0.01           0.11
mean of word vectors, idf        6.4                   0.01           0.11
sentence model                  24.6                   4.53           0.74
```

The index of BM25 is the compressed lists of the terms, without the texts and the vocabulary, and each vector is kept as numbers
of 32 bits. The expensive part of the dense search is not in the table: passing the 16,045 statements through the model, once,
took 15 minutes, and the model itself is 390 MB.

### Questions with and without the search

The questions are in [samples](samples/): about the gazette, 20 with a known answer and 2 that no act answers; about JurisTCU, 13
and 2. An answer is right when it has one of the accepted forms. The model reads the three first passages and takes the likeliest
token at each step, so it always says the same:

```text
$ ./run self-study/nlp/dense-retrieval run questions
20 questions, and 2 without answer  passage found  right  gave up  s each  refused
----------------------------------  -------------  -----  -------  ------  -------
no passages                                     0      2        8     0.8   0 of 2
BM25                                           20     18        0     1.7   1 of 2
sentence model                                 20     18        0     1.8   1 of 2
BM25 and vectors                               20     18        0     1.7   1 of 2

$ ./run self-study/nlp/dense-retrieval run questions --collection juristcu
13 questions, and 2 without answer  passage found  right  gave up  s each  refused
----------------------------------  -------------  -----  -------  ------  -------
no passages                                     0      0        5     0.5   0 of 2
BM25                                            9      7        3     0.8   0 of 2
sentence model                                 12     10        2     1.0   1 of 2
BM25 and vectors                               13      9        2     0.9   1 of 2
```

- **Without passages the model invents or gives up.** Of its two right answers about the gazette, one repeats the office that the
  question nearly says, and the other is a lucky parrot. About the court it knows none of the 13.
- **With them it reads well, mostly.** The gazette has only 14 acts, so every search finds the right one among three, and 18 of 20
  answers are right. The two wrong ones are not the fault of the search: from the passage that has the answer it does not
  understand that the pigeons pay *uma pena*, nor that the inspector of the birds wears a hat.
- **On the court the search decides.** BM25 finds the passage in 9 of 13 questions, the sentence model in 12 and both in all 13.
  The questions were written on purpose with other words than the decisions, and there the vectors help most.
- **More found is not more right.** With both searches every question has its passage, and 9 answers are right, one fewer than
  with the sentence model alone: the right passage comes with other neighbours, and for one question the model then copies a
  phrase of it instead of the number of days.
- **It refuses badly.** Of the two questions without answer of each collection it refuses one or none, although the instructions
  ask for it. Asked how many ducks may take part in an electronic auction, it says five.

The model is small. A larger one would read better, and the search in front of it would be the same.

### Beside the published libraries

The tokenizers and the language model are written here, and [reference/run_transformers.py](reference/run_transformers.py) ran the
libraries of reference once on the same files. Their results are saved in
[reference/transformers.json](reference/transformers.json):

```text
$ ./run self-study/nlp/dense-retrieval run check
equal      sentence tokens, tokenizers 0.23.3: 2,004 texts, 53,349 tokens
equal      language tokens, tokenizers 0.23.3: 2,004 texts, 54,387 tokens
equal      language model, transformers 5.26.0: 305 tokens read, scores up to 0.0001 apart, '82'
equal      language model, transformers 5.26.0: 244 tokens read, scores up to 0.0000 apart, 'A comissão de licitação'
equal      language model, transformers 5.26.0: 54 tokens read, scores up to 0.0000 apart, 'Lisboa'
```

`check` goes through 2,000 texts with accents, emoji and symbols and four sentences. When the libraries ran, the 16,045 statements
were there too, and the tokens of both models were equal in all 18,045 texts. The language model writes the same answers as
transformers 5.26.0.

## Concepts

- **Vectors of passages.** The mean of the word vectors, or a transformer trained so that a question is close to the passage that
  answers it: $\ell = -\ln\big(\exp(q \cdot p^{+}/\tau) / \sum_i \exp(q \cdot p_i/\tau)\big)$.
- **Exact and approximate search.** The cosine with every passage, or with those of the closest groups only, and the recall that
  this costs.
- **Joining two orders.** By the places, $\sum 1/(60 + \text{place})$, or by the scores, scaled and weighted.
- **Answers from passages.** The passages go before the question in the text of the model, and come back with the answer.
- **What to count.** The passage was found; the answer is right; the model gave up; the model refused what has no answer.
- **A model of today.** Rotary positions, RMSNorm, SwiGLU and heads that share keys and values, on the attention of the small
  transformer.

The full explanation, with every formula worked out on small numbers, is in [Dense retrieval and answers from
passages](../../notes/dense-retrieval.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 75 tests of
`tests/` with unittest, each named after what it shows. Those that need a model or the collection are skipped when the files are
not in `data/`; the rest use invented texts, word vectors learned on the spot and a tiny language model with random weights:

- `test_search.py`: the exact search against loops and scikit-learn, the groups, the recall, and the two ways of joining;
- `test_vectors.py`: the means of word vectors by hand, the vectors kept in a file and made again when the texts change, and the
  sentence model, which puts a question next to its answer;
- `test_tokens.py`: both tokenizers against the saved results of the library, with accents, emoji and special tokens;
- `test_qwen.py`: the rotation, the norm and the heads that share keys, the cache against the whole text, and the published
  weights against the saved scores;
- `test_answers.py`: the conversation that the model receives, the closest sentence, what counts as a right answer, and from end
  to end a question whose passage is known, which is among those used;
- `test_experiment.py`: BM25 here against the one of its own work, the weight chosen on one half of the queries and measured on
  the other;
- `test_note.py`: every number of the worked examples of the concept note;
- `test_cli.py`: the interface from end to end, the prompt, the messages and the demo.

```sh
./run self-study/nlp/dense-retrieval test
```

## Limitations

- **An answer may be wrong and look right.** The model has half a billion parameters, reads three passages and does not always say
  that it does not know. The passages shown are those that it received, and not a proof. It is no legal advice: JurisTCU is a
  research collection, and decisions change.
- The sentence model was not trained for this court nor on this collection. One model was tried, and others may do better.
- The judgements of JurisTCU cover 15 documents per query, chosen among the results of the searches of its authors, so a new
  search is measured with many unknowns. Nearly equal statements exist, one judged and the other not.
- The questions are few, 33 with answers and 4 without, and were written by the author of the searches, who knew the passages. The
  numbers show what happens, and not how often it would happen to somebody else. One question about the court got more accepted
  passages after a first run, in which the model was right from a statement that was not in the list.
- An answer is right when it contains an accepted form, so a long answer with the right number in a wrong sentence passes.
- The word vectors are those of Wikipedia, and the words of a court that Wikipedia lacks have none.
- Only the approximate search in groups was written. There is no quantisation and no graph, and the collection is too small to
  need either.
- The vectors of the passages are kept whole in memory, and a new passage means making the file again.

## Beyond the assignment

- **The decoder of a published model on the attention of this area**, equal to the one of the library: [qwen.py](dense/qwen.py),
  `run check`.
- **Two ways of joining the searches**, with the weight chosen on one half and measured on the other: `run compare`.
- **A table of costs**: size, time of the query and time of the search: `run costs`.
- **Questions without an answer in the collection**, to see whether the model refuses: `run questions`.
- **An answer without a language model**, the sentence closest to the question: `--reader sentence`.
- **A scripted demo** of six scenes, each checked, without any file: `demo`.

## References

- KARPUKHIN, V. et al. Dense Passage Retrieval for Open-Domain Question Answering. EMNLP, 6769–6781, 2020.
- CORMACK, G. V.; CLARKE, C. L. A.; BUETTCHER, S. Reciprocal rank fusion outperforms Condorcet and individual rank learning
  methods. SIGIR, 758–759, 2009.
- JÉGOU, H.; DOUZE, M.; SCHMID, C. Product Quantization for Nearest Neighbor Search. IEEE Transactions on Pattern Analysis and
  Machine Intelligence, 33(1), 117–128, 2011.
- LEWIS, P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. arXiv, 2020.
- SU, J. et al. RoFormer: Enhanced transformer with Rotary Position Embedding. Neurocomputing, 568, 127063, 2024.
- QWEN TEAM. Qwen2.5 Technical Report. arXiv, 2024.
- FERNANDES, L. C. et al. JurisTCU, in the [references of information
  retrieval](../../../docs/references/information-retrieval.md).
- transformers 5.26.0 and tokenizers 0.23.3.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
