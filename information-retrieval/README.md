**English** · [Português](README.pt-BR.md)

# Information retrieval

How a search engine finds documents: the analysis of the text, the index and what is answered from it. The
texts are in Portuguese. Each folder below is a work of its own, with its README, its `work.toml` and its
tests.

| Work | What it shows | Runs in |
|---|---|---|
| [inverted-index](inverted-index/README.md) | `ptindex`, a package and a terminal tool without dependencies: tokens and normalisation for Portuguese, with the pronouns attached to verbs; stopwords; the RSLP stemmer read from a rule file, with a trace of its rules; a positional inverted index with variable-byte and Elias gamma codes, saved in a documented format; word and phrase lookup with the accents of the query restored; statistics and a Zipf plot; the stemmer compared with NLTK and the index with a linear scan | `python`, with the collection, the rules and the stopwords fetched by `tools/fetch_dataset.py` |

From the root of the repository:

```sh
uv run tools/fetch_dataset.py juristcu-documents rslp-portuguese portuguese-stopwords   # once
./run information-retrieval/inverted-index test                          # ruff and every test
./run information-retrieval/inverted-index demo                          # seven scenes, without input
./run information-retrieval/inverted-index run build                     # index the collection, in data/
./run information-retrieval/inverted-index run lookup "restos a pagar"   # a phrase
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Python, next to the [text preprocessing](../machine-learning/README.md)
of machine learning and the [natural language processing](../self-study/nlp/README.md) works. The index is a
package that other works import: the
[retrieval models and effectiveness metrics](https://github.com/ruanpato/computer-science-studies/issues/106)
rank on it, and the
[search over news headlines](https://github.com/ruanpato/computer-science-studies/issues/150) applies it to
another collection.

## Concepts

| Note | What it explains |
|---|---|
| [Text analysis and the inverted index](notes/inverted-index.md) | what Portuguese asks of a tokeniser, accents, the RSLP stemmer and its two kinds of mistakes, posting lists, phrase queries from positions, variable-byte and gamma codes with their bytes, and Zipf's law, with worked examples on an invented gazette |

The books and papers are in the [information retrieval references](../docs/references/information-retrieval.md),
and the datasets in [datasets](../docs/datasets.md).
