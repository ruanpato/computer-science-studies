**English** · [Português](README.pt-BR.md)

# Self-study

Small programs and a first REST API, written while learning: the subsets of a word,
the Fibonacci numbers, troops shared among commanders, a news scraper and an API in Flask on PostgreSQL;
a study of Bayesian updating, from the binomial to the Beta-Binomial model, and of A/B tests on top of it; Markov chains, PageRank, random
walks and Poisson processes, simulated and exact; Markov chain Monte Carlo from scratch; hidden Markov models,
from the likelihood to learning; speech signal processing from scratch, from a WAV file to MFCCs; two offline speech
recognisers compared by their word error rate, voices compared by how well those recognisers understand them, and spoken commands
recognised by a small network;
n-gram language
models, a part-of-speech tagger, a subword tokenizer, word vectors and a small transformer of Portuguese text; linear regression three
ways, logistic regression and
Naive Bayes written from scratch, the validation of those models, nearest neighbours, trees and forests, support vector machines,
clusters, principal components and mixtures without labels, and sentiment classifiers built on the linear models.
Each folder below is a work of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [subsets](subsets/README.md) | the set of letters of a line and all its subsets, counted in binary, printed and written to a file | `c-cpp` |
| [iterative-fibonacci](iterative-fibonacci/README.md) | the first $n$ Fibonacci numbers, each one the sum of the two before it, kept in a list | `python` |
| [troop-splitter](troop-splitter/README.md) | the troops of a strategy game shared among commanders by integer division, the remainder going to the first one | `python` |
| [news-scraper](news-scraper/README.md) | the headlines of two news sites, picked out of their HTML by tag and class with Beautiful Soup; tested on recorded pages | `python` |
| [flask-restful-api](flask-restful-api/README.md) | a REST API in Flask with one resource, and a helper that lists and adds people in PostgreSQL with bound parameters | `python`, with the `postgres` service |
| [voice commands](algorithms-basics/py_implementations/voice_recognition/README.md) | the plan of a voice interface for the troop splitter; it has no code | nothing to run |
| [bayesian-and-stochastic/beta-binomial](bayesian-and-stochastic/beta-binomial/README.md) | a Beta prior updated by binomial data, its credible intervals beside the Wald, Wilson and Clopper-Pearson confidence intervals, their coverage for small samples and the posterior predictive; compared with SciPy | `python` |
| [bayesian-and-stochastic/ab-testing](bayesian-and-stochastic/ab-testing/README.md) | which of two variants has the higher rate: the probability that B is better by draws, by quadrature and by an exact sum, the expected loss of each choice, the two-proportion z test on the same counts, and what repeated looks do to both, simulated and exact; compared with SciPy | `python` |
| [bayesian-and-stochastic/markov-chains](bayesian-and-stochastic/markov-chains/README.md) | finite Markov chains with their stationary distribution by linear solve, by power iteration and by a long run, PageRank alone and added to BM25, the gambler's ruin and absorbing chains, returns of random walks to the origin, and Poisson processes, each simulation within a tolerance of its exact result; compared with SciPy | `python` |
| [bayesian-and-stochastic/mcmc](bayesian-and-stochastic/mcmc/README.md) | random-walk Metropolis-Hastings with a tuned step, Gibbs sampling and Hamiltonian Monte Carlo, with traces, autocorrelation, effective sample size and R-hat, on posteriors with an exact answer; detailed balance checked on a few states; compared with PyMC and ArviZ, whose summaries are saved | `python` |
| [bayesian-and-stochastic/hidden-markov-models](bayesian-and-stochastic/hidden-markov-models/README.md) | forward and backward with scaling and with logarithms, Viterbi with its trellis drawn step by step, posterior decoding and Baum-Welch with restarts, on the weather guessed from a cat, a loaded die and a coffee machine; compared with the enumeration of every path and with NLTK | `python` |
| [speech/signal-processing](speech/signal-processing/README.md) | WAV files, the FFT, the spectrogram, pre-emphasis and filters, the mel filter bank and MFCCs, with deltas and pitch, each written with NumPy and compared with SciPy and librosa; synthetic signals and recordings of spoken digits | `python` |
| [speech/recognition](speech/recognition/README.md) | two offline recognisers of Portuguese, Vosk and Whisper, on the same recordings: a word error rate with its alignment, text normalisation at four levels, bootstrap intervals and real-time factors, a command that transcribes a WAV file, and what each one writes when nobody speaks; the error rate compared with JiWER | `python`, with models and recordings fetched by `tools/fetch_dataset.py` |
| [speech/synthesis](speech/synthesis/README.md) | a formant synthesiser from scratch, from Portuguese spelling to phones by rules and to sound by resonators, beside a Brazilian voice of Piper and the Portuguese model of Coqui TTS, offline, with scripts for pyttsx3 and gTTS; the same twenty sentences, with real-time factors, a check of each file, the word error rate of three recognisers, spectrograms side by side, a blind listening session and a command that reads a text file aloud; the rules compared with eSpeak NG | `python`, with voices and recognisers fetched by `tools/fetch_dataset.py` |
| [speech/keyword-spotting](speech/keyword-spotting/README.md) | ten spoken commands, another word or nobody speaking, from a second of sound: the MFCCs of [signal processing](speech/signal-processing/README.md) into the network of [neural networks from scratch](../artificial-intelligence/neural-networks/README.md), tested on people that the training never heard, with a confusion matrix, changed copies of the recordings, unknown words that nobody taught, a command for WAV files and a live view; a convolutional network in PyTorch on the same clips, and a language of whistles when there are no recordings | `python`, with recordings fetched by `tools/fetch_dataset.py` |
| [nlp/ngram-models](nlp/ngram-models/README.md) | n-gram language models of words and letters of a Portuguese corpus, smoothed by Laplace, add-$`k`$ and Kneser-Ney, their perplexity on held-out text, generated sentences and a next-word prompt; compared with NLTK | `python`, with a corpus fetched by `tools/fetch_dataset.py` |
| [machine-learning/linear-regression](machine-learning/linear-regression/README.md) | least squares by the normal equation, batch, mini-batch and stochastic gradient descent, Ridge and Lasso by coordinate descent, regularisation paths and feature scaling; compared with scikit-learn | `python`, with a dataset fetched by `tools/fetch_dataset.py` |
| [nlp/text-classification](nlp/text-classification/README.md) | sentiment classifiers on bag-of-words and TF-IDF features of unigrams and bigrams, with the Naive Bayes and the logistic regression of the work below; held-out and cross-validated scores against the majority baseline, the terms that weigh most, an error analysis and a prompt that explains each decision; compared with scikit-learn | `python`, with a dataset fetched by `tools/fetch_dataset.py` |
| [nlp/pos-tagging](nlp/pos-tagging/README.md) | a part-of-speech tagger of Portuguese as a hidden Markov model of one or two tags of context, decoded by the Viterbi of [hidden Markov models](bayesian-and-stochastic/hidden-markov-models/README.md), with suffixes and shapes for unknown words, accuracy on known and unknown words with the confusion matrix, and a prompt that colours the tags; compared with the most frequent tag and with two taggers of NLTK | `python`, with a corpus fetched by `tools/fetch_dataset.py` |
| [nlp/bpe-tokenizer](nlp/bpe-tokenizer/README.md) | a byte-pair encoding tokenizer with the standard library only: the merges learned from a Portuguese corpus, any UTF-8 text encoded and given back exactly, a documented file, tokens per word by size of the vocabulary and a view that colours the tokens; compared with the library tokenizers, whose results are saved | `python`, with a corpus fetched by `tools/fetch_dataset.py` |
| [nlp/word-embeddings](nlp/word-embeddings/README.md) | word vectors learned from the Portuguese Wikipedia by skip-gram and CBOW with negative sampling, written from scratch, with gradients checked against finite differences; a prompt for neighbours and analogies, the share of analogies solved beside a baseline that ignores the relation, and maps on the principal components of [clustering and mixtures](machine-learning/clustering-and-mixtures/README.md); compared with gensim, whose measures are saved | `python`, with a text fetched by `tools/fetch_dataset.py` |
| [nlp/transformer](nlp/transformer/README.md) | attention and a decoder-only transformer from scratch, in NumPy and in PyTorch, trained on subwords of [bpe-tokenizer](nlp/bpe-tokenizer/README.md) and on characters of the novels of Machado de Assis; text drawn with temperature and top-k, maps of the attention in the terminal, a cache of keys and values that is timed, and the bits per character beside the n-grams of [ngram-models](nlp/ngram-models/README.md); compared with the attention of PyTorch | `python`, with a text fetched by `tools/fetch_dataset.py` |
| [nlp/sequence-tasks](nlp/sequence-tasks/README.md) | the [transformer](nlp/transformer/README.md) trained on copying, reversing and adding: right answers by length, on both sides of the last length of the training, with learned positions, sines, no positions and a recurrent network; the maps of the attention measured against the position that each answer needs, and with each head switched off; a demo that trains the three and fails when one is not learned; compared with a transformer of the layers of PyTorch | `python` |
| [machine-learning/logistic-and-naive-bayes](machine-learning/logistic-and-naive-bayes/README.md) | binary and softmax logistic regression by gradient descent, Gaussian and multinomial Naive Bayes, precision, recall, F1, ROC curves and calibration; compared with scikit-learn | `python` |
| [machine-learning/model-validation](machine-learning/model-validation/README.md) | k-fold and stratified cross-validation, the bias-variance decomposition by simulation and exactly, learning and validation curves, leakage and its correction by a pipeline, nested cross-validation, bootstrap intervals, grid and random search, and a case study with a part held out; compared with scikit-learn | `python` |
| [machine-learning/trees-and-forests](machine-learning/trees-and-forests/README.md) | k-nearest neighbours, decision trees by entropy and Gini, and random forests with the out-of-bag error and two importances of each feature; decision boundaries, trees drawn as text, DOT and Mermaid, and nested cross-validation; compared with scikit-learn, the trees split by split | `python` |
| [machine-learning/support-vector-machines](machine-learning/support-vector-machines/README.md) | the widest road between two classes, by subgradient descent on the hinge loss and by sequential minimal optimisation of the dual, with polynomial and RBF kernels, a duality gap with every answer, the support vectors drawn, and a page with sliders for $`C`$ and $`\gamma`$; compared with scikit-learn, and the problem that each of its classes solves | `python` |
| [machine-learning/clustering-and-mixtures](machine-learning/clustering-and-mixtures/README.md) | k-means with k-means++, principal components through the covariance and through an SVD written from scratch, and mixtures of Gaussians by EM; the number of groups by three criteria, the iterations as a film, and the posteriors of EM beside those of a hidden Markov model; compared with scikit-learn | `python` |
| [machine-learning/time-series](machine-learning/time-series/README.md) | the hourly load of two villages and of Brazil in a TimescaleDB hypertable, with window queries equal to pandas across gaps and changes of the clock; decomposition and Holt-Winters from scratch, an ARIMA and a regression on lags, from a rolling origin and beside the copy of last week, with the coverage of their intervals; compared with statsmodels | `python`, with the `postgres` service and a dataset fetched by `tools/fetch_dataset.py` |

[algorithms-basics](algorithms-basics/README.md) is the folder where these programs started: it keeps the
naming rules of that time.

From the root of the repository:

```sh
./run self-study/subsets test                        # build and check one work
echo "Ana Banana" | ./run self-study/subsets run     # run a program on one line of input
./run self-study/flask-restful-api test              # start the PostgreSQL service and check the API
./run self-study/bayesian-and-stochastic/beta-binomial demo   # play the Bayesian update, scene by scene
./run self-study/bayesian-and-stochastic/ab-testing demo      # two signs at the pier, and somebody who keeps looking
./run self-study/bayesian-and-stochastic/markov-chains demo   # chains, PageRank, ruin, walks and capybaras
./run self-study/bayesian-and-stochastic/mcmc demo            # three samplers and how to tell when they fail
./run self-study/bayesian-and-stochastic/hidden-markov-models demo   # likelihood, decoding and learning, scene by scene
./run self-study/speech/signal-processing demo                # from synthetic sounds to MFCCs, scene by scene
./run self-study/speech/recognition demo                      # two recognisers, their mistakes and a kettle
./run self-study/speech/synthesis demo                        # a robot, two neural voices and who understands them
./run self-study/speech/keyword-spotting demo                 # whistled commands, a trombone and, with the recordings, people
./run self-study/nlp/ngram-models demo                       # count, smooth, measure and generate text
./run self-study/machine-learning/linear-regression demo          # three ways to the same line, scene by scene
./run self-study/nlp/text-classification demo                # features, two classifiers and their mistakes
./run self-study/nlp/pos-tagging demo                        # tag sentences about ducks, scene by scene
./run self-study/nlp/bpe-tokenizer demo                      # papa, pata, pato and the merges that join them
./run self-study/nlp/word-embeddings demo                    # learn where ducklings live, from gossip
./run self-study/nlp/transformer demo                        # who lost the umbrella, and which head remembers
./run self-study/nlp/sequence-tasks demo                     # pato, otap and 38 + 45, learned in a minute
./run self-study/machine-learning/logistic-and-naive-bayes demo   # two classifiers, scene by scene
./run self-study/machine-learning/model-validation demo           # folds, curves, leaks and a case study
./run self-study/machine-learning/trees-and-forests demo          # a goat, her hats and three classifiers
./run self-study/machine-learning/support-vector-machines demo    # a road between geese and tomatoes
./run self-study/machine-learning/clustering-and-mixtures demo    # bees, lost socks and digits without labels
./run self-study/machine-learning/time-series demo                # a goat, a cable and who can beat last week
./run --all test                                     # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands. The scraper needs the network, which the containers of `./run` do not have, so its tests read
pages recorded in its `tests/pages/`.

## Concepts

| Note | What it explains |
|---|---|
| [Subsets, sequences and fair shares](notes/subsets-sequences-and-shares.md) | the power set counted in binary, the Fibonacci recurrence by iteration, and sharing by quotient and remainder |
| [HTTP, scraping and a REST API](notes/http-scraping-and-rest.md) | requests, methods and status codes, finding elements in HTML, resources and REST in Flask, and bound parameters in SQL |
| [Bayesian updating of a proportion](notes/bayesian-updating.md) | Bayes' rule, the conjugate Beta prior of the binomial, credible and confidence intervals, their coverage, the posterior predictive and the incomplete beta function |
| [Bayesian A/B testing](notes/bayesian-ab-testing.md) | two posteriors and their difference, the probability that one variant is better by three roads, the expected loss derived, the z test on the same counts and what each number says, the prior counted as people, and repeated looks: the false alarms of both approaches, and what a posterior promises when its prior is right |
| [Markov chains and random walks](notes/markov-chains.md) | transition matrices and diagrams, the stationary distribution with its classes and periods, how far a simulation may be from it, detailed balance, PageRank alone and in a search, absorbing chains and the gambler's ruin, returns to the origin and Pólya's theorem, the Poisson process and its wait, and tolerances in standard errors |
| [Markov chain Monte Carlo](notes/markov-chain-monte-carlo.md) | draws instead of integrals, Metropolis-Hastings, Gibbs sampling and Hamiltonian Monte Carlo with why detailed balance makes each one work, the size of a step, and traces, autocorrelation, effective sample size and R-hat with what they cannot show |
| [Hidden Markov models](notes/hidden-markov-models.md) | the model and its two assumptions, forward and backward on a trellis, scaling and logarithms, posteriors, Viterbi, and Baum-Welch with the argument for its growing likelihood |
| [Speech signal processing](notes/speech-signal-processing.md) | WAV files, the DFT and the FFT, windows and the STFT, pre-emphasis and filters, the mel scale, MFCCs, deltas and pitch by autocorrelation |
| [Speech recognition and its error rate](notes/speech-recognition.md) | recognition as a search through an acoustic model, a dictionary and a language model, and as writing by an encoder and a decoder, why the second may write what nobody said, the word error rate by alignment, text normalisation, the bootstrap over sentences and the real-time factor |
| [Speech synthesis](notes/speech-synthesis.md) | from a text to phones by rules, with the stress and the joins between words, formants as a cascade of resonators, VITS from the symbols to the samples, and how to compare voices by a recogniser, by listeners and by speed |
| [Keyword spotting](notes/keyword-spotting.md) | one answer for a second of sound, the classes "unknown" and "silence", a split by speaker and its bootstrap, the confusion matrix, copies moved in time and noisy, convolution and pooling against a fully connected layer, and how a sound that goes on becomes commands |
| [N-gram language models](notes/ngram-language-models.md) | the chain rule and the Markov assumption, sentence markers, counts and maximum likelihood, Laplace and add-$`k`$, absolute discounting and Kneser-Ney with continuation counts, interpolation and backoff, perplexity and sampling |
| [Linear regression three ways](notes/linear-regression.md) | least squares and the normal equations by Cholesky and QR, Ridge and shrinkage, gradient descent with the step 1/L and the condition number, feature scaling, mini-batches, learning-rate schedules and averaging, the Lasso by coordinate descent with the duality gap, and regularisation paths |
| [Logistic regression and Naive Bayes](notes/logistic-regression-and-naive-bayes.md) | the cross-entropy and its gradient, the softmax, gradient descent and the gradient check, the Naive Bayes decision rule with smoothing, precision, recall, F1, the ROC curve, and calibration |
| [Model validation and the bias-variance trade-off](notes/model-validation.md) | the error on new data as bias, variance and noise, k-fold and stratified cross-validation and what their spread says, how to read learning and validation curves, leakage, the flattery of the winner of a search and nested cross-validation, and a study in order |
| [Neighbours, trees and forests](notes/neighbours-trees-and-forests.md) | distances and the choice of $`k`$, entropy, Gini and the gain of a split, greedy trees and their limits, why averaging correlated trees works, bagging and the out-of-bag error, and what two importances say of a feature |
| [Support vector machines and kernels](notes/support-vector-machines.md) | the margin and the hinge loss, subgradients, the primal and the dual derived, the gap that proves an answer, who the support vectors are, the kernel trick with the polynomial and the RBF kernels, what $`C`$ and $`\gamma`$ do, and sequential minimal optimisation by hand |
| [Clusters, components and mixtures](notes/clusters-components-and-mixtures.md) | k-means and why it stops, k-means++, the elbow, the silhouette and the BIC, principal components as eigenvectors and as singular vectors, the E and M steps derived, why the likelihood never falls, and k-means and hidden Markov models as relatives of the mixture |
| [Time series](notes/time-series.md) | instants and clocks, hypertables, `RANGE` and `ROWS`, gaps filled from the past, continuous aggregates, trend, season and remainder by moving averages and by local lines, Holt-Winters and how its error grows, ARIMA as a regression tied to two weights, the rolling origin, the MASE and the coverage of an interval |
| [Text classification](notes/text-classification.md) | tokens and n-grams, the bag of words and TF-IDF, Naive Bayes and logistic regression on words as one weight per term, negation marking, the majority baseline, macro F1 and cross-validation without leaks |
| [Part-of-speech tagging](notes/part-of-speech-tagging.md) | the tagset and the baseline, the hidden Markov model of words and tags, counts with a prior, unknown words by their endings and shapes, trigrams as pairs of tags, and how to measure a tagger |
| [Subword tokenization](notes/subword-tokenization.md) | words, characters and the units between them, the bytes of UTF-8, byte-pair encoding with its ties and its two ways of counting, why no string is learned twice, encoding in the order of the merges, special tokens, and the size of a vocabulary |
| [Word embeddings](notes/word-embeddings.md) | words by their company, skip-gram and CBOW, negative sampling with its gradients, subsampling and the alias table, the vectors as a factorisation of the mutual information, neighbours, analogies and their baseline, and the biases of the text |
| [Attention and transformers](notes/attention-and-transformers.md) | queries, keys and values with an example by hand, the division by the square root, the causal mask, several heads, positions, residual blocks and layer normalisation, the count of the parameters, the training and its two losses, temperature and top-k, the cache, how far to trust an attention map, and what separates a small model from the large ones |
| [Three small tasks](notes/three-small-tasks.md) | what copying, reversing and adding ask of a transformer: where to look, with a circle of places and a rotation, the carry and the order of the digits, what the causal mask says without positions, why longer inputs fail, maps beside ablation, and how much zero failures say |

The books, the papers and the manuals are in the [self-study references](../docs/references/self-study.md).
