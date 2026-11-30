**English** · [Português](README.pt-BR.md)

# Natural language processing

Studies of how a program can model and classify text, on corpora in Portuguese. Each folder below is a work
of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [ngram-models](ngram-models/README.md) | n-gram language models of words and of letters, smoothed by Laplace, add-$k$ and Kneser-Ney (interpolated and backoff), their perplexity on held-out text, generation from a seed and a next-word prompt; compared with NLTK | `python` |

The corpus, the Portuguese Bosque treebank of Universal Dependencies, is fetched by a script and listed in
[datasets](../../docs/datasets.md). The ideas are explained in
[N-gram language models](../notes/ngram-language-models.md), and the references are in the
[self-study references](../../docs/references/self-study.md).
