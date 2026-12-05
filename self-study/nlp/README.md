**English** · [Português](README.pt-BR.md)

# Natural language processing

Studies of how a program can model, tag and classify text, give its words a place, write more of it and answer from it, on corpora in Portuguese. Each folder below is a work
of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [ngram-models](ngram-models/README.md) | n-gram language models of words and of letters, smoothed by Laplace, add-$`k`$ and Kneser-Ney (interpolated and backoff), their perplexity on held-out text, generation from a seed and a next-word prompt; compared with NLTK | `python` |
| [text-classification](text-classification/README.md) | sentiment classifiers on bag-of-words and TF-IDF features of unigrams and bigrams, with the multinomial Naive Bayes and the logistic regression of [machine learning](../machine-learning/README.md); held-out and cross-validated scores against the majority baseline, the terms that weigh most, an error analysis, training on one site and testing on another, and a prompt that explains each decision; compared with scikit-learn | `python` |
| [pos-tagging](pos-tagging/README.md) | a part-of-speech tagger of Portuguese as a hidden Markov model of one or two tags of context, decoded by the Viterbi of [hidden Markov models](../bayesian-and-stochastic/hidden-markov-models/README.md), with suffixes and shapes for unknown words, accuracy on known and unknown words with the confusion matrix, and a prompt that colours the tags; compared with the most frequent tag and with two taggers of NLTK | `python` |
| [bpe-tokenizer](bpe-tokenizer/README.md) | a byte-pair encoding tokenizer with the standard library only: the merges learned from a corpus, any UTF-8 text encoded and given back exactly, a text format for the vocabulary, tokens per word by size of the vocabulary beside bytes, characters and words, and a view that colours the tokens and explains the training step by step; compared with the library tokenizers, whose results are saved | `python` |
| [word-embeddings](word-embeddings/README.md) | word vectors learned from the Portuguese Wikipedia by skip-gram and CBOW with negative sampling, written from scratch, with gradients checked against finite differences; a prompt for neighbours and analogies, the share of analogies solved beside a baseline that ignores the relation, and maps on the principal components of [clustering and mixtures](../machine-learning/clustering-and-mixtures/README.md); compared with gensim, whose measures are saved | `python` |
| [transformer](transformer/README.md) | attention and a decoder-only transformer from scratch, in NumPy and in PyTorch, trained on subwords of [bpe-tokenizer](bpe-tokenizer/README.md) and on characters of the novels of Machado de Assis; text drawn with temperature and top-k, maps of the attention in the terminal, a cache of keys and values that is timed, and the bits per character beside the n-grams of [ngram-models](ngram-models/README.md); compared with the attention of PyTorch | `python` |
| [sequence-tasks](sequence-tasks/README.md) | the [transformer](transformer/README.md) trained on copying, reversing and adding: right answers by length, on both sides of the last length of the training, with learned positions, sines, no positions and a recurrent network; the maps of the attention measured against the position that each answer needs, and with each head switched off; a demo that trains the three and fails when one is not learned; compared with a transformer of the layers of PyTorch | `python` |
| [dense-retrieval](dense-retrieval/README.md) | search by meaning beside the BM25 of [information retrieval](../../information-retrieval/README.md), on the same collection, queries and measures: passages as the mean of word vectors and by a sentence model, the exact search beside one in groups, and the two searches joined; a published language model on the attention of the [transformer](transformer/README.md) that answers from the passages found and shows them, with and without them, on questions with known answers; compared with transformers and tokenizers, whose results are saved | `python` |

The corpus of the n-gram models, of the tagger and of the tokenizer, the Portuguese Bosque treebank of Universal
Dependencies, the dataset of the classifiers, the Sentiment Labelled Sentences of the UCI repository, the text of
the word vectors, a part of the Portuguese Wikipedia, the novels of the transformer, by Machado de Assis, and the two models of the dense retrieval are fetched by
a script and listed in
[datasets](../../docs/datasets.md). The ideas are explained in
[N-gram language models](../notes/ngram-language-models.md), [Text classification](../notes/text-classification.md),
[Part-of-speech tagging](../notes/part-of-speech-tagging.md),
[Subword tokenization](../notes/subword-tokenization.md), [Word embeddings](../notes/word-embeddings.md),
[Attention and transformers](../notes/attention-and-transformers.md),
[Three small tasks](../notes/three-small-tasks.md) and
[Dense retrieval and answers from passages](../notes/dense-retrieval.md), and the references are in the
[self-study references](../../docs/references/self-study.md).

The [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md),
in the [machine learning](../../machine-learning/README.md) area, adds stopwords and lemmatisation with
WordNet to the tokens of these works, and the
[topics of that collection](../../machine-learning/covid-news-topics/README.md) join its bigrams into one token.
