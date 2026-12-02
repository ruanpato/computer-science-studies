**English** · [Português](README.pt-BR.md)

# Inverted index for Portuguese

`ptindex` turns texts in Portuguese into terms and builds a positional inverted index from them. The analysis
knows the pronouns attached to verbs, the stopwords and the RSLP stemmer. The index answers words and phrases
in milliseconds, is saved in a documented format, and is a package that other works import, as the [retrieval
models](../retrieval-models/README.md) do.

| | |
|---|---|
| Area | [Information retrieval](../README.md) |
| Language and tools | Python 3.12 or newer, standard library only; NLTK 3.10 as the reference of the stemmer; ruff; unittest |
| Runs in | `python` |

Python keeps the index next to the [text preprocessing](../../machine-learning/covid-news-preprocessing/README.md)
and the [natural language processing](../../self-study/nlp/README.md) works of this repository, and next to
NLTK, against which the stemmer is checked.

## What it asks

A text pipeline and an index for a public collection in Portuguese.

- check the licence of the collection, keep it out of the repository and fetch it with a script that checks
  its checksum;
- cut the text into tokens and normalise them, with the accents and the capital letters of Portuguese;
- remove the stopwords and stem the other words with the RSLP algorithm;
- build an inverted index whose posting lists have, for each term, the documents and the positions;
- save the index and load it again, in a format that is written down;
- answer queries of one word and phrases, the latter from the positions;
- test the tokens and the stems on sentences written by hand, and the index against a linear scan of the
  collection, on random queries.

## How to run

### The data

Three files are fetched once, from the root of the repository, with the script that checks their SHA-256:

```sh
uv run tools/fetch_dataset.py juristcu-documents rslp-portuguese portuguese-stopwords
```

| Name | What it is | Bytes | Licence |
|---|---|---:|---|
| `juristcu-documents` | `doc.csv` of JurisTCU: 16,045 statements of the case law of the Brazilian Federal Court of Accounts, each with the excerpt of the decision it comes from | 94,482,415 | CC BY 4.0 |
| `rslp-portuguese` | the 242 rules of RSLP, as Apache Lucene 10.5.2 distributes them | 12,300 | Apache-2.0 |
| `portuguese-stopwords` | the 203 stopwords of the Snowball project, as Lucene distributes them | 4,589 | BSD-3-Clause |

They land in `data/`, which Git ignores, and the program checks the SHA-256 again before reading them.
[Datasets](../../docs/datasets.md) has the sources and the terms. The decisions are public and name real
people, so this repository shows only identifiers and counts of them, never their text.

Without the files, `--sample` uses the [gazette of Brejo](samples/brejo-gazette.csv), fourteen invented acts of
a town ruled by capybaras, with [a few rules](samples/mini-rules.rslp) and
[stopwords](samples/mini-stopwords.txt) written by hand. The tests and the demo need nothing else.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run information-retrieval/inverted-index test                        # ruff and every test
./run information-retrieval/inverted-index demo                        # seven scenes, without input
./run information-retrieval/inverted-index run build                   # write data/juristcu-index/
./run information-retrieval/inverted-index run lookup licitacao        # a word
./run information-retrieval/inverted-index run lookup "restos a pagar" --show 2   # a phrase, with passages
./run information-retrieval/inverted-index run postings acórdão        # a posting list
./run information-retrieval/inverted-index run stem licitações         # the rules RSLP applies
./run information-retrieval/inverted-index run analyse "Comprá-los-ão sem licitação?"
./run information-retrieval/inverted-index run describe                # the vocabulary and Zipf's law
./run information-retrieval/inverted-index run stats                   # list lengths and the three codes
./run information-retrieval/inverted-index run compare                 # the stemmer against NLTK
./run information-retrieval/inverted-index run check                   # random queries against a linear scan
./run information-retrieval/inverted-index shell                       # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--sample`, and
`--no-color` before the name of the command (or the `NO_COLOR` variable) turns the colours off.
`python -m ptindex --help` lists everything.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install nltk` for `compare` and ruff for the format and lint checks | `python3 -m ptindex build`, `python3 -m ptindex demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project python -m ptindex build` and the same with `-m unittest discover -s tests -v` |

Every command of this README ran in the container (Python 3.14.10, NLTK 3.10.4, ruff 0.17.6). On Windows the
tests also ran natively with `uv` and Python 3.12, without NLTK, so the three comparisons with it were skipped.
Linux and macOS were not tried natively.

### Example

A phrase on the whole collection, typed without accents (`run lookup "fiscalizacao de contratos" --limit 3`):

```text
phrase: fiscal +2:contrat; "fiscalizacao" read as "fiscalização"; not indexed: de
229 documents, 390 occurrences, in 16.0 ms
document  times  positions
--------  -----  ---------
50096         1  960
54815         1  473
54797         1  598
... 226 more; --limit N shows more of them
```

A phrase on the gazette, with the passage (`run lookup --sample "restos a pagar" --show 1`):

```text
phrase: rest +2:pag; not indexed: a
1 document, 1 occurrence
document  times  positions
--------  -----  ---------
B-06          1  1

B-06
  Os [restos] a [pagar] do baile da terceira idade serão pagos em bolo de...
```

## The pipeline

```mermaid
flowchart LR
    CSV[(doc.csv)] -->|collection.py| T[text without HTML]
    T -->|text.py| K[tokens at positions]
    K -->|stopwords.py| S[words with content]
    S -->|rslp.py| R[stems]
    R -->|analysis.py| M[terms without accents]
    M -->|index.py, codes.py| I[posting lists]
    I -->|storage.py| D[(folder of the index)]
    D --> Q[query.py: words and phrases]
```

| Step | What it does | Tokens | Distinct |
|---|---|---:|---:|
| pieces as written | the text cut at spaces and punctuation | 11,780,315 | 102,364 |
| tokens in lower case | hyphens, clitics, elisions and numbers resolved | 11,876,183 | 77,161 |
| without stopwords and clitics | what is indexed | 7,353,795 | 76,989 |
| accents folded, without a stemmer | for comparison | 7,353,795 | 76,102 |
| stemmed, then folded: the terms | what the index has | 7,353,795 | 44,303 |

The figures are of both fields of JurisTCU and come from `run describe`. The stopwords take 38% of the tokens
and almost none of the vocabulary; the stemmer takes 42% of the vocabulary and no tokens.

The tokeniser has five decisions of its own for Portuguese: "comprá-los" is the verb "comprar" and the pronoun
"los"; "far-se-á" is "fará" and "se"; "caixa d'água" is the same phrase as "caixa de água"; "guarda-chuva" is
two tokens; and "8.666/93" is the numbers 8666 and 93. Every token takes a position, also the ones that are
not indexed.

## The index on disk

An index is a folder with eight files. The text files are UTF-8, have no header, and separate the columns
with tabs.

| File | What it holds |
|---|---|
| `manifest.json` | the format and its version, the code of the lists, the field and the collection indexed, the counts, and the size and SHA-256 of every other file; it is written last |
| `documents.tsv` | one line per document, in the order of their numbers, from 0: its key and the number of indexed tokens |
| `terms.tsv` | one line per term, in alphabetical order: the term, the documents with it, its occurrences, and the place and size in bytes of its list in `postings.bin` and of its list in `positions.bin` |
| `postings.bin` | for each document of a term, two numbers: the gap to the previous document and the occurrences |
| `positions.bin` | for each of those documents, the gaps between the positions of the term |
| `accents.tsv` | a word without accents and the accented form the collection uses for it |
| `rules.rslp`, `stopwords.txt` | copies of the files of the analysis, so that the queries are analysed as the documents were |

Gaps start at 1: the first document has the gap of its number plus 1, and the first position in each document
has the gap of the position plus 1. The numbers are in one of three codes (`--codec`):

- `vbyte`, the default: seven bits per byte, the most significant first, and the high bit set in the last byte
  of each number;
- `gamma`: the Elias gamma code, with zeros at the end of each list up to a whole byte;
- `raw`: 32 bits each, little-endian.

The first token of the second field of a document comes 100 positions after the last one of the first field.
Reading a folder checks every file against the manifest and refuses a folder that was changed or not finished.

### From another program

With this folder in `PYTHONPATH`:

```python
from pathlib import Path

from ptindex.analysis import read_analyzer
from ptindex.index import IndexBuilder
from ptindex.query import lookup
from ptindex.storage import load

index = load(Path("data/juristcu-index"))
postings = index.postings("licit")  # postings.docs and postings.tfs, in the same order
index.lengths, index.keys, index.df("licit")
query, matches = lookup(index, "restos a pagar")

analyzer = read_analyzer(Path("portuguese.rslp"), Path("portuguese_stop.txt"))
builder = IndexBuilder(analyzer)
builder.add("a-key", ["Um título", "Um texto"])
other = builder.finish()
```

## Concepts

- **Analysis**: the function from a text to terms, the same for documents and queries.
- **RSLP**: a suffix stripper with 242 rules in seven steps; each step applies the first rule that fits.
- **Positional inverted index**: for each term, the documents that contain it and the positions. A word is
  answered in time proportional to its list, not to the collection.
- **Phrase query**: an intersection of the lists, the shortest first, and then of the positions moved back by
  the distance of each word.
- **Gap codes**: sorted lists are stored as differences, which are small and take one byte or a few bits.

The full explanation is in [Text analysis and the inverted index](../notes/inverted-index.md), with worked
examples that a test checks.

## Results

Measured on both fields of JurisTCU, in the container, on one core.

**Building.** 16,045 documents, 44,303 terms, 3,712,591 postings and 7,353,795 positions in about 27 s, 190 MB
of memory at most. The folder has 21.8 MB, for 75.5 million characters of text. The statements alone take about 8 s, most of
them to read the CSV file.

**The codes** (`run stats`), in bytes:

| Code | Postings | Positions | Both | Of raw |
|---|---:|---:|---:|---:|
| `raw` | 29,700,728 | 29,415,180 | 59,115,908 | 100.0% |
| `vbyte` | 7,650,668 | 12,375,660 | 20,026,328 | 33.9% |
| `gamma` | 3,438,945 | 13,876,697 | 17,315,642 | 29.3% |

Gamma more than halves the postings, whose numbers are mostly small, and loses on the positions, whose gaps are larger.

**The stemmer against NLTK** (`run compare`), on the 51,249 distinct words of letters of the collection. NLTK
reads the same rules from files that the program writes for it.

- With the rules read as NLTK reads them, there are no differences: both programs give the same stem for
  every word.
- With the rules read as their file says, 616 words (1.2%) have another stem, accents aside. NLTK runs the
  feminine and the augmentative before the adverb, and takes every exception as a whole word, while the file
  says that in some steps an exception is an ending that protects every word that has it. For example,
  "devidamente" gives `dev` here and `devid` there, and "política" gives `politic` here and `polit` there.

**The index against a linear scan** (`run check`): 100 random queries on both fields and 400 on the statements,
half of them phrases, give the same documents and positions as reading everything.

**Zipf's law** (`run describe`): the frequency of the word at rank $r$ is near $2{,}533{,}888 / r^{1.19}$. Half of
the terms (22,526) are in a single document.

## Tests

`run test` runs ruff and the tests of `tests/` with unittest:

- `test_text.py`: tokens of hand-written sentences, with their places in the text;
- `test_rslp.py`: the rule file and its errors, known stems, and the comparison with NLTK on 20,000 random
  words and, when the data was fetched, on every word of the statements;
- `test_codes.py`: known bytes, round trips of random lists, and damaged data;
- `test_index.py`: posting lists and phrases that can be read, and random queries on 60 random collections, on
  the gazette and, when the data was fetched, on the 16,045 statements, each compared with the linear scan;
- `test_storage.py`: a saved index comes back the same in every code, and a changed folder is refused;
- `test_note.py`: the worked examples of the concept note, in both languages;
- `test_cli.py`: the commands from end to end and the whole demo.

Without the fetched files, the four tests that read them are skipped and the rest passes.

```sh
./run information-retrieval/inverted-index test
```

A failure prints the output of the check that failed; `build/unit.txt` keeps the last run of the tests.

## Limitations

- The index is built in memory and never updated: a new document means a new index.
- A stopword in a phrase matches any word in that place: "restos a pagar" also finds "restos não pagar".
- "não" is a stopword, so a negation cannot be searched.
- A comma between digits is always a decimal comma: "artigos 1,2" has the number 1,2.
- The pronoun after a hyphen is recognised by its form, so "mão-a-mão" loses its "a" as if it were a pronoun. The
  restored infinitive is a guess from the last vowel.
- RSLP is rough: "livro" and "livre" share a stem, and "ação" and "ações" do not.
- Accents are restored word by word, from the frequencies of the collection, without looking at the context.
- The excerpts are the text of decisions as published, with headings such as "Voto:" that become terms found in
  most documents.
- The rules of RSLP come from the file of Lucene. The paper was not read, so differences between both are not
  known.

## Beyond the assignment

- The index compressed with variable-byte and Elias gamma codes, and the size saved: `run stats`,
  `run build --codec gamma`.
- Statistics of the index and of the vocabulary, with a Zipf plot in the terminal: `run stats`, `run describe`.
- The stemmer compared with NLTK's on every word of the collection: `run compare`.
- The path of a word through the rules, and a posting list with its gaps and bytes: `run stem`, `run postings`.
- Accents restored in queries: `run lookup licitacao`.
- Pronouns attached to verbs and inside them: `run analyse "Comprá-los-ão"`.

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- BAEZA-YATES, Ricardo; RIBEIRO-NETO, Berthier. Modern Information Retrieval: the concepts and technology behind
  search. 2. ed. New York: Addison Wesley, 2011.
- ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: Proceedings Eighth Symposium on
  String Processing and Information Retrieval, 186–193. IEEE, 2001.
- ELIAS, P. Universal codeword sets and representations of the integers. IEEE Transactions on Information Theory,
  21(2), 194–203, 1975.
- FERNANDES, Leandro Carísio et al. JurisTCU: a Brazilian Portuguese information retrieval dataset with query
  relevance judgments. Language Resources and Evaluation, 60(1), 2026.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
