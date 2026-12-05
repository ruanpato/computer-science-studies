**English** · [Português](README.pt-BR.md)

# Information retrieval

How a search engine finds documents: the analysis of the text, the index, the models that rank on it and how
to tell whether the answers are good. The texts are in Portuguese. Each folder below is a work of its own,
with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [inverted-index](inverted-index/README.md) | `ptindex`, a package and a terminal tool without dependencies: tokens and normalisation for Portuguese, with the pronouns attached to verbs; stopwords; the RSLP stemmer read from a rule file, with a trace of its rules; a positional inverted index with variable-byte and Elias gamma codes, saved in a documented format; word and phrase lookup with the accents of the query restored; statistics and a Zipf plot; the stemmer compared with NLTK and the index with a linear scan | `python`, with the collection, the rules and the stopwords fetched by `tools/fetch_dataset.py` |
| [retrieval-models](retrieval-models/README.md) | `retrieval`, a package and a terminal tool on that index: Boolean expressions with AND, OR, NOT, phrases and parentheses; TF-IDF with cosine similarity; BM25; precision, recall, MAP, nDCG, bpref and the share of judged documents; the three models compared on the 150 queries of JurisTCU with a randomisation test and next to the numbers of its paper; a sweep of $k_1$ and $b$ and precision-recall curves, with SVG charts; the effect of each step of the analysis; a search prompt that marks the matches and explains a score | `python`, with the collection, its queries and its judgements fetched by `tools/fetch_dataset.py` |
| [headline-search](headline-search/README.md) | `headline_search`, a terminal tool on both packages for the headlines that the [news scraper](../self-study/news-scraper/README.md) prints: the format of its output and a converter; ranked queries, also while they are being typed; the same news from two sites put together by the Jaccard index; headlines by day; precision at $k$ with its highest possible value on 18 queries marked by hand over 104 invented headlines; and what is left of $k_1$ and $b$ when no word is repeated | `python`; the headlines of the sites are collected by whoever uses it and are not in the repository |

From the root of the repository:

```sh
# once: the collection, its queries and judgements, the rules of the stemmer and the stopwords
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements rslp-portuguese portuguese-stopwords
./run information-retrieval/inverted-index test                          # ruff and every test
./run information-retrieval/inverted-index demo                          # seven scenes, without input
./run information-retrieval/inverted-index run build                     # index the collection, in data/
./run information-retrieval/inverted-index run lookup "restos a pagar"   # a phrase
./run information-retrieval/retrieval-models test                        # ruff and every test
./run information-retrieval/retrieval-models demo                        # seven scenes, without input
./run information-retrieval/retrieval-models run index                   # once: the indexes it ranks on
./run information-retrieval/retrieval-models run search                  # the search prompt
./run information-retrieval/retrieval-models run compare                 # the three models, measured
./run information-retrieval/headline-search test                         # ruff and every test
./run information-retrieval/headline-search demo                         # eight scenes, without input
./run information-retrieval/headline-search run search --sample          # searches while you type
./run information-retrieval/headline-search run measure                  # precision at k
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

The works of this area are written in Python, next to the [text preprocessing](../machine-learning/README.md) of
machine learning and the [natural language processing](../self-study/nlp/README.md) works. The index is a
package that other works import: the [retrieval models](retrieval-models/README.md) rank on it, and the [search
over news headlines](headline-search/README.md) applies both to another collection, and the [dense
retrieval](../self-study/nlp/dense-retrieval/README.md) of natural language processing compares vectors with them.

## Concepts

| Note | What it explains |
|---|---|
| [Text analysis and the inverted index](notes/inverted-index.md) | what Portuguese asks of a tokeniser, accents, the RSLP stemmer and its two kinds of mistakes, posting lists, phrase queries from positions, variable-byte and gamma codes with their bytes, and Zipf's law, with worked examples on an invented gazette |
| [Retrieval models and how to measure them](notes/ranking-and-measuring.md) | Boolean expressions over sorted lists, TF-IDF and the cosine, BM25 and what its parameters do, precision, recall, average precision, nDCG and the precision-recall curve, documents that nobody judged, the randomisation test and the choice of parameters, with every example worked out by hand on four short documents |
| [Searching short texts](notes/short-texts.md) | BM25 when every word occurs once, ties, precision at $k$ with few relevant documents, words that are still being typed, and the Jaccard index for texts that say the same, with examples on four headlines |

The books and papers are in the [information retrieval references](../docs/references/information-retrieval.md),
and the datasets in [datasets](../docs/datasets.md).
