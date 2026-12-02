**English** · [Português](text-classification.pt-BR.md)

# Text classification

A text classifier reads a piece of text and names its class: positive or negative, spam or not, sport or
politics. The classic recipe has two halves. The first turns each text into a vector of numbers, here a bag
of words or TF-IDF; the second is a linear model on those vectors, here a multinomial Naive Bayes or a
logistic regression. This note builds both halves on a corpus of four texts, shows that both models decide
by adding one weight per word, and says how to measure the result honestly.

**Before reading:** [Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md), which
derives both models, their smoothing and their training, and logarithms.
**In this repository:** the [text classification](../nlp/text-classification/README.md) work, whose tests
check every number of this note.

## From a text to a vector

### Tokens and n-grams

A **tokeniser** cuts the text into tokens. Here a token is a run of letters, which may hold an apostrophe or
a hyphen ("don't", "diz-lhe"), a number, or one of the marks `!` and `?`; everything is folded to lower
case, and other punctuation is dropped. An **n-gram** is a run of $n$ consecutive tokens; unigrams and
bigrams together are the **terms** of a text:

```text
text:     O café é ótimo!
tokens:   o  café  é  ótimo  !
terms:    o  café  é  ótimo  !  "o café"  "café é"  "é ótimo"  "ótimo !"
```

Bigrams keep a little of the word order that a bag of single words throws away: "not good" is a term of
its own.

### The bag of words

The **vocabulary** is the set of terms of the training texts, in a fixed order, here alphabetical. A text
becomes a vector $x$ with one entry per term of the vocabulary: $x_t$ is how many times term $t$ occurs in
it. Terms that training never saw are dropped. Most entries are zero, so the vectors of a corpus are kept
in a **sparse matrix**, which stores only the non-zero entries.

### TF-IDF

A term that appears in nearly every text, such as "o" or "the", says little about any of them. **TF-IDF**
weighs each count $\mathrm{tf}$ by the inverse document frequency of the term,

$$
\mathrm{idf}(t) = \ln \frac{1 + n}{1 + \mathrm{df}(t)} + 1,
$$

where $n$ is the number of training texts and $\mathrm{df}(t)$ the number of them that hold $t$. The ones
inside the fraction act as one extra text holding every term, so no division is by zero; the final $+1$
keeps a term found in every text from vanishing. Each row is then divided by its Euclidean length, so a long
and a short text with the same proportions get the same vector. These are the defaults of scikit-learn's
`TfidfVectorizer`.

### Worked example

Four training texts, unigrams only:

| Text | Class |
|---|---|
| pão bom | positive |
| café bom bom | positive |
| pão ruim | negative |
| café frio | negative |

The vocabulary, in alphabetical order, is *bom, café, frio, pão, ruim*, and the bag of words is

$$
X = \begin{pmatrix}
1 & 0 & 0 & 1 & 0 \\
2 & 1 & 0 & 0 & 0 \\
0 & 0 & 0 & 1 & 1 \\
0 & 1 & 1 & 0 & 0
\end{pmatrix}.
$$

With $n = 4$, the terms in two texts (*bom, café, pão*) get $\mathrm{idf} = \ln(5/3) + 1 = 1.5108$ and the
terms in one (*frio, ruim*) get $\ln(5/2) + 1 = 1.9163$. The row of "pão ruim" is
$(1.5108,\ 1.9163)$ on *pão* and *ruim*; its length is $\sqrt{1.5108^2 + 1.9163^2} = 2.4402$, so its TF-IDF
row is $(0.6191,\ 0.7853)$. The rarer term weighs more.

```mermaid
flowchart LR
    A[text] --> B[tokens]
    B --> C[unigrams and bigrams]
    C --> D["counts x_t<br/>(vocabulary of the training texts)"]
    D --> E["TF-IDF<br/>(idf of the training texts, unit rows)"]
    E --> F[linear model]
    D --> F
    F --> G[class and probability]
```

## Multinomial Naive Bayes on words

Naive Bayes reads a text as words drawn one by one, independently, from a distribution $P(t \mid c)$ that
belongs to its class, and picks the class with the largest posterior:

$$
\hat c = \arg\max_c \Big[\log P(c) + \sum_t x_t \log P(t \mid c)\Big],
\qquad
P(t \mid c) = \frac{N_{ct} + \alpha}{N_c + \alpha |V|},
$$

where $N_{ct}$ is the count of $t$ in the training texts of class $c$, $N_c$ the count of all their terms,
and $\alpha = 1$ is Laplace smoothing, which keeps an unseen pair of term and class from giving probability
zero. The derivation is in [Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md).

### Worked example

In the four texts, the positive class holds *bom* 3 times, *café* once and *pão* once ($N_+ = 5$), and the
negative class holds *café, frio, pão, ruim* once each ($N_- = 4$). With $|V| = 5$:

| Term | $P(t \mid +)$ | $P(t \mid -)$ | $w_t = \ln\frac{P(t \mid +)}{P(t \mid -)}$ |
|---|---|---|---|
| bom | $4/10$ | $1/9$ | $\ln 3.6 = 1.2809$ |
| café | $2/10$ | $2/9$ | $\ln 0.9 = -0.1054$ |
| frio | $1/10$ | $2/9$ | $\ln 0.45 = -0.7985$ |
| pão | $2/10$ | $2/9$ | $\ln 0.9 = -0.1054$ |
| ruim | $1/10$ | $2/9$ | $\ln 0.45 = -0.7985$ |

The classes have two texts each, so the priors cancel. For "café bom" the log-odds of positive is
$-0.1054 + 1.2809 = 1.1756$, and $P(+ \mid \text{café bom}) = 1/(1 + e^{-1.1756}) = 0.7642$. For "pão frio"
it is $-0.1054 - 0.7985 = -0.9039$, and $P(+) = 0.2883$: negative. *café* and *pão* appear once in each
class, yet they lean slightly negative, because the negative texts have fewer words in all and each of their
words gets a larger share.

## Logistic regression on words

Logistic regression models the posterior directly,
$P(+ \mid x) = \sigma(w \cdot x + b) = 1/(1 + e^{-(w \cdot x + b)})$, and chooses $w$ and $b$ that minimise the
cross-entropy of the training labels plus the penalty $\lVert w \rVert^2 / 2C$. It has no closed form: the
weights come from gradient descent. A small $C$ pulls every weight toward zero; a large one lets the model
follow the training texts closely.

## Both models add one weight per term

For two classes, the Naive Bayes log-odds is

```math
\log \frac{P(+ \mid x)}{P(- \mid x)}
= \underbrace{\log \frac{P(+)}{P(-)}}_{b}
+ \sum_t x_t \underbrace{\log \frac{P(t \mid +)}{P(t \mid -)}}_{w_t},
```

the same linear form $w \cdot x + b$ as logistic regression. The two differ in how they choose $w$: Naive Bayes
counts each term on its own, as if the others did not exist (a **generative** model, of how texts are
written); logistic regression fits all weights together to separate the classes (a **discriminative**
model). When two terms always come together, such as "não" and "não gostei", Naive Bayes counts the
evidence twice; logistic regression shares it between them.

The linear form gives an **explanation** of every decision: the contribution of term $t$ to a text is
$x_t w_t$, and the contributions and $b$ add up to the log-odds. The terms with the largest $w_t$ are the
**most informative features** of the positive class, those with the most negative $w_t$ the ones of the
negative class.

## Negation

A bag of words reads "not good" as *not* and *good*, and *good* still pushes toward positive. Bigrams
help a little. A simple rule helps more: add the prefix `not_` to every word between a negation and the next
punctuation mark, so that "not good, but cheap" becomes *not, not_good, but, cheap*. *not_good* is then a
term of its own and learns its own weight. Pang, Lee and Vaithyanathan (2002) used this marking in their
sentiment experiments.

## Measuring honestly

### The baseline

A classifier is only useful if it beats the rule that always answers the larger class of the training
data. On balanced classes that rule gets 50 % right; a model that gets 52 % has learned very little.

### Precision, recall and F1

From the confusion matrix, with TP, FP and FN the true positives, false positives and false negatives of a
class: precision $P = \mathrm{TP}/(\mathrm{TP} + \mathrm{FP})$, recall $R = \mathrm{TP}/(\mathrm{TP} + \mathrm{FN})$ and
$F_1 = 2PR/(P + R)$. The **macro** average takes the mean over the classes, so each class counts the same.

For 4 positive and 6 negative texts, with 3 positives found, 1 missed, and 2 negatives called positive:
positive $P = 3/5$, $R = 3/4$, $F_1 = 2/3$; negative $P = 4/5$, $R = 4/6$, $F_1 = 8/11$; macro $F_1 = 0.6970$;
accuracy $7/10$.

### Held-out text and cross-validation

The score on training texts says how well a model remembers, not how well it generalises, so the scores
come from texts the model never saw. **Stratified** splits keep the share of each class in every part.
In **$k$-fold cross-validation** the texts are cut into $k$ folds; each fold is scored once by a model trained
on the other $k - 1$, and the mean and standard deviation of the $k$ scores are reported.

```mermaid
flowchart TB
    D[all texts] --> S["k stratified folds"]
    S --> R1["fold 1 held out, train on 2..k"]
    S --> R2["fold 2 held out, train on 1, 3..k"]
    S --> Rk["fold k held out, train on 1..k-1"]
    R1 --> M[mean and standard deviation]
    R2 --> M
    Rk --> M
```

The vocabulary and the idf are part of the model: they are fitted on the training part of each split. A
vocabulary built from all the texts would let the test texts decide which terms exist, a quiet leak.

## Common mistakes

- **Fitting the features on everything.** Building the vocabulary or the idf before splitting leaks the
  test texts into training. Fit the features inside each fold.
- **Reading one split as the truth.** On a few hundred test texts one point of accuracy is a handful of
  texts; the spread over folds is often larger than the difference between two models.
- **Tuning on the test part.** Choosing $C$ or $\alpha$ by their test score makes that score optimistic.
  Choose them by cross-validation on the training part, or say that the test score was used.
- **Reading weights as meanings.** A large weight on *battery* says the training reviews of batteries were
  mostly complaints, not that the word is negative.
- **Forgetting the baseline**, and calling 70 % good on data where one class is 70 % of the texts.

## Check yourself

1. In the worked example, why does *café*, found once in each class, lean negative? What happens to its
   weight if a fifth, positive text "bolo" is added?
2. Compute the TF-IDF row of "café bom bom" in the worked example. Why is it the same as the counts divided
   by their length? (Answer: $(0.8944,\ 0.4472)$, since *bom* and *café* have the same idf.)
3. Show that, for two classes, the Naive Bayes decision is $\mathrm{sign}(w \cdot x + b)$, and write $b$.
4. Run `./run self-study/nlp/text-classification run evaluate --sample` and then with `--negation`. Which
   model gains, and which sentences of the sample explain it?
5. Why must the idf be fitted inside each fold of the cross-validation?

## References

- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University Press,
  2008. Chapter 6 for term weighting and TF-IDF, chapter 13 for Naive Bayes on text and the evaluation of
  classifiers.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 4 for generative and
  discriminative linear classifiers.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM,
  18(11), 613–620, 1975. Texts as vectors of weighted terms.
- SPARCK JONES, K. A statistical interpretation of term specificity and its application in retrieval.
  Journal of Documentation, 28(1), 11–21, 1972. The idea behind the inverse document frequency.
- PANG, B.; LEE, L.; VAITHYANATHAN, S. Thumbs up? Sentiment classification using machine learning
  techniques. EMNLP 2002, 79–86. Naive Bayes and other classifiers on unigrams and bigrams of film reviews,
  with negation marking.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
