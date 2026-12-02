# Information retrieval: references

The books are standard texts on information retrieval and search engines, and the papers are the ones that
introduced the stemmer, the code and the collection this area uses, with a survey of inverted files. Each
ISBN-13 was found in the records named under "Checked", for the edition given, and its check digit was
computed again. Each DOI was resolved at doi.org and its metadata read from Crossref. The papers were checked
as references; only the passages named under "Checked" were read.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `manning2008` | MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York: Cambridge University Press, 2008. | 978-0-521-86571-5 | 2026-12-02, [Open Library](https://openlibrary.org/isbn/9780521865715) (the title, the three authors, New York, Cambridge University Press, this ISBN) and the [front matter](https://assets.cambridge.org/97805218/65715/frontmatter/9780521865715_frontmatter.pdf) of the publisher (this ISBN, the table of contents) | inverted indexes, positional postings, compression: [Text analysis and the inverted index](../../information-retrieval/notes/inverted-index.md) and the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |
| `baezayates2011` | BAEZA-YATES, Ricardo; RIBEIRO-NETO, Berthier. Modern Information Retrieval: the concepts and technology behind search. 2. ed. New York: Addison Wesley, 2011. | 978-0-321-41691-9 | 2026-12-02, [Open Library](https://openlibrary.org/isbn/9780321416919) (the title and subtitle, both authors, Second edition, New York, Addison Wesley, 2011, this ISBN) and the [site of the book](https://users.dcc.uchile.cl/~rbaeza/mir2ed/contents.php.html) (the chapters: 6, Documents: Languages & Properties; 9, Indexing and Searching) | text properties and indexing: the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `orengo2001` | ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: Proceedings Eighth Symposium on String Processing and Information Retrieval, 186–193. IEEE, 2001. | 10.1109/SPIRE.2001.989755 | 2026-12-02, doi.org and Crossref. The rules and their order were read in the file of Apache Lucene, not in the paper | the RSLP stemmer: [Text analysis and the inverted index](../../information-retrieval/notes/inverted-index.md) and the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |
| `elias1975` | ELIAS, P. Universal codeword sets and representations of the integers. IEEE Transactions on Information Theory, 21(2), 194–203, 1975. | 10.1109/TIT.1975.1055349 | 2026-12-02, doi.org and Crossref | the gamma code: [Text analysis and the inverted index](../../information-retrieval/notes/inverted-index.md) |
| `zobel2006` | ZOBEL, Justin; MOFFAT, Alistair. Inverted files for text search engines. ACM Computing Surveys, 38(2), article 6, 2006. | 10.1145/1132956.1132959 | 2026-12-02, doi.org and Crossref | construction, compression and querying of indexes: [Text analysis and the inverted index](../../information-retrieval/notes/inverted-index.md) |
| `fernandes2026` | FERNANDES, Leandro Carísio; RIBEIRO, Leandro dos Santos; DE CASTRO, Marcos Vinícius Borela; DA SILVA PACHECO, Leonardo Augusto; DE OLIVEIRA SANDES, Edans Flávius. JurisTCU: a Brazilian Portuguese information retrieval dataset with query relevance judgments. Language Resources and Evaluation, 60(1), 2026. | 10.1007/s10579-025-09881-w | 2026-12-02, doi.org and Crossref; the description of the files on the [card of the dataset](https://huggingface.co/datasets/LeandroRibeiro/JurisTCU/blob/3315ff726bd0870cf857623a4c88860c9c60ec6a/README.md) | the collection: the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `lucene-rslp` | APACHE SOFTWARE FOUNDATION. Apache Lucene 10.5.2: `org.apache.lucene.analysis.pt.RSLPStemmerBase` and `portuguese.rslp`. | <https://github.com/apache/lucene/blob/releases/lucene/10.5.2/lucene/analysis/common/src/java/org/apache/lucene/analysis/pt/RSLPStemmerBase.java>, tag releases/lucene/10.5.2 | 2026-12-02, the source (the format of the rules, the two kinds of exceptions, the order of the steps) and the rule file | the rule file and how it is read: the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |
| `nltk-rslp` | NLTK PROJECT. NLTK 3.10.4: `nltk.stem.rslp.RSLPStemmer`. | <https://github.com/nltk/nltk/blob/v3.10.4/nltk/stem/rslp.py>, the version installed in the `python` image | 2026-12-02, the source installed in the image (the files of rules, the order of the steps, the exceptions) | the reference the stemmer is compared with: the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |
| `unicode-nfkc` | UNICODE CONSORTIUM. Unicode Standard Annex #15: Unicode Normalization Forms. | <https://www.unicode.org/reports/tr15/tr15-58.html>, revision 58 (Unicode 18.0.0, 2026-08-12) | 2026-12-02, the page (the four forms and compatibility characters) | NFKC in the tokeniser: the [inverted index for Portuguese](../../information-retrieval/inverted-index/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum. This area uses
`juristcu-documents`, the documents of JurisTCU, `rslp-portuguese`, the rules of the RSLP stemmer, and
`portuguese-stopwords`, the stopword list of the Snowball project.

## Not verified yet

None.
