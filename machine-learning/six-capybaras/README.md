**English** · [Português](README.pt-BR.md)

# Six capybaras through every model

The worked examples of the notes on [supervised](../notes/supervised-learning.md) and
[unsupervised](../notes/unsupervised-learning.md) learning, computed by the implementations of this repository.
One table of six capybaras, small enough to check by hand, goes through regression, classification, trees,
groups and components, and six letters about dogs and trees go through the topic models.

| | |
|---|---|
| Area | [Machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the works linked under "The map"; scikit-learn for boosting, NMF and the variational LDA, which the repository does not write from scratch; ruff; unittest |
| Runs in | `python` |

## What it asks

Notes that explain the algorithms and formulas of the machine learning area and link each one to the code that
shows it, and a way to know that text and code agree.

- a note on supervised learning: regression, classification, losses, overfitting, regularisation and metrics;
- a note on unsupervised learning: groups, dimensionality reduction and topic models;
- every formula explained where it is used, and every concept linked to its implementation;
- diagrams of the way from data to a validated model;
- every number, link and command of the notes checked by a test.

## The map

Where each algorithm is explained from the start, and where its code is. The notes of this work compare them;
the last column says when each one is a good first try.

| Algorithm | Derivation | Implementation | Reach for it when |
|---|---|---|---|
| least squares, Ridge, Lasso | [Linear regression three ways](../../self-study/notes/linear-regression.md) | [linear-regression](../../self-study/machine-learning/linear-regression/README.md) | a number to predict, and the effect of each feature to read |
| logistic regression, Naive Bayes, metrics, calibration | [Logistic regression and Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.md) | [logistic-and-naive-bayes](../../self-study/machine-learning/logistic-and-naive-bayes/README.md) | a class to predict, with a probability |
| nearest neighbours, trees, random forests | [Neighbours, trees and forests](../../self-study/notes/neighbours-trees-and-forests.md) | [trees-and-forests](../../self-study/machine-learning/trees-and-forests/README.md) | few dimensions, or a table of mixed columns |
| support vector machine, kernels | [Support vector machines and kernels](../../self-study/notes/support-vector-machines.md) | [support-vector-machines](../../self-study/machine-learning/support-vector-machines/README.md) | borders that bend, up to some thousands of samples |
| boosting | [Supervised learning](../notes/supervised-learning.md#forests-and-boosting-many-trees), in short | scikit-learn, in the [Titanic competition](../titanic-competition/README.md) | a table, and time to tune |
| cross-validation, bias and variance | [Model validation](../../self-study/notes/model-validation.md) | [model-validation](../../self-study/machine-learning/model-validation/README.md) | always |
| k-means, mixtures of Gaussians, principal components | [Clusters, components and mixtures](../../self-study/notes/clusters-components-and-mixtures.md) | [clustering-and-mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.md) | no answers: groups, or fewer dimensions |
| latent semantic analysis, NMF, LDA | [Unsupervised learning](../notes/unsupervised-learning.md#topics) | the SVD of [clustering-and-mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.md), the Gibbs sampler of [covid-news-topics](../covid-news-topics/README.md), and scikit-learn | a collection of texts |
| features, baselines, leaks, nested search | [Supervised learning on a table](../notes/supervised-learning-on-a-table.md) | [titanic-competition](../titanic-competition/README.md) | real data |
| tokens, lemmas, vocabulary | [Text preprocessing](../notes/text-preprocessing.md) | [covid-news-preprocessing](../covid-news-preprocessing/README.md) | before any model of text |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run machine-learning/six-capybaras test           # ruff and the 52 tests
./run machine-learning/six-capybaras run            # every example
./run machine-learning/six-capybaras run degrees    # one of them, or several names
./run machine-learning/six-capybaras demo           # every example, and eight checks
./run machine-learning/six-capybaras shell          # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The examples are `herd`, `losses`, `line`,
`degrees`, `shrinkage`, `probabilities`, `thresholds`, `cuts`, `classifiers`, `boosting`, `groups`,
`components`, `topics` and `sampler`. The output has no colours.

### Natively

The work imports the packages of six other works by their place in the repository, so it needs the whole clone,
and nothing on `PYTHONPATH`.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn`; ruff for the format and lint checks | `python3 -m capybaras demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m capybaras demo`, `python -m unittest discover -s tests -v` |

Everything was run in the container only (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, ruff 0.17.6); the
native commands were not tried on Linux, macOS or Windows.

### Example

```text
$ ./run machine-learning/six-capybaras run degrees classifiers
== degrees: Polynomials: the training error falls, the error held out does not
   degree  MSE, training  MSE, held out  slices at 0 h  at 7 h
   0               3.583          5.160            4.5     4.5
   1               0.667          1.567            1.0     8.0
   2               0.595          4.040            2.0     9.0
   3               0.225          5.911            6.7     4.3
   4               0.130         68.600           12.7    10.3
   5               0.000              -          -13.0    36.0

== classifiers: Right on the six, and right when held out
   classifier           right, training  right, held out
   majority                       0.667            0.667
   logistic regression            0.667            0.500
   Naive Bayes                    0.667            0.500
   1 neighbour                    1.000            0.500
   3 neighbours                   0.667            0.500
   tree                           1.000            0.500
```

The herd is invented: hours in the sun, slices of watermelon eaten afterwards, and who fell asleep in the
wheelbarrow of the Lagoa do Cochilo. The numbers were chosen so that the line is exactly $y = x + 1$.

## Concepts

- **One skeleton.** Every supervised model minimises a mean loss plus a penalty,
  $`\frac1n\sum_i \ell(y_i, f_\theta(x_i)) + \lambda\,\Omega(\theta)`$. The losses come from likelihoods, and the
  penalties from priors.
- **The training error is not a result.** The polynomial of degree 5 errs by nothing on the six capybaras, and
  predicts $-13$ slices without sun.
- **Measures answer questions.** Accuracy needs the majority class beside it, the threshold follows from the
  costs, and precision depends on how rare the positives are.
- **One table as a product of two.** k-means, mixtures, components, NMF and LDA all describe $X$ by $ZW$, and
  differ in what $Z$ and $W$ may be.

The full explanation is in [Supervised learning](../notes/supervised-learning.md) and
[Unsupervised learning](../notes/unsupervised-learning.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and
the 52 tests of `tests/` with unittest:

- `test_examples.py`: the examples against arithmetic done in the test, in fractions where there are some: the
  formulas of Ridge and the Lasso, which scikit-learn confirms, the gains of the tree, Bayes' rule for Dalva,
  the pairs of the ROC, the costs of a threshold, a round of boosting, k-means, the quadratic of the two
  variances, the updates of NMF, and the step of Gibbs against the posterior itself;
- `test_notes.py`: every number in the tables and in most of the worked examples of the two notes, in both
  languages; every link and its anchor, with the language it leads to; every function that a note says is in a
  file; every command; and that the two languages have the same headings, tables and formulas;
- `test_cli.py`: the examples by name, an unknown name, and the demo.

```sh
./run machine-learning/six-capybaras test
```

## Limitations

- Six samples show how a model computes, and not whether it is good. The other works have the real comparisons.
- Nothing is implemented here. Boosting, NMF and the variational LDA are the ones of scikit-learn, and the
  support vector machine has no example.
- The tests of the notes check numbers, links and names; whether the explanation is right is for a reader.
- The links to web pages are not followed, because the containers have no network.
- The last digits of the iterative fits may change with another version of a library. The notes show two or
  three decimals.

## Beyond the assignment

- **The map** of the algorithms, with the derivation, the code and when to use each one: above, and with the
  details in the two notes.
- **The notes as a test**: `test_notes.py`.
- **Every example as a command**: `run NAME`.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. Proceedings of the National Academy of Sciences,
  101(suppl. 1), 5228–5235, 2004.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401,
  788–791, 1999.
- scikit-learn 1.9.1, for boosting, NMF and LDA.

Where and when each entry was checked is in the
[machine learning references](../../docs/references/machine-learning.md), with the others that the two notes
cite.
