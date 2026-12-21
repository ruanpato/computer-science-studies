**English** · [Português](README.pt-BR.md)

# Titanic competition on Kaggle

An end-to-end solution of the getting-started competition "Titanic - Machine Learning from Disaster" of
Kaggle: who survived the sinking, predicted from the passenger list. The work describes the lists, derives
features from the name, the family and the cabin, compares eight models by stratified cross-validation in
scikit-learn pipelines with fixed seeds, and writes the submission file with one command, checked against
the format before it is sent. Each submission is recorded in [submissions.md](submissions.md).

| | |
|---|---|
| Area | [Machine learning](../README.md) |
| Language and tools | Python 3.10 or newer; scikit-learn, NumPy, SciPy and matplotlib; ruff; unittest |
| Runs in | `python` |

Python and scikit-learn keep the work next to the classical models of the
[machine-learning self-study](../../self-study/machine-learning/README.md), and the same package runs inside
the notebook that the competition rules ask for on Kaggle. It applies the validation practice that the
[study of model validation](../../self-study/machine-learning/model-validation/README.md) covers:
stratified folds, every step fitted inside the folds, and a nested estimate for a tuned model.

## What it asks

Build a classifier of survival on the competition data and take it through Kaggle's submission process.

- read the rules of the competition first and follow them: one account per person, a daily limit of
  submissions, no hand labelling, no outside knowledge of who survived;
- download the data with a script that uses the Kaggle credentials of the maintainer, kept outside the
  repository, and check a checksum; never commit the data;
- explore the data, with charts of survival by the main variables;
- fill the empty fields, encode the categories and derive features such as the size of the family and the
  honorific in the name;
- compare several models with stratified cross-validation in scikit-learn pipelines;
- write the submission file with one command and check it against the expected format;
- send each submission from the maintainer's account, only after asking, commit before each one, and log its
  public score with the date, since Kaggle drops scores from the leaderboard after two months;
- share the same code as a public notebook of the competition on Kaggle.

## How to run

### The competition files

The files belong to the competition and its rules allow them to be used only for the competition and for
non-commercial academic work, and not to be passed on, so they are not in the repository, nor is any row of
them. They come as `titanic.zip`, 34,877 bytes, holding `train.csv` (891 passengers with their outcome),
`test.csv` (418 passengers without it) and `gender_submission.csv` (an example submission). To get them, join
the competition on Kaggle (the page asks to accept its rules) and then either:

```sh
# download titanic.zip from the Data page of the competition, then, from the root of the repository:
uv run --no-project machine-learning/titanic-competition/fetch.py --zip PATH/titanic.zip

# or, with the Kaggle API token set up as the Kaggle client documents, outside the repository:
uv run --no-project machine-learning/titanic-competition/fetch.py
```

`fetch.py` runs on the host, not in the container. Without `--zip` it calls `kaggle competitions download -c
titanic` of the `kaggle` package 2.2.5 through `uvx`, which fetches that package and its dependencies from
PyPI; the script never reads the token. It keeps the zip in `data/titanic/`, which Git ignores, only when the
SHA-256 of `train.csv` and `test.csv` are the ones in [datasets](../../docs/datasets.md), and the program
checks them again before every read. `fetch.py --check` checks the file that is there.

Without the files, `--synthetic` uses the Gravy Boat: 600 invented passengers with outcomes and 300
without, drawn by [`titanic/synthetic.py`](titanic/synthetic.py) from an invented rule of survival. The
tests and the demo need nothing else; the tests that read the competition files run when they have been
fetched.

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run machine-learning/titanic-competition test                  # ruff and every test
./run machine-learning/titanic-competition demo                  # seven scenes, without input
./run machine-learning/titanic-competition run describe          # the lists, empty fields, survival by variable
./run machine-learning/titanic-competition run plots             # SVG charts in build/plots/
./run machine-learning/titanic-competition run features          # the features of the hand-written passengers
./run machine-learning/titanic-competition run compare           # eight models, 5 folds repeated 5 times
./run machine-learning/titanic-competition run ablation          # which features help the random forest
./run machine-learning/titanic-competition run tune              # random search of boosting, nested estimate
./run machine-learning/titanic-competition run curve             # learning curve of the random forest
./run machine-learning/titanic-competition run explain           # permutation importance and errors by group
./run machine-learning/titanic-competition run predict --model boosting   # build/submission-boosting.csv
./run machine-learning/titanic-competition run validate build/submission-boosting.csv
./run machine-learning/titanic-competition run notebook --model boosting  # build/kaggle/titanic-competition.ipynb
./run machine-learning/titanic-competition run log               # the submissions logged, and how many fit today
./run machine-learning/titanic-competition shell                 # a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command takes `--no-color` (or the
`NO_COLOR` variable); the ones that read data take `--synthetic` for the Gravy Boat or `--data PATH` for
another `titanic.zip` or a folder with `train.csv` and `test.csv`; the ones that cross-validate take
`--folds`, `--repeats`, `--seed` (67 by default) and `--jobs`. `python -m titanic --help` lists everything.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.10 or newer and `pip install numpy scipy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m titanic compare`, `python3 -m titanic demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with scikit-learn --with matplotlib python -m titanic compare` and the same with `-m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, scikit-learn 1.9.1, NumPy
2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6). On the host only `fetch.py --zip` and `fetch.py
--check` ran, with Python 3.12 through `uv`; the download through the Kaggle client did not run, since the
files were downloaded from the Data page. The code uses `OneHotEncoder(sparse_output=...)`, which
scikit-learn has since version 1.2; older versions were not tried.

### Example

The comparison on the competition files (`run compare`, about 13 seconds):

```text
Models on the passenger lists of the Kaggle competition
stratified 5-fold cross-validation, repeated 5 times, seed 67; engineered features; accuracy on each validation fold

model           mean     std     min     max  training      gap  seconds  what
------------  ------  ------  ------  ------  --------  -------  -------  -----------------------------------------------------------
boosting      0.8319  0.0267  0.7809  0.8764    0.9087  +0.0768      4.1  gradient boosting, 200 trees of depth 3, learning rate 0.05
forest        0.8276  0.0307  0.7709  0.8933    0.8750  +0.0474      6.7  random forest, 300 trees of depth at most 7
logistic      0.8272  0.0319  0.7598  0.8933    0.8387  +0.0115      0.5  logistic regression, L2 penalty, C = 1
svm           0.8263  0.0310  0.7709  0.8876    0.8471  +0.0208      0.8  support vector machine, RBF kernel, C = 1
tree          0.8139  0.0273  0.7765  0.8764    0.8620  +0.0480      0.4  decision tree, depth at most 5
knn           0.8110  0.0331  0.7528  0.8764    0.8350  +0.0240      0.5  k nearest neighbours, k = 15, on scaled features
sex-majority  0.7868  0.0282  0.7416  0.8315    0.7868  +0.0000      0.0  the most common outcome of each sex in the training rows
majority      0.6162  0.0024  0.6124  0.6180    0.6162  +0.0000      0.0  always the most common outcome of the training rows
```

The six models land within about two points of each other, and the standard deviation across folds is
about three points, so the order of the first four is not settled by these folds; they beat the rule "the
women survive" by 2.4 to 4.5 points.

## The analysis

`run describe` counts, over the training list; every group of five passengers or more is shown here.

- **Empty fields.** Age is empty for 177 of 891 passengers in the training list and 86 of 418 in the test
  list, the cabin for 687 and 327, the port for 2 and 0, and the fare for 0 and 1.
- **Survival.** 342 of 891 passengers survived (38.4%).

| Variable | Survival rate by group |
|---|---|
| sex | female 74.2% (314), male 18.9% (577) |
| ticket class | 1st 63.0% (216), 2nd 47.3% (184), 3rd 24.2% (491) |
| title | Mr 15.7% (517), Mrs 79.4% (126), Miss 70.3% (185), Master 57.5% (40), Rare 34.8% (23) |
| age | 0–11: 57.4% (68), 12–17: 48.9% (45), 18–29: 35.1% (271), 30–44: 42.3% (215), 45–59: 40.4% (89), 60+: 26.9% (26), unknown: 29.4% (177) |
| family | alone 30.4% (537), 2 to 4: 57.9% (292), 5 or more: 16.1% (62) |
| port | Cherbourg 55.4% (168), Queenstown 39.0% (77), Southampton 33.7% (644) |
| cabin | known 66.7% (204), unknown 30.0% (687) |
| deck | B 74.5% (47), C 59.3% (59), D 75.8% (33), E 75.0% (32), A 46.7% (15), F 61.5% (13) |

Sex and class carry most of it; the title adds age to sex (Master is a boy), an unknown age goes with a lower
rate, and 176 of the 204 known cabins are in first class, so the deck mostly repeats the class. `run plots` draws one SVG
chart per variable and one of the ages of survivors and of the others, into `build/plots/`.

## Features

`FeatureBuilder` turns the ten raw columns into eleven features, and its `fit` learns how to fill empty
fields from the training rows only, so cross-validation learns them again on each training fold:

| Feature | From | How |
|---|---|---|
| `pclass`, `sex` | class, sex | as categories |
| `age` | age, name | an empty age gets the median age of the passenger's title in the training rows |
| `age_missing` | age | 1 when the age was empty |
| `fare` | fare, class | $\log(1 + \text{fare})$; an empty fare gets the median fare of the class |
| `embarked` | port | an empty port gets the most common one |
| `title` | name | the honorific between the comma and the full stop: Mr, Mrs (and Mme), Miss (and Mlle, Ms), Master, and Rare for every other |
| `family_size` | siblings and spouses, parents and children | the two counts plus one |
| `family` | the same | alone, small (2 to 4), large (5 or more) |
| `cabin_known`, `deck` | cabin | whether a cabin is written, and the letter of the first one |

`make_encoder` then scales the numbers to mean 0 and variance 1 and encodes the categories one-hot; a
category not seen in fit becomes all zeros. `run ablation` measures each feature: the random forest drops
from 0.8276 to 0.8211 with the seven basic features, and logistic regression from 0.8272 to 0.7944; without
the title they lose 0.9 and 1.5 points, while dropping the family kind or the deck moves them by less than
half a point either way.

## Concepts

- **Pipelines and leakage**: every step that learns from data (filling, scaling, encoding, the model) sits
  in one `Pipeline`, so that cross-validation fits it on the training folds only and the validation fold
  stays unseen.
- **Stratified k-fold**: the passengers are shuffled and cut into $k$ folds that keep the share of survivors;
  each fold is scored by a model fitted on the other $k-1$, and repeating with other shuffles averages out
  one lucky cut. The estimate is the mean $\bar a = \frac{1}{kr}\sum a_i$ of the $kr$ fold accuracies.
- **Baselines**: the majority class (61.6%) and the majority of each sex (78.7%) say how much a model adds.
- **Nested cross-validation**: a search that picks the best of many settings by the same folds that score
  it is optimistic; repeating the whole search inside each outer fold gives an estimate on data the search
  never saw.
- **Learning curves and permutation importance**: accuracy as the training folds grow, and the drop in
  accuracy when one column is shuffled among the passengers of a validation fold.

The full explanation, with worked examples on the hand-written passengers, is in
[Supervised learning on a table](../notes/supervised-learning-on-a-table.md).

## Tests

`tests/run-tests.sh` runs `ruff format --check`, `ruff check` and the 85 tests of `tests/` with unittest, 79
without the competition files and 6 that read them:

- `test_data.py`: the reader of the lists on the hand-written passengers of
  [samples/gravy-boat.csv](samples/gravy-boat.csv) (empty fields, types, bad rows with their line numbers),
  and the checks of a zip or a folder against the SHA-256;
- `test_features.py`: titles and their groups, family kinds, decks, the medians that fit learns, and the
  filling of a new passenger with what fit learned and only that;
- `test_models.py`: every pipeline from the raw columns, stratified folds, "the same seed gives the same
  scores", a filling learned again on each training fold, the ablation, the search, the learning curve,
  permutation importance and the out-of-fold errors, on the invented voyage;
- `test_submission.py`: the file written and every way a file can break the format;
- `test_log.py`: [submissions.md](submissions.md) follows its format, and broken rows are named;
- `test_notebook.py`: the notebook for Kaggle holds the package byte for byte;
- `test_note.py`: the worked examples of the concept note, in both languages, against the program;
- `test_fetch.py`: `fetch.py` checks a zip by the files inside it, without the network;
- `test_cli.py`: every command from end to end, the errors that say what to do, and the demo, which "runs
  without input and every one of its checks passes";
- `test_competition.py` (with the files fetched): the counts this README reports, reproducible
  cross-validation and submission bytes, a valid submission, and the notebook run from start to end on the
  competition files.

A failure prints the test and the difference; `build/unit.txt` keeps the whole run.

```sh
./run machine-learning/titanic-competition test
```

## Submissions

Each submission is a remote step through the maintainer's account, made only with the maintainer's yes
for that submission. Before it, `run predict` prints the cross-validation score and the SHA-256 of the file
and checks its format, and `run log` says how many submissions of the day the rules still allow. After it,
the date, the model, the subject of the commit the file was made from, the SHA-256 and the public score go
into [submissions.md](submissions.md). The SHA-256 identifies the file, since the same code, data and seed
write the same bytes again, while the hash of a commit changes when the history is rebased.

The first submission, gradient boosting with a cross-validation accuracy of 0.8319, scored 0.76315 on the
public part of the test list, almost seven points lower and more than twice the spread of the folds. The
public part is a few hundred passengers, so the score moves by a fraction of a point for each passenger; a
gap of this size also says that the training list is not a perfect sample of the test list, which a
cross-validation on the training list cannot see.

## The notebook on Kaggle

The rules ask that code shared in public be shared on Kaggle too, in a notebook of the competition.
`run notebook --model boosting` writes `build/kaggle/titanic-competition.ipynb`: its first cell writes this
package, byte for byte, into the working folder, and the next cells run `describe`, `compare` and `predict`
on the competition files under `/kaggle/input`, writing `submission.csv`. The maintainer publishes it: a
notebook of the competition (its Code tab) with the content of this file, run on Kaggle and saved as a
public version. The code is MIT, as the rest of this repository, and the notebook on Kaggle is under the
Apache 2.0 licence, as every public notebook there. The rules accept both: they ask for a licence approved
by the Open Source Initiative that does not limit commercial use.

The notebook of this work on Kaggle is
[Titanic: features, cross-validation and submission](https://www.kaggle.com/code/ruanpato/titanic-features-cross-validation-and-submission).
Version 2 ran there on 21 December 2026 (UTC), from start to end in 82 seconds, with Python 3.13 and
without an accelerator or the internet. The competition files were under `/kaggle/input/competitions/titanic`;
`compare` gave boosting a mean accuracy of 0.8317 (standard deviation 0.0265), against 0.8319 (0.0267) in the
container, and `submission.csv` came out with the SHA-256 of submission 1 in [submissions.md](submissions.md).

## Limitations

- The competition files are not in the repository, by their rules; whoever runs the work needs a Kaggle
  account that has joined the competition.
- The test list is small: 418 passengers, of which the public score uses a part, so one passenger more or
  less right moves the score by about half a point; the differences between the best models are smaller than
  that.
- The fold accuracies share passengers, so their standard deviation is not the error of the mean, and the
  comparison does not test whether one model is better than another.
- No feature comes from the ticket (passengers who share one) or from the surname (families): computing
  them over the training and test lists together would use the test list in fit.
- The age of a passenger without one is a median by title, not a model of age.
- The search covers one model at a time with a budget of 20 settings; the nested estimate is reported, but
  `predict` uses the default setting.
- The download through the Kaggle client was not run; the files of this work came from the Data page.
- The notebook ran on Kaggle twice, on 7 and 21 December 2026, in the environment of those days: the mean
  accuracy of cross-validation differed from the container's in the fourth decimal place and `submission.csv`
  came out the same both times, but other versions of Python or of scikit-learn there may give other numbers.

## Beyond the assignment

- **A hyperparameter search with a fixed budget and seed**, with its nested estimate: `run tune` (boosting:
  0.8306 with the default setting, 0.8328 for the best setting on the folds that chose it, 0.8316 nested).
- **A learning curve**: `run curve --model boosting`; the gap between training and validation falls from 24
  points with 71 passengers to 8 with 712, while validation rises from 0.759 to 0.828.
- **Feature importance and error analysis**: `run explain --model boosting`. Shuffling the name, and so the
  title, costs 17 points; the sex alone only 2.5, since the title holds it too. Out of fold, the model is
  right for 94.7% of women in first class and 89.6% of men in third, but for 68.1% of women in third class
  and 59.8% of men in first, the two groups whose survival is closest to even.
- **An ablation of the features**: `run ablation`, the basic set, the engineered set and the engineered set
  without each new feature.
- **Invented passengers with a known rule**, so the whole pipeline is tested without the competition files:
  `--synthetic`.
- **The notebook built from the package itself**, tested byte for byte and run end to end: `run notebook`.
- **A demonstration in seven scenes**, each with its check: `./run machine-learning/titanic-competition demo`.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed.
  Springer, 2021.
- BREIMAN, L. Random Forests. Machine Learning, 45(1), 2001.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics,
  29(5), 2001.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory,
  13(1), 1967.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 2006.
- scikit-learn 1.9: Cross-validation, Tuning the hyper-parameters, Pipelines and composite estimators,
  Permutation feature importance. Kaggle: the rules and the data page of the competition.

See the [machine learning references](../../docs/references/machine-learning.md) for the ISBNs, DOIs and
links.
