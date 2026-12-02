**English** · [Português](ranking-and-measuring.pt-BR.md)

# Retrieval models and how to measure them

An index says where the words are. A retrieval model decides, from that, which documents answer a query and in
which order. No model is right by construction: each one is a guess about what people mean, and the only way
to know whether a guess is good is to ask people, write down what they say and measure. This note covers three
models and the measures that compare them.

**Before reading:** [Text analysis and the inverted index](inverted-index.md), logarithms, the dot product and
the length of a vector.
**In this repository:** the [retrieval models](../retrieval-models/README.md), which run on the
[inverted index for Portuguese](../inverted-index/README.md). A test checks every worked example below.

The examples use four documents of a few words, with no stopwords and no stemmer:

| Document | Text | Length |
|---|---|---:|
| A | pastel pastel feira | 3 |
| B | pastel lago | 2 |
| C | lago capivara capivara capivara | 4 |
| D | feira chuva chuva | 3 |

There are $N = 4$ documents with an average length of 3. "pastel", "feira" and "lago" are in two documents
each, "capivara" and "chuva" in one.

## The Boolean model

A query is an expression with AND, OR and NOT, and a document either satisfies it or does not. There is no
order: every answer is as good as any other.

### How it works

A word gives its sorted list of documents, and each operator goes once over two sorted lists, advancing the
pointer that is behind:

```text
intersect(a, b):
    while both lists have something left
        if their first numbers are equal, keep it and advance both
        otherwise advance the list with the smaller number
```

NOT alone would give almost the whole collection. Inside an AND it does not need to: `a AND NOT b` is the list
of `a` without the numbers of `b`.

### Worked example

| Expression | Steps | Answer |
|---|---|---|
| `pastel AND feira` | {A, B} ∩ {A, D} | A |
| `pastel OR feira` | {A, B} ∪ {A, D} | A, B, D |
| `pastel AND NOT feira` | {A, B} − {A, D} | B |
| `NOT pastel AND NOT feira` | everything − {A, B} − {A, D} | C |

### Cost

Each operator takes time proportional to the sum of the lengths of its two lists. In a chain of ANDs the
shortest lists go first, because each result is at most as long as the shortest list so far.

### Where it fails

The expression has to be right. One word too many and nothing is found; one too few and thousands of documents
come back with no hint about where to start. On the questions written as whole sentences in JurisTCU, an AND of
all the words answers with nothing for most of them.

### In the code

`Parser`, `intersect()`, `union()`, `difference()` and `evaluate()` in
[`boolean.py`](../retrieval-models/retrieval/boolean.py).

## TF-IDF and the vector space

Ranking needs a number per document. Two ideas give one:

- a word that occurs more in a document says more about it: the **term frequency** $\mathrm{tf}_{t,d}$, with
  a logarithm, because the tenth occurrence says less than the first;
- a word that is in few documents says more about the ones that have it: the **inverse document frequency**,
  $\mathrm{idf}_t = \ln(N / \mathrm{df}_t)$, which is zero for a word of every document.

Their product is the weight of the term in the document:

$$
w_{t,d} = (1 + \ln \mathrm{tf}_{t,d}) \cdot \ln \frac{N}{\mathrm{df}_t}
$$

and $w_{t,d} = 0$ when the term is not there. The weights of a document form a vector with one coordinate per
term of the vocabulary, and so do the weights of the query. The score is the **cosine** of the angle between
both vectors:

```math
\mathrm{score}(q, d) = \frac{\sum_t w_{t,q} \, w_{t,d}}{\sqrt{\sum_t w_{t,q}^2} \; \sqrt{\sum_t w_{t,d}^2}}
```

Dividing by the lengths of the vectors is what keeps a long document from winning just by having more words.

### Worked example

The query is "pastel feira". Both words are in two documents of four, so their idf is $\ln 2 = 0.693$, and both
weigh 0.693 in the query, whose vector has length $0.693\sqrt{2} = 0.980$.

| Document | Weights | Length of the vector | Cosine |
|---|---|---:|---:|
| A | pastel $(1 + \ln 2) \cdot 0.693 = 1.174$, feira 0.693 | 1.363 | **0.968** |
| B | pastel 0.693, lago 0.693 | 0.980 | **0.500** |
| D | feira 0.693, chuva $(1 + \ln 2) \cdot \ln 4 = 2.347$ | 2.447 | **0.200** |

C has neither word and gets no score at all. B and D have one word of the query each, but "chuva" makes the
vector of D point elsewhere.

### Cost

A query adds up its terms one posting list after the other, so it takes time proportional to the sum of their
lengths. The lengths of the vectors of the documents do not depend on the query, and are computed once, with
one pass over the index.

### In the code

`Statistics` and `TfIdf` in [`models.py`](../retrieval-models/retrieval/models.py).

## BM25

BM25 comes from a probabilistic view of relevance. It keeps both ideas and makes them adjustable:

```math
\mathrm{score}(q, d) = \sum_{t \in q} \ln\left(1 + \frac{N - \mathrm{df}_t + 0.5}{\mathrm{df}_t + 0.5}\right)
\cdot \frac{\mathrm{tf}_{t,d} \, (k_1 + 1)}{\mathrm{tf}_{t,d} + k_1 \left(1 - b + b \, \frac{|d|}{\overline{|d|}}\right)}
```

where $|d|$ is the number of indexed tokens of the document and $\overline{|d|}$ its average.

- The second factor starts at 0 and never reaches $k_1 + 1$: however many times a word occurs, it is worth a
  bounded amount. $k_1$ says how slowly the bound is approached. With $k_1 = 0$ only presence counts.
- $b$ says how much the length matters. With $b = 1$ a document twice as long needs twice the occurrences; with
  $b = 0$ the length is ignored.

### Worked example

The same query, with the usual $k_1 = 1.2$ and $b = 0.75$. The idf of both words is
$\ln(1 + 2.5 / 2.5) = \ln 2 = 0.693$.

| Document | $`k_1(1 - b + b\,\lvert d\rvert / 3)`$ | pastel | feira | Score |
|---|---:|---:|---:|---:|
| A | 1.2 | $0.693 \cdot 4.4 / 3.2 = 0.953$ | $0.693 \cdot 2.2 / 2.2 = 0.693$ | **1.646** |
| B | 0.9 | $0.693 \cdot 2.2 / 1.9 = 0.803$ | 0 | **0.803** |
| D | 1.2 | 0 | $0.693 \cdot 2.2 / 2.2 = 0.693$ | **0.693** |

The order is the one of TF-IDF, but D is not punished for "chuva": BM25 looks at how long a document is, not at
what else it talks about. The second "pastel" of A is worth 0.260, against 0.693 for the first.

### In the code

`Bm25` in [`models.py`](../retrieval-models/retrieval/models.py). In the search prompt, `:why 1` prints the part
of each word.

## Measuring a set

Somebody reads documents and says which ones answer each query. With that list of relevant documents, two
numbers describe an answer:

$$
\text{precision} = \frac{\text{relevant documents retrieved}}{\text{documents retrieved}}
\qquad
\text{recall} = \frac{\text{relevant documents retrieved}}{\text{relevant documents}}
$$

They pull in opposite directions. Returning everything has recall 1 and a precision near 0; returning one good
document has precision 1 and little recall.

## Measuring an order

People read from the top, so the place of each relevant document matters.

### Worked example

A query has five judged documents, with degrees from 0 (irrelevant) to 3 (highly relevant). A system answers
with five documents, one of which nobody judged, and misses one of the best:

| Place | Document | Degree | Relevant so far | Precision here |
|---:|---|---|---:|---:|
| 1 | d1 | 3 | 1 | 1/1 |
| 2 | d2 | 0 | 1 | 1/2 |
| 3 | d3 | 2 | 2 | 2/3 |
| 4 | d4 | not judged | 2 | 2/4 |
| 5 | d5 | 1 | 3 | 3/5 |
| — | d9 | 3 | | |

Every degree above 0 counts as relevant, so there are four relevant documents. d4 counts as irrelevant.

- **Precision at 5** is $3/5 = 0.6$, and the **recall** is $3/4 = 0.75$.
- **Average precision** takes the precision at the place of each relevant document, with 0 for the ones that
  were missed, and divides by how many there are:

$$
\mathrm{AP} = \frac{1 + 2/3 + 3/5 + 0}{4} = 0.567
$$

  Its mean over the queries is **MAP**. It falls when a relevant document moves down, and more when that
  happens near the top.
- **nDCG** also uses the degrees. The discounted cumulative gain divides each degree by the logarithm of its
  place, and the result is divided by the one of the best possible order, 3, 3, 2, 1, 0:

$$
\mathrm{DCG@5} = \frac{3}{\log_2 2} + \frac{0}{\log_2 3} + \frac{2}{\log_2 4} + \frac{0}{\log_2 5} + \frac{1}{\log_2 6} = 4.387
$$

$$
\mathrm{nDCG@5} = \frac{4.387}{3 + 3/\log_2 3 + 2/\log_2 4 + 1/\log_2 5} = \frac{4.387}{6.323} = 0.694
$$

- The **precision-recall curve** joins both measures. At each level of recall it has the best precision at that
  recall or a higher one: here 1 up to recall 0.25, then 0.667 up to 0.5, 0.6 up to 0.75, and 0 after it.

There are other versions of nDCG, with $2^{\text{degree}} - 1$ instead of the degree. Numbers of different
versions cannot be compared.

### In the code

[`metrics.py`](../retrieval-models/retrieval/metrics.py), with the same example in its tests, compared with
scikit-learn on random rankings.

## What nobody judged

Nobody reads 16,045 documents for each of 150 queries. JurisTCU has 15 judged documents per query: the ten that
a neural reranker put first among the candidates of BM25 and of a semantic model, and five drawn from the first
thousand of BM25. The other 16,030 are unknown, and the measures above call them irrelevant.

That makes the numbers low and uneven. In the first ten documents of BM25, 4.5 were judged on average, and almost
all of those are relevant. Whether the other 5.5 are good, nobody knows. Three things help to read such numbers:

1. **Report how much was judged.** A system with 45% of its first ten documents judged and one with 36% are
   being compared partly on how much they agree with the systems that chose the documents.
2. **Ignore what was not judged.** *bpref* only asks how often a document judged irrelevant comes before a
   relevant one. With $R$ relevant and $I$ irrelevant documents judged,

```math
\mathrm{bpref} = \frac{1}{R} \sum_{r} \left( 1 - \frac{\min(\text{irrelevant before } r,\; \min(R, I))}{\min(R, I)} \right)
```

   over the relevant documents $r$ that were retrieved.
3. **Compare only on the same collection, with the same judgements**, and never across collections.

On JurisTCU, BM25 has an nDCG@10 of 0.543 and TF-IDF one of 0.449, but their bpref is 0.891 and 0.885. They order
the judged documents equally well. What separates them is how many judged documents they bring to the top.

## Is the difference real?

Another set of queries would give other numbers. A **randomisation test** asks how easily chance alone would give
a difference as large as the one found. If both systems were equal, swapping their values on any query would
change nothing that matters. So: swap at random, many times, and count how often the difference of the means is
at least as large as the real one. That share is the p-value.

### Worked example

Two systems are measured on three queries, and the first is better by 1 on all of them. There are $2^3 = 8$ ways of
swapping, and the difference is as extreme in two of them: no swap and all swaps. The p-value is $2/8 = 0.25$. Three
queries are not enough to say anything, however clear they look.

## Choosing the parameters

The best $k_1$ and $b$ of a grid were chosen on the queries that measure them, so their value is optimistic. An
honest number comes from choosing on half of the queries and measuring on the other half, and then the other way
around. On the statements of JurisTCU the best pair of the grid has 0.569, the usual values 0.543, and the pairs
chosen on one half give 0.558 on the other. With the excerpts too, the same procedure gives 0.419, which is below
the 0.433 of the usual values: there, choosing on 75 queries did harm.

## Common mistakes

- Comparing the scores of two queries or two models. Scores only order the documents of one query.
- Computing recall for a query without relevant documents: it divides by zero, and the query has to be set aside.
- Taking unjudged for irrelevant without saying so.
- Tuning on the queries that are then reported.
- Averaging a metric over all the queries and forgetting that a system can win the mean and lose most queries.

## Check yourself

1. Why does C get no score for "pastel feira" in TF-IDF, and what does that say about words with the same meaning?
2. What is the score of A in BM25 with $k_1 = 0$? Does the answer depend on $b$?
3. In the ranking of the example, swap d2 and d3. Which of precision at 5, AP and nDCG@5 change?
4. A system returns the same ten documents for every query. Which of its measures can be high, and when?
5. Run `python -m retrieval search` and compare `:why 1` with bm25 and with tf-idf on the same query.

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New
  York: Cambridge University Press, 2008. Chapter 1 for Boolean queries, 6 for TF-IDF and the vector space, 8 for
  evaluation and 11 for the probabilistic models.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 and 809–840, 2000.
  Where BM25 comes from.
- SPARCK JONES, Karen. A statistical interpretation of term specificity and its application in retrieval. Journal
  of Documentation, 28(1), 11–21, 1972. The inverse document frequency.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM, 18(11),
  613–620, 1975. The vector space model.
- JÄRVELIN, Kalervo; KEKÄLÄINEN, Jaana. Cumulated gain-based evaluation of IR techniques. ACM Transactions on
  Information Systems, 20(4), 422–446, 2002. DCG and nDCG.
- BUCKLEY, Chris; VOORHEES, Ellen M. Retrieval evaluation with incomplete information. In: SIGIR '04, 25–32. ACM,
  2004. bpref.
- SMUCKER, Mark D.; ALLAN, James; CARTERETTE, Ben. A comparison of statistical significance tests for information
  retrieval evaluation. In: CIKM '07, 623–632. ACM, 2007. The randomisation test.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
