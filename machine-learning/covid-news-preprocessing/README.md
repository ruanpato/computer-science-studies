**English** · [Português](README.pt-BR.md)

# Preprocessing of a COVID-19 news collection

A pipeline that turns the CBC news collection about COVID-19 into lists of lemmas: it reads the CSV file,
describes its fields, drops what is broken or repeated, and passes the title, description and text of every
article through normalisation, tokenisation, case folding, stopword removal and lemmatisation with WordNet.
The processed collection is written in a documented format for the
[topic extraction](https://github.com/ruanpato/computer-science-studies/issues/102) that comes next, and a
terminal tool shows each step on any article, sentence or word.

| | |
|---|---|
| Area | [Machine learning](../README.md) |
| Language and tools | Python 3.12 or newer; the stopword list of scikit-learn; WordNet 3.0 read from its archive; NLTK 3.10 as the reference of the comparison; ruff; unittest |
| Runs in | `python` |

Python keeps the work next to the [natural language processing](../../self-study/nlp/README.md) and
[machine-learning](../../self-study/machine-learning/README.md) works of this repository, and next to NLTK
and scikit-learn, against which the stopwords and the lemmatiser are checked.

## What it asks

A preprocessing pipeline for a public collection of news articles in English about COVID-19.

- check the licence of the collection, keep it out of the repository and fetch it with a script that checks
  its checksum;
- load the collection and describe its fields and its size;
- tokenise the title, the text and the description, remove the stopwords and lemmatise what remains;
- save the processed collection in a documented format that later steps can read;
- compare raw and processed text on a sample of articles by hand, and record what the comparison shows;
- explain tokenisation, stopwords and lemmatisation;
- test the pipeline on short hand-written texts with known tokens and lemmas, and keep the full run
  reproducible from the download and the checksum.

## How to run

### The collection and WordNet

The collection is "COVID-19 Real News Data of CBC News" on Zenodo (DOI 10.5281/zenodo.4722470), a copy of a
Kaggle dataset that is no longer online: 6,788 articles of cbc.ca crawled in the first months of the
pandemic, in one CSV file of 34,377,157 bytes. The texts belong to CBC. Zenodo labels the copy CC BY 4.0;
the Kaggle original was CC BY-NC-SA 4.0, and that is the licence this repository records (see
[datasets](../../docs/datasets.md)). The lemmatiser reads WordNet 3.0 of Princeton University, an archive of
11,537,239 bytes under the WordNet 3.0 licence. Neither is in the repository: fetch both once, from the root,
with the script that checks their SHA-256:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet    # or: python3 tools/fetch_dataset.py ...
```

They land in `data/cbc-covid-news/` and `data/wordnet/`, which Git ignores; the program checks the SHA-256
again before reading them, and reads WordNet without unpacking it. Without them, `--sample` uses the
[Capybara Courier](samples/capybara-courier.csv), eight invented articles about a valley of capybaras in
the columns of the CBC file, one malformed and one repeated, and `--lexicon sample` uses a
[small lexicon written by hand](samples/mini-lexicon.txt) in the shape of WordNet. The tests and the demo
need neither file; the tests that read them run when they have been fetched.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run machine-learning/covid-news-preprocessing test                   # ruff and every test
./run machine-learning/covid-news-preprocessing demo                   # seven scenes, without input
./run machine-learning/covid-news-preprocessing run describe           # the fields and the size
./run machine-learning/covid-news-preprocessing run process            # write data/cbc-covid-news-processed/
./run machine-learning/covid-news-preprocessing run stats              # tokens and types after each step
./run machine-learning/covid-news-preprocessing run check -n 8         # a random sample, raw beside processed
./run machine-learning/covid-news-preprocessing run show 3165          # one article through every step
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
./run machine-learning/covid-news-preprocessing run lemma leaves axes better
./run machine-learning/covid-news-preprocessing shell                  # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--no-color` (or the
`NO_COLOR` variable), and the ones that read the collection take `--sample` for the invented articles or
`--csv PATH` for another file with the same columns. `--lexicon wordnet|sample` picks the lexicon; by default
WordNet is used when it has been fetched. `python -m newsprep --help` lists everything.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install scikit-learn nltk`; ruff for the format and lint checks | `python3 -m newsprep process`, `python3 -m newsprep demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with scikit-learn --with nltk python -m newsprep process` and the same with `-m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, scikit-learn 1.9.1, NLTK
3.10.4, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through
`uv`, without these libraries.

### Example

A sentence of your own through the five steps, with WordNet (`run text`):

```text
Lexicon: WordNet 3.0 (117,798 nouns, 11,529 verbs, 21,479 adjectives, 4,481 adverbs)
  original
      The capybaras weren't told about the WHO's two-metre rule, so the lifeguards were wearing
      masks.
  tokens (19)
      The capybaras were n't told about the WHO 's two-metre rule , so the lifeguards were wearing
      masks .
  lower case (19)
      the capybaras were n't told about the who 's two-metre rule , so the lifeguards were wearing
      masks .
  words (17)
      the capybaras were n't told about the who 's two-metre rule so the lifeguards were wearing
      masks
  no stopwords (8)
      capybaras told who two-metre rule lifeguards wearing masks
  lemmas (8)
      capybara tell who two-metre rule lifeguard wear mask
  lemmas
      capybaras -> capybara: noun 'capybara' (by a detachment rule), 0 tagged senses
      lifeguards -> lifeguard: noun 'lifeguard' (by a detachment rule), 0 tagged senses
      masks -> mask: noun 'mask' (by a detachment rule), 2 tagged senses
      rule -> rule: noun 'rule', 5 tagged senses
      told -> tell: verb 'tell' (from the exception list), 8 tagged senses
      two-metre -> two-metre: not in WordNet 3.0; kept as it is
      wearing -> wear: verb 'wear' (by a detachment rule), 6 tagged senses; also possible: wearing
```

## The collection

`run describe` reads the file and counts, without printing any text of an article:

| | Count | What |
|---|---:|---|
| data rows | 6,788 | under a header of seven columns: an unnamed row number, `authors`, `title`, `publish_date`, `description`, `text`, `url` |
| malformed | 1 | row 577: pieces of a text stand where the row number and the date should be; dropped |
| duplicates | 1,645 | every field but the row number repeats an earlier row; dropped |
| kept | 5,142 | the articles the pipeline processes |
| same text | 102 | kept: the text repeats a kept article under another title, date or address |
| no authors | 1,715 | kept, with an empty list of authors |
| no url | 1 | kept, with an empty address |

Words per field, split at spaces, over the 5,142 articles kept:

| Field | Empty | Distinct | Min | Median | Max | Total |
|---|---:|---:|---:|---:|---:|---:|
| title | 0 | 4,997 | 2 | 12 | 22 | 59,457 |
| description | 2 | 4,988 | 0 | 29 | 81 | 151,011 |
| text | 0 | 5,040 | 27 | 658 | 5,275 | 3,881,193 |

The dates go from 2012-12-11 to 2020-05-03, but almost every article is from 2020: 163 in January, 306 in
February, 1,782 in March, 2,674 in April and 203 in the first three days of May; 14 come from seven earlier
months. `authors` is written as a Python list of bylines, `publish_date` as `YYYY-MM-DD H:MM`, and the
file uses CRLF line ends with line breaks inside quoted fields.

## The processed collection

`run process` writes three files into `data/cbc-covid-news-processed/`, about 16 seconds for the whole
collection. They are UTF-8 with Unix line ends, and the same input gives the same bytes.

- `documents.jsonl`: one JSON object per article kept, in the order of the CSV file:

  ```json
  {"id": 0, "row": 0, "date": "2020-03-23T09:15", "url": "https://capybara-courier.example/news/hot-springs-1.0001", "title": ["capybara", "valley", "close", "hot", "spring", "covid-19", "case", "rise"], "description": ["mayor", "ask", "resident", "soak", "home"], "text": ["capybara", "valley", "famous", "hot", "spring", "..."]}
  ```

  `id` is the row number the CSV gives the article, `row` its position among the data rows from 0, `date`
  the publication date in ISO 8601, `url` its address, and `title`, `description` and `text` the lemmas of
  each field, in the order of the text. Acronyms are lemmas in lower case ("who" is the organisation, since
  the pronoun is a stopword).
- `vocabulary.tsv`: a header and one line per lemma, with the lemma, the number of documents that hold it
  and its number of occurrences, the most frequent first: 43,349 lemmas, from *say* (58,733 occurrences in
  5,007 documents), *covid-19*, *health*, *people* and *case* down.
- `manifest.json`: the format name (`newsprep/1`), the SHA-256 of the CSV file and of WordNet, the stopword
  list, the steps, the counts of articles kept and dropped, and the tokens and types after each step.

The example above is the first article of the Capybara Courier. To read the files in Python:

```python
import json

with open("data/cbc-covid-news-processed/documents.jsonl", encoding="utf-8") as handle:
    documents = [json.loads(line) for line in handle]
tokens = [d["title"] + d["description"] + d["text"] for d in documents]
```

For the topic extraction: the description repeats the first sentence of the text in many articles, so
joining the three fields counts the lead twice; *say*, *covid-19* and *coronavirus* appear in nearly every
document and may be better treated as stopwords of this collection; and the 102 articles with the same text
are kept, one per address.

## The manual check

`run check -n 8 --seed 66` drew eight articles and printed, for each, the raw and the processed title,
description and start of the text, the tokens dropped by kind, every word the lemmatiser changed and every
word WordNet does not know. What the comparison showed:

- **Tokens.** Contractions and possessives split as expected, numbers, times and percentages left, and
  addresses and handles stayed whole and were dropped. Hyphenated compounds stayed whole, which keeps
  *covid-19*, *self-isolate* and *two-metre* as single terms.
- **Glued words.** In several articles two words were joined with no space where a heading or a paragraph
  ended in the crawled text, a plural noun followed by the first word of the next heading; each became one
  token that WordNet does not know. The pipeline does not split them.
- **Stopwords.** About half of each article went as stopwords. Besides function words, the list took words
  that carry content in news, in the sample *system*, *bill*, *interest*, *serious* and *front*, and verbs
  such as *call*, *find*, *keep*, *move*, *show* and *take*; after lemmatisation it also took their inflected
  forms (*systems*, *details*, *interesting*). Titles such as "Dr." leave *dr*.
- **Lemmas.** Plurals and verb forms came back right (*cases* → *case*, *died* → *die*, *children* →
  *child*, *said* → *say*). Comparatives became their adjective (*best* → *good*, *earlier* → *early*). Without
  a tagger, some words took the wrong part of speech: *according* → *accord*, *interesting* → *interest*,
  *parenting* → *parent*, *deserted* → *desert*; and hyphenated adjectives made from participles lost their
  ending (*long-awaited* → *long-await*).
- **Names.** Names of people and places that WordNet does not know were kept in lower case; a few collided
  with common words, as *Wales* → *wale*.
- **Not in WordNet.** WordNet 3.0 is from 2006: *coronavirus*, *covid-19*, *self-isolation* and
  *telehealth* are not in it and were kept as they are.
- **The collection.** Not every article is about the pandemic: the crawl holds other news of the same weeks,
  and a few older articles.

## Concepts

- **Tokenisation**: an ordered list of patterns tried at each position of the normalised text, each giving
  a token and its kind (word, acronym, clitic, number, address, punctuation); one pass, $O(n)$ in the length
  of the text.
- **Case folding and acronyms**: every token goes to lower case, but words in capitals keep the kind
  *acronym*, so that "WHO" and "US" survive the stopwords that remove "who" and "us".
- **Stopwords**: the 318 English words of scikit-learn and seven clitics, applied to the words and again to
  the lemmas; they remove 47.7% of the tokens and 0.5% of the types of the collection.
- **Lemmatisation**: WordNet's morphy tries the exception list of a part of speech, or else its rules of
  detachment once, and keeps the candidates that WordNet lists; the lemmatiser picks, over the four parts of
  speech, the lemma with the most tagged senses, which takes the types from 53,261 to 43,349.

The full explanation, with worked examples, is in [Text preprocessing](../notes/text-preprocessing.md).

## Tests

`tests/run-tests.sh` runs `ruff format --check`, `ruff check` and the 88 tests of `tests/` with unittest:

- `test_text.py`: normalisation and tokens on hand-written sentences: kinds, clitics, acronyms and initials,
  addresses, handles and numbers;
- `test_lexicon.py`: morphy on a lexicon written in the test (rules applied once and in order, exception
  lists, the word itself), the choice of a lemma and its ties, hyphenated words, and the readers of WordNet's
  index and exception files;
- `test_collection.py`: the CSV reader, the malformed row, the duplicates, the description and the stopword
  list, on the Capybara Courier;
- `test_pipeline.py`: the five steps on sentences with known tokens and lemmas, and the three files on disk:
  their keys, their counts, and the same bytes on a second run;
- `test_note.py`: the worked examples of the concept note, in both languages, against the program;
- `test_cli.py`: every command from end to end, the errors that say what to do, and the demo, which "runs
  without input and every one of its checks passes";
- `test_wordnet.py` (with WordNet fetched): the size of WordNet 3.0, and morphy compared with NLTK 3.10 on
  more than 300,000 pairs of a word and a part of speech, the lemmas and their order equal;
- `test_collection_cbc.py` (with both files fetched): the whole collection read, described and processed,
  with the counts this README and the note report.

A failure prints the test and the difference; `build/unit.txt` keeps the whole run.

```sh
./run machine-learning/covid-news-preprocessing test
```

## Limitations

- There is no part-of-speech tagger: the lemma of a word is chosen by the senses WordNet tagged, not by the
  sentence, so *leaves* is always *leave* and *according* is *accord*.
- WordNet 3.0 does not know the words of the pandemic, nor most names; they are kept as they are, in lower
  case, and a name that looks like a plural can lose its *s*.
- Hyphenated words that WordNet does not know have only their last part lemmatised, which turns adjectives
  made from participles into verbs (*long-awaited* → *long-await*).
- Words glued together in the crawled text are not split.
- The stopword list removes some content words and common verbs and keeps *say*, the most frequent lemma.
- Exact duplicates are dropped, but articles that share only their text are kept.
- Only English is handled: the tokenizer splits English clitics, and the lexicon is English.
- spaCy is not in the `python` image, so its tokens and lemmas are not compared with these.

## Beyond the assignment

- **morphy from WordNet's own files**, compared with NLTK on more than 300,000 pairs: `./run
  machine-learning/covid-news-preprocessing test` (`test_wordnet.py`).
- **A part of speech chosen by tagged senses** instead of the noun that lemmatisers take by default:
  `run lemma leaves testing better` lists every candidate and marks the one chosen.
- **Acronyms kept apart from stopwords**, so the organisation stays while the pronoun goes: `run text "WHO
  told us"`.
- **Vocabulary statistics after each step**, and the most frequent words before and after: `run stats`.
- **A terminal tool to look inside**: `run show <id>` follows one article through every step, `run check`
  prepares the manual check, `run text` and `run lemma` explain any sentence or word.
- **A reproducible output**: the same bytes from the same input, with a manifest that records the checksums
  of the collection and of WordNet.
- **A demonstration in seven scenes**, each with its check: `./run machine-learning/covid-news-preprocessing demo`.

## References

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008.
- BIRD, S.; KLEIN, E.; LOPER, E. Natural Language Processing with Python. O'Reilly, 2009.
- FELLBAUM, C. (ed.). WordNet: An Electronic Lexical Database. MIT Press, 1998.
- MILLER, G. A. WordNet: a lexical database for English. Communications of the ACM, 38(11), 1995.
- PORTER, M. F. An algorithm for suffix stripping. Program, 14(3), 1980.
- NOTHMAN, J.; QIN, H.; YURCHAK, R. Stop Word Lists in Free Open-source Software Packages. NLP-OSS, 2018.
- Princeton University, morphy(7WN); scikit-learn 1.9, Using stop words; NLTK 3.10.4, the WordNet reader.

See the [machine learning references](../../docs/references/machine-learning.md) for the ISBNs, DOIs and
links.
