**English** · [Português](README.pt-BR.md)

# Search over news headlines

`headline_search` reads the headlines that the [news scraper](../../self-study/news-scraper/README.md) prints, indexes
them and answers queries, also while they are being typed. It puts together headlines that tell the same news, counts
the headlines of a query by day, and measures its answers on 18 queries over 104 invented headlines. It shows what
happens to a ranking made for long documents when each document is one line.

| | |
|---|---|
| Area | [Information retrieval](../README.md) |
| Language and tools | Python 3.12 or newer, standard library only, on the [inverted index](../inverted-index/README.md) and the [retrieval models](../retrieval-models/README.md) of this area; Requests and Beautiful Soup for the scraper; ruff; unittest |
| Runs in | `python` |

It is written in Python because the index, the models and the scraper are.

## What it asks

A search tool over the headlines of the scraper, with the index and the models of this area.

- say what the scraper prints, and turn it into the documents that the index reads;
- build the collection on the machine of who uses it, and keep collected headlines out of the repository;
- answer ranked queries from the command line;
- write queries with the relevant headlines marked by hand, and report the precision at $k$;
- say how to build the collection and the index and how to search.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run information-retrieval/headline-search test                                  # ruff and every test
./run information-retrieval/headline-search demo                                  # eight scenes, without input
./run information-retrieval/headline-search run search --sample                   # searches while you type
./run information-retrieval/headline-search run search --sample greve dos pasteleiros
./run information-retrieval/headline-search run timeline --sample greve           # headlines by day
./run information-retrieval/headline-search run similar --sample                  # the same news twice
./run information-retrieval/headline-search run measure                           # precision at k
./run information-retrieval/headline-search run parameters                        # k1 and b on short texts
./run information-retrieval/headline-search run analysis                          # other stopwords and rules
./run information-retrieval/headline-search shell                                 # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--sample` uses the [invented
headlines](samples/headlines.csv), and needs nothing that has to be fetched: the stopwords and the few stemming rules are
the ones written for the sample of the inverted index. `--rslp` uses all the rules of RSLP and the stopwords of Snowball
instead, after

```sh
uv run tools/fetch_dataset.py rslp-portuguese portuguese-stopwords
```

`--all` shows every headline on its own, `--model tf-idf` ranks with the other model, and `--no-color` before the name of
the command (or the `NO_COLOR` variable) turns the colours off. `python -m headline_search --help` lists everything.

### With your own headlines

The headlines of the sites belong to the sites. This repository has none of them, and what you collect stays in
`data/headlines/`, which Git ignores. Read the terms of use and the `robots.txt` of both sites before collecting; one run
asks for two pages.

The containers of `./run` have no network, so the first step runs natively, from this folder, with the setup of the next
section:

```sh
python -m headline_search collect     # runs the scraper; writes data/headlines/captures/2026-03-16-0730.txt
python -m headline_search convert     # all the captures, in data/headlines/headlines.csv
python -m headline_search build       # the index, in data/headlines/index/; needs the fetched rules
python -m headline_search search      # and the other commands, without --sample
```

`convert`, `build` and `search` also run in the container. `collect` again on other days, then `convert` and `build`, makes
the collection grow. A headline that is still there is counted, not repeated, and the keys of the older ones do not
change. `collect --recorded` reads the invented pages of the tests of the scraper and needs no network.

On 30 November 2026 the scraper no longer found headlines on the page of BBC, as [its
README](../../self-study/news-scraper/README.md#limitations) says. `collect` prints how many each site gave and says when
one gave none.

### Natively

The work imports `ptindex` and `retrieval`, so both folders have to be in `PYTHONPATH`; the `work.toml` does the same in
the container.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `python3 -m pip install requests beautifulsoup4` in a virtual environment, for `collect` and `demo`; ruff for the format and lint checks | `export PYTHONPATH=../inverted-index:../retrieval-models`, then `python3 -m headline_search search --sample`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `$env:PYTHONPATH = "..\inverted-index;..\retrieval-models"`, then `uv run --no-project python -m headline_search search --sample` and the same with `-m unittest discover -s tests -v` |

Every command of this README ran in the container (Python 3.14.10, ruff 0.17.6), except `collect` without `--recorded`,
which was not run: no page of the sites was downloaded for this work. On Windows the tests also ran natively with `uv`
and Python 3.12, without Requests and Beautiful Soup, so the ones that run the scraper were skipped, and so was the one
that needs a Unix terminal. Linux and macOS were not tried natively.

### Example

A query. The second report of the same hail goes under the first:

```text
$ python -m headline_search search --sample granizo carros
3 headlines, bm25
  1.  7.094  M-008  Chuva de [granizo] amassa 42 [carros] em Brejo Alto
             2026-03-02, JORNAL DA POÇA
              similar:  M-009  [Granizo] amassa 42 [carros] em Brejo Alto, e funilaria faz fila
  2.  3.592  M-050  [Granizo] do tamanho de uma jabuticaba cai em Lagoa Torta
             2026-03-09, JORNAL DA POÇA
```

The search while typing, after `capivara mul` and Tab. "mul" is not finished and stands for "multa" and "multas":

```text
search> capivara mul
6 headlines; the last word so far: multa, multas

>  1.  6.885  2026-03-09  [Capivara] é nomeada fiscal do lago e [multa] pedalinhos  +1 similar
              capivar: in 6 headlines, idf 2.78, 1 time here: 2.938
              mult: in 2 headlines, idf 3.74, 1 time here: 3.947
              O BERRANTE, M-051
              similar:  [Capivara] vira fiscal do lago e aplica 12 [multas] a pedalinhos
...
```

A story over the days:

```text
$ python -m headline_search timeline --sample greve
5 headlines with every word of the query, by the day of the first capture
day         matches  of
----------  -------  --  ----------------
2026-03-02        2   8  ########
2026-03-03        0   8
2026-03-04        0   8
2026-03-05        1   8  ####
2026-03-06        0   8
2026-03-07        2   8  ########
2026-03-08        -   0  no new headlines
...
```

## What the scraper prints

`headlines.py` writes for people. After the answer `br`, the text has, for each site:

| Line | What it is |
|---|---|
| `ESC[31m` | the start of the red colour, on a line of its own |
| `HEADLINES: G1.GLOBO` and `ESC[m` | the name of the site, in capitals and without `.com`, centred in 110 columns |
| `____...` and a space | a rule of 110 characters, followed by an empty line |
| `-> A headline` | one line for each headline: the first line of the text of the element |
| `-> ` | a headline that started with a line break, so its first line was empty |
| `____...` and a space | the rule that ends the site |

There is no date, no address and no text of the news. The same headline can come more than once, because a page shows it
in more than one place. Before the first site comes the question, and, when `help` was the answer, lines that also start
with `->` and are not headlines.

The scraper is not changed by this work. `collect` runs it as a program, gives it the answer and keeps everything it
prints in a file, the *capture*, whose name starts with the date. `convert` reads captures, also the ones made by hand with
`>` in a shell. It

- takes as headlines the lines with an arrow after the first name of a site;
- removes colours and every other control character, so a headline cannot do anything to the terminal that shows it;
- drops empty headlines, and keeps each headline once for each site;
- says how many lines it dropped, the lines it did not understand, and whether the file ends in the middle.

## The collection

`headlines.csv` has one headline in each row and is a collection that `ptindex` and `retrieval` can read too:

| Column | What it holds |
|---|---|
| `KEY` | the date and a number, such as `20260316-001` |
| `ENUNCIADO` | the headline, with `&` and `<` as HTML entities, because `ptindex` removes HTML |
| `EXCERTO` | nothing: the column of the text, which the scraper does not print |
| `DATE` | the day of the first capture with the headline |
| `SITE` | the name of the site, as the scraper prints it |
| `SEEN` | how many captures had it |

```mermaid
flowchart LR
    S[news-scraper] -->|collect| C[(captures)]
    C -->|convert| H[(headlines.csv)]
    H -->|build, with ptindex| I[(index)]
    I --> E[engine.py: BM25 of retrieval]
    H --> E
    E --> Q[search]
    E --> L[search while typing]
    E --> T[timeline]
```

## Results

All the numbers are of the invented headlines, with the small rules, and are the same in every run. There is no number
of a real collection here.

### The queries and the marks

[samples/](samples/) has 104 headlines of two papers that do not exist, over two weeks, with words that are hard on
purpose: accents that tell words apart (avó, avô), an acronym that is also a word (SOPA), words with two meanings (manga,
banco), irregular plurals (pães, cães), numbers, and the same news written twice. [queries.csv](samples/queries.csv) has 18
queries with what the person wants to know, and [judgements.csv](samples/judgements.csv) the relevant headlines of each,
with degrees from 1 to 3. Any degree counts as relevant.

The marks were made by reading the headlines, before the program existed, and were not changed afterwards. All 104
headlines were considered for every query, so a headline without a mark is irrelevant, and not unknown.

Whoever wrote the headlines also wrote the queries and the marks. The collection has the difficulties that its author
thought of, in the amounts that were put there. With 18 queries, one that goes from bad to good moves a mean by 0.05. The
numbers show how the program behaves and what each difficulty costs. They do not say how well it would do on the front
pages of real sites.

### Precision at k

`run measure`, with BM25, for some of the queries. Each precision has next to it the highest value it can have:

| Query | Relevant | P@1 | P@3 | P@5 | P@10 | AP |
|---|---:|---:|---:|---:|---:|---:|
| greve dos pasteleiros | 7 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.70 / 0.70 | 1.000 |
| banco da praça | 3 | 1.00 / 1.00 | 1.00 / 1.00 | 0.60 / 0.60 | 0.30 / 0.30 | 1.000 |
| manga | 4 | 1.00 / 1.00 | 0.67 / 1.00 | 0.60 / 0.80 | 0.40 / 0.40 | 0.793 |
| SOPA | 2 | 0.00 / 1.00 | 0.33 / 0.67 | 0.40 / 0.40 | 0.20 / 0.20 | 0.500 |
| onibus atrasado | 6 | 0.00 / 1.00 | 0.33 / 1.00 | 0.60 / 1.00 | 0.50 / 0.60 | 0.469 |
| temperatura recorde | 5 | 0.00 / 1.00 | 0.67 / 1.00 | 0.40 / 1.00 | 0.20 / 0.50 | 0.233 |
| cães perdidos | 3 | 0.00 / 1.00 | 0.33 / 1.00 | 0.20 / 0.60 | 0.10 / 0.30 | 0.167 |

A query with three relevant headlines cannot have a P@10 above 0.3: the other seven places are wrong in any order. So a
low P@10 says little by itself. *Found@k* is the relevant headlines among the first $k$, divided by the most that fit
there, and goes up to 1 for every query. The means over the 18 queries:

| Model | P@1 | P@3 | P@5 | P@10 | Found@5 | Found@10 | MAP | nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Boolean, every word | 0.722 | 0.556 | 0.422 | 0.222 | 0.560 | 0.549 | 0.492 | 0.593 |
| TF-IDF, cosine | 0.722 | 0.796 | 0.667 | 0.378 | 0.855 | 0.893 | 0.767 | 0.820 |
| BM25 | 0.722 | 0.796 | 0.656 | 0.378 | 0.841 | 0.893 | 0.773 | 0.828 |
| Highest possible | 1.000 | 0.944 | 0.789 | 0.422 | 1.000 | 1.000 | 1.000 | 1.000 |

- Asking for every word loses almost half of the relevant headlines: with seven words in each, the one that says the same
  in other words is out.
- BM25 and TF-IDF cannot be told apart ($p = 0.51$ in the randomisation test of the [retrieval
  models](../retrieval-models/README.md)). They differ in how they count repetitions and length, and there is almost
  nothing of both here.
- What is lost is lost to the words. "cães perdidos" does not find "cachorros sumidos", "temperatura recorde" finds a
  record in the sale of coconut water first, and SOPA, the society of anonymous pastry fryers, is the same term as a
  soup.

### What is left of BM25

The headlines have 6.89 indexed words on average, from 5 to 10, and 99.4% of the postings (709 of 713) have a term
frequency of 1. The part of BM25 about repetitions has nothing to do, and a word is worth its idf times a factor of the
length alone (`run parameters`, with $k_1 = 1.2$):

| Headline | $b = 0$ | $b = 0.75$ | $b = 1$ |
|---|---:|---:|---:|
| 5 words, once | 1.000 | 1.127 | 1.176 |
| 7 words, once | 1.000 | 0.994 | 0.992 |
| 10 words, once | 1.000 | 0.844 | 0.803 |
| 5 words, twice | 1.375 | 1.490 | 1.533 |

With $b = 0$, $k_1$ changes nothing but those four postings. With another $b$, all that $k_1$ does is say how much the
length counts. nDCG@10 over the 18 queries:

| | $k_1 = 0$ | 0.3 | 0.6 | 1.2 | 2 | 3 |
|---|---:|---:|---:|---:|---:|---:|
| $b = 1$ | 0.864 | 0.829 | 0.828 | 0.828 | 0.828 | 0.828 |
| $b = 0.75$ | 0.864 | 0.830 | 0.828 | 0.828 | 0.828 | 0.828 |
| $b = 0.5$ | 0.864 | 0.830 | 0.829 | 0.829 | 0.828 | 0.828 |
| $b = 0.25$ | 0.864 | 0.830 | 0.830 | 0.830 | 0.830 | 0.829 |
| $b = 0$ | 0.864 | 0.859 | 0.859 | 0.859 | 0.859 | 0.859 |

Length is not worth its place here: a longer headline is not about more things, it says more about one. But without it
most scores are equal, and equal scores keep the order of the collection, which is the order of the days. Part of the
difference could be that order, so the ties were also put in the reverse order and in 200 random ones:

| Parameters | First ten results tied with another | Oldest first | Newest first | At random |
|---|---:|---:|---:|---:|
| $k_1 = 0$ | 94% | 0.864 | 0.850 | 0.861 |
| $k_1 = 1.2$, $b = 0$ | 91% | 0.859 | 0.847 | 0.857 |
| $k_1 = 1.2$, $b = 0.25$ | 39% | 0.830 | 0.825 | 0.829 |
| $k_1 = 1.2$, $b = 0.75$ | 39% | 0.828 | 0.823 | 0.827 |

The advantage of ignoring the length is larger than what the ties do, and small: 0.03 on 18 queries. The program keeps
the usual $k_1 = 1.2$ and $b = 0.75$. Choosing others on the queries that measure them would only fit the sample.

### The steps of the analysis

BM25 with other analyses of the text (`run analysis`; the last two rows need the fetched files):

| Analysis | Terms | P@5 | Found@10 | MAP | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| only lower case, without accents | 454 | 0.656 | 0.828 | 0.763 | 0.815 |
| a few stopwords | 433 | 0.622 | 0.828 | 0.721 | 0.786 |
| a few stopwords and rules | 405 | 0.656 | 0.893 | 0.773 | 0.828 |
| the Snowball stopwords | 425 | 0.633 | 0.828 | 0.716 | 0.778 |
| the Snowball stopwords and RSLP | 371 | 0.656 | 0.911 | 0.781 | 0.850 |

The stemmer brings headlines that no other step finds, because in a line of seven words there is no second chance to
have the word in the form of the query. Removing the stopwords alone makes it worse, and not for what they match. The query
SOPA has no stopword, and its nDCG@10 goes from 0.920 to 0.651: all the headlines with the word have the same idf, and
taking out a "de" here and two there changes which of them is the shortest.

### The same news twice

The two papers tell the same news 12 times, and those pairs are marked in [same-news.csv](samples/same-news.csv). Two
headlines are put together when the Jaccard index of their terms is 0.5 or more, a value that was chosen before the table
was seen (`run similar --sample`):

| Threshold | Pairs | Right | Precision | Recall |
|---:|---:|---:|---:|---:|
| 0.3 | 16 | 10 | 0.625 | 0.833 |
| 0.4 | 9 | 7 | 0.778 | 0.583 |
| 0.5 | 6 | 5 | 0.833 | 0.417 |
| 0.6 | 3 | 3 | 1.000 | 0.250 |

It finds fewer than half of the pairs, and the one it gets wrong is the worst mistake there is. "Pasteleiros de Vila Sossego
entram em greve por óleo novo" and "Acaba a greve dos pasteleiros em Vila Sossego" have half of their terms in common, and
are the beginning and the end of the strike. That is why a result that was put under another is still shown, with its
key, and not hidden.

## Concepts

- **Short texts**: with one occurrence of each word, BM25 is a sum of idf with a discount for length, and most scores are
  equal.
- **Precision at k with few relevant documents**: its highest value is $\min(R, k) / k$, and has to be shown with it.
- **Unfinished words**: the words that start with some letters are neighbours in alphabetical order; their posting lists
  are read as the list of one term.
- **Jaccard index**: what two sets have in common, divided by everything they have.

The full explanation is in [Searching short texts](../notes/short-texts.md), with worked examples that a test checks.

## Tests

`run test` runs ruff and the tests of `tests/` with unittest:

- `test_capture.py`: the output of the scraper, also from the scraper itself on its recorded pages, with colours, help,
  empty headlines, cut files, control characters and the encodings of Windows;
- `test_collection.py`: repeated headlines, dates and keys when captures are added, and the file read back by `ptindex`;
- `test_engine.py`: the order of the results of fixed queries, from the file of headlines to the answer; every beginning of
  every word compared with a linear scan; the group of terms compared with BM25; and the pairs compared with all against
  all;
- `test_measure.py`: precision with more places than relevant headlines, the marks, and the ties, worked out by hand;
- `test_live.py`: keys one by one, 800 random keys in five sizes of terminal, and a session in a pseudo-terminal of the
  system;
- `test_docs.py`: the examples and the tables of both READMEs and of both notes;
- `test_cli.py`: from the scraper to an answer, what each command says when a step is missing, and the whole demo.

Without the fetched files, the tests that read them are skipped and the rest passes.

```sh
./run information-retrieval/headline-search test
```

A failure prints the output of the check that failed; `build/unit.txt` keeps the last run of the tests.

## Limitations

- No real headline was collected for this work. The converter was checked on the output of the scraper for its recorded
  pages and on texts written for the tests, and the numbers come from invented headlines.
- The scraper gives neither the address nor the text of the news, so a result cannot be opened, and only the words of the
  headline can be found.
- The day of a headline is the one of its first capture. The front page of a day without captures is gone, and `timeline`
  cannot tell a day without news from a day without captures.
- A headline that a site corrects is another headline.
- Words with the same meaning do not meet, and words written the same do: SOPA and sopa, the fruit and the sleeve, avó and
  avô.
- The index is built again from the start each time, which takes a moment for some thousands of headlines.
- The search while typing completes only the last word, does not correct a letter that was typed wrong, and ranks with
  BM25 alone. It was tried in a pseudo-terminal of Linux; the keys of the Windows console have a test with a stand-in for
  the console, and no more.
- Characters that take two columns, such as emoji, can push a line of that search over the edge of the terminal, where it is
  cut.
- The randomisation test and the choice on half of the queries need more than 18 queries to say something.

## Beyond the assignment

- A terminal search that answers at each key, with the parts of each score: `run search --sample`.
- Headlines that tell the same news put together in the results, and measured: `run similar --sample`.
- The headlines of a query by day: `run timeline --sample greve`.
- What $k_1$ and $b$ do when no word is repeated, and how much of the difference comes from ties: `run parameters`.
- The effect of stopwords and stemming on a line of text: `run analysis`.

## References

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 and 809–840, 2000.
- BRODER, A. Z. On the resemblance and containment of documents. In: Proceedings. Compression and Complexity of
  SEQUENCES 1997, 21–29. IEEE Computer Society.

ISBN, DOI and what was checked are in the [references of the area](../../docs/references/information-retrieval.md).
