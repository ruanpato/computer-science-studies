**English** · [Português](ngram-language-models.pt-BR.md)

# N-gram language models

A language model gives a probability to every sentence: "o pato nada na lagoa" should come out far more
likely than "lagoa na nada pato o". The oldest working answer counts short sequences of words, n-grams, in a
large text and reads the probabilities off the counts. This note builds such a model, shows why raw counts
fail on new text, fixes them with Laplace and Kneser-Ney smoothing, and measures the result with perplexity.

**Before reading:** conditional probability, $P(A \mid B) = P(A \cap B)/P(B)$, and logarithms.
**In this repository:** the [n-gram language models](../nlp/ngram-models/README.md), whose tests check every
number of this note.

## From a sentence to a product of predictions

By the chain rule, the probability of a sentence $w_1 w_2 \dots w_m$ is a product of predictions, each word
given everything before it:

$$
P(w_1 \dots w_m) = \prod_{i=1}^{m} P(w_i \mid w_1 \dots w_{i-1}).
$$

Long histories are almost never seen twice, so an **n-gram model** keeps only the last $n - 1$ words, the
**Markov assumption**:

$$
P(w_i \mid w_1 \dots w_{i-1}) \approx P(w_i \mid w_{i-n+1} \dots w_{i-1}).
$$

A unigram model ($n = 1$) ignores the history; a bigram model looks one word back; a trigram model, two.

### Sentence markers

The first word of a sentence has no history, and nothing so far says where a sentence ends. Both are fixed
by padding each sentence with $n - 1$ start markers `<s>` and one end marker `</s>`:

```text
trigram model:  <s> <s> o pato nada </s>
predictions:    P(o | <s> <s>)  P(pato | <s> o)  P(nada | o pato)  P(</s> | pato nada)
```

`</s>` is predicted like any word, so the probabilities of all sentences, of every length, add up to one.
`<s>` is never predicted: it is only ever given.

### The vocabulary

The **targets** are the words a model can predict. Words seen fewer than a minimum number of times in
training are replaced by one token, `<unk>`, which also stands for every word of new text that training never
showed. The vocabulary is then the kept words, `</s>` and `<unk>`, and its size is written $|V|$.

## Counting: maximum likelihood

The estimate that makes the training text most likely is the relative frequency, with $h$ the history of
$n - 1$ words and $c(\cdot)$ a count in the padded training text:

```math
P_{\mathrm{MLE}}(w \mid h) = \frac{c(h\,w)}{c(h)}, \qquad c(h) = \sum_{w} c(h\,w).
```

### Worked example

The corpus has three sentences: *o gato come*, *o pato come*, *o gato dorme*. With bigrams, the vocabulary
is closed (every word is known) and has $|V| = 6$ targets: come, dorme, gato, o, pato and `</s>`.

| Context $h$ | Followers and counts $`c(h\,w)`$ | $c(h)$ |
|---|---|---|
| `<s>` | o 3 | 3 |
| o | gato 2, pato 1 | 3 |
| gato | come 1, dorme 1 | 2 |
| pato | come 1 | 1 |
| come | `</s>` 2 | 2 |
| dorme | `</s>` 1 | 1 |

So $P(\text{pato} \mid \text{o}) = 1/3$ and $P(\text{gato} \mid \text{o}) = 2/3$. The new sentence *o pato
dorme* gets

$$
P = \underbrace{\tfrac{3}{3}}_{o \mid \langle s\rangle}\cdot\underbrace{\tfrac{1}{3}}_{pato \mid o}\cdot
\underbrace{\tfrac{0}{1}}_{dorme \mid pato}\cdot\underbrace{\tfrac{1}{1}}_{\langle/s\rangle \mid dorme} = 0,
$$

because the cat sleeps but the duck was never seen sleeping. One unseen bigram makes the whole sentence
impossible. In a real corpus most bigrams of new text were never seen, so maximum likelihood is useless on
it: the probability has to be **smoothed**, moved from what was seen to what was not.

## Laplace and add-$`k`$ smoothing

Pretend every possible n-gram was seen $`k`$ more times than it was:

```math
P_{\mathrm{add}\text{-}k}(w \mid h) = \frac{c(h\,w) + k}{c(h) + k\,|V|}.
```

$k = 1$ is **Laplace smoothing**. In the example, $P(\text{dorme} \mid \text{pato}) = (0 + 1)/(1 + 6) = 1/7$,
and *o pato dorme* gets

$$
P = \frac{4}{9}\cdot\frac{2}{9}\cdot\frac{1}{7}\cdot\frac{2}{7} = \frac{16}{3969}.
$$

The share of a context that goes to unseen words is $`k\,(|V| - N_{1+}(h\,\cdot))/(c(h) + k|V|)`$, where
$`N_{1+}(h\,\cdot)`$ is the number of different words seen after $h$. With $|V| = 8000$ and a context seen 5
times, Laplace gives more than 99.8% of the probability to words that never followed it. That is why, in
the comparison of the work, Laplace gets *worse* as the order grows; a smaller $`k`$, chosen on validation
text, softens the damage but does not remove it.

## Kneser-Ney smoothing

### Absolute discounting

Counts seen once or twice are inflated by luck; counts of thousands are not. **Absolute discounting**
subtracts the same small number $d$, between 0 and 1, from every count that is not zero, and hands the
total taken, $`d\,N_{1+}(h\,\cdot)`$, to a lower-order distribution $P(w \mid h')$, where $h'$ is $h$ without
its first word:

```math
P(w \mid h) = \frac{\max(c(h\,w) - d,\ 0)}{c(h)} + \frac{d\,N_{1+}(h\,\cdot)}{c(h)}\;P(w \mid h').
```

It sums to one: the first terms add to $`(c(h) - d\,N_{1+}(h\,\cdot))/c(h)`$, and the second to
$`d\,N_{1+}(h\,\cdot)/c(h)`$ times a distribution that sums to one.

### Continuation counts

The lower order matters only when the higher one has little to say. Then the useful question is not how
often a word occurs, but **in how many different contexts** it occurs. "Paulo" is frequent in Brazilian
newspapers, but nearly always after "São"; as a guess after a context never seen, it is poor. Kneser-Ney
replaces the counts of every order below the highest by **continuation counts**:

```math
N_{1+}(\cdot\,h\,w) = \bigl|\{x : c(x\,h\,w) > 0\}\bigr|,
\qquad
P_{\mathrm{cont}}(w \mid h) \text{ uses } N_{1+}(\cdot\,h\,w) \text{ in place of } c(h\,w).
```

For unigrams, $`P_{\mathrm{cont}}(w) \propto N_{1+}(\cdot\,w)`$, the number of different words seen before $w$.

### Interpolated Kneser-Ney

Putting the two ideas together, with $c_{\mathrm{KN}}$ the count at the highest order and the continuation
count below it:

```math
P_{\mathrm{KN}}(w \mid h) = \frac{\max(c_{\mathrm{KN}}(h\,w) - d,\ 0)}{\sum_v c_{\mathrm{KN}}(h\,v)}
+ \frac{d\,\bigl|\{v : c_{\mathrm{KN}}(h\,v) > 0\}\bigr|}{\sum_v c_{\mathrm{KN}}(h\,v)}\;P_{\mathrm{KN}}(w \mid h').
```

The recursion ends in the uniform distribution $1/|V|$, so that a word never seen at all still gets a share.
A context never seen at an order passes everything to the next order down.

```mermaid
flowchart LR
    T["trigram level<br/>counts c(h w)"] -->|"weight d·N1+(h·)/c(h)"| B["bigram level<br/>continuation counts N1+(· h w)"]
    B -->|"weight"| U["unigram level<br/>N1+(· w)"]
    U -->|"weight"| Z["uniform 1/|V|"]
```

### Worked example

Bigrams of the three sentences, $d = 1/2$. The continuation counts are $`N_{1+}(\cdot\,w) = 1`$ for o, gato,
pato and dorme, and 2 for come (after gato and after pato) and `</s>` (after come and after dorme): 8 in all,
over 6 different words. The unigram level is

```math
P_1(w) = \frac{\max(N_{1+}(\cdot\,w) - \tfrac12,\ 0)}{8} + \frac{\tfrac12 \cdot 6}{8}\cdot\frac{1}{6},
\qquad P_1(\text{pato}) = \tfrac{1}{16} + \tfrac{1}{16} = \tfrac18,\quad P_1(\text{come}) = \tfrac{3}{16} + \tfrac{1}{16} = \tfrac14.
```

Then, for *o pato dorme*:

| Prediction | Discounted count | Weight of the lower order | Result |
|---|---|---|---|
| o after `<s>` | $(3 - \frac12)/3 = \frac56$ | $\frac12\cdot\frac13\cdot P_1(o) = \frac{1}{48}$ | $\frac{41}{48}$ |
| pato after o | $(1 - \frac12)/3 = \frac16$ | $\frac12\cdot\frac23\cdot\frac18 = \frac{1}{24}$ | $\frac{5}{24}$ |
| dorme after pato | $0$ | $\frac12\cdot\frac11\cdot\frac18 = \frac{1}{16}$ | $\frac{1}{16}$ |
| `</s>` after dorme | $(1 - \frac12)/1 = \frac12$ | $\frac12\cdot\frac11\cdot\frac14 = \frac18$ | $\frac58$ |

$$
P(\text{o pato dorme}) = \frac{41}{48}\cdot\frac{5}{24}\cdot\frac{1}{16}\cdot\frac{5}{8} = \frac{1025}{147456},
$$

more than Laplace's $16/3969$: Kneser-Ney took less from the bigrams it saw and gave the duck's nap a sensible
share. With trigrams the recursion has one more step: $P(\text{dorme} \mid \text{o gato})$ is
$\frac14 + \frac12 \cdot P(\text{dorme} \mid \text{gato}) = \frac14 + \frac12\cdot\frac{5}{16} = \frac{13}{32}$.

### Backoff

The **backoff** form, the one Kneser and Ney published, keeps the discounted estimate where the n-gram was
seen and uses the lower order *only* where it was not, scaled by a weight $\alpha(h)$ chosen so that the
whole sums to one:

```math
P_{\mathrm{BO}}(w \mid h) =
\begin{cases}
\dfrac{c(h\,w) - d}{c(h)} & \text{if } c(h\,w) > 0,\\[2ex]
\alpha(h)\,P_{\mathrm{BO}}(w \mid h') & \text{otherwise,}
\end{cases}
\qquad
\alpha(h) = \frac{d\,N_{1+}(h\,\cdot)/c(h)}{1 - \sum_{w : c(h\,w) > 0} P_{\mathrm{BO}}(w \mid h')}.
```

After *pato* only *come* was seen: $P(\text{come} \mid \text{pato}) = 1/2$, and
$\alpha = \frac{1/2}{1 - 1/4} = \frac23$, so $P(\text{dorme} \mid \text{pato}) = \frac23\cdot\frac18 = \frac{1}{12}$.
Chen and Goodman's comparison favours the interpolated form, and so does the comparison of the work, at
every order.

### Cost

Counting reads each of the $N$ tokens once per order: $O(nN)$ time, and memory for every distinct n-gram of
every order. One probability walks down the $n$ levels, $O(n)$ dictionary look-ups. A full distribution over
the vocabulary, needed to draw or rank words, is $`O(n\,|V|)`$.

### In the code

`counts.py` pads the sentences and builds, for each order, the table of counts and, below the highest order,
the table of continuation counts (`NgramCounts.continuation`). `models.py` has `MLE`, `AddK` and `Laplace`,
and `KneserNey`, whose `_level_prob` is the recursion above and whose `_alpha_of` is $\alpha(h)$.

## Perplexity

A model is judged by how much probability it gives to text it has not seen. **Perplexity** is that
probability, inverted and normalised by the number $N$ of predicted tokens (every word and every `</s>`):

```math
\mathrm{PP} = P(w_1 \dots w_N)^{-1/N} = \exp\!\Bigl(-\frac{1}{N}\sum_{i=1}^{N} \ln P(w_i \mid h_i)\Bigr) = 2^{H},
```

where $H$ is the cross-entropy in bits per token. A model that spreads its guess evenly over $`k`$ words at
every step has perplexity $`k`$; lower is better, and a single zero makes it infinite.

### Worked example

*o pato dorme* has $N = 4$ predicted tokens. Laplace gives $(3969/16)^{1/4} = \sqrt{15.75} \approx 3.969$,
about 1.99 bits per token; Kneser-Ney gives $(147456/1025)^{1/4} \approx 3.463$, about 1.79 bits; maximum
likelihood gives infinity.

### Choosing $`k`$ and $d$ fairly

The corpus is shuffled with a fixed seed and cut into **training** (80%), **validation** (10%) and **test**
(10%). Counts come from training; $`k`$ and $d$ are the values of a small grid with the lowest perplexity on
validation; the perplexity reported is the one on test, which took no part in any choice.

## Generating text

A model is also a machine for writing: start from the history `<s> … <s>`, draw the next word from
$P(\cdot \mid h)$, shift it into the history, and stop at `</s>`.

```text
history ← (<s>, …, <s>)          n − 1 markers
repeat
    p ← P(· | history) over the vocabulary
    w ← draw from p with the generator of the seed
    if w = </s>: stop
    append w to the sentence and to the history
```

With the same seed the same sentences come out. A maximum likelihood model can only repeat n-grams of the
training text; a smoothed one also invents new combinations, and with trigrams it keeps local grammar but
loses the thread after a few words.

## Letters instead of words

Nothing above needs the units to be words. Over characters, with `_` for the space, a unigram model is the
table of letter frequencies and a bigram model the table of letter pairs: the frequency analysis that breaks
a substitution cipher, which a letter trigram model scores even better. The work
[Breaking the substitution cipher](../../security/breaking-substitution/README.md) does it.

## Common mistakes

- Forgetting `</s>`: the model then gives probability to every prefix, and sentences of all lengths no
  longer add up to one.
- Counting `<s>` as a target, or in $N$: the start is given, not predicted.
- Choosing $`k`$ or $d$ on the test part: the reported perplexity then flatters the model.
- Comparing perplexities computed with different vocabularies: a model with a tiny vocabulary and many
  `<unk>` scores better without being better.
- Using raw counts at the lower orders of Kneser-Ney: that is absolute discounting, not Kneser-Ney.

## Check yourself

1. In the example, what is $P(\text{come} \mid \text{gato})$ with Laplace, and with interpolated Kneser-Ney at
   $d = 1/2$? (Answers: $2/8 = 1/4$ and $\frac14 + \frac12\cdot\frac14 = \frac38$.)
2. Why does the comparison table show Laplace getting worse from bigrams to trigrams, while Kneser-Ney gets
   better?
3. Run `./run self-study/nlp/ngram-models run compare --orders 1 2 3 4` and explain why the 4-gram model is
   not better than the trigram model on this corpus.
4. Run `generate --method mle --order 3 --sample --min-count 1` and find each generated trigram in the sample text.

## References

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. On n-grams,
  smoothing, Kneser-Ney and perplexity.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
  On n-gram models and the estimators for sparse data.
- KNESER, R.; NEY, H. Improved backing-off for M-gram language modeling. ICASSP 1995. The continuation
  counts and the backoff form.
- CHEN, S. F.; GOODMAN, J. An empirical study of smoothing techniques for language modeling. Computer
  Speech & Language, 13(4), 1999. The interpolated form and the comparison of smoothing methods.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
