**English** · [Português](dense-retrieval.pt-BR.md)

# Dense retrieval and answers from passages

A search by words finds the passages that share words with the query. A dense search gives each passage a vector, and finds those
whose vectors point the same way, even without a word in common. With either, a language model can answer a question from what was
found, instead of from what it remembers. This note explains the three pieces, how to join the two searches, how to search fast,
and how to measure the whole thing without fooling oneself.

**Before reading:** [Retrieval models and how to measure them](../../information-retrieval/notes/ranking-and-measuring.md), for
BM25, nDCG and the judgements; [Word embeddings](word-embeddings.md); [Attention and transformers](attention-and-transformers.md),
for the language model.
**In this repository:** [dense retrieval and answers](../nlp/dense-retrieval/README.md), whose tests check every number worked out
in this note.

## What the words miss

On the notice board of Vila Marreca hangs this notice:

```text
A oficina da Rua do Dedo Torto conserta furadeira e serrote toda terça.
```

Somebody with rusty pliers asks for *alicate enferrujado*. There is no word in common, and BM25 gives the workshop zero: it could
as well not exist. Stemming and lists of synonyms help with the cases that somebody thought of. This is the **vocabulary
mismatch**, and the gap gets wider when the questions and the passages are written by different people, such as a citizen and a
court.

## A vector for each passage

The idea is to place the passages in a space where being close means being about the same thing. The query goes to the same space,
and the answer is its neighbourhood. Closeness is the **cosine**. If all vectors are divided by their length beforehand, it is
just the dot product.

For the query $`(0.6,\ 0.8)`$ and three passages, all of length 1:

| Passage | Vector | Cosine | Place |
|---|---|---|---|
| A | $`(1, 0)`$ | 0.60 | 3 |
| B | $`(0, 1)`$ | 0.80 | 2 |
| C | $`(0.8,\ 0.6)`$ | $0.48 + 0.48 = 0.96$ | 1 |

There are two ways of making the vectors here.

### The mean of the word vectors

Take the [vector of each word](word-embeddings.md), and the passage is their mean. It costs nothing and needs no training of its
own. *Alicate*, *furadeira* and *serrote* are neighbours, so the workshop is found.

It has two weaknesses. Every word weighs the same, and the many that say nothing pull all the means towards the same place;
weighting each word by its idf, the weight that rare words have in BM25, helps. And the order is gone: *o gato perdeu o rato* and
*o rato perdeu o gato* have the same vector. A long passage about many things is in the middle of them all.

### A model trained for it

A transformer without the causal mask reads the whole text, and the vector of one of its positions stands for the whole. The model
is trained for that. Its examples are pairs of a question $q$ and the passage $p^{+}$ that answers it; with them go the passages
$`p_1, \ldots, p_n`$ of other questions, $p^{+}$ being one of them, and the loss asks for the right one to have the highest
cosine:

$$
\ell = -\ln \frac{\exp(q \cdot p^{+} / \tau)}{\sum_{i} \exp(q \cdot p_i / \tau)}.
$$

This is the same softmax as that of the next word, with passages instead of words. With the cosines 0.8 for the right one and 0.5
and 0.2 for two others, and $\tau = 0.1$, the right passage has the probability $1/(1 + e^{-3} + e^{-6}) = 0.950$ and the loss is
0.051. Trained on enough pairs, the model learns which differences of wording do not matter.

The query and the passage never meet inside the model. That is what makes it fast: the vectors of the passages are computed once,
and a query costs one pass of the model and one product with each passage. It is also the limit, because one vector has to hold
everything that somebody may ask of a passage. Models that read the two together (rerankers) are better and far slower, so they
only reorder the first few results.

## Finding the neighbours

**Exact.** Multiply the query by all vectors and keep the $k$ best. For $N$ passages of $d$ numbers it is $N d$ multiplications:
16 thousand passages of 384 numbers are 6 million, less than two milliseconds for a processor. An exact search is the right choice
for longer than one would think.

**Approximate.** For many millions, one gives up some neighbours for speed. The **inverted file** groups the passages around $g$
centres with [k-means](clusters-components-and-mixtures.md), compares the query with the centres, and then only with the passages
of the $m$ closest groups. If the groups had the same size, the comparisons would be

$$
g + \frac{m}{g} N.
$$

With $`N = 16\,000`$, $g = 128$ and $m = 8$ they are $`128 + 1\,000 = 1\,128`$, 7% of the exact ones. What is lost are the
neighbours on the other side of a border between groups. The measure is the **recall** of the search against the exact one: of the
ten true neighbours, how many came. Do not mix it up with the recall of the passages that answer the query: an approximate search
may miss neighbours that were irrelevant anyway.

## Joining the two searches

The two make different mistakes. Words are exact: the number of a law, a name, a fixed expression. Vectors are tolerant: another
wording, a related idea. Their scores have no common unit, because BM25 has no upper limit and the cosines of a model stay in a
narrow band. Take four passages:

| Passage | BM25 | place | cosine | place |
|---|---|---|---|---|
| A | 12 | 1 | 0.70 | 2 |
| B | 8 | 2 | 0.50 | 4 |
| C | 2 | 3 | 0.90 | 1 |
| D | 0 | 4 | 0.60 | 3 |

**By the places.** Reciprocal rank fusion gives $1/(60 + \text{place})$ for each list and adds. A gets $1/61 + 1/62 = 0.0325$, C
gets $1/63 + 1/61 = 0.0323$, B gets $1/62 + 1/64 = 0.0318$ and D $1/64 + 1/63 = 0.0315$. The 60 comes from the authors of the
method, and makes the first places count little more than the next ones. Nothing has to be chosen, and whether a passage won by
far or by a hair is lost.

**By the scores.** Scale each list so that its lowest is 0 and its highest 1, and take $w$ of one and $1 - w$ of the other. With
$w = 0.5$:

| Passage | BM25 scaled | cosine scaled | half of each |
|---|---|---|---|
| A | 1 | 0.50 | 0.750 |
| B | 0.667 | 0 | 0.333 |
| C | 0.167 | 1 | 0.583 |
| D | 0 | 0.25 | 0.125 |

It keeps the distances, and $w$ has to be chosen. Choosing it on the queries that are then reported flatters the result. With few
queries, choose it on one half and measure on the other, and then the other way round.

## Answers from passages

A language model answers from its weights, fluently, whether it knows or not. Put the passages in front of it and the task
changes: from remembering to reading. The whole method is a text:

```text
[system]    Answer in a few words, using only what is written in the passages. If the answer is not there, write: I don't know.
[user]      Passages:
            [1] ...
            [2] ...
            [3] ...

            Question: ...
[assistant]
```

and the model goes on from there, token by token. This is **retrieval-augmented generation**. It brings three things: the
knowledge can be changed without training, it can be private, and the answer comes with the passages that it had in front of it,
so a person can check it.

That last one needs care with words. The passages shown are those that the model *received*. Nothing guarantees that the answer is
in them, or that it was taken from them and not from memory.

### Where it goes wrong

```mermaid
flowchart LR
    Q["question"] --> S["search"] --> P["passages"] --> M["language model"] --> A["answer"]
    S -. "the passage is not<br/>among the first" .-> E1["nothing to read"]
    M -. "reads the wrong line,<br/>or does not read at all" .-> E2["a wrong answer<br/>with the right passage"]
    M -. "the collection<br/>has no answer" .-> E3["an invented answer<br/>instead of 'I don't know'"]
```

So one number is not enough. For questions whose answer and passage are known, count apart:

- **found:** was a right passage among those given?
- **right:** does the answer have what was asked for?
- **gave up:** how many times did the model say that it does not know, when there was an answer?
- **refused:** of the questions that the collection does not answer, how many did it refuse?

And always the same questions **without passages**. If the model gets them right then, the questions were measuring its memory.
The questions of this repository are about an invented town for that reason, and also about a real collection.

More passages raise the chance that the right one is there, and give the model more to get lost in. They also cost: a pass over
the passages takes most of the time of a short answer.

## Inside a language model of today

The model that answers here has 494 million parameters, and it is the [transformer of this area](attention-and-transformers.md)
with four parts exchanged.

- **Rotary positions.** Nothing is added to the embeddings. Each pair of numbers of the query of the place $p$ turns by the angle
  $p\theta$, and of the key of the place $j$ by $j\theta$, so their product depends on $p - j$ only. With $\theta = 45°$, a query
  and a key equal to $`(1, 0)`$ at the places 4 and 1 have the product $\cos 135° = -0.707$, and at the places 10 and 7 the same.
  Each pair has its own $\theta$, from fast to slow.
- **RMSNorm.** The vector is divided by the root of the mean of the squares, and no mean is subtracted. For $`(1, 2, 3, 6)`$ that
  root is $\sqrt{50/4} = 3.536$ and the result is $`(0.283,\ 0.566,\ 0.849,\ 1.697)`$.
- **SwiGLU.** The feed-forward network gets a third matrix. One makes the numbers, and another makes the gate that each of them is
  multiplied by: $`W_3\,(\mathrm{silu}(W_1 x) \odot W_2 x)`$, with $\mathrm{silu}(z) = z/(1 + e^{-z})$.
- **Grouped queries.** The 14 heads share 2 sets of keys and values. The cache is seven times smaller, which is what limits the
  length of a conversation.

## Measuring with few judgements

Nobody reads 16 thousand passages for 150 queries. The judges of a collection read a **pool**: the first results of some searches.
A new search brings passages that nobody judged, and the usual measures count them as irrelevant. If the pool was made by searches
of one kind, those of another kind are punished for what they do best.

Two checks help. The share of the first ten that was judged says how much of the result is known. And bpref only looks at the
order of the judged ones. When a system has a lower nDCG and a lower share of judged results, part of the distance may be silence,
and the honest sentence says both numbers.

With queries in common, compare query by query. The difference of two means says little when one search wins in 57 queries and
loses in 88. A randomisation test asks how often chance alone, exchanging the two results of each query at random, gives a
difference as large.

## Common mistakes

- **Judging the search by the answers alone.** A model with a good memory hides a bad search, and a weak model hides a good one.
- **Comparing with a weak search by words.** Without stemming and good parameters, BM25 loses to anything.
- **Vectors from two models.** The query and the passages must go through the same model, with the same treatment.
- **Forgetting to divide by the length.** Without it the dot product prefers long vectors.
- **Passages longer than the model reads.** What is beyond its limit is cut, in silence.
- **Choosing the weight on the test queries.**
- **Trusting the answer because the sources are listed.**

## Check yourself

1. In the table of the cosines, which passage wins for the query $`(1, 0)`$? And if C were $`(1.6,\ 1.2)`$, not divided by its
   length?
2. With $`N = 1\,000\,000`$ and $m = 1$, which number of groups $g$ gives the fewest comparisons?
3. In the example of the four passages, for which weights $w$ does C come before A?
4. The search finds the passage in all of 13 questions and 9 answers are right. What else should be looked at before blaming the
   model?
5. Run `./run self-study/nlp/dense-retrieval run search --collection village --by terms "alicate enferrujado"`, and then with
   `--by idf`. And `"processo 1987"`?

## References

- KARPUKHIN, V. et al. Dense Passage Retrieval for Open-Domain Question Answering. EMNLP, 6769–6781, 2020. One vector for the
  question, one for the passage, and the loss with the passages of the other questions.
- REIMERS, N.; GUREVYCH, I. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. EMNLP-IJCNLP, 3980–3990, 2019. Why the
  two should not have to meet inside the model.
- THAKUR, N. et al. BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models. arXiv, 2021. BM25
  beside the dense searches on many collections.
- CORMACK, G. V.; CLARKE, C. L. A.; BUETTCHER, S. Reciprocal rank fusion outperforms Condorcet and individual rank learning
  methods. SIGIR, 758–759, 2009.
- JÉGOU, H.; DOUZE, M.; SCHMID, C. Product Quantization for Nearest Neighbor Search. IEEE Transactions on Pattern Analysis and
  Machine Intelligence, 33(1), 117–128, 2011. The inverted file of vectors.
- LEWIS, P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. arXiv, 2020.
- SU, J. et al. RoFormer: Enhanced transformer with Rotary Position Embedding. Neurocomputing, 568, 127063, 2024; ZHANG, B.;
  SENNRICH, R. Root Mean Square Layer Normalization. arXiv, 2019; SHAZEER, N. GLU Variants Improve Transformer. arXiv, 2020;
  AINSLIE, J. et al. GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints. EMNLP, 4895–4901, 2023.
  The four parts.
- BUCKLEY, C.; VOORHEES, E. M. Retrieval evaluation with incomplete information. SIGIR, 25–32, 2004. bpref. It is in the
  [references of information retrieval](../../docs/references/information-retrieval.md).

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
