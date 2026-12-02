**English** · [Português](part-of-speech-tagging.pt-BR.md)

# Part-of-speech tagging

*O pato não nada nada*: the duck does not swim at all. The first *nada* is a verb, the second a pronoun, and
whoever reads the sentence knows it without thinking. Part-of-speech tagging is giving each word its
grammatical class in its sentence, and a hidden Markov model is the classical way to do it: the words are seen,
the classes are hidden. This note builds that model for Portuguese, with attention to the two things that decide
how good it is: smoothing, and the words never seen.

**Before reading:** [hidden Markov models](hidden-markov-models.md), up to Viterbi, and the
[Beta prior](bayesian-updating.md#the-conjugate-beta-prior) as imagined trials.
**In this repository:** the [part-of-speech tagger](../nlp/pos-tagging/README.md), on the decoder of the
[hidden Markov models](../bayesian-and-stochastic/hidden-markov-models/README.md) work.

## The task

A **tagset** is the list of classes. Universal Dependencies uses the same 17 for every language: nouns (`NOUN`)
and proper nouns (`PROPN`), verbs (`VERB`) and auxiliaries (`AUX`), adjectives, adverbs, determiners,
pronouns, prepositions (`ADP`), two kinds of conjunction, numbers, interjections, particles, punctuation,
symbols, and `X` for the rest. Contractions are split into syntactic words first, so *na lagoa* is three words:
*em*/`ADP` *a*/`DET` *lagoa*/`NOUN`.

Most words have a single class, but the ambiguous ones are the common ones. In the training file of the Bosque
treebank, 2,112 of 21,689 distinct words (in lower case) appear with more than one tag, and those words make up
64.5% of the text. So two questions must be answered at the same time: what does the **word** suggest, and what
does the **context** suggest?

### The baseline

Give each word the tag it had most often in training, and to a word never seen the most frequent tag, `NOUN`.
It ignores the context and is already right for 86.27% of the words of the test file. A tagger is worth what it
adds to that.

## The model

The states are the tags $t_1 \dots t_n$ and the symbols the words $w_1 \dots w_n$. A sentence starts after a
marker and ends in another one, which the last tag must be able to reach:

```math
P(w, t) = \prod_{i=1}^{n} P(t_i \mid t_{i-1})\, P(w_i \mid t_i) \;\cdot\; P(\text{end} \mid t_n),
\qquad t_0 = \text{start}.
```

Here nothing is hidden in training: the corpus has the tags, so learning is counting, and Baum-Welch is not
needed. The tags are hidden only for new sentences, where Viterbi finds the sequence with the largest product.

### Smoothing with a prior

A pair of tags that never came together in training has count zero, and one zero erases the whole sentence. The
cure is the one of the Beta-Binomial model, with more than two outcomes. Start from a prior distribution $p$
worth $s$ imagined observations, and add the counts $n_k$, whose total is $n$:

```math
\hat p_k = \frac{n_k + s\,p_k}{n + s}.
```

This is the mean of a Dirichlet posterior. With many counts it is close to $n_k / n$, and with none it is the
prior. The prior of each context is the estimate of a shorter context: for a transition, the share of each tag
in the whole text. The same formula with another prior and another strength estimates everything below.

### Worked example

Three sentences to learn from:

| | | | |
|---|---|---|---|
| o/`DET` | pato/`NOUN` | nada/`VERB` | |
| o/`DET` | gato/`NOUN` | diz/`VERB` | nada/`PRON` |
| a/`DET` | pata/`NOUN` | nada/`VERB` | |

What should *o gato diz nada* get? The most frequent tag of *nada* is `VERB`, two against one, so the baseline
says it is a verb, and is wrong.

A verb was followed once by a pronoun and twice by the end. The shares over all 13 outcomes, with the three
ends, are 3/13 for `VERB`, 1/13 for `PRON` and 3/13 for the end. With a prior worth $s = 1$:

$$
P(\text{PRON} \mid \text{VERB}) = \frac{1 + 1/13}{3 + 1} = \frac{14}{52}, \quad
P(\text{VERB} \mid \text{VERB}) = \frac{0 + 3/13}{3 + 1} = \frac{3}{52}, \quad
P(\text{end} \mid \text{VERB}) = \frac{2 + 3/13}{4} = \frac{29}{52},
$$

and $P(\text{end} \mid \text{PRON}) = (1 + 3/13)/2 = 8/13$. For the words, use Bayes' rule, which will also serve
for unknown words: $`P(w \mid t) = P(t \mid w)\, P(w) / P(t)`$. The factor $P(w)$ is the same for every tag of
the same word, so the score of a word is $P(t \mid w)/P(t)$. For *nada* it is $(2/3)/(3/10) = 20/9$ as a verb and
$(1/3)/(1/10) = 10/3$ as a pronoun: rarer, but pronouns are rarer still.

The two candidates differ only at the end of the sentence, after *diz*/`VERB`:

$$
\underbrace{\tfrac{14}{52} \cdot \tfrac{10}{3} \cdot \tfrac{8}{13}}_{\text{PRON}} \approx 0.5523
\qquad
\underbrace{\tfrac{3}{52} \cdot \tfrac{20}{9} \cdot \tfrac{29}{52}}_{\text{VERB}} \approx 0.0715.
$$

The pronoun wins by 7.72 to 1. Forward and backward give it a posterior of 0.8854, after all the other
sequences take their share.

```mermaid
flowchart LR
    start(["start"]) --> det["DET<br/>o"] --> noun["NOUN<br/>gato"] --> verb["VERB<br/>diz"]
    verb -->|"14/52"| pron["PRON<br/>nada, 10/3"] -->|"8/13"| fim(["end"])
    verb -->|"3/52"| verb2["VERB<br/>nada, 20/9"] -->|"29/52"| fim
```

### In the code

`postag/smoothing.py`, `with_prior`, is the formula above, and `postag/tagger.py` uses it for the bigrams with
the overall shares as the prior, and for the trigrams with the bigrams as the prior. `HmmTagger.scores` returns
$P(t \mid w)/P(t)$ for each word, and `hmm.viterbi` takes the logarithms.

## Words never seen

About one word in eleven of the test file (9.0%) never appeared in training. The baseline gets 27.82% of them
right. But an unknown word is not a blank:

- **its ending**: *-ção* is a noun, *-mente* an adverb, *-ou* a verb in the past;
- **its shape**: a capital letter inside the sentence says proper noun, and digits say number. A capital in the
  first word says little.

### How it works

The words to come behave like the **rare** words of the training text, not like *de* and *que*. So count only
the words seen at most 10 times, and estimate $P(t \mid \text{form})$ in steps from the general to the
particular, each step being the prior of the next one:

```text
all rare words  ->  rare words with this shape  ->  ... ending in o  ->  in ão  ->  in ção  ->  ... up to 8 letters
```

When an ending was never seen, the estimate stays at the last one that was. If the prior says `NOUN` with 0.4
and is worth 2 observations, and the next ending was seen twice, always in nouns, the estimate becomes
$(2 + 2 \cdot 0.4)/(2 + 2) = 0.7$.

A known word uses the same estimate as *its* prior: its own counts speak louder, and the form helps a word
seen once or twice. There is one path for both cases, and an unknown word is simply a word whose counts are
zero.

### Worked example

A sentence whose words no newspaper ever printed, tagged by the model trained on the treebank:

```text
word         tag    meaning                     P(tag)
O            DET    determiner or article        1.000
marrecólogo  NOUN   noun                         0.963  new word
Anacleto     PROPN  proper noun                  0.877  new word
quaquejou    VERB   verb                         0.998  new word
calmamente   ADV    adverb                       1.000
```

### What each part is worth

Accuracy on the test file of Bosque, 27,604 words of 1,167 sentences:

| Tagger | All words | Known | Unknown | Whole sentences |
|---|---|---|---|---|
| most frequent tag | 86.27% | 92.08% | 27.82% | 11.91% |
| bigram, unknown words as any rare word | 92.08% | 95.08% | 61.92% | 27.93% |
| bigram, with the shape | 93.49% | 95.10% | 77.35% | 34.36% |
| bigram, with the suffix | 93.71% | 95.23% | 78.44% | 35.48% |
| bigram, with both | 94.55% | 95.34% | 86.57% | 39.59% |
| trigram, with both | 94.94% | 95.55% | 88.78% | 43.19% |

With the context and the tags of the rare words alone, more than half of the unknown words are already right.
Shape and suffix help in different places, and together they help more than either. Even at 95% per word, more
than half of the sentences have some mistake: errors add up along a sentence, which is why the last column is
so much lower.

## Two tags of context

A trigram model looks at the two previous tags, $P(t_i \mid t_{i-2}, t_{i-1})$. No new algorithm is needed: make
each state a **pair** of tags $(u, v)$, and let it go only to pairs $(v, t)$ that begin where it ended.

```mermaid
flowchart LR
    a["(start, DET)"] --> b["(DET, NOUN)"] --> c["(NOUN, VERB)"] --> d["(VERB, PRON)"]
```

With $K = 17$ tags there are $K^2 + K = 306$ states, the pairs with the start included. The same Viterbi runs on
the larger table, in which almost all entries are zero. Trigrams are rarer than bigrams, so their prior is the
bigram estimate: a pair of tags never seen falls back to the last one by itself.

### Cost

Viterbi with $N$ states takes $O(N^2)$ per word: $17^2 = 289$ products for bigrams and $306^2 = 93{,}636$ for
pairs. Only $17 \cdot 306 = 5{,}202$ of those are possible, and a decoder written only for trigrams would use
just them.

## Measuring

- **Three parts.** Count on the training file, choose the strengths and the longest suffix on the development
  file, and measure on the test file. Choosing on the test file would measure the choice.
- **Accuracy, and its parts.** The overall number is dominated by punctuation, articles and prepositions. Known
  and unknown words must be told apart.
- **The confusion matrix.** Rows are the real tags and columns those given. Here the largest mistakes are
  between `SCONJ` and `PRON`, 199 of the 1,397 mistakes of the trigram model, and 169 of them are the word
  *que*. *Disse que vem* has a conjunction and *o bolo que vem* a pronoun, and what decides between them is the
  structure of the sentence, beyond two tags of context.
- **The limit of the corpus.** In the training file *nada* appears 57 times and is never a verb: newspapers do
  not write about ducks. The model trained on it tags both words of *não nada nada* as pronouns, while the one
  trained on the sample text, where ducks swim, gets them right.

## Common mistakes

- Using $P(t \mid w)$ as if it were $P(w \mid t)$: without the division by $P(t)$, frequent tags count twice,
  once in the word and once in the transition.
- Estimating the suffixes from all the words: *-e* would look like a preposition, because of *de*.
- Treating *O* at the start of a sentence as a word different from *o*, or any initial capital as a sign of a
  name.
- Reporting only the overall accuracy, or comparing it across tagsets and corpora as if it were the same number.
- Adding the end of the sentence to the counts and forgetting it when decoding, or the other way round.

## Check yourself

1. In the worked example, which tag would *nada* get if the prior of the transitions had a huge strength?
   (Answer: the context would say the same after any tag, and the two candidates would be
   $\frac{1}{13} \cdot \frac{10}{3}$ and $\frac{3}{13} \cdot \frac{20}{9}$, with the same end: the verb.)
2. Why does the baseline get 27.82% of the unknown words right, and not zero?
3. Run `./run self-study/nlp/pos-tagging run tag "Eu canto o canto."` and look for the words that make the
   model unsure.
4. Run `run compare --part dev` and `run compare --part test`. Is the order of the taggers the same? (Answer:
   except for the shape alone and the suffix alone, which change places.)

## References

- BRANTS, T. TnT: a statistical part-of-speech tagger. Proceedings of the Sixth Conference on Applied Natural
  Language Processing, 224–231, 2000. Trigrams of tags, suffixes of rare words by Bayes' rule, and capitals.
- DE MARNEFFE, M.-C. et al. Universal Dependencies. Computational Linguistics, 47(2), 255–308, 2021. The tags and the
  syntactic words.
- RADEMAKER, A. et al. Universal Dependencies for Portuguese. Depling 2017, 197–206. The Bosque treebank.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Tagging with hidden
  Markov models and the treatment of unknown words.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999. Markov
  model taggers and their evaluation.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
