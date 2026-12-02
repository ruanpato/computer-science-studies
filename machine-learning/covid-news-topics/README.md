**English** · [Português](README.pt-BR.md)

# Topics of the COVID-19 news collection

What 5,142 news articles of the CBC about COVID-19 are about, found by a topic model: bigrams are joined, the
document-word matrix is built, latent Dirichlet allocation is fitted by a Gibbs sampler written here, the number of
topics is chosen by the coherence of their words, and the ten largest topics get a label written by hand. The same
topics are then looked for in other ways, followed week by week and drawn on a map.

| | |
|---|---|
| Area | [Machine learning](../README.md) |
| Language and tools | Python 3.12 or newer; NumPy, SciPy; numba, which compiles the sampler; scikit-learn for the NMF and the LDA of the comparison; NLTK as a reference in the tests; ruff; unittest |
| Runs in | `python` |

The sampler is written here, and not taken from gensim, because the `python` image has everything it needs and a
Gibbs sampler gives the same bytes from the same seed with any number of threads.

## What it asks

Topics of the collection that the [preprocessing work](../covid-news-preprocessing/README.md) turned into lemmas.

- form bigrams from the lemmas;
- build the dictionary and the document-word matrix;
- extract topics with latent Dirichlet allocation, choosing their number with a measure of coherence;
- show the 10 words with the highest weight of each topic;
- give each document to its dominant topic and order the topics by number of documents;
- label the 10 largest topics and say how each label was chosen;
- make the run reproducible from a fixed seed, and check it on a small collection with two obvious topics.

## How to run

### The collection

The collection is the one of the preprocessing work, with its licence, CC BY-NC-SA 4.0, and its checksum in
[datasets](../../docs/datasets.md); the texts belong to the CBC. It is not in the repository. Fetch it and process it
once, from the root:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet
./run machine-learning/covid-news-preprocessing run process     # writes data/cbc-covid-news-processed/
```

The topics read the title and the text of each article from that folder. The description is not read, because in
1,877 articles it is the start of the text, and those words would count twice. The models go to
`data/cbc-covid-news-topics/`, which Git ignores as well. This folder holds only words, counts, numbers and labels,
and no text of an article.

Without the collection, `--sample` uses the **Valley Courier**, 60 invented articles about a hot spring full of
capybaras and a cheese rolling championship, made by [synthetic.py](newstopics/synthetic.py). The tests and the demo
need nothing else; the tests that fit the topics of the CBC collection run when it has been processed.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run machine-learning/covid-news-topics test                    # ruff and every test
./run machine-learning/covid-news-topics demo                    # eight scenes, without input
./run machine-learning/covid-news-topics run phrases             # the bigrams
./run machine-learning/covid-news-topics run dictionary          # the dictionary and the matrix
./run machine-learning/covid-news-topics run choose --jobs 8     # the number of topics: 36 models, 11 minutes
./run machine-learning/covid-news-topics run fit                 # 60 topics, a minute and a half
./run machine-learning/covid-news-topics run topics --all        # every topic, its words and its size
./run machine-learning/covid-news-topics run topic 4             # one topic in detail
./run machine-learning/covid-news-topics run document 525        # the topics of one article, by its id
./run machine-learning/covid-news-topics run weeks               # the topics over time
./run machine-learning/covid-news-topics run compare             # another seed, variational LDA and NMF
./run machine-learning/covid-news-topics run map                 # the interactive map, an HTML file
./run machine-learning/covid-news-topics shell                   # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--sample`, and `--no-color` (or
the `NO_COLOR` variable) before its name. `topics`, `topic`, `document`, `weeks`, `compare` and `map` read the model
that `fit` wrote. `python -m newstopics --help` lists everything.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy scipy numba scikit-learn nltk`; ruff for the format and lint checks | `python3 -m newstopics fit`, `python3 -m newstopics demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy,scipy,numba,scikit-learn,nltk python -m newstopics fit` and the same with `-m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14, NumPy 2.5.5, SciPy 1.18.1, numba 0.68.1,
scikit-learn 1.9.1, NLTK 3.10.4). Nothing was run natively: the Windows machine of this work has Python only through
`uv`, without these libraries.

### Example

Documents drawn from ten known topics, the rows and the columns of a square of 25 words, and the topics the sampler
finds in them (the first scene of `demo`; each cell is a word, darker where it weighs more):

```text
one document in each square, three of the 400:
|**::######|   |::..::....|   |####..##::|
|::##::  ::|   |::    ..  |   |  ..  ::  |
|####  ::**|   |::..    ..|   |  ::  ::  |
|::**    ..|   |......**##|   |..::..##..|
|  ::    ::|   |****....::|   |  ..  ::..|

the ten topics the sampler found, each cell a word:
|##########|   |          |   |          |   |          |   |          |
|          |   |##########|   |          |   |          |   |      ....|
|          |   |          |   |######**##|   |          |   |          |
|          |   |          |   |          |   |##########|   |          |
|          |   |          |   |          |   |          |   |########**|

|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      **  |   |        **|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
```

## From lemmas to a matrix

| Step | Result |
|---|---|
| documents | 5,142 articles, 2,019,570 lemmas in their titles and texts |
| bigrams | 1,227 pairs that occur at least 20 times with a normalised PMI of at least 0.5, such as *public_health*, *long-term_care*, *nova_scotia* and *cruise_ship*; joined, they leave 1,903,580 tokens |
| too rare | 35,704 words in fewer than 10 documents |
| too common | 19 words in more than half of the documents: *say*, *covid-19*, *people*, *health*, *time*, *work*, *need*, *pandemic*, *come*, *week*, *day*, *case*, *coronavirus*, *new*, *include*, *know*, *canada*, *home*, *help* |
| dictionary | 8,561 words |
| matrix | 5,142 × 8,561, with 965,004 cells that are not zero (2.2%) and 1,554,434 tokens |

## How many topics

The measure is the **NPMI coherence**: how much more often than by chance two of the ten words of a topic share a
window of 10 tokens in the articles, from −1 to 1. It was chosen over the others for three reasons: each pair is on a
fixed scale and can be worked out by hand, it is measured on the collection itself, and a published comparison with
human judges covers it (Lau, Newman and Baldwin, 2014). UMass, which counts whole documents, is shown beside it.

Each number of topics was fitted with the seeds 102, 103 and 104:

| Topics | NPMI | sd between seeds | UMass | Smallest topic | Largest topic |
|---:|---:|---:|---:|---:|---:|
| 10 | 0.0662 | 0.0084 | −1.055 | 275 | 890 |
| 15 | 0.0754 | 0.0046 | −1.143 | 200 | 746 |
| 20 | 0.0868 | 0.0048 | −1.191 | 103 | 558 |
| 25 | 0.0875 | 0.0072 | −1.205 | 70 | 519 |
| 30 | 0.0932 | 0.0089 | −1.240 | 55 | 427 |
| 40 | 0.0942 | 0.0018 | −1.298 | 42 | 334 |
| 50 | 0.1004 | 0.0034 | −1.322 | 30 | 272 |
| **60** | 0.1060 | 0.0037 | −1.304 | 22 | 237 |
| 80 | 0.1083 | 0.0061 | −1.369 | 2 | 202 |
| 100 | 0.1059 | 0.0043 | −1.391 | 5 | 152 |
| 130 | 0.1084 | 0.0006 | −1.386 | 0 | 114 |
| 160 | 0.0992 | 0.0033 | −1.437 | 0 | 138 |

The curve rises up to 60 topics, is flat from 60 to 130 and falls at 160. The highest mean is at 130, 0.0001 above the
one at 80, and the standard error of a mean is 0.0031, so the coherence does not tell these models apart. The rule of
the program is the fewest topics within one standard error of the highest, which is **60**. The rule and the numbers
above 60 were added after a first search, from 10 to 60, ended with its best value at the edge. UMass says something
else: it is highest at 10 topics, as it prefers few topics made of frequent words.

## The topics

60 topics, seed 102, α = 5/60, β = 0.01, 600 sweeps with 400 of burn-in, and the average of the 10 states saved after
them. Each document goes to the topic with the largest share of it. The ten topics with most documents:

| Topic | Label | Documents | NPMI | The 10 words with the highest weight |
|---:|---|---:|---:|---|
| 1 | Confirmed cases and their contacts | 230 | 0.073 | travel, symptom, virus, confirm, test, public_health, contact, return, test_positive, patient |
| 2 | Everyday life in people's own words | 195 | 0.113 | just, like, think, really, thing, want, make, good, lot, try |
| 3 | The outbreak in China | 127 | 0.110 | china, chinese, wuhan, outbreak, virus, city, report, sars, spread, travel |
| 4 | Schools and universities | 125 | 0.196 | school, student, university, teacher, class, learn, education, parent, online, close |
| 5 | Workplaces and unions | 125 | 0.073 | worker, employee, union, staff, company, safety, statement, member, president, measure |
| 6 | Emergency orders and their enforcement | 124 | 0.065 | order, public_health, close, measure, emergency, state_emergency, social_distance, rule, public, business |
| 7 | City streets, parks and transit | 123 | 0.109 | city, park, close, transit, bus, mayor, driver, public, street, service |
| 8 | The pandemic around the world | 118 | 0.051 | country, italy, lockdown, government, report, world, read_happen, infection, monday, death |
| 9 | Shops, restaurants and groceries | 117 | 0.179 | store, customer, shop, restaurant, food, business, order, grocery_store, delivery, sell |
| 10 | Indigenous and northern communities | 115 | 0.126 | community, nation, territory, nwt, chief, yukon, northern, indigenous, nunavut, north |

These ten have 1,399 documents and the other fifty 3,743, which add up to the 5,142 of the collection. `run topics
--all` shows the rest: protective equipment, long-term care, cancelled events, the price of oil, prisons and courts,
cruise ships (the most coherent, 0.355), vaccine research, elections, sport and one topic for each of several
provinces. One of the sixty, with 48 documents, is made of pieces of HTML that were in the crawled text (*href*,
*mdash*, *br*).

### How the labels were chosen

The labels are in [labels.toml](labels.toml), written by hand, and the program never makes one. For each of the ten
topics, three things were read together:

1. the ten words with the highest weight;
2. the 20 most relevant words, with the relevance of Sievert and Shirley at 0.6, which moves up the words that are
   frequent in the topic and not everywhere (`run topic N`);
3. the titles of the ten articles with the largest share of the topic, read on the machine with the `show` command of
   the preprocessing work.

The label is the shortest name that covers the three. It says what the articles are about. When the words and the
documents did not agree, the documents decided: topic 2 has no subject in its words, which are those of speech, and
its articles are first-person accounts and tips about days at home. The file gives the reason of each label in one
sentence. Each label is tied to its ten words, so a model with other topics shows "no label" instead of a wrong one.

### Over time

The mean share of some topics in the articles of a week (`run weeks` gives all the weeks):

| Week of | Articles | Cases and contacts | China | Schools | Emergency orders | Everyday life |
|---|---:|---:|---:|---:|---:|---:|
| 2020-01-20 | 59 | 10.0% | 28.7% | 0.1% | 0.5% | 2.6% |
| 2020-02-17 | 61 | 7.1% | 11.1% | 0.9% | 0.5% | 5.1% |
| 2020-03-09 | 381 | 9.0% | 0.7% | 3.6% | 1.9% | 3.7% |
| 2020-03-16 | 526 | 5.0% | 0.6% | 2.2% | 6.5% | 5.1% |
| 2020-04-27 | 688 | 1.2% | 0.4% | 2.0% | 2.3% | 6.5% |

The outbreak in China is over a quarter of the news of late January and almost nothing in March. Schools are highest
in the week of 9 March and emergency orders in the next one.

## The same topics by other ways

`run compare` fits 60 topics in three other ways and pairs each topic of the model with one of theirs:

| Fitted by | NPMI | Smallest | Largest | Words in common, of 10 | Documents in the paired topic | Adjusted Rand index |
|---|---:|---:|---:|---:|---:|---:|
| LDA by Gibbs sampling (the model) | 0.1019 | 29 | 230 | 10.0 | 100.0% | 1.000 |
| the same, seed 103 | 0.1072 | 22 | 168 | 5.8 | 51.8% | 0.389 |
| LDA by variational Bayes, scikit-learn | 0.0628 | 8 | 294 | 5.0 | 46.1% | 0.308 |
| NMF of the TF-IDF matrix, scikit-learn | 0.1566 | 11 | 232 | 4.5 | 40.9% | 0.253 |

- **Another seed is another reading.** Only half of the articles stay in the paired topic when the seed changes. The
  subjects come back, and the borders between them move. The labels above are of one run.
- **NMF is the most coherent by this measure.** TF-IDF takes it to words that are specific and come together, such as
  the names of the places of one region.
- **The sampler is ahead of the variational LDA** with the same α and β. On the bars, where the truth is known, both
  find the ten topics.

## Concepts

- **Bigrams by normalised PMI**: a pair becomes one token when it comes together far more often than chance; one pass
  to count and one to join, $O(N)$ for $N$ tokens.
- **Latent Dirichlet allocation**: each document is a mixture of topics and each topic a distribution over words.
- **Collapsed Gibbs sampling**: the topic of each token is drawn again given all the others,
  $P(k) \propto (n_{dk} + \alpha)(n_{kw} + \beta)/(n_k + V\beta)$; a sweep costs $O(NK)$ for $K$ topics.
- **Coherence**: the mean NPMI of the pairs of the ten words of a topic, over sliding windows.
- **NMF**: the matrix as a product of two without negative numbers.
- **Relevance and the topic map**: the words that tell a topic apart, and topics with similar words side by side.

The full explanation, with worked examples, is in [Topic models](../notes/topic-models.md).

## Tests

`tests/run-tests.sh` runs `ruff format --check`, `ruff check` and the tests of `tests/` with unittest:

- `test_phrases.py`: the NPMI by hand and against the PMI of NLTK, and which pairs are joined;
- `test_dictionary.py`: the limits and the matrix by hand, and against `CountVectorizer` of scikit-learn;
- `test_gibbs.py`: the probabilities of one draw by hand, the counts after a sweep, the compiled loop against the same
  code in plain Python, the same bytes with one thread and with four, and the ten bars found again;
- `test_coherence.py`: NPMI and UMass worked by hand, and the sliding windows against a slow list of every window;
- `test_model.py`: "sixty invented articles about a hot spring and a cheese rolling split into exactly those two
  topics", two topics have the highest coherence, the sizes add up to the number of documents, the same run writes the
  same bytes, and the number of processes does not change the choice;
- `test_documents.py`: the files that the preprocessing work writes are the ones this work reads;
- `test_topicmap.py`: the distances against SciPy, and a page with words and numbers only and no request to the network;
- `test_note.py`: the worked examples of the concept note, in both languages;
- `test_cli.py`: every command from end to end, the errors that say what to do, and the demo;
- `test_cbc.py` (with the collection processed): the 60 topics fitted from the start, with the sizes, the words and
  the labels of the table above.

A failure prints the test and the difference; `build/unit.txt` keeps the whole run.

```sh
./run machine-learning/covid-news-topics test
```

## Limitations

- The topics change with the seed, as the comparison shows; nothing here averages or aligns several runs.
- The dominant topic simplifies: it has less than a third of the document in 62% of the articles.
- The differences of coherence between 60 and 130 topics are smaller than the ones between seeds, so 60 is a choice of
  simplicity and not a property of the collection.
- The coherence is measured on the collection the topics were fitted on, after the stopwords were removed, so a window
  of 10 tokens covers more than 10 words of the original text.
- Bigrams were formed after the stopwords went, so a pair such as *state_emergency* had a word between its parts.
  Longer expressions are only joined in pairs.
- The 102 articles whose text repeats another article are kept, and HTML and links that were in the crawled text became
  words.
- The labels were written from the words and ten titles per topic, and no second person labelled them.
- α is the same for every topic and is not learned.
- On the map, two dimensions keep 8% of the spread of the distances between the 60 topics. It is a place to start
  reading, and the distances on it are a hint at most.
- The dark colours of the map were not looked at in a browser.

## Beyond the assignment

- **A Gibbs sampler of its own**, tested on topics that are known: the first scene of `demo`.
- **An interactive map**, one HTML file without libraries: circles by size and similarity, the words of a topic with a
  slider from frequent to distinctive, its share week by week, and a table with everything: `run map`, then open
  `data/cbc-covid-news-topics/topic-map.html`.
- **A comparison** with another seed, with the variational LDA and with NMF, which pairs the topics one to one:
  `run compare`.
- **Topics over time**, by the date of publication: `run weeks`.
- **A look inside** any topic or any article: `run topic 4`, `run document 525`.
- **Results that do not depend on threads or processes**: `--jobs` only changes how long `choose` takes.
- **A demonstration in eight scenes**, each with its check: `./run machine-learning/covid-news-topics demo`.

The [study of n-gram models](../../self-study/nlp/ngram-models/README.md) counts the same bigrams for another purpose,
to predict the next word.

## References

- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 2012.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. PNAS, 101(suppl. 1), 2004.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM, 2015.
- LAU, J. H.; NEWMAN, D.; BALDWIN, T. Machine Reading Tea Leaves: Automatically Evaluating Topic Coherence and Topic
  Model Quality. EACL, 2014.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401, 1999.
- SIEVERT, C.; SHIRLEY, K. LDAvis: A method for visualizing and interpreting topics. 2014.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- scikit-learn 1.9, Decomposing signals in components: NMF and latent Dirichlet allocation.

See the [machine learning references](../../docs/references/machine-learning.md) for the ISBNs, DOIs and links.
