# Machine learning: references

The books are standard texts on natural language processing and information retrieval, and the
description of WordNet. Each ISBN-13 was found in the records named under "Checked", for the edition given,
and its check digit was computed again; where a record shows only the ISBN-10, the ISBN-13 is that number
with the prefix 978 and a new check digit. Where a record differs from the reference, the table says so. Each
DOI was resolved at doi.org and its metadata read from Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `jurafsky2009` | JURAFSKY, Daniel; MARTIN, James H. Speech and Language Processing: An Introduction to Natural Language Processing, Computational Linguistics, and Speech Recognition. 2. ed. Prentice Hall, 2009. | 978-0-13-187321-6 | 2026-12-01, [Open Library](https://openlibrary.org/isbn/9780131873216) ("Speech and Language Processing (2nd Edition)", 2 edition, Prentice Hall, ISBN-10 0131873210, this ISBN). The record dates the edition December 1, 2006 and names no authors | words, morphology, tokenisation and stemming: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) |
| `manning2008` | MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York: Cambridge University Press, 2008. | 978-0-521-86571-5 | 2026-12-01, [Open Library](https://openlibrary.org/isbn/9780521865715) ("Introduction to information retrieval", the three authors, New York, Cambridge University Press, 2008, ISBN-10 0521865719, this ISBN) | tokens, stopwords, normalisation, stemming and lemmatisation: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) and the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |
| `bird2009` | BIRD, Steven; KLEIN, Ewan; LOPER, Edward. Natural Language Processing with Python: Analyzing Text with the Natural Language Toolkit. Sebastopol: O'Reilly, 2009. | 978-0-596-51649-9 | 2026-12-01, [Open Library](https://openlibrary.org/isbn/9780596516499) (the title and subtitle, Steven Bird, Ewan Klein and Edward Loper, O'Reilly, June 2009, this ISBN; the place is written "Sebastapol"); chapters 2 and 3 read at [nltk.org/book](https://www.nltk.org/book/) | WordNet, stopwords, tokenisation and lemmatisation with NLTK: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) |
| `fellbaum1998` | FELLBAUM, Christiane (ed.). WordNet: An Electronic Lexical Database. Cambridge, Mass.: MIT Press, 1998. | 978-0-262-06197-1 | 2026-12-01, [Open Library](https://openlibrary.org/isbn/026206197X) ("WordNet: an electronic lexical database", edited by Christiane Fellbaum, Cambridge, Mass, MIT Press, 1998, ISBN-10 026206197X; no ISBN-13) | the lexical database the lemmatiser reads: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) and the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `miller1995` | MILLER, George A. WordNet: a lexical database for English. Communications of the ACM, 38(11), 39–41, 1995. | 10.1145/219717.219748 | 2026-12-01, doi.org and Crossref | WordNet: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) |
| `porter1980` | PORTER, M. F. An algorithm for suffix stripping. Program, 14(3), 130–137, 1980. | 10.1108/eb046814 | 2026-12-01, doi.org and Crossref | stemming against lemmatisation: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) |
| `nothman2018` | NOTHMAN, Joel; QIN, Hanmin; YURCHAK, Roman. Stop Word Lists in Free Open-source Software Packages. In: Proceedings of Workshop for NLP Open Source Software (NLP-OSS), 7–12. Association for Computational Linguistics, 2018. | 10.18653/v1/W18-2502 | 2026-12-01, doi.org and Crossref | the stopword list of scikit-learn and its known issues: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) and the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `wordnet-morphy` | PRINCETON UNIVERSITY. morphy(7WN): discussion of WordNet's morphological processing. WordNet 3.0 documentation. | <https://wordnet.princeton.edu/documentation/morphy7wn>, read in its copy in the Internet Archive of 2024 | 2026-12-01, the page (rules of detachment, exception lists, single words, collocations, hyphenation) | the morphy algorithm: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) and the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |
| `sklearn-stop-words` | SCIKIT-LEARN. scikit-learn documentation: 8.2.3.4 Using stop words. | <https://scikit-learn.org/1.9/modules/feature_extraction.html>, the page of scikit-learn 1.9.1, which the `python` image runs | 2026-12-01, the page (the known issues of the English list and the citation of Nothman, Qin and Yurchak) | the stopword list: [Text preprocessing](../../machine-learning/notes/text-preprocessing.md) and the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |
| `nltk-wordnet` | NLTK PROJECT. NLTK 3.10.4: `nltk.corpus.reader.wordnet.WordNetCorpusReader._morphy` and `nltk.stem.WordNetLemmatizer`. | <https://github.com/nltk/nltk/blob/v3.10.4/nltk/corpus/reader/wordnet.py>, tag v3.10.4, the version installed in the `python` image | 2026-12-01, the source installed in the image and the file of the tag (the rules, one pass of them, the exception lists and the shortest lemma) | the reference the morphy of the work is compared with: [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum. This area uses
`cbc-covid-news`, the CBC news collection about COVID-19 (DOI 10.5281/zenodo.4722470), and `wordnet`, the
release WordNet 3.0 of Princeton University.

## Not verified yet

None.
