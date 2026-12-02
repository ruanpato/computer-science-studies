**English** · [Português](README.pt-BR.md)

# k-NN, decision trees and random forests

Three classifiers written from scratch with NumPy: the k-nearest neighbours with a choice of distance, a decision
tree that splits by entropy or by the Gini impurity, and a random forest with its out-of-bag error and two
importances of each feature. The goat Jurema and the hats she eats show what each one can see, and a public dataset
shows what each one is worth beside scikit-learn and beside a linear model.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; scikit-learn as the reference and for the public datasets; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python keeps this work next to its neighbours: the data comes from
[logistic regression and Naive Bayes](../logistic-and-naive-bayes/README.md), and the folds, the pipeline and the
nested cross-validation from [model validation](../model-validation/README.md).

## What it asks

A study of three families of classifiers:

- k-nearest neighbours with a choice of the distance and of $k$;
- a decision tree with the entropy and the Gini impurity, and with limits of depth and of leaf size;
- a random forest with bootstrap samples and a random subset of the features at each node;
- the importance of the features by the decrease of impurity and by permutation;
- the accuracy compared with scikit-learn, and a small tree printed as text;
- public data with its licence checked, and the entropy, the Gini impurity and bagging explained with formulas.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/machine-learning/trees-and-forests test                      # ruff and the 71 tests
./run self-study/machine-learning/trees-and-forests run datasets              # two public datasets and five invented ones
./run self-study/machine-learning/trees-and-forests run splits                # the best first questions, with their gains
./run self-study/machine-learning/trees-and-forests run tree --max-depth 2    # a small tree as text
./run self-study/machine-learning/trees-and-forests run tree --format dot --out build/tree.dot    # for Graphviz
./run self-study/machine-learning/trees-and-forests run neighbours            # k-NN by k, distance and scale
./run self-study/machine-learning/trees-and-forests run map --model 15-nn     # the pasture drawn with letters
./run self-study/machine-learning/trees-and-forests run forest                # what looking at few features gains
./run self-study/machine-learning/trees-and-forests run oob                   # out-of-bag error beside 5 folds
./run self-study/machine-learning/trees-and-forests run importance            # two importances that disagree
./run self-study/machine-learning/trees-and-forests run compare               # each model against scikit-learn's
./run self-study/machine-learning/trees-and-forests run validate              # nested cross-validation, about 20 seconds
./run self-study/machine-learning/trees-and-forests run plot                  # five SVG charts in build/plots
./run self-study/machine-learning/trees-and-forests demo                      # eight scenes, each checked
./run self-study/machine-learning/trees-and-forests shell                     # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Most commands take `--dataset` and `--seed`, and the
same seed gives the same numbers; `--no-color` (before the command) or the `NO_COLOR` variable turns the colours
off, and `python -m trees <command> --help` lists the other options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m trees tree`, `python3 -m trees demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m trees tree`, `python -m trees demo`, `python -m unittest discover -s tests -v` |

The work finds its neighbours in the repository by itself (`trees/siblings.py`), so it needs the whole clone, not
only this folder. The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib
3.11.2, ruff 0.17.6). Nothing was run natively on Linux, macOS or Windows.

### Example

Jurema, the goat of Vila Sossego, ate five of ten hats. Which question about a hat is the best one to ask first, and
what does the tree do with it?

```text
$ ./run self-study/machine-learning/trees-and-forests run splits --top 4
ten-hats: [5 5] samples of ignored, eaten. Entropy 1.0000 bits, Gini 0.5000.

cut                                      yes        no   entropy    gain      Gini    gain
smell of cheese <= 3.5?                [4 0]     [1 5]    0.3900  0.6100    0.1667  0.3333
smell of cheese <= 2.5?                [3 0]     [2 5]    0.6042  0.3958    0.2857  0.2143
smell of cheese <= 6.5?                [5 2]     [0 3]    0.6042  0.3958    0.2857  0.2143
smell of cheese <= 4.5?                [4 1]     [1 4]    0.7219  0.2781    0.3200  0.1800

Sorted by entropy. The impurity after a cut is the mean of its two sides, weighted by their sizes.

$ ./run self-study/machine-learning/trees-and-forests run tree --dataset ten-hats
[samples of ignored, of eaten] gini of the node
smell of cheese <= 3.5?  [5, 5] 0.500
|-- yes: ignored  [4, 0] 0.000
`-- no: brim (cm) <= 14.5?  [1, 5] 0.278
    |-- yes: eaten  [0, 5] 0.000
    `-- no: ignored  [1, 0] 0.000

depth 2, 3 leaves; accuracy 1.0000 on 10 training samples
```

## Data

| Dataset | What it is | Licence | Used for |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 samples, 30 measurements of cell nuclei, malignant or benign | CC BY 4.0 | the comparisons and the nested validation |
| `digits` | Optical Recognition of Handwritten Digits: 1797 digits as 8 by 8 counts | CC BY 4.0 | the comparisons, with ten classes |
| `ten-hats` | invented: ten hats by smell of cheese and brim | none | a tree by hand |
| `pasture` | invented: 300 hats by where they landed; Jurema eats within the 4 m of her rope, and 8% of the fates are turned around | none, made from a seed | the boundaries, where the truth is known |
| `wardrobe` | invented: 400 of those hats with four columns more: a copy of one, and a price, a serial number and a ribbon that say nothing | none, made from a seed | the two importances |
| `sourdough`, `fruit-stall` | invented, from the classifiers work | none, made from a seed | more comparisons |

The two public datasets come from the UCI Machine Learning Repository and are part of the scikit-learn package, so
nothing is downloaded. The loader of the classifiers work checks the SHA-256 of each file before reading it and
refuses another file. The licences, the checksums and the citations are in the
[list of datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## Results

**Beside scikit-learn**, on the same 427 training and 142 test samples of `breast-cancer` (`run compare`):

| Model | Ours | scikit-learn | Same answer | What was compared |
|---|---:|---:|---:|---|
| 5-NN, Euclidean, standardised | 0.9577 | 0.9577 | 1.000 | the distances agree to rounding |
| tree, Gini, depth 3 | 0.9296 | 0.9085 | 0.979 | 9 nodes equal, 2 ties, 0 different |
| tree, entropy, depth 3 | 0.9085 | 0.9085 | 1.000 | 9 nodes equal, 0 ties, 0 different |
| forest of 100 trees | 0.9577 | 0.9437 | 0.986 | out-of-bag error 0.0422 and 0.0422 |

A **tie** is a node where two cuts are equally good. scikit-learn breaks it by a random order of the features and
this work by the order of the columns, so two correct trees may part there, and the first Gini tree does. The
comparison walks both trees from the root and stops at the ties; down to them no split differs, on the two public
datasets and on 300 random ones. Forests use other random numbers, and are compared by their accuracy.

**The three families**, by nested cross-validation on the 427 samples of the development part of the
[case study of model validation](../model-validation/README.md#the-case-study), with its folds (`run validate`):

| Family | Settings searched | Estimate | Spread over the outer folds |
|---|---:|---:|---:|
| k-NN, standardised | 12 | 0.9673 | 0.017 |
| tree | 12 | 0.9251 | 0.020 |
| forest of 50 trees | 3 | 0.9555 | 0.010 |
| logistic regression, from that study | 6 | **0.9766** | 0.008 |

What the numbers support: one tree is about four points behind the others, more than its spread. The order of the
other three is less certain, since their differences are about the size of the spreads. The part held out in that
study is not read here, because it was made to be read once.

**What each one sees.** In the pasture the truth is a circle. `run map` draws each model, and `boundaries.svg` shows
six of them with the hats. One neighbour learns every odd fate and agrees with the circle on 89.9% of the area;
fifteen, on 96.2%. A tree without limits, on 87.1%; a small one draws a box, 92.3%; a hundred deep trees together,
95.7%.

## Concepts

- **k-nearest neighbours.** Keep the data; a new sample gets the class with the most votes among the $k$ closest. No
  cost to fit, $O(nd)$ for each prediction. Small $k$: variance. Large $k$: bias.
- **Impurity.** With $p_c$ the shares of the classes in a node, the entropy is $H = -\sum p_c \log_2 p_c$ and the
  Gini impurity $G = 1 - \sum p_c^2$. A split is worth the impurity of the node minus the mean impurity of its
  children, weighted by their sizes; it is never negative.
- **Decision tree.** At each node, try every threshold of every feature and keep the split worth the most;
  $`O(d\,n \log n)`$ per node with sorted columns and cumulative counts. Its regions are boxes, and only the order of
  the values matters.
- **Bagging and random forest.** The mean of $B$ trees with variance $\sigma^2$ and correlation $\rho$ has the
  variance $\rho \sigma^2 + \frac{1 - \rho}{B} \sigma^2$. Bootstrap samples and random subsets of the features lower
  $\rho$.
- **Out-of-bag error.** Each tree misses about $e^{-1} \approx 37$% of the samples, which can judge it.
- **Importance.** By impurity: the decrease each feature brought, free and biased. By permutation: the accuracy lost
  when its column is shuffled, on samples the model has not seen.

The full explanation, with worked examples, is in
[Neighbours, trees and forests](../../notes/neighbours-trees-and-forests.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 71
tests of `tests/` with unittest, each named after what it shows, in about a minute:

- `test_knn.py`: distances and votes by hand; the triangle inequality; the two ends of $k$; ties;
- `test_tree.py`: the impurities and the splits by hand, with fractions; the search against brute force on 200 random
  groups; the tree of the ten hats; an exclusive or; limits that hold; the same groups in other units; the drawings as
  text, DOT and Mermaid;
- `test_forest.py`: the share out of the bag, the out-of-bag vote of one hat, the error on 20,000 new hats; the
  expected drop of a permutation over all exchanges; the importance of a serial number;
- `test_reference.py`: neighbours, distances and probabilities equal to `KNeighborsClassifier`; trees equal to
  `DecisionTreeClassifier` node by node, down to the first tie; forests within two points of
  `RandomForestClassifier` on average, and both importances close to the reference's;
- `test_cli.py`: each command, the messages for wrong requests, the demo and the charts.

```sh
./run self-study/machine-learning/trees-and-forests test
```

## Limitations

- Classification only. There are no regression trees, no boosting, no missing values and no categorical features with
  more than two values, except as numbers.
- The trees stop by limits and are not pruned afterwards.
- k-NN compares each new sample with the whole training set; there is no k-d tree, and 1,797 digits are comfortable but
  a million would not be.
- The forest is sequential NumPy: 100 trees on 427 samples take about a second. scikit-learn is compiled, and much
  faster on larger data.
- A forest averages the probabilities of its trees, as scikit-learn does; Breiman's original counts one vote per tree.
- The permutation importance measures accuracy and one feature at a time, so features that repeat each other hide
  each other.
- The DOT files follow the [DOT language](https://graphviz.org/doc/info/lang.html) and the tests check their nodes,
  edges and quotes, but Graphviz is not in the image and no file was drawn with it.
- The nested validation uses one dataset and one set of folds. It says nothing about which family is better elsewhere.

## Beyond the assignment

- **The learned tree as a Graphviz file and as a Mermaid diagram**, which GitHub draws:
  `run tree --format dot --out build/tree.dot`, then `dot -Tsvg build/tree.dot -o tree.svg` on a machine with
  Graphviz; `run tree --format mermaid`.
- **The out-of-bag error beside cross-validation**, tree by tree: `run oob`, and `out-of-bag.svg`.
- **Decision boundaries** of six models over the pasture, with the share of the area each one gets right: `run map`
  with letters, and `boundaries.svg`.
- **What a forest gains from its trees being different**: the accuracy of one tree, how often two trees agree, and the
  accuracy of the forest, by the number of features per node: `run forest --dataset digits`.
- **Useless columns that look important**, and two copies that share their importance: `run importance`.
- **Nested cross-validation** of the three families beside the logistic regression: `run validate`.
- **A scripted demo** of eight scenes, each checked: `demo`.

## For other works

The models have `fit`, `predict` and `predict_proba`, so they go into the pipelines of
[model validation](../model-validation/README.md) and into the functions of scikit-learn that only need those:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/trees-and-forests")
from trees import DecisionTree, KNearestNeighbours, RandomForest, permutation_importance

# X_train, y_train, X_test, y_test: arrays, with any labels
forest = RandomForest(n_trees=200, seed=1).fit(X_train, y_train)
forest.oob_error_
permutation_importance(forest, X_test, y_test).mean
```

The [Titanic competition](../../../machine-learning/titanic-competition/README.md) uses the trees and the forest of
scikit-learn on passengers, and reads their importances.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory, 13(1), 21–27,
  1967.
- QUINLAN, J. R. Induction of decision trees. Machine Learning, 1(1), 81–106, 1986.
- HYAFIL, L.; RIVEST, R. L. Constructing optimal binary decision trees is NP-complete. Information Processing
  Letters, 5(1), 15–17, 1976.
- BREIMAN, L. Bagging predictors. Machine Learning, 24(2), 123–140, 1996.
- BREIMAN, L. Random forests. Machine Learning, 45(1), 5–32, 2001.
- STROBL, C.; BOULESTEIX, A.-L.; ZEILEIS, A.; HOTHORN, T. Bias in random forest variable importance measures:
  illustrations, sources and a solution. BMC Bioinformatics, 8, 25, 2007.
- scikit-learn 1.9.1, the reference models and the public datasets.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
