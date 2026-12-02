**English** · [Português](inverted-index.pt-BR.md)

# Text analysis and the inverted index

A search engine does not read the documents when a question arrives. It reads them once, beforehand, and
writes down for each word the places where it occurs. That table, from words to places, is the inverted
index, and what counts as a word is decided by the analysis of the text. This note follows both, from a
sentence in Portuguese to the bytes of a posting list.

**Before reading:** sorted lists, binary search, binary numbers, and the idea of tokens and stopwords (see
[Text preprocessing](../../machine-learning/notes/text-preprocessing.md), which works on English).
**In this repository:** the [inverted index for Portuguese](../inverted-index/README.md), from which every
example below comes. The examples use the invented gazette of its `samples/` folder, and a test checks them.

## From a text to terms

A **token** is an occurrence of a word in a text. A **term** is what the index stores for it. Two tokens
with the same term are the same word for the search: whoever asks for one finds the other. The analysis is
the function that takes tokens to terms, and it must be the same for the documents and for the queries.

```mermaid
flowchart LR
    A[text] --> B[normalisation]
    B --> C[tokens, each at a position]
    C --> D{stopword<br/>or clitic?}
    D -- yes --> E[position kept, no term]
    D -- no --> F[stem]
    F --> G[accents folded]
    G --> H[term at its position]
```

### What Portuguese asks of a tokeniser

1. **One form of each letter.** Unicode writes "ã" as one character or as "a" followed by a combining tilde.
   The normal form NFKC makes both the same, and turns "1º" into "1o".
2. **Pronouns attached to verbs.** In "comprá-los" the verb is "comprar", which lost its *r* before the
   pronoun *los*. In "far-se-á" the pronoun is inside the verb "fará". Cutting at the hyphens alone would
   give "comprá", "far" and "á", words that no other document has.
3. **Compound words.** "guarda-chuva" becomes two tokens side by side, so that it is found with and without
   the hyphen.
4. **Numbers.** "8.666/93" is the law 8666 of the year 93: the dot separates thousands, the comma separates
   decimals, and the slash separates two numbers.

### Worked example

The sentence "Licitá-los-ão na caixa d'água, conforme a Lei 1.042/2019." has eleven tokens:

| Position | Written | Token | Term |
|---:|---|---|---|
| 0 | Licitá-los-ão | licitarão | `licit` |
| 1 | los | los | clitic |
| 2 | na | na | stopword |
| 3 | caixa | caixa | `caix` |
| 4 | d' | de | stopword |
| 5 | água | água | `agu` |
| 6 | conforme | conforme | `conform` |
| 7 | a | a | stopword |
| 8 | Lei | lei | `lei` |
| 9 | 1.042 | 1042 | `1042` |
| 10 | 2019 | 2019 | `2019` |

Clitics and stopwords have no term, but they keep their positions. Phrases depend on that, as shown below.

### Accents

Readers type "licitacao" when they mean "licitação", and the index folds the accents of its terms. Folding
is not enough when there is a stemmer: RSLP knows the ending "-ação" and does not know "-acao", so "licitação"
would give `licit` and "licitacao" would give another term. The index therefore remembers, for each word
without accents, the accented form that the collection uses, when that form is at least ten times more
frequent. A query word is replaced by it before the analysis. "esta" (this) and "está" (is) are both common,
so nothing is restored there.

### In the code

`normalize()` and `split_piece()` in [`text.py`](../inverted-index/ptindex/text.py), `Analyzer` in
[`analysis.py`](../inverted-index/ptindex/analysis.py) and `accented_forms()` in
[`index.py`](../inverted-index/ptindex/index.py).

## Stemming with RSLP

Stemming cuts the endings of a word so that its inflected and derived forms meet: "licitação", "licitações",
"licitar" and "licitou" all become `licit`. The result does not have to be a word. RSLP (*Removedor de
Sufixos da Língua Portuguesa*) is the suffix stripper that Orengo and Huyck published for Portuguese. It is
a list of rules, and each rule has four parts:

| Part | Example | Meaning |
|---|---|---|
| suffix | `ões` | the ending the word must have |
| shortest stem | `3` | how many letters must remain before it |
| replacement | `ão` | what takes its place, often nothing |
| exceptions | `lápis`, `cais` | words, or endings, that the rule leaves alone |

### How it works

The rules are grouped in seven steps. A step applies the first rule that fits, or none, and the last three
steps are alternatives: once one of them changes the word, the others do not run.

```mermaid
flowchart TD
    P[plural] --> ADV[adverb: -mente] --> F[feminine] --> AUG[augmentative and diminutive] --> N[noun endings]
    N -- changed --> Z[remove the accents]
    N -- nothing fits --> V[verb endings]
    V -- changed --> Z
    V -- nothing fits --> O[final vowel]
    O --> Z
```

### Worked example

With the few rules of the sample file, "licitações" and "licitou" take different paths to the same stem:

| Step | licitações | licitou |
|---|---|---|
| Plural | `-ões` → `ão`: licitação | no rule fits |
| Adverb, feminine, augmentative | no rule fits | no rule fits |
| Noun | `-ação` → nothing: licit | no rule fits |
| Verb | does not run | `-ou` → nothing: licit |
| Accents | licit | licit |

### What goes wrong

A stemmer makes two kinds of mistake, and both come from looking only at the letters:

- **overstemming**: different words meet. With the whole set of rules "livro" (book), "livre" (free) and
  "livrar" (to rid) all become `livr`, and "universo" and "universidade" become `univers`;
- **understemming**: forms of one word stay apart. "ação" gives `acao` and its plural "ações" gives `aco`,
  because the stem before "ões" is too short for the plural rule.

Overstemming brings documents that were not wanted; understemming misses some that were. How much each costs
can only be measured with queries and judgements.

### In the code

`Parser`, `Step.match()` and `Stemmer.trace()` in [`rslp.py`](../inverted-index/ptindex/rslp.py).
`python -m ptindex stem WORD` prints the path of any word.

## The inverted index

Number the documents from 0. For each term $t$ the index has a **posting list**: the documents that contain
it, in order, each with the number of occurrences and their positions. The length of the list is the
**document frequency** $`\mathrm{df}_t`$, and the occurrences in document $`d`$ are the **term frequency**
$`\mathrm{tf}_{t,d}`$.

### How it works

```text
for each document, numbered d = 0, 1, 2, ...
    for each term t at position p of the document
        add p to the positions of t in d
    for each term t found in d
        append (d, tf, positions) to the list of t
```

The documents are read in order, so each list is born sorted and no sorting step is needed.

### Worked example

In the gazette, "capivara" and "capivaras" have the term `capivar`, which occurs in three documents:

| Document | Number | tf | Positions |
|---|---:|---:|---|
| B-01 | 0 | 3 | 1, 117, 132 |
| B-09 | 8 | 2 | 5, 118 |
| B-11 | 10 | 2 | 11, 131 |

The positions above 100 are in the second field of the document: the first token of a field comes 100
positions after the last one of the field before it, so that no phrase runs from one into the other.

### Cost

Building takes time proportional to the number of tokens $N$. A word query reads one list, so it takes time
proportional to $`\mathrm{df}_t`$ instead of $N$: that is the whole point. The index has one posting per pair of
term and document and one position per indexed token.

### In the code

`IndexBuilder.add()` and `Index.positional()` in [`index.py`](../inverted-index/ptindex/index.py).

## Phrases

The documents with the phrase "restos a pagar" are found with two intersections: one of documents, one of
positions.

### How it works

1. Analyse the phrase. "a" is a stopword, so what remains is `rest` at distance 0 and `pag` at distance 2.
2. Intersect the document lists, starting with the shortest, because the result is never longer than it.
3. In each document that remains, move the positions of each term back by its distance and intersect them.
   What is left are the positions where the phrase starts.

### Worked example

The list of `rest` has only document B-06, with positions 1 and 125. The list of `pag` has five documents,
among them B-06, with positions 3, 10 and 129.

| Term | Distance | Positions in B-06 | Moved back |
|---|---:|---|---|
| `rest` | 0 | 1, 125 | **1**, 125 |
| `pag` | 2 | 3, 10, 129 | **1**, 8, 127 |

The phrase starts at position 1: "Os **restos** a **pagar** do baile". At 125 the text says "Os restos do
pudim, a pagar", with both words too far apart, and it is not a match. Had the analysis dropped the stopword
together with its position, "restos pagar" would match too, and so would any text with "restos" and "pagar"
separated by stopwords.

### Cost

With the lists in memory, step 2 takes time proportional to the sum of the lengths of the lists, and step 3
to the number of positions in the documents that remain.

### In the code

`phrase()` in [`query.py`](../inverted-index/ptindex/query.py). Next to it, `linear_scan()` answers the same
question by reading everything, and the tests compare both on random queries.

## Compression

Sorted lists hold large numbers that are close together. Storing the **gaps**, the differences between
neighbours, makes them small, and small numbers can take few bits if the code has no fixed width.

### Worked example

The document numbers of `capivar` are 0, 8 and 10. The first gap is the number plus 1, so that no gap is
zero: 1, 8, 2. Next to each gap comes its tf, so the list to encode is **1 3 8 2 2 2**.

- **Fixed width**: six numbers of 32 bits, 24 bytes.
- **Variable byte**: seven bits of the number in each byte, and the high bit set in the last byte of the
  number. Every number up to 127 takes one byte: `81 83 88 82 82 82`, 6 bytes. A larger number such as 824,
  which is 110 0111000 in binary, takes two: `06 b8`.
- **Elias gamma**: the binary form of the number, with as many zeros before it as it has bits after the
  first. It takes $2\lfloor \log_2 n \rfloor + 1$ bits. Then 1 is `1`, 3 is `011`, 8 is `0001000` and 2 is
  `010`:

```text
 1   3     8       2   2   2     fill
 1  011 0001000   010 010 010    0000     =  b1 09 20, 3 bytes
```

### Choosing a code

Gamma is short for small numbers and long for large ones: 1 takes 1 bit and 1000 takes 19, against 8 and 16
in variable byte. Document gaps are small for common terms, which own most of the postings.
Positions in a long document are further apart. In the index of the JurisTCU collection gamma wins on the
postings (3.4 MB against 7.7 MB) and loses on the positions (13.9 MB against 12.4 MB). Variable byte is also
simpler to decode, because it works on whole bytes, and it is what the index uses by default.

### In the code

[`codes.py`](../inverted-index/ptindex/codes.py). `python -m ptindex stats` measures the three codes on any
index.

## How often words occur

Sort the words of a collection by frequency. **Zipf's law** says that the frequency of the word at rank $r$ is
close to

$$
f(r) = \frac{C}{r^{s}}, \qquad \log f(r) = \log C - s \log r,
$$

with $s$ near 1: a straight line on logarithmic axes. A few words are everywhere and most words are rare. In
JurisTCU the commonest word is 5.7% of the 11.9 million tokens, and half of the 44,303 terms of the index are
in a single document. Two decisions follow. Stopwords are worth removing because a short list of words
owns a large part of the text: there, the stopwords and the clitics are 38% of the tokens. And a posting list must be cheap when it has one entry,
because most do not have many more.

## Common mistakes

- Analysing queries and documents differently. A query that is not stemmed against an index of stems finds
  almost nothing, without any error.
- Folding the accents before stemming: the rules of RSLP are written with accents and stop matching.
- Removing stopwords together with their positions, which makes phrases match texts that do not have them.
- Encoding a gap of zero in gamma, which has no code for it.
- Testing an index only with words that are in it. Words and phrases without matches take other paths.

## Check yourself

1. Why does the search for "restos a pagar" also find "restos não pagar"? Which of its words are indexed?
2. Write 300 in variable byte and in gamma. Which is shorter?
3. Which step of RSLP changes "pastéis", and with which rule? Try `python -m ptindex stem --sample pastéis`.
4. Two terms have posting lists of 10 and 10,000 documents. At most how many documents have both, and which
   list should be read first?
5. What would change in the index if the first token of the second field came right after the last token of
   the first?

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New
  York: Cambridge University Press, 2008. Chapters 1 and 2 for the index, the analysis and positional
  queries, chapter 5 for Zipf's law and both codes.
- ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: Proceedings Eighth Symposium
  on String Processing and Information Retrieval, 186–193. IEEE, 2001. The paper of RSLP.
- ELIAS, P. Universal codeword sets and representations of the integers. IEEE Transactions on Information
  Theory, 21(2), 194–203, 1975. The gamma code.
- ZOBEL, Justin; MOFFAT, Alistair. Inverted files for text search engines. ACM Computing Surveys, 38(2),
  article 6, 2006. A survey of how indexes are built, compressed and queried.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
