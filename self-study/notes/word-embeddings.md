**English** · [Português](word-embeddings.pt-BR.md)

# Word embeddings

A word embedding gives each word a vector of a hundred or so numbers, placed so that words used in the same way are
close together. Nobody writes those numbers: they come from a small prediction task over a large text. This note builds
the task (skip-gram and CBOW with negative sampling, the two models of word2vec), derives its gradients, shows what
the vectors converge to, and says how to question them without fooling oneself.

**Before reading:** [Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md), for the sigmoid, the
cross-entropy and gradient descent; [N-gram language models](ngram-language-models.md), for tokens and counts;
principal components, in [Clusters, components and mixtures](clusters-components-and-mixtures.md).
**In this repository:** the [word embeddings](../nlp/word-embeddings/README.md) work, whose tests check every number of
this note.

## Words by their company

### From a symbol to a point

A program that numbers its words knows that *pato* is word 4 and *ganso* is word 918, and nothing else. A
[bag of words](text-classification.md) has the same trouble: *pato* and *ganso* are two unrelated columns, and what is
learned about one does not help the other.

The way out is the **distributional hypothesis**: words that appear in similar contexts have similar meanings. In

```text
o pato nada na lagoa        o ganso nada na lagoa
o pato canta de manhã       o ganso canta de manhã
```

the two birds are interchangeable, and a model that has to guess the words around them is better off giving both the
same numbers. That is the whole trick. Each word has an **input vector** $v_w$, used when the word is given, and an
**output vector** $u_w$, used when the word is predicted. After training, the input vectors are the embeddings.

### Examples from a text

Take a centre word, and as its **context** the words at most $m$ places away in the same sentence. **Skip-gram** predicts
each word of the context from the centre, one at a time; **CBOW** (continuous bag of words) predicts the centre from the
mean of the context. With $m = 1$:

```text
o pato nada na lagoa

skip-gram   (o → pato) (pato → o) (pato → nada) (nada → pato) (nada → na) (na → nada) (na → lagoa) (lagoa → na)
CBOW        ({pato} → o) ({o, nada} → pato) ({pato, na} → nada) ({nada, lagoa} → na) ({na} → lagoa)
```

For a larger window, the reach of each centre is drawn at random from 1 to $m$. A neighbour at distance $j$ is then used
with probability $(m - j + 1)/m$, so near words count more than far ones.

```mermaid
flowchart LR
    T[sentences] --> V["vocabulary<br/>(words seen often enough)"]
    V --> S["subsampling<br/>of frequent words"]
    S --> P["pairs<br/>(centre, neighbour)"]
    P --> G["gradient step on<br/>1 true + k negative words"]
    N["table of<br/>negative words"] --> G
    G --> E["input vectors =<br/>embeddings"]
```

## Negative sampling

### Why not the softmax

The natural model of "the word $o$ near the word $c$" is a softmax over the vocabulary $V$:

$$
P(o \mid c) = \frac{\exp(u_o \cdot v_c)}{\sum_{w \in V} \exp(u_w \cdot v_c)}.
$$

Its gradient touches the output vector of every word of $V$, for every pair of the text: with 30,000 words and 100
million pairs, that is out of the question. **Negative sampling** asks an easier question. Given the pair $(c, o)$, draw
$k$ other words $n_1, \dots, n_k$ from a noise distribution $Q$, and train a logistic regression to tell the true
neighbour from the drawn ones.

### The objective

With $\sigma(x) = 1/(1 + e^{-x})$ and $h = v_c$, the loss of one example is

$$
\ell = -\ln \sigma(u_o \cdot h) - \sum_{i=1}^{k} \ln \sigma(-u_{n_i} \cdot h).
$$

Write $t_0 = 1$ for the true word and $t_i = 0$ for the negative ones, and $x_i = u_i \cdot h$ for the $k + 1$ scores. Since
$\sigma(-x) = 1 - \sigma(x)$, the loss is the sum of $k + 1$ cross-entropies,

$$
\ell = -\sum_{i=0}^{k} \big[ t_i \ln \sigma(x_i) + (1 - t_i) \ln (1 - \sigma(x_i)) \big].
$$

For CBOW only $h$ changes: it is the mean of the input vectors of the context, and $o$ is the centre.

### The gradients

The derivative of the sigmoid is $\sigma'(x) = \sigma(x)(1 - \sigma(x))$, so

```math
\frac{\partial \ell}{\partial x_i}
= -t_i \,(1 - \sigma(x_i)) + (1 - t_i)\,\sigma(x_i)
= \sigma(x_i) - t_i = e_i .
```

The **error** $e_i$ is the predicted probability minus the label. By the chain rule, with $\partial x_i / \partial u_i = h$
and $\partial x_i / \partial h = u_i$,

```math
\frac{\partial \ell}{\partial u_i} = e_i\, h,
\qquad
\frac{\partial \ell}{\partial h} = \sum_{i=0}^{k} e_i\, u_i .
```

In CBOW, $h = \frac{1}{|C|} \sum_{w \in C} v_w$, so each word of the context receives $`\frac{1}{|C|}\,\partial \ell / \partial h`$.
A step of descent with rate $\eta$ subtracts $\eta$ times each gradient: it pulls $u_o$ and $h$ together and pushes $h$
away from the negative words, and the closer a prediction already is, the smaller the step.

### Worked example

Vectors of two numbers and one negative word: $h = (1, 0)$, $u_0 = (\ln 3, 0)$ for the true word and $u_1 = (0, 1)$ for the
negative one.

1. Scores: $x_0 = \ln 3 = 1.0986$ and $x_1 = 0$.
2. Probabilities: $\sigma(x_0) = 3/4$ and $\sigma(x_1) = 1/2$.
3. Loss: $-\ln \tfrac34 - \ln \tfrac12 = 0.2877 + 0.6931 = 0.9808$.
4. Errors: $e_0 = \tfrac34 - 1 = -0.25$ and $e_1 = \tfrac12 - 0 = 0.5$.
5. Gradients: $\partial \ell/\partial u_0 = (-0.25, 0)$, $\partial \ell/\partial u_1 = (0.5, 0)$, and
   $`\partial \ell/\partial h = -0.25\,(1.0986, 0) + 0.5\,(0, 1) = (-0.2747, 0.5)`$.
6. A step with $\eta = 0.4$ gives $h = (1.1099, -0.2)$, $u_0 = (1.1986, 0)$ and $u_1 = (-0.2, 1)$.

The scores are now $1.3303$ and $-0.4220$, and the loss is $0.2346 + 0.5043 = 0.7389$: the true word became more likely and
the negative one less.

### Cost

An example costs $O(kd)$ operations for vectors of $d$ numbers, whatever the size of the vocabulary. The text gives about
$m + 1$ pairs per word that survives subsampling.

### In the code

`wordvec/model.py` has `losses` and `gradients`, line by line as above for a whole batch, and `descend`, which subtracts
the gradients from the rows they belong to. A word may appear many times in a batch, and its row must receive the **sum** of
its gradients: `matrix[rows] -= step` in NumPy would keep only one of them.

### How to know that the gradients are right

Move one entry of a matrix by a small $\varepsilon$ to each side and compare:

$$
\frac{\partial L}{\partial \theta} \approx \frac{L(\theta + \varepsilon) - L(\theta - \varepsilon)}{2\varepsilon}.
$$

On a vocabulary of seven words there are 28 entries in each matrix, and all of them can be tried. `python -m wordvec gradients`
does it for both models, with repeated words in the batch, which is where the mistakes hide.

## Frequent words

### Subsampling

In Portuguese, *de*, *a* and *o* are near everything, so being near them says little. Each occurrence of a word with the
share $f(w)$ of the text is kept with probability

```math
P_{\text{keep}}(w) = \min\!\left(1, \sqrt{t / f(w)}\right),
```

with a threshold $t$ such as $10^{-4}$. A word that is 4% of the text is kept once in 20 times
($\sqrt{0.0001/0.04} = 0.05$), and one with a share of $10^{-4}$ or less is always kept. The words are removed before the
windows are cut, so the window of the words that stay reaches further.

### The table of negative words

The noise distribution raises the counts to $3/4$:

$$
Q(w) = \frac{\mathrm{count}(w)^{3/4}}{\sum_{w'} \mathrm{count}(w')^{3/4}} .
$$

The power flattens the distribution. Of two words with the counts 16 and 1, the first would be drawn 94.1% of the time by
its count, and is drawn $16^{3/4}/(16^{3/4} + 1) = 8/9 = 88.9$% of the time. The value $3/4$ comes from experiments, not
from a derivation.

The draw happens $k$ times per pair, so it must be fast. The **alias method** builds, for $n$ words, a table of $n$ slots of
equal probability, each shared by at most two words:

1. multiply each probability by $n$; words below 1 are *small*, and the others *large*;
2. take a small word; its slot is its own up to its value, and a large word fills the rest and loses that much;
3. the large word may become small; repeat until nothing is left.

For $Q = (1/2, 1/3, 1/6)$ the values are $1.5$, $1$ and $0.5$. The third slot is half of word 3 and half of word 2, which
is left with $0.5$ and becomes small. The second slot is then half of word 2 and half of word 1, which is left with 1 and has
the first slot to itself. The first word has $(1 + 0.5)/3 = 1/2$, as it should. A draw picks
a slot and then compares one random number with the cut: two steps for any vocabulary. The table is `NoiseTable`, in
`wordvec/vocabulary.py`.

## What the vectors converge to

The same pair occurs many times, and its expected loss depends only on its score $x = u_o \cdot v_c$. Per example, it is
the true pair $P(c, o)$ times and a negative pair $`k\,P(c)\,Q(o)`$ times, on average:

```math
\mathbb{E}[\ell](x) = -P(c, o) \ln \sigma(x) - k\,P(c)\,Q(o) \ln \sigma(-x).
```

The derivative is $`-P(c,o)\,(1 - \sigma(x)) + k\,P(c)\,Q(o)\,\sigma(x)`$, and it is zero when
$`\sigma(x)/(1 - \sigma(x)) = e^x = P(c,o) / (k\,P(c)\,Q(o))`$, that is,

```math
u_o \cdot v_c = \ln \frac{P(c, o)}{P(c)\,Q(o)} - \ln k .
```

When $Q$ is the plain distribution of words, the first term is the **pointwise mutual information** (PMI) of the two words:
how many times more often they meet than they would by chance, in logarithms. If *pato* is the centre of 5% of the pairs,
*lagoa* the neighbour in 4%, and the two meet in 2%, chance would give 0.2%; the PMI is $\ln 10 = 2.3026$, and with $k = 5$ the
best score is $\ln 10 - \ln 5 = \ln 2 = 0.6931$.

So word2vec factorises a table. $V^2$ numbers, one per pair of words, are squeezed into two matrices with $d$ columns, and the
squeeze is what makes words with similar rows land close together. With $d = |V|$ there is no squeeze, and the test
`OptimumTest` sees the products reach the formula.

## Questions to the vectors

### Neighbours

The **cosine** compares directions and ignores lengths, which depend on how often a word was seen:

```math
\cos(a, b) = \frac{v_a \cdot v_b}{\lVert v_a \rVert\,\lVert v_b \rVert} .
```

With every vector divided by its length, one product of a matrix by a vector gives the cosines of a word with all others.

### Analogies

If two pairs of words have the same relation, the differences of their vectors should be alike:
$v_{\text{gatinho}} - v_{\text{gato}} \approx v_{\text{patinho}} - v_{\text{pato}}$. To answer "*gato* is to *gatinho* as *pato* is to
what?", look for the word closest to $v_{\text{gatinho}} - v_{\text{gato}} + v_{\text{pato}}$, with vectors of length 1.

| Word | Vector | Length 1 |
|---|---|---|
| pato | $(0, 1)$ | $(0, 1)$ |
| patinho | $(1, 1)$ | $(0.7071, 0.7071)$ |
| gato | $(0, 2)$ | $(0, 1)$ |
| gatinho | $(1, 2)$ | $(0.4472, 0.8944)$ |
| lagoa | $(0.1, 1)$ | $(0.0995, 0.9950)$ |

The query is $(0.4472, 0.8944) - (0, 1) + (0, 1) = (0.4472, 0.8944)$. Its cosine with *patinho* is $0.9487$ and with *lagoa*
$0.9345$: the answer is *patinho*. The three words of the question are never candidates, and that rule matters. Here *gatinho*
itself has the cosine 1 and would win.

### The baseline that analogies need

Because the question words are excluded, a system may be right without using the relation: in the vectors
trained on Wikipedia, the closest word to *superior* is *inferior*, with no analogy at all. The baseline answers with the neighbour of $c$ and ignores $a$ and $b$. In
the table, the closest to *pato* is *lagoa* ($0.9950$), and the baseline fails. The share of questions solved means something
only next to the share that the baseline solves.

### A map

Nobody sees a hundred dimensions. [Principal components](clusters-components-and-mixtures.md) give the plane that keeps most
of the variance of the chosen words. The plane of fifty words of a few groups often keeps a third of it, or less: words that
are far apart on the map are far apart, but two words drawn side by side may differ in the directions that were dropped.

## What the vectors also learn

The vectors repeat the text, with its gaps and its prejudices. If a corpus writes about a group of people mostly in some roles
or with some adjectives, the vectors place them together, and whatever is built on top inherits it. This was measured: vectors
trained on ordinary text reproduce the biases that psychology finds in people. The sizes of the corpora and the share of
analogies solved say nothing about this, and a system that ranks people should not rest on such vectors without checking.

## Common mistakes

- **Losing repeated gradients.** `matrix[rows] -= step` with a repeated row applies one of the steps. The finite differences
  catch it only if the batch of the check repeats words.
- **Giving the whole gradient of the mean to each word of CBOW.** The derivative has the factor $1/|C|$, and the original
  program leaves it out, as gensim does. The finite differences show the mistake. With the correct gradient each word takes a step
  $|C|$ times smaller, and the learning rate has to grow: the rate that suits skip-gram is too low.
- **A batch that is too large.** The gradients of a batch are computed at the same point and added. A frequent word may appear
  hundreds of times in a large batch and jump past the minimum; the loss then goes up.
- **Comparing with the dot product.** It favours long vectors, and the neighbours of everything become the same few words.
- **Analogies without a baseline**, or without saying how many questions had a word outside the vocabulary.
- **Reading a map as a proof.** Choose the words before looking, and say how much variance the plane keeps.
- **A small text.** With a hundred thousand words, most pairs are seen once or twice, and the neighbours are accidents.

## Check yourself

1. Why does the loss start at $(k + 1) \ln 2$ when the output vectors start at zero?
2. In the worked example, what would the gradient of $h$ be with the same negative word drawn twice?
3. With $k = 1$ and $Q$ equal to the distribution of words, what is the best score of two words that meet exactly as often as
   chance says?
4. Build the alias table of $(0.7, 0.2, 0.1)$ by hand, and check it with `NoiseTable`.
5. Run `./run self-study/nlp/word-embeddings run train --corpus village --subsample 0` and compare the analogies and the time
   with those of the default threshold.

## References

- MIKOLOV, T.; CHEN, K.; CORRADO, G.; DEAN, J. Efficient Estimation of Word Representations in Vector Space. arXiv, 2013. The
  two models and the analogies.
- MIKOLOV, T.; SUTSKEVER, I.; CHEN, K.; CORRADO, G.; DEAN, J. Distributed Representations of Words and Phrases and their
  Compositionality. arXiv, 2013. Negative sampling, subsampling and the power $3/4$.
- GOLDBERG, Y.; LEVY, O. word2vec Explained: deriving Mikolov et al.'s negative-sampling word-embedding method. arXiv, 2014.
  The objective, step by step.
- LEVY, O.; GOLDBERG, Y.; DAGAN, I. Improving Distributional Similarity with Lessons Learned from Word Embeddings.
  Transactions of the Association for Computational Linguistics, 3, 211–225, 2015. The shifted mutual information, and what
  each setting is worth.
- LINZEN, T. Issues in evaluating semantic spaces using word analogies. Proceedings of the 1st Workshop on Evaluating
  Vector-Space Representations for NLP, 13–18, 2016. The baselines of the analogies.
- IRSOY, O.; BENTON, A.; STRATOS, K. Corrected CBOW Performs as well as Skip-gram. Proceedings of the Second Workshop on Insights
  from Negative Results in NLP, 1–8, 2021. The missing factor of CBOW.
- CALISKAN, A.; BRYSON, J. J.; NARAYANAN, A. Semantics derived automatically from language corpora contain human-like biases.
  Science, 356(6334), 183–186, 2017. The biases, measured.
- WALKER, A. J. An Efficient Method for Generating Discrete Random Variables with General Distributions. ACM Transactions on
  Mathematical Software, 3(3), 253–256, 1977. The alias method.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
