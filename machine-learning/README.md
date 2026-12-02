**English** · [Português](README.pt-BR.md)

# Machine learning

Machine learning on real data, from the raw files to what a model reads and how well it predicts: a
collection of news texts and a passenger list of a Kaggle competition. Each folder below is a work of its
own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [covid-news-preprocessing](covid-news-preprocessing/README.md) | `newsprep`, a package and a terminal tool: the CBC news collection about COVID-19 read and described, its malformed row and repeated articles dropped, and the title, description and text of each article normalised, tokenised, folded to lower case, cleared of stopwords and lemmatised with WordNet's morphy; the result written as JSON Lines with a vocabulary and a manifest, a sample checked by hand, the vocabulary after each step; morphy compared with NLTK | `python`, with the collection and WordNet fetched by `tools/fetch_dataset.py` |
| [titanic-competition](titanic-competition/README.md) | `titanic`, a package and a terminal tool for the Titanic competition on Kaggle: the passenger lists described with survival by each main variable and SVG charts, features from the title in the name, the family and the cabin, empty fields filled inside the folds, eight models compared by stratified cross-validation repeated with fixed seeds, an ablation, a random search with its nested estimate, a learning curve, permutation importance and errors by group; the submission file written and checked against the format, a log of submissions and the notebook for Kaggle | `python`, with the competition files downloaded from Kaggle by `fetch.py` |

From the root of the repository:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet                           # once: the collection and WordNet 3.0
./run machine-learning/covid-news-preprocessing test                          # ruff and every test
./run machine-learning/covid-news-preprocessing demo                          # seven scenes, without input
./run machine-learning/covid-news-preprocessing run process                   # the processed collection, in data/
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
uv run --no-project machine-learning/titanic-competition/fetch.py --zip PATH/titanic.zip   # once, on the host
./run machine-learning/titanic-competition test                               # ruff and every test
./run machine-learning/titanic-competition demo                               # seven scenes, without input
./run machine-learning/titanic-competition run compare                        # eight models, stratified folds
./run machine-learning/titanic-competition run predict --model boosting       # the submission file
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Python, next to the classical models of the
[machine-learning self-study](../self-study/machine-learning/README.md) and the
[natural language processing](../self-study/nlp/README.md) works, whose tokenizers and classifiers read
text in the same way. The processed collection is the input of the topic extraction that comes next. The
Titanic competition applies the validation practice of the
[study of model validation](https://github.com/ruanpato/computer-science-studies/issues/113): stratified
folds, every step that learns fitted inside them, and a nested estimate for a tuned model.

## Concepts

| Note | What it explains |
|---|---|
| [Text preprocessing](notes/text-preprocessing.md) | tokens and types, a tokenizer as an ordered list of patterns, clitics and acronyms, case folding, stopword lists and their known issues, stemming against lemmatisation, WordNet's morphy with its rules of detachment and exception lists, choosing a part of speech by tagged senses, and the vocabulary after each step of the CBC collection |
| [Supervised learning on a table](notes/supervised-learning-on-a-table.md) | baselines, features and the filling of empty fields learned in fit, leakage and pipelines, stratified and repeated k-fold cross-validation and what its spread says, the models compared, a random search and nested cross-validation, learning curves and permutation importance, with worked examples on sixteen hand-written passengers |

The books, papers and manuals are in the
[machine learning references](../docs/references/machine-learning.md), and the datasets in
[datasets](../docs/datasets.md).
