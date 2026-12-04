**English** · [Português](short-texts.pt-BR.md)

# Searching short texts

A headline has about seven words that matter, and it says each of them once. The models that rank long documents
still run on it, but part of what they measure is no longer there. This note shows what is left of BM25 when every
word occurs once, how to read a precision at k when a query has only a few good answers, how to search for a word that
is still being typed, and how to tell that two headlines give the same news.

**Before reading:** [Retrieval models and how to measure them](ranking-and-measuring.md), for BM25 and precision at k,
and [Text analysis and the inverted index](inverted-index.md), for terms and posting lists.
**In this repository:** the [search over news headlines](../headline-search/README.md), on the
[inverted index](../inverted-index/README.md) and the [retrieval models](../retrieval-models/README.md) of this area. A
test checks every worked example below.

The examples use four headlines, with no stopwords and no stemmer:

| Headline | Text | Length |
|---|---|---:|
| A | pato bravo | 2 |
| B | pato atravessa avenida movimentada | 4 |
| C | lago recebe patos | 3 |
| D | chuva enche lago | 3 |

There are $N = 4$ headlines with an average length of 3.

## When every word occurs once

BM25 multiplies the weight of a word, its idf, by a factor that depends on how many times the word occurs in the
document and on how long the document is. With one occurrence the factor is

```math
f(|d|) = \frac{k_1 + 1}{1 + k_1 \left(1 - b + b \, \frac{|d|}{\overline{|d|}}\right)}
```

Two things follow.

- With $b = 0$ the factor is 1 for every $k_1$. The score of a headline is the sum of the idf of the words it has, and
  nothing else.
- With $b > 0$ the factor is above 1 for a headline shorter than the average and below 1 for a longer one. $k_1$ was made
  to say how fast repetitions stop counting. Here there are no repetitions, and all it does is say how much the length
  counts: from nothing, with $k_1 = 0$, to a factor that approaches
  $`1 / (1 - b + b\,\lvert d\rvert / \overline{\lvert d\rvert})`$ as it grows.

TF-IDF loses the same part: $1 + \ln 1 = 1$, so a weight is only the idf of the word.

### Worked example

The query is "pato", which is in A and in B, so its idf is $\ln(1 + 2.5 / 2.5) = 0.693$. With $k_1 = 1.2$:

| Headline | Length | Factor, $b = 0.75$ | Score, $b = 0.75$ | Score, $b = 0$ |
|---|---:|---:|---:|---:|
| A | 2 | $2.2 / 1.9 = 1.158$ | **0.803** | **0.693** |
| B | 4 | $2.2 / 2.5 = 0.880$ | **0.610** | **0.693** |

With the length, A wins because it says less. Without it, A and B are tied, and the program has to put one of them
first for a reason that has nothing to do with the query.

### Is a short headline better?

The discount for length was made for long documents, for two reasons: a long document repeats words only because it is
long, and it may be about many things. The first reason is gone when nothing is repeated. The second is weak: a headline
with nine words is about one piece of news, as one with five is, and tells more of it.

So less discount could be expected to be better, and the measure of the [headline
search](../headline-search/README.md#what-is-left-of-bm25) agrees, with care. On its 18 queries, nDCG@10 is 0.859 with
$b = 0$ and 0.828 with $b = 0.75$. But with $b = 0$, 91% of the first ten results are tied with another one, and the
collection is in the order of the days. Putting the ties in the reverse order gives 0.847, and at random 0.857 on
average. A difference between two settings has to be larger than what the ties alone can do, and the order of the ties
has to be said.

### In the code

`weight()` and `ties()` in [`measure.py`](../headline-search/headline_search/measure.py); the command `parameters`
prints the tables.

## A handful of good answers

Precision at $k$ is the part of the first $k$ places with a relevant document. When a query has $R$ relevant documents
and $R < k$, some places are wrong whatever the order is, and the highest possible value is

$$
\frac{\min(R, k)}{k}
$$

### Worked example

A query has two relevant headlines, and the ranking has them in the places 1 and 3:

| $k$ | Relevant in the first $k$ | P@k | Highest possible | Found, of what fits |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1.000 | 1.000 | 1.000 |
| 3 | 2 | 0.667 | 0.667 | 1.000 |
| 5 | 2 | 0.400 | 0.400 | 1.000 |
| 10 | 2 | 0.200 | 0.200 | 1.000 |

P@10 is 0.2, and no system can do better. A mean of P@10 over queries with few relevant documents says more about the
queries than about the system. Three ways out:

1. choose a small $k$, near the number of relevant documents;
2. print the highest possible value next to each precision;
3. divide one by the other, which gives the last column: the relevant documents found, over the most that fit in $k$
   places. Its mean over the queries counts each query the same.

The measures that look at the whole ranking, AP and nDCG, divide by the best order of each query and do not have this
problem.

### In the code

`Precision` and `measure()` in [`measure.py`](../headline-search/headline_search/measure.py).

## A word that is not finished

A search that answers after each key has a last word that may still grow. "pat" is not a word of the collection. It
stands for every word that starts with it.

### How it works

1. Keep all the words of the collection in alphabetical order, without accents.
2. Find the place of the typed letters with a binary search. The words that start with them are the ones from there on,
   side by side.
3. Take the terms of those words as **one** term: its document frequency is the number of documents with at least one of
   them, and its frequency in a document is the sum of theirs.

### Worked example

"pat" stands for "pato", in A and B, and "patos", in C. Added up as two words of a query, they would give

| Word | Headlines | idf |
|---|---:|---:|
| pato | 2 | $\ln(1 + 2.5 / 2.5) = 0.693$ |
| patos | 1 | $\ln(1 + 3.5 / 1.5) = 1.204$ |
| "pat..." as one term | 3 | $\ln(1 + 1.5 / 3.5) = 0.357$ |

and C would win for having the rarer form, which nobody asked for. As one term, the three headlines have the same idf,
and the letters typed next decide. A rare completion is not better than a common one.

### Cost

The binary search takes $O(\log V)$ comparisons in a vocabulary of $V$ words, and the rest is reading the posting lists
of the completions. The first letters are the expensive ones, because they complete to the most words. That is why the
search starts at the second letter.

### In the code

`Engine.starting_with()`, `Engine.groups()` and `Engine.group_scores()` in
[`engine.py`](../headline-search/headline_search/engine.py).

## The same news twice

Two sites tell the same story, and a list of results repeats it. The **Jaccard index** of two sets of terms is

$$
J(A, B) = \frac{|A \cap B|}{|A \cup B|}
$$

1 when both have the same terms, in any order, and 0 when they have none in common. Two headlines with an index over a
threshold are taken as the same news.

Long documents are compared by runs of several words in a row, the *shingles*, because two long documents share many
single words by chance. In a headline a run of four words is more than half of it, and changing one word breaks all of
them, so the sets here have single terms.

### Worked example

| Pair | In common | In all | Index |
|---|---:|---:|---:|
| {greve, pasteleiros, começa, vila} and {greve, pasteleiros, começa, óleo} | 3 | 5 | 0.6 |
| {greve, pasteleiros, começa} and {greve, pasteleiros, acaba} | 2 | 4 | 0.5 |

The second pair is the beginning and the end of a strike. One word changes, it is the word that matters, and the index
cannot know that. With a threshold of 0.5 both go together, and with 0.6 the threshold is already losing pairs that
say the same with other words. There is no threshold that separates them, because the index counts words and not what
they say.

### From pairs to groups

Being similar does not pass along: if X is like Y and Y is like Z, X and Z may have little in common. Joining everything
that a chain connects ends with long groups of different news. In a list of results there is a simple way out: go down
the list, and put each result under the first one above it that is similar, comparing only with the ones that were not
put under another.

### Cost

Comparing all pairs of $n$ documents takes $n(n-1)/2$ comparisons. The index saves most of them: each posting list names
the pairs that share its term, and adding 1 for each gives the size of every intersection that is not empty. For large
collections of long documents there are sketches of fixed size, such as min-wise hashing, that estimate the index
without reading the sets.

### In the code

`jaccard()`, `pairs()` and `fold()` in [`similar.py`](../headline-search/headline_search/similar.py).

## Common mistakes

- Tuning $k_1$ on texts without repetition and explaining the result with repetitions. It only changes what the length
  does.
- Reading a low P@10 as a bad system when the queries have three relevant documents.
- Forgetting the ties. With short texts and few words in the query most scores are equal, and the order of the file
  decides what people see.
- Giving each completion of an unfinished word its own idf, so that typing errors and rare forms win.
- Taking two texts with almost the same words as the same news. "Sobe" and "cai" are one word apart.

## Check yourself

1. Why are the scores of A and B equal with $b = 0$, and which of them comes first in the program?
2. What is the factor of B with $k_1 = 0$? And with a very large $k_1$ and $b = 0.75$?
3. A query has 7 relevant documents and a system finds all of them in the first 10 places. What is its P@10, and what
   part of what was possible did it find?
4. Which headlines does "pat" find, and which does "pato" followed by a space? What would a stemmer change?
5. Run `python -m headline_search similar --sample --threshold 0.4`. Which of the new pairs are the same news?

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008. Chapter 8 for precision at k and 11 for the probabilistic models.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 and 809–840, 2000.
  Where $k_1$ and $b$ come from.
- BRODER, A. Z. On the resemblance and containment of documents. In: Proceedings. Compression and Complexity of
  SEQUENCES 1997, 21–29. IEEE Computer Society. Shingles, the index of two sets of them, and its estimate.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
