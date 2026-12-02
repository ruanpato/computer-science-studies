**English** · [Português](README.pt-BR.md)

# Machine learning

Machine learning on real data, from the raw files to what a model reads and how well it predicts: a
collection of news texts and its topics, and a passenger list of a Kaggle competition. Each folder below is a work of its
own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [covid-news-preprocessing](covid-news-preprocessing/README.md) | `newsprep`, a package and a terminal tool: the CBC news collection about COVID-19 read and described, its malformed row and repeated articles dropped, and the title, description and text of each article normalised, tokenised, folded to lower case, cleared of stopwords and lemmatised with WordNet's morphy; the result written as JSON Lines with a vocabulary and a manifest, a sample checked by hand, the vocabulary after each step; morphy compared with NLTK | `python`, with the collection and WordNet fetched by `tools/fetch_dataset.py` |
| [covid-news-topics](covid-news-topics/README.md) | `newstopics`, a package and a terminal tool: the topics of the processed news collection, with bigrams joined by normalised PMI, the dictionary and the document-word matrix, latent Dirichlet allocation by a collapsed Gibbs sampler compiled with numba, the number of topics chosen by NPMI coherence over three seeds, the topics in order of documents with labels written by hand for the ten largest; another seed, the variational LDA and the NMF of scikit-learn beside them, the topics per week and an interactive map in one HTML file | `python`, with the collection processed by `covid-news-preprocessing` |
| [titanic-competition](titanic-competition/README.md) | `titanic`, a package and a terminal tool for the Titanic competition on Kaggle: the passenger lists described with survival by each main variable and SVG charts, features from the title in the name, the family and the cabin, empty fields filled inside the folds, eight models compared by stratified cross-validation repeated with fixed seeds, an ablation, a random search with its nested estimate, a learning curve, permutation importance and errors by group; the submission file written and checked against the format, a log of submissions and the notebook for Kaggle | `python`, with the competition files downloaded from Kaggle by `fetch.py` |
| [six-capybaras](six-capybaras/README.md) | the worked examples of the notes on supervised and unsupervised learning: one table of six capybaras through a line, polynomials, Ridge, the Lasso, logistic regression, Naive Bayes, neighbours, trees, boosting, k-means, mixtures and principal components, and six letters through latent semantic analysis, NMF and LDA, all computed by the works of this repository and scikit-learn; a map of the algorithms; a test that computes every number of the notes and follows their links | `python` |

From the root of the repository:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet                           # once: the collection and WordNet 3.0
./run machine-learning/covid-news-preprocessing test                          # ruff and every test
./run machine-learning/covid-news-preprocessing demo                          # seven scenes, without input
./run machine-learning/covid-news-preprocessing run process                   # the processed collection, in data/
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
./run machine-learning/covid-news-topics test                                 # ruff and every test
./run machine-learning/covid-news-topics demo                                 # eight scenes, without input
./run machine-learning/covid-news-topics run fit                              # 60 topics of the processed collection
./run machine-learning/covid-news-topics run map                              # the interactive map, an HTML file
uv run --no-project machine-learning/titanic-competition/fetch.py --zip PATH/titanic.zip   # once, on the host
./run machine-learning/titanic-competition test                               # ruff and every test
./run machine-learning/titanic-competition demo                               # seven scenes, without input
./run machine-learning/titanic-competition run compare                        # eight models, stratified folds
./run machine-learning/titanic-competition run predict --model boosting       # the submission file
./run machine-learning/six-capybaras demo                                     # every example of the two notes, checked
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

The works of this area are written in Python, next to the classical models of the
[machine-learning self-study](../self-study/machine-learning/README.md) and the
[natural language processing](../self-study/nlp/README.md) works, whose tokenizers and classifiers read
text in the same way. The processed collection is the input of the topic extraction. The
Titanic competition applies the validation practice of the
[study of model validation](../self-study/machine-learning/model-validation/README.md): stratified
folds, every step that learns fitted inside them, and a nested estimate for a tuned model.

## Concepts

| Note | What it explains |
|---|---|
| [Supervised learning](notes/supervised-learning.md) | one skeleton for every model, a loss and a brake; regression, its measures and overfitting; Ridge and the Lasso as opinions; the losses of classifiers, logistic regression, Naive Bayes, support vectors, neighbours, trees, forests and boosting; metrics, thresholds from costs and rare classes; the way from data to a validated model; which model, when; each with the link to its derivation and its code |
| [Unsupervised learning](notes/unsupervised-learning.md) | groups, components and topics as a table written as a product of two; k-means and soft groups, how many groups and the adjusted Rand index; principal components beside regression; latent semantic analysis, NMF and LDA with a step of its Gibbs sampler, and coherence; which method, when |
| [Text preprocessing](notes/text-preprocessing.md) | tokens and types, a tokenizer as an ordered list of patterns, clitics and acronyms, case folding, stopword lists and their known issues, stemming against lemmatisation, WordNet's morphy with its rules of detachment and exception lists, choosing a part of speech by tagged senses, and the vocabulary after each step of the CBC collection |
| [Topic models](notes/topic-models.md) | collocations by PMI and normalised PMI, the bag of words and the dictionary, latent Dirichlet allocation as a story and collapsed Gibbs sampling, dominant topics, NPMI and UMass coherence and how to read their curve, non-negative matrix factorisation, relevance, labels and topic maps, with worked examples |
| [Supervised learning on a table](notes/supervised-learning-on-a-table.md) | baselines, features and the filling of empty fields learned in fit, leakage and pipelines, stratified and repeated k-fold cross-validation and what its spread says, the models compared, a random search and nested cross-validation, learning curves and permutation importance, with worked examples on sixteen hand-written passengers |

The books, papers and manuals are in the
[machine learning references](../docs/references/machine-learning.md), and the datasets in
[datasets](../docs/datasets.md).
