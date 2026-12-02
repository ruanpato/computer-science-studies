**English** · [Português](topic-models.pt-BR.md)

# Topic models

A topic model reads a collection of documents and finds groups of words that tend to come together: *school,
student, teacher, class* in one, *market, price, oil* in another. It also says how much of each document comes
from each group. Nobody labels the documents before: the groups come out of the counts. It is a way to see what a
collection of thousands of texts is about without reading them all, and it is easy to trust too much, so this note
also covers how to choose the number of topics and how to check what came out.

**Before reading:** tokens, stopwords and lemmas, in [Text preprocessing](text-preprocessing.md); bigrams, in
[N-gram language models](../../self-study/notes/ngram-language-models.md).
**In this repository:** [topics of the COVID-19 news collection](../covid-news-topics/README.md), whose code
every example below runs.

## Words that belong together

Topics see one token at a time. *Public health* is two tokens, and as two tokens it says less than it does as one.
A **collocation** is a pair of words that come side by side far more often than chance would put them there.

Let a collection have $N$ tokens, with the word $a$ occurring $n_a$ times, $b$ occurring $n_b$ times, and the pair
$ab$ occurring $n_{ab}$ times. The **pointwise mutual information** compares the pair with what two independent
words would give:

```math
\mathrm{PMI}(a, b) = \log \frac{P(a, b)}{P(a)\,P(b)} = \log \frac{n_{ab}\,N}{n_a\,n_b}
```

It is 0 at chance. It has no fixed top, and it is largest for rare words: two words that occur once each, side by
side, get the highest score of all. Dividing by its own largest value for that count gives the **normalised** PMI,
from $-1$ to $1$:

$$
\mathrm{NPMI}(a, b) = \frac{\mathrm{PMI}(a, b)}{-\log P(a, b)}
$$

It is 1 when the two words only ever come together, 0 at chance, and $-1$ is its limit for a pair that never
occurs. A minimum count keeps out the pairs that are rare and lucky.

### Worked example

In 16 tokens, *hot* occurs 2 times, *spring* 4 times, and *hot spring* 2 times. With logarithms of base 2:

- $\mathrm{PMI} = \log_2 \frac{2 \cdot 16}{2 \cdot 4} = \log_2 4 = 2$: four times more often than by chance;
- $-\log_2 P = \log_2 \frac{16}{2} = 3$;
- $\mathrm{NPMI} = 2 / 3 \approx 0.667$. It is not 1, because *spring* also occurs twice without *hot*.

### In the code

`find_phrases` in [phrases.py](../covid-news-topics/newstopics/phrases.py) counts words and pairs in one pass, and
`join` turns the chosen pairs into one token, `hot_spring`. When two pairs overlap, as in *a b c* with both *ab*
and *bc* chosen, the one with the higher NPMI wins. Counting and joining cost $O(N)$.

## The document-word matrix

A topic model forgets the order of the words. All it reads is a matrix $X$ with a row per document and a column per
word, where $x_{dw}$ is how many times the word $w$ occurs in the document $d$: a **bag of words**.

The columns are the **dictionary**. A word in fewer than a handful of documents cannot show that it comes together
with others, and a word in most of them cannot tell one topic from another, so both limits are set on the number of
documents that hold the word. In the news collection, 2.2% of the cells are not zero, which is why the matrix is
stored by its cells that are not.

## Latent Dirichlet allocation

**Latent Dirichlet allocation** (LDA) is a story about how documents are written. It is false, and useful:

1. each of the $K$ topics is a distribution over the dictionary, $\phi_k$, drawn from a Dirichlet distribution with
   parameter $\beta$;
2. each document has its own mixture of topics, $\theta_d$, drawn from a Dirichlet with parameter $\alpha$;
3. for each token of the document, draw a topic $z$ from $\theta_d$, and then a word from $\phi_z$.

```mermaid
flowchart LR
    A(["α"]) --> T["θ: the topics of a document"]
    T --> Z["z: the topic of a token"]
    Z --> W["w: the word"]
    B(["β"]) --> P["φ: the words of a topic"]
    P --> W
```

Only the words are seen. Fitting the model is running the story backwards: from $w$, find the $z$, the $\theta$ and
the $\phi$ that make it likely. A small $\alpha$ says that a document is about few topics, and a small $\beta$ that
a topic uses few words.

A document is a *mixture*, and this is the difference from clustering: an article about a school that closes its
kitchen can be half about schools and half about restaurants.

### How it works: collapsed Gibbs sampling

$\theta$ and $\phi$ can be integrated out of the equations, which leaves only the topic $z_i$ of each token.
**Gibbs sampling** then visits the tokens one by one. It forgets the topic of the token, and draws it again given
the topics of all the others:

```math
P(z_i = k \mid z_{-i}, w) \;\propto\; (n_{dk} + \alpha)\;\frac{n_{kw} + \beta}{n_k + V\beta}
```

where, without counting the token itself, $n_{dk}$ is the number of tokens of the document in topic $k$, $n_{kw}$
the number of times the word is in topic $k$ over the whole collection, $n_k$ the number of tokens in topic $k$, and
$V$ the size of the dictionary. The two factors ask two questions: how much does this document like the topic, and
how much does the topic like this word?

```text
give every token a random topic, and count n_dk, n_kw and n_k
repeat for S sweeps:
    for every token i, with document d, word w and topic k:
        take it out of the counts: n_dk, n_kw and n_k go down by 1
        draw a new topic k with the probabilities above
        put it back into the counts: n_dk, n_kw and n_k go up by 1
    after the burn-in, every few sweeps, add the counts to an average
phi_kw   = (n_kw + beta)  / (n_k + V beta)         from the averages
theta_dk = (n_dk + alpha) / (n_d + K alpha)
```

The first sweeps still remember the random start, and are thrown away: they are the **burn-in**. The logarithm of
$P(w, z)$ shows when they are over, because it climbs at first and then only wavers.

### Worked example

Two topics, a dictionary of the two words *towel* and *rind*, $\alpha = 0.5$ and $\beta = 0.1$. The token to draw is
a *towel*. Without it, its document has 2 tokens in topic 1 and 1 in topic 2. In the whole collection *towel* is 3
times in topic 1 and never in topic 2, and the topics have 5 and 3 tokens.

| Topic | Document | Word | Weight | Probability |
|---|---|---|---|---|
| 1 | 2 + 0.5 = 2.5 | (3 + 0.1) / (5 + 0.2) = 0.5962 | 1.4904 | 0.9695 |
| 2 | 1 + 0.5 = 1.5 | (0 + 0.1) / (3 + 0.2) = 0.0313 | 0.0469 | 0.0305 |

The token goes to topic 1 almost always. It still can go to topic 2, because of $\beta$, and this is how the chain
leaves a bad start.

### Cost

One sweep computes $K$ weights for each of the $N$ tokens, $O(NK)$, and keeps $O(N + DK + VK)$ numbers. With the
1,554,434 tokens of the news collection, 60 topics and 600 sweeps, that is 56 billion weights, which is why the
inner loop is compiled.

### In the code

`sweep` in [gibbs.py](../covid-news-topics/newstopics/gibbs.py) is the inner loop, compiled by numba, and
`log_joint` the curve to watch. All the random numbers come from one generator with a seed. The tests draw documents
from topics that are known, the rows and columns of a square of 25 words, and check that the sampler finds them.

## From shares to one topic

The **dominant topic** of a document is the one with the largest share. It puts each document in one place, so the
sizes of the topics add up to the number of documents and the topics can be put in order. It also throws information
away: with 60 topics, the dominant topic has less than a third of the document in 62% of the news articles.

## How many topics

The number $K$ is given to the model, and the model is happy with any. The usual way to choose it is to fit several
and measure whether the words of each topic go together in the texts: its **coherence**.

### How it works

Take the 10 words with the highest weight of a topic. Slide a window of 10 tokens over the texts, one token at a
time, and let $P(a)$ be the share of windows that hold $a$ and $P(a, b)$ the share that hold both words. The **NPMI
coherence** of the topic is the mean of the same NPMI as above over its 45 pairs of words. The coherence of a model
is the mean over its topics.

Another measure, **UMass**, counts documents instead of windows. With the words in order of weight, it is the mean
over the pairs, $a$ before $b$, of

$$
\log \frac{D(a, b) + 1}{D(a)}
$$

where $D$ counts the documents that hold the words. Two measures can disagree: UMass tends to prefer few topics made
of frequent words, because those are in many documents together.

### Worked example

Four short texts, each of them one window: *a b*, *a b*, *c d*, *a c*. So $P(a) = 3/4$, $P(b) = P(c) = 1/2$,
$P(a, b) = 1/2$, $P(a, c) = 1/4$ and $P(b, c) = 0$. For a topic with the words *a, b, c*:

| Pair | Ratio | NPMI |
|---|---|---|
| a b | 0.5 / (0.75 · 0.5) = 1.3333 | 0.4150 |
| a c | 0.25 / (0.75 · 0.5) = 0.6667 | -0.2925 |
| b c | 0 | -1.0000 |

The coherence is the mean, $-0.2925$. The pair that never meets pulls it down, as it should.

### Reading the curve

The coherence changes with $K$, and it also changes with the seed. So each $K$ needs more than one run, and a
difference smaller than the one between seeds is not a reason to prefer a model. When the curve is flat at the top, a
common rule is to take the simplest model within one **standard error** of the best: here, the fewest topics.

Coherence says that the words go together. It does not say that the topic is useful, that the topics differ from
each other, or that another seed would find the same ones.

## Another way: non-negative matrix factorisation

**Non-negative matrix factorisation** (NMF) has no story. It looks for two matrices without negative numbers whose
product is close to $X$:

```math
X \approx W H, \qquad W \ge 0,\; H \ge 0
```

The $K$ rows of $H$ are the topics, over the words, and the rows of $W$ are the documents, over the topics. Since
nothing can be negative, parts can only be added, and each part tends to be a recognisable group of words. It is
usually applied to TF-IDF weights, which lower the words that are in many documents. That leads it to words that
are rare and specific, where LDA, which reads the raw counts, has more words of general use.

## Reading and naming topics

The ten words with the highest weight are the usual summary of a topic, and the most frequent words of the
collection crowd into them. The **relevance** of a word mixes its weight in the topic with how much more it weighs
there than in the whole collection, with $\lambda$ between 0 and 1:

$$
r(w, k) = \lambda \log \phi_{kw} + (1 - \lambda) \log \frac{\phi_{kw}}{P(w)}
$$

With $\lambda = 1$ the order is that of the weight, and with $\lambda = 0$ it is that of the words that are almost
exclusive to the topic.

A label is written by a person who reads the words *and* some documents with a large share of the topic. Words alone
mislead: a topic with *just, like, think, really* has no subject in its words, and the documents show that it is made
of people talking about their days.

A **topic map** puts each topic at a point, so that topics with similar words are close. The distance between two
distributions is the Jensen-Shannon distance, 0 when they are equal and 1 when they share no word, and
multidimensional scaling looks for points in the plane that keep the distances. Sixty topics do not fit in two
dimensions, so the map says how much of the distances it keeps.

## Common mistakes

- **Trusting one run.** Fit another seed and match the topics. In the news collection only about half of the
  documents stay in the matched topic; the subjects come back, and their borders move.
- **Choosing $K$ at the end of the range that was tried.** If the best is the largest, the range was too short.
- **Labelling by the first word.** Read the documents too, and write down the criterion.
- **Counting the same text twice.** Repeated articles and a summary that repeats the first sentence make words come
  together more than they do.
- **Reading the share of a topic over time as interest of readers.** It is what was published and collected.

## Check yourself

1. Why does a topic model need no labels, and what does it need instead?
2. In the worked example of Gibbs sampling, what are the probabilities if $\beta = 1$? Is the draw more or less
   certain? (Weights $2.5 \cdot 4/7$ and $1.5 \cdot 1/5$.)
3. A pair occurs 3 times in 81 tokens, and each of its words occurs 9 times. What is its NPMI?
4. Run `./run machine-learning/covid-news-topics run choose --sample`. Why does the coherence fall after 2 topics?

## References

- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 2012. The introduction to read first:
  the story of LDA and what it is for.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. PNAS, 101(suppl. 1), 2004. The collapsed Gibbs sampler
  and the example of the bars.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM, 2015. Coherence measures
  in one framework, compared with the judgement of people.
- LAU, J. H.; NEWMAN, D.; BALDWIN, T. Machine Reading Tea Leaves. EACL, 2014. Coherence by NPMI as a substitute for
  people who judge topics.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401, 1999.
- SIEVERT, C.; SHIRLEY, K. LDAvis: A method for visualizing and interpreting topics. 2014. The relevance of a word and
  the topic map.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999. On
  collocations and mutual information.

See the [machine learning references](../../docs/references/machine-learning.md) for the ISBNs, DOIs and links.
