**English** · [Português](text-preprocessing.pt-BR.md)

# Text preprocessing

Before a program can count, compare or group texts, it has to decide what the units of a text are and which
of them matter. Preprocessing turns a text into a list of terms: it cuts the text into tokens, folds the
forms that mean the same thing, drops the words that carry grammar rather than content and brings each word
back to its dictionary form. Every later step, from a bag of words to a topic model, sees only what this
stage keeps.

**Before reading:** regular expressions, and what a bag of words is (see
[Text classification](../../self-study/notes/text-classification.md)).
**In this repository:** [preprocessing of a COVID-19 news collection](../covid-news-preprocessing/README.md),
whose pipeline every example below comes from.

## Tokens

A **token** is one occurrence of a unit of text: a word, a number, a punctuation mark. A **type** is a
distinct token: in "the duck saw the pond" there are five tokens and four types. With $N$ the number of
tokens of a collection and $V$ its number of types, each step of the pipeline lowers $N$, $V$ or both.

Cutting at spaces is not enough. "pond." keeps its period, "don't" is two words of grammar in one,
"COVID-19" and "care-worker" are single words with a hyphen inside, "U.S." is one word with two periods, and
"1,250" is a number. A tokenizer is a list of patterns tried in order at each position of the text; the
first that matches gives the token and its **kind**.

### How it works

1. **Normalise** the characters that only change how a text looks. Unicode's NFKC form turns the no-break
   space into a space and the ellipsis into three periods; zero-width characters and soft hyphens are
   removed; curly quotes become straight ones, so that "Canada’s" and "Canada's" give the same tokens.
2. **Match** at each position, in this order: an address (`https://…`, `www.…`), an e-mail address, a
   handle (`@name`), capital initials with periods ("U.S."), a number with inner points or commas, a word
   (letters and digits joined by inner hyphens or apostrophes, with at least one letter), and any other
   character as punctuation.
3. **Split clitics**: a word that ends in an English contraction or possessive becomes two tokens, "don't"
   → "do" + "n't", "Canada's" → "Canada" + "'s". Three negatives get their verb back: "can't" → "can",
   "won't" → "will", "shan't" → "shall".
4. **Mark acronyms**: a word whose letters are all capitals, at least two of them ("WHO", "PPE",
   "COVID-19"), or capital initials, which lose their periods ("U.S." → "US").

### Worked example

The sentence below goes through the five steps of the pipeline. The lemmas are the same with WordNet 3.0
and with the sample lexicon of the work.

```text
original      The WHO said U.S. cases weren't rising… but the hospitals’ nurses were testing 1,250 masks!
tokens        The WHO said US cases were n't rising . . . but the hospitals ' nurses were testing 1,250 masks !
lower case    the who said us cases were n't rising . . . but the hospitals ' nurses were testing 1,250 masks !
words         the who said us cases were n't rising but the hospitals nurses were testing masks
no stopwords  who said us cases rising hospitals nurses testing masks
lemmas        who say us case rise hospital nurse testing mask
```

Twenty-one tokens become nine lemmas. The ellipsis became three periods, "weren't" two tokens, and the
apostrophe after "hospitals" is punctuation because no letter follows it. "WHO" and "US" survive the
stopwords because they are acronyms; "who" and "us" as pronouns would not.

### Cost

One pass over the text: each position tries a fixed number of patterns, so tokenising a text of $n$
characters takes $O(n)$ time. The 5,142 articles of the CBC collection, 4.7 million tokens, are tokenised,
filtered and lemmatised in about 16 seconds in the container.

### In the code

`newsprep/text.py`: `normalize`, the pattern `PIECE`, `split_clitic` and `tokenize`.

## Case folding

Folding every token to lower case makes "Health", "health" and "HEALTH" one type. It is the cheapest
reduction of the vocabulary and the one that loses most silently: "Wales" becomes "wales", which the
lemmatiser then reads as the plural of "wale", and "US" would become the pronoun "us". The pipeline folds
acronyms too, but keeps their kind, so the next steps leave them alone.

On the CBC collection, folding case takes the vocabulary from 68,487 to 60,267 types, 12.0% fewer.

## Stopwords

**Stopwords** are the words that hold a sentence together without saying what it is about: articles,
pronouns, prepositions, auxiliary verbs. They are the most frequent words of any collection, so removing
them shrinks the number of tokens a lot and the number of types very little. With $N_\text{words}$ the tokens
before the list is applied and $N_\text{content}$ after it, the share removed is

$$
s = 1 - \frac{N_\text{content}}{N_\text{words}} = 1 - \frac{2\,143\,647}{4\,102\,297} \approx 0.477
$$

on the CBC collection: almost half of the words go, while the vocabulary loses 265 of its 53,526 types.

A stopword list is a choice, not a fact of the language. The pipeline uses the 318 English words of
scikit-learn, which ships with the library, plus the seven clitics the tokenizer splits off. scikit-learn's
own documentation warns that the list has known issues; Nothman, Qin and Yurchak compared the lists of
free software packages and found that they disagree widely and hold surprising entries. This list removes
"fire", "bill", "system" and "interest", and common verbs such as "call", "give", "go", "keep", "move" and
"take". Single letters are removed too.

The list is applied twice: to the words, and again to the lemmas, because lemmatisation can turn a word
that is not on the list into one that is ("went" → "go", "been" → "be").

## Stemming and lemmatisation

Both bring the forms of a word together. A **stemmer** cuts suffixes by rules and does not need the result
to be a word; Porter's algorithm, the best known, strips suffixes in steps that look at the shape of what
remains. A **lemmatiser** returns the **lemma**, the form a dictionary lists, and needs a dictionary to do
it. NLTK's Porter stemmer and the lemmatiser of this work, on the same words:

| Word | Porter stem | Lemma |
|---|---|---|
| studies | studi | study |
| universities | univers | university |
| was | wa | be |
| hospitalized | hospit | hospitalize |
| better | better | good |

A stem is enough to count, but a lemma can be read, and the topics of a later step are lists of words
someone has to label.

### morphy

WordNet is a lexical database of English that lists the lemmas of nouns, verbs, adjectives and adverbs in
one index file per part of speech, and the irregular forms in one **exception list** per part of speech
("mice mouse", "went go"). Its **morphy** algorithm finds the lemmas of a word $w$ for one part of speech
$p$. With $L_p$ the lemmas of $p$, $E_p$ its exception list and $R_p$ its **rules of detachment**, each a
suffix and what replaces it:

| Part of speech | Rules (suffix → ending) |
|---|---|
| noun | s → ∅, ses → s, ves → f, xes → x, zes → z, ches → ch, shes → sh, men → man, ies → y |
| verb | s → ∅, ies → y, es → e, es → ∅, ed → e, ed → ∅, ing → e, ing → ∅ |
| adjective | er → ∅, est → ∅, er → e, est → e |
| adverb | none |

the candidates are

$$
C_p(w) =
\begin{cases}
\{w\} \cup E_p(w) & \text{if } w \text{ is in } E_p,\\
\{w\} \cup \{\, u r : w = u s,\ (s \to r) \in R_p \,\} & \text{otherwise,}
\end{cases}
$$

and the lemmas are the candidates that WordNet lists for that part of speech, $C_p(w) \cap L_p$, in the
order they were made. The rules are applied once: "knives" gives "knif" by ves → f, which is not a noun, and
morphy stops there; "knives" is found because the noun exception list holds "knives knife".

```text
morphy(w, p):
    if w in exceptions[p]: forms = [w] + exceptions[p][w]
    else:                  forms = [w] + [w without s, plus r  for (s, r) in rules[p] if w ends with s]
    return the forms, without repeats, that index[p] lists
```

This is the single-word part of WordNet's morphy, as NLTK 3.10 implements it; WordNet's own library also
handles collocations, hyphens and nouns in "-ful". The work compares its morphy with NLTK's on more than
300,000 pairs of a word and a part of speech, and finds no difference.

### Choosing a part of speech

morphy needs the part of speech, and a word alone does not have one: "leaves" is a noun in "the leaves
fell" and a verb in "she leaves at noon". A part-of-speech tagger would decide from the sentence; without
one, the lemmatiser looks at all four parts of speech and picks the lemma whose word has the most **tagged
senses**, the number of its senses that were found in the semantic concordances when WordNet was built
(the field `tagsense_cnt` of the index):

$$
\hat\ell(w) = \operatorname*{arg\,max}_{(p,\ c)\ :\ c \in C_p(w) \cap L_p} t_p(c)
$$

with ties going to noun, then verb, adjective and adverb, and then to the shorter lemma. A word that WordNet
does not know is kept as it is; a hyphenated word that it does not know keeps its head and has its last part
lemmatised ("care-workers" → "care-worker").

### Worked example

From WordNet 3.0, with the numbers of tagged senses:

| Word | Candidates | Lemma |
|---|---|---|
| leaves | noun *leaf* 1 and *leave* 2 (exception list), verb *leave* 14 (rule s → ∅) | leave |
| axes | noun *ax* 1 and *axis* 1 (exception list), verb *axe* 0 and *ax* 0 (rules) | ax: a tie, the noun comes first and "ax" is shorter |
| better | noun, verb, adjective and adverb *better*; adjective *good* 14 and *well* 3, adverb *well* 8 (exception lists) | good |
| testing | noun *testing* 3, verb *test* 3 | testing: a tie, the noun comes first |

### Cost

morphy makes at most $1 + |R_p|$ candidates and looks each up in a hash table, so one word costs a few
dictionary lookups. A collection repeats its words, so the lemmatiser keeps a cache from word to lemma: the
CBC collection has 2.1 million content tokens but only 53,261 distinct ones to lemmatise. Reading WordNet's
index and exception files from the archive takes about half a second.

### In the code

`newsprep/lexicon.py`: `RULES`, `Lexicon.morphy`, `best` and `Lemmatizer.decide`;
`tests/test_wordnet.py` compares morphy with NLTK.

## The pipeline as a whole

```mermaid
flowchart LR
    A[field of an article] --> B[normalise and tokenise]
    B --> C[lower case]
    C --> D[keep words, acronyms and clitics]
    D --> E[drop stopwords, keep acronyms]
    E --> F[lemmatise, drop lemmas that are stopwords]
    F --> G[list of lemmas]
```

On the title, description and text of the 5,142 articles kept from the CBC collection:

| Step | Tokens | Types | Types against the step before |
|---|---:|---:|---:|
| tokens | 4,733,476 | 68,487 | |
| lower case | 4,733,476 | 60,267 | −12.0% |
| words | 4,102,297 | 53,526 | −11.2% |
| no stopwords | 2,143,647 | 53,261 | −0.5% |
| lemmas | 2,101,542 | 43,349 | −18.6% |

Stopwords take the tokens; case folding and lemmatisation take the types.

## Common mistakes

- **Lower-casing before looking for acronyms.** "WHO" and "US" become stopwords. Decide the kind of a token
  from its original case, then fold.
- **Lemmatising with the default part of speech.** NLTK's `WordNetLemmatizer.lemmatize` takes the noun by
  default, so "running" comes back unchanged and "was" becomes "wa", which WordNet lists as a noun.
  Pass a part of speech, or choose one as this work does.
- **Removing stopwords only before lemmatising.** "went" is not a stopword and "go" is; check the lemmas too.
- **Trusting a stopword list unread.** Read the list against the collection: a list for one task removes
  words that another task needs.
- **Applying the rules of detachment again and again.** morphy applies them once; repeating them turns
  words into other words that happen to be in the dictionary.

## References

- Jurafsky and Martin, *Speech and Language Processing*, 2nd ed., on words, morphology, tokenisation and
  the Porter stemmer.
- Manning, Raghavan and Schütze, *Introduction to Information Retrieval*, on tokens, stopwords,
  normalisation, stemming and lemmatisation.
- Bird, Klein and Loper, *Natural Language Processing with Python*, chapters 2 and 3, on WordNet,
  stopwords, tokenisation and lemmatisation with NLTK.
- Fellbaum (ed.), *WordNet: An Electronic Lexical Database*, and Miller, "WordNet: a lexical database for
  English".
- Porter, "An algorithm for suffix stripping".
- Nothman, Qin and Yurchak, "Stop Word Lists in Free Open-source Software Packages".

The full entries, with ISBN and DOI, are in the
[machine learning references](../../docs/references/machine-learning.md).
