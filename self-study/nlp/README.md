**English** · [Português](README.pt-BR.md)

# Natural language processing

Studies of how a program can model and classify text, on corpora in Portuguese. Each folder below is a work
of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [ngram-models](ngram-models/README.md) | n-gram language models of words and of letters, smoothed by Laplace, add-$k$ and Kneser-Ney (interpolated and backoff), their perplexity on held-out text, generation from a seed and a next-word prompt; compared with NLTK | `python` |
| [text-classification](text-classification/README.md) | sentiment classifiers on bag-of-words and TF-IDF features of unigrams and bigrams, with the multinomial Naive Bayes and the logistic regression of [machine learning](../machine-learning/README.md); held-out and cross-validated scores against the majority baseline, the terms that weigh most, an error analysis, training on one site and testing on another, and a prompt that explains each decision; compared with scikit-learn | `python` |

The corpus of the n-gram models, the Portuguese Bosque treebank of Universal Dependencies, and the dataset of
the classifiers, the Sentiment Labelled Sentences of the UCI repository, are fetched by a script and listed in
[datasets](../../docs/datasets.md). The ideas are explained in
[N-gram language models](../notes/ngram-language-models.md) and [Text classification](../notes/text-classification.md),
and the references are in the [self-study references](../../docs/references/self-study.md).

The [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md),
in the [machine learning](../../machine-learning/README.md) area, adds stopwords and lemmatisation with
WordNet to the tokens of these works.
