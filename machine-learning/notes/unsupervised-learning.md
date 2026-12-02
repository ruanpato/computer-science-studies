**English** · [Português](unsupervised-learning.pt-BR.md)

# Unsupervised learning

Without answers to imitate, what is there to learn? A shorter description. Say which group a sample is in
instead of all its numbers, or where it is along two directions instead of sixty-four, or how much of each
subject a letter has instead of all its words. This note puts the groups, the components and the topics side by
side as three ways of writing a table as a product of two smaller ones, on the six capybaras of the supervised
note and on six letters about dogs and trees.

**Before reading:** means, variances, matrices and Bayes' rule, and
[supervised learning](supervised-learning.md), whose table and whose skeleton continue here.
**In this repository:** [six capybaras through every model](../six-capybaras/README.md), which computes every
number below;
[k-means, PCA and Gaussian mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.md),
written from scratch and derived in
[Clusters, components and mixtures](../../self-study/notes/clusters-components-and-mixtures.md); and the
[preprocessing of a news collection](../covid-news-preprocessing/README.md), which makes the input of a topic
model.

## The same skeleton, with the sample as its own answer

Supervised learning compares $f(x)$ with $y$. Here there is no $y$, and the loss compares the sample with what
is left of it after the description:

$$
\hat\theta = \arg\min_\theta \frac1n \sum_{i=1}^{n} \ell\bigl(x_i, \text{the rebuilt } x_i\bigr) .
$$

Put the samples in the rows of $X$, $n \times d$. Most of the methods below look for a product of two thin
matrices,

$$
X \approx Z W, \qquad Z \text{ is } n \times k, \quad W \text{ is } k \times d, \quad k \ll d :
$$

$W$ has $k$ typical rows (centres, directions, topics), and row $i$ of $Z$ says how much of each one goes into
sample $i$. What changes is what $Z$ and $W$ may be:

| Method | A row of $Z$ | A row of $W$ | Loss |
|---|---|---|---|
| k-means | one 1 and the rest 0: the sample is in one group | a centre | squared error |
| mixture of Gaussians | probabilities: the sample may be in each group | the mean of a component, which also has a covariance | $-\ln p(x)$ |
| principal components | any numbers | directions of length 1, perpendicular | squared error, on centred data |
| NMF | no negative numbers | no negative numbers | squared error, or a divergence |
| latent Dirichlet allocation | probabilities: how much of each topic | probabilities: how often each word | $-\ln p(x)$, with priors |

## Groups

### k-means

Forget who fell asleep and keep two numbers of each capybara, the hours of sun and the slices: $(1, 3)$,
$(2, 2)$, $(3, 3)$, $(4, 6)$, $(5, 6)$, $(6, 7)$. Choose centres, give each sample to the closest one, move each
centre to the mean of its samples, and repeat. Neither step can raise the **inertia**,
$J = \sum_i \lVert x_i - \mu_{z_i} \rVert^2$.

With Amora and Bento as the first centres, $(1, 3)$ and $(2, 2)$:

| Step | Centres | Groups | $J$ |
|---|---|---|---:|
| assign | $(1, 3)$ and $(2, 2)$ | Amora, Dalva, Eusebio, Farofa; Bento, Cacau | 86.000 |
| update, assign | $(4, 5.5)$ and $(2.5, 2.5)$ | Dalva, Eusebio, Farofa; Amora, Bento, Cacau | 11.250 |
| update, assign | $(5, 6.333)$ and $(2, 2.667)$ | the same | 5.333 |

A bad start was repaired in two rounds. It is not always so: the algorithm stops in a valley and not in the
deepest one, so it is started several times, with centres drawn far apart (k-means++). Derivation, starts and
cost: [k-means](../../self-study/notes/clusters-components-and-mixtures.md#k-means). Code: `lloyd` and
`plus_plus` in [kmeans.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/kmeans.py).

### Soft groups

Cacau, with 3 hours, is the closest to the other side, and k-means says nothing about that. A **mixture of
Gaussians** does. Put on each centre a round Gaussian with variance 4 and equal weights. By Bayes' rule the
share of the first group in Cacau is

$$
r = \frac{e^{-d_1^2 / 8}}{e^{-d_1^2 / 8} + e^{-d_2^2 / 8}} = \frac{1}{1 + e^{-(15.11 - 1.11)/8}} = \frac{1}{1 + e^{-1.75}} = 0.852 ,
$$

with $d_1^2 = 1.11$ and $d_2^2 = 15.11$, the squared distances to the two centres. Amora has $0.963$. These
shares are the **E step** of expectation-maximisation. The **M step** estimates the weights, means and
covariances again, with each sample counted in the shares that it has, and the two alternate until the
likelihood stops growing. With the variance going to 0 the shares become 0 and 1, and it is k-means.

The mixture also has a covariance for each group, so it can follow long groups, and it gives a probability to a
new sample, which k-means does not. Derivation of the two steps and the proof that the likelihood never falls:
[Mixtures of Gaussians](../../self-study/notes/clusters-components-and-mixtures.md#mixtures-of-gaussians). Code:
`expectation` and `maximisation` in
[mixture.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/mixture.py). When the group of a
sample depends on the one before, it is a [hidden Markov model](../../self-study/notes/hidden-markov-models.md).

### How many groups, and are they there?

$J$ always falls with more groups, so it cannot choose their number. The **silhouette** of a sample compares its
mean distance to its own group, $a$, with the one to the nearest other group, $b$: $s = (b - a)/\max(a, b)$. For
the capybaras its mean is 0.665 with two groups, 0.446 with three and 0.190 with four. Two is the best *of
these*. Every criterion names a number, also for points spread at random. The elbow, the BIC and an example
without any group:
[How many groups?](../../self-study/notes/clusters-components-and-mixtures.md#how-many-groups).

If somebody does know the answer, the groups can be compared with it. Names do not matter, so one counts pairs.
Let $n_{ij}$ be the samples of class $i$ in group $j$, $a_i$ and $b_j$ the totals, and $\binom{n}{2}$ the number
of pairs among $n$. The **adjusted Rand index** is

$$
\mathrm{ARI} = \frac{\sum_{ij} \binom{n_{ij}}{2} - E}{\frac12 \Bigl( \sum_i \binom{a_i}{2} + \sum_j \binom{b_j}{2} \Bigr) - E}, \qquad
E = \sum_i \binom{a_i}{2} \sum_j \binom{b_j}{2} \Big/ \binom{n}{2} ,
$$

where $E$ is what chance would give: 1 for the same groups, 0 on average for groups at random.

Do the two groups of the capybaras say who fell asleep? The first has 3 awake, and the second 1 awake and 2
asleep. The pairs together in both are $3 + 1 = 4$; in the classes, of sizes 4 and 2, there are $6 + 1 = 7$, and
in the groups $3 + 3 = 6$. So $E = 42/15 = 2.8$ and $\mathrm{ARI} = (4 - 2.8)/(6.5 - 2.8) = 0.324$. They are
groups of sun and watermelon. The algorithm was never told about naps, and a grouping answers the question of
its features, not ours. Code: `silhouettes` and `agreement` in
[selection.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/selection.py).

## Fewer dimensions

### Principal components

Find the direction $v$, of length 1, along which the samples vary the most. With $S$ the covariance matrix, the
variance along $v$ is $v^\top S v$, and the best $v$ is the eigenvector of the largest eigenvalue:
$Sv = \lambda v$. For the capybaras

```math
S = \begin{pmatrix} 3.5 & 3.5 \\ 3.5 & 4.3 \end{pmatrix}, \qquad
\lambda = \frac{7.8 \pm \sqrt{7.8^2 - 4 \cdot 2.8}}{2} = 7.423 \text{ and } 0.377 ,
```

with 7.8 the trace and 2.8 the determinant. The first component has $7.423/7.8 = 95.2$% of the variance, and
its direction is $(0.666, 0.746)$: "a day of sun and watermelon", in one number. Keeping $q$ components is the
rebuilding with the smallest squared error among all the planes of dimension $q$.

### It is not a regression

The slope of the first component is $0.746/0.666 = 1.121$. Predicting the slices from the sun gave a slope of 1,
and predicting the sun from the slices gives, drawn on the same axes, 1.229. The regression measures the errors
in the direction of the answer. The component has no answer, and measures them perpendicular to the line, so it
falls between the two.

Two more differences matter in practice. The components depend on the units, so standardise unless all the
features have the same one. And a direction with little variance may be the one that tells the classes apart:
the components are chosen without looking at any answer. The two roads to them, by the covariance and by the
singular value decomposition (SVD):
[Principal components](../../self-study/notes/clusters-components-and-mixtures.md#principal-components). Code:
[pca.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/pca.py) and
[svd.py](../../self-study/machine-learning/clustering-and-mixtures/clusters/svd.py).

## Topics

A collection of texts becomes a table too, with a row for each text, a column for each word and the counts
inside ([From a text to a vector](../../self-study/notes/text-classification.md#from-a-text-to-a-vector)). The
columns are thousands, and [preprocessing](text-preprocessing.md) decides what they are. Six letters and five
words, where *bark* is what dogs do and what trees have:

| Letter | tail | walk | bark | leaf | root |
|---|---:|---:|---:|---:|---:|
| 1. tail bark walk tail | 2 | 1 | 1 | 0 | 0 |
| 2. walk tail bark | 1 | 1 | 1 | 0 | 0 |
| 3. bark tail walk walk | 1 | 2 | 1 | 0 | 0 |
| 4. leaf bark root leaf | 0 | 0 | 1 | 2 | 1 |
| 5. root leaf bark | 0 | 0 | 1 | 1 | 1 |
| 6. leaf root tail walk | 1 | 1 | 0 | 1 | 1 |

k-means finds two groups, letters 1 to 3 and letters 4 to 6, and it has to put letter 6 in one of them, although
it is half of each. A **topic model** lets a text have several subjects and a word have several meanings.

### The SVD of the counts

The singular value decomposition of $X$, cut at $k$ values, is the $ZW$ of rank $k$ with the smallest squared
error (Eckart and Young), and on texts it is called **latent semantic analysis**. The first direction,
$(0.56, 0.56, 0.47, 0.31, 0.23)$, is "any letter", and the second, $(0.34, 0.34, -0.12, -0.72, -0.47)$, is "dogs
against trees". It is a good description, and it is hard to read: what is a letter with $-0.72$ of *leaf*?

### Non-negative matrix factorisation

NMF asks for $Z \ge 0$ and $W \ge 0$. Parts can only be added, so each row of $W$ has to look like a part. With
squared error, the two matrices can be found by multiplying each entry by a ratio that is 1 at a minimum (Lee
and Seung):

$$
W \leftarrow W \odot \frac{Z^\top X}{Z^\top Z W}, \qquad Z \leftarrow Z \odot \frac{X W^\top}{Z W W^\top} ,
$$

with $\odot$ and the division entry by entry. What was not negative stays so, and the error never rises. As in
k-means, the minimum found depends on the start. With $k = 2$, each row of $W$ divided by its sum, and beside it
the topics of LDA, the next method, with $\alpha = \beta = \frac12$:

| | tail | walk | bark | leaf | root |
|---|---:|---:|---:|---:|---:|
| NMF, topic 1 | 0.38 | 0.38 | 0.23 | 0.00 | 0.02 |
| NMF, topic 2 | 0.01 | 0.01 | 0.21 | 0.46 | 0.31 |
| LDA, topic 1 | 0.35 | 0.35 | 0.23 | 0.03 | 0.04 |
| LDA, topic 2 | 0.05 | 0.05 | 0.22 | 0.39 | 0.30 |

The word *bark* is in both topics, with about the same weight, and letter 6 has 0.51 of the first. Of a sum of
squares of 28, the two centres of k-means leave 4.000, and NMF leaves 2.504, the same three decimals as the SVD
of rank 2, which leaves the least possible. On this table the restriction costs almost nothing; in general NMF
can come close to the SVD and never beat it.

### Latent Dirichlet allocation

LDA tells how the letters were written. With $K$ topics and $V$ words:

1. each topic $k$ has its probabilities of words, $\phi_k \sim \mathrm{Dirichlet}(\beta)$;
2. each text $d$ has its probabilities of topics, $\theta_d \sim \mathrm{Dirichlet}(\alpha)$;
3. each word of the text draws a topic $z \sim \theta_d$, and then the word from $\phi_z$.

A Dirichlet draws a list of probabilities, as the [Beta](../../self-study/notes/bayesian-updating.md) draws one,
and small $\alpha$ and $\beta$ prefer lists with a few large entries: texts with few topics, and topics with few
words. It is the mixture again, with one step more: in a mixture a whole text has one component, and here each
word has its own.

```mermaid
flowchart LR
    A["alpha"] --> T["topics of the text, theta"]
    T --> Z["topic of the word, z"]
    Z --> W["word"]
    P["words of the topic, phi"] --> W
    B["beta"] --> P
```

Only the words are seen. The posterior has no closed form, and two roads lead near it. **Variational inference**
is an EM with a simpler family of distributions, and it is the one of scikit-learn, with which the table was
made. The **collapsed Gibbs sampler** (Griffiths and Steyvers) integrates $\theta$ and $\phi$ out and draws the
topic of one word at a time, given the topics of all the others:

```math
P(z_i = k \mid \text{the rest}) \;\propto\; (n_{dk} + \alpha) \, \frac{n_{kw} + \beta}{n_k + V\beta} ,
```

where $n_{dk}$ counts the other words of the text in topic $k$, $n_{kw}$ the other copies of this word in topic
$k$, and $n_k$ all the other words in topic $k$. The first factor asks what the text is about, and the second
what the word usually means. It is the
[Gibbs sampling](../../self-study/notes/markov-chain-monte-carlo.md#gibbs-sampling) of another note, on discrete
variables.

### Worked example: one bark

Every word is settled except the *bark* of letter 4, "leaf bark root leaf". The barks of letters 1 to 3 are with
the dogs and the one of letter 5 with the trees, and $\alpha = \beta = \frac12$. The topic of the dogs has 13
words, 3 of them *bark*, and none in this letter. The one of the trees has 8, with 1 *bark*, and 3 in this
letter. So

$$
\text{dogs: } \bigl(0 + \tfrac12\bigr) \frac{3 + \frac12}{13 + \frac52} = 0.113, \qquad
\text{trees: } \bigl(3 + \tfrac12\bigr) \frac{1 + \frac12}{8 + \frac52} = 0.500 ,
$$

and the probability of the trees is $0.500/0.613 = 0.816$. The word says dogs, the company it keeps says trees,
and the company wins.

The [topics of the news collection](../covid-news-topics/README.md) come from this sampler, written there and run
on thousands of articles. [Topic models](topic-models.md) has the details, from the bigrams to the map of the topics.

### Is a topic any good?

The likelihood of held-out text can be estimated, and it does not say whether a person would understand the
topics. The **coherence** tries to: the top words of a good topic appear together. The measure called UMass
takes them in order, with $D(w)$ the number of texts with the word $w$ and $D(w, u)$ with both:

$$
C = \sum_{i=2}^{M} \sum_{j=1}^{i-1} \ln \frac{D(w_i, w_j) + 1}{D(w_j)} .
$$

For *tail, walk, bark*: *tail* is in 4 letters and all 4 have *walk*, 3 have *bark*, and of the 4 with *walk* 3
have *bark*, so $C = \ln\frac54 + \ln\frac44 + \ln\frac44 = 0.223$. For the mixed *tail, leaf, bark* it is
$\ln\frac24 + \ln\frac44 + \ln\frac33 = -0.693$. There are several measures, with other scales, and numbers of
two different ones cannot be compared. The names of the topics are given by a person who reads the words and the
texts, and that is an interpretation.

## From data to a description that holds

```mermaid
flowchart TB
    D[data without answers] --> Q["say what the description is for"]
    Q --> P["features in comparable units, or preprocessed text"]
    P --> M["fit for several k, with several starts"]
    M --> I["inside: inertia, silhouette, BIC, coherence"]
    M --> S["stability: the same groups from other starts and other samples?"]
    M --> O["outside: known labels, or the task that uses it"]
    I --> C{"do they agree?"}
    S --> C
    O --> C
    C -->|no| P
    C -->|yes| N["read examples of each group, name it, and say how it was chosen"]
```

When the description feeds a classifier, the choice becomes easy again: components and topics are one more step
of the pipeline, fitted inside the folds, and
[cross-validation](supervised-learning.md#from-data-to-a-validated-model) chooses $k$ by the score of the
classifier.

## Which one, when

| Method | Reach for it when | Watch for |
|---|---|---|
| [k-means](../../self-study/machine-learning/clustering-and-mixtures/README.md) | many samples, round groups of similar width, speed | scales, the start, one group per sample |
| [Mixture of Gaussians](../../self-study/machine-learning/clustering-and-mixtures/README.md) | long or overlapping groups, probabilities, a density | many parameters in many dimensions, components that collapse |
| [Principal components](../../self-study/machine-learning/clustering-and-mixtures/README.md) | many correlated numbers, a drawing in two dimensions, a step before another model | units, and variance that is not meaning |
| NMF | counts, spectra, pixels: things that add up; a fast topic model | the start, and the scale shared between $Z$ and $W$ |
| LDA | long texts with several subjects, and probabilities of them | short texts, the choice of $K$, $\alpha$ and $\beta$, different runs |
| [Hidden Markov model](../../self-study/bayesian-and-stochastic/hidden-markov-models/README.md) | groups that follow one another in time | the number of states, and the start |

## Common mistakes

- **Believing in the groups because the algorithm gave some.** It always does.
- **Comparing groups by their numbers.** Group 1 of one run may be group 2 of the next. Compare pairs, or match
  the centres.
- **Forgetting the units.** Slices in grams would decide everything.
- **Taking a component for a cause.** It is a direction in which things vary together.
- **Reading one run of a topic model.** Try other seeds, and keep what comes back.
- **Choosing $k$ by the labels and then reporting the agreement with the same labels.**

## Check yourself

1. Start k-means at Dalva and Farofa. Which groups does it end in, and with which $J$?
2. With variance 1 instead of 4, what is the share of the first group in Cacau?
3. Why is the determinant of $S$ equal to the product of the two variances of the components?
4. In the Gibbs step, about how many words of letter 4 would have to be with the dogs for *bark* to go with
   them?
5. Compute the UMass coherence of *leaf, root, bark*. Check with `unsupervised.coherence`.
6. Add the letter "bark bark bark". What would k-means, NMF and LDA say of it?

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapter
  14: clusters, principal components and NMF.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 9 for mixtures and EM, and 12
  for principal components.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Mixtures, and topic models with
  their samplers.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Chapters 16 and 18: clusters of texts and latent semantic indexing.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 211–218,
  1936.
- DEERWESTER, S. et al. Indexing by latent semantic analysis. Journal of the American Society for Information
  Science, 41(6), 391–407, 1990.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401,
  788–791, 1999.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. Proceedings of the National Academy of Sciences,
  101(suppl. 1), 5228–5235, 2004. The collapsed Gibbs sampler of LDA.
- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 77–84, 2012. An introduction to LDA
  by one of its authors.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM 2015, 399–408. UMass
  and the others, compared with people.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2, 193–218, 1985. The adjusted Rand
  index.
- scikit-learn 1.9: Decomposing signals in components. NMF and the variational inference of LDA.

The ISBNs, DOIs and links are in the [machine learning references](../../docs/references/machine-learning.md).
