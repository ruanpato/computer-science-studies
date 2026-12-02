**English** · [Português](supervised-learning-on-a-table.pt-BR.md)

# Supervised learning on a table

A table of examples with a known outcome, and another without: learn from the first, predict the second.
Most of the work is not in the model but around it: turning raw columns into features, filling what is
empty, and measuring the result honestly, on data the model and everything before it never saw. This note
follows those steps on a passenger list, with the sixteen hand-written passengers of the Gravy Boat as the
running example.

**Before reading:** what a classifier is and how logistic regression predicts a probability (see
[Logistic regression and Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.md)), and a median.
**In this repository:** the [Titanic competition on Kaggle](../titanic-competition/README.md), whose code
every example below comes from.

## The task and its baselines

Each row is a passenger $x$ with columns such as class, name, sex, age and fare, and an outcome
$`y \in \{0, 1\}`$. A classifier $f$ predicts $\hat y = f(x)$; its **accuracy** on $n$ passengers is the share
it gets right:

$$
\text{accuracy} = \frac{1}{n} \sum_{i=1}^{n} [\hat y_i = y_i]
$$

A number means little alone. Two **baselines** frame it: the **majority class**, which predicts the most
common outcome for everybody, and a **one-column rule**, which predicts for each value of one column the
outcome most common among the training rows with that value.

### Worked example

Of the sixteen passengers of [gravy-boat.csv](../titanic-competition/samples/gravy-boat.csv), nine survived.
The majority class predicts "survived" for all and is right $9/16 = 56.25$% of the time. By sex, the eight
women all survived and one of the eight men did (Master Puddingham), so the rule by sex predicts "survived"
for women and "did not" for men, and is right $15/16 = 93.75$% on these rows. A model is worth its
complexity only by what it adds to these.

### In the code

`GroupMajority` in [models.py](../titanic-competition/titanic/models.py) is the one-column rule; the model
`majority` is scikit-learn's `DummyClassifier(strategy="most_frequent")`.

## Features, and what is learned from data

Raw columns are rarely what a model should read. A name is unique to its passenger, but the honorific in it
("Mr", "Miss", "Master") says sex and roughly age; two counts of relatives add up to a family size; a cabin
number gives a deck. Some fields are empty and must be filled. Each such step is a function of the row,
except that some depend on the data: the age given to a passenger without one is a median **learned** from
other passengers.

### How it works

`FeatureBuilder` in [features.py](../titanic-competition/titanic/features.py) is a scikit-learn transformer:

1. `fit` reads the training rows and learns the median age of each title, the median fare of each class and
   the most common port.
2. `transform` derives, for any row, the title (between the comma after the surname and the next full stop,
   grouped into Mr, Mrs, Miss, Master and Rare), the family size $`1 + \text{siblings and spouses} +
   \text{parents and children}`$ and its kind (alone, 2 to 4, 5 or more), the deck (the letter of the first
   cabin), $\log(1 + \text{fare})$ and flags for an empty age and a known cabin, and fills empty fields with
   what `fit` learned, and only that.
3. `make_encoder` scales each number to $z = (x - \mu)/\sigma$, with $\mu$ and $\sigma$ learned in `fit`,
   and turns each category into one-hot columns: class "1" becomes $(1, 0, 0)$ over the classes 1, 2, 3; a
   category not seen in `fit` becomes all zeros.

### Worked example

Fitted on the sixteen passengers, `FeatureBuilder` learns the median ages Master 4 (from 0.83, 4 and 8),
Miss 21.5 (from 24 and 19; Miss Fizzwick's age is empty), Mr 26, Mrs 38 and Rare 55, the median fare of the
third class, 12.37 (between 9.5 and 15.24), and the most common port, S. Miss Fizzwick then gets age 21.5
with `age_missing` 1; Captain Gubbins, who paid nothing on record, gets $\log(1 + 12.37) \approx 2.59$; the
Puddlefords, three siblings and two parents aboard, are a family of six, kind large; and the Pennyfeathers'
cabin "C23 C25" is deck C. `python -m titanic features` prints the whole table.

## Leakage

A measurement is honest when the passengers it is made on played no part in fitting anything. **Leakage**
is when they did: a median, a mean for scaling or a category list computed over all the rows, before the
data is split, carries information from the validation rows into training. The cure is to put every step
that learns in one `Pipeline` and to give the pipeline, not its output, to the cross-validation, which then
fits all of it again on each training part.

### Worked example

Split the sixteen passengers into four stratified folds (seed 67, below). When the fold of passengers 3, 7,
8 and 14 is held out, the training rows have one Miss with an age, Ms Tumbleweed, 19, so the pipeline fills
Miss Fizzwick's age with 19. A filling fitted on all sixteen rows would use 21.5, the median of Tumbleweed
and of Mlle Quibble, who is in the held-out fold herself. On sixteen rows the difference is small; with many
steps that learn, or a target used to build a feature, it is what makes a score too good to be true.

## Stratified k-fold cross-validation

One split into training and validation gives one number that depends on which passengers fell where.
**k-fold cross-validation** uses every passenger for validation exactly once.

### How it works

1. Shuffle the rows with a fixed seed and cut them into $k$ folds of nearly equal size. **Stratified**: cut
   each class separately, so that every fold keeps the share of survivors of the whole list.
2. For each fold $j$, fit the pipeline on the other $k - 1$ folds and measure its accuracy $a_j$ on fold $j$.
3. Report the mean $\bar a = \frac{1}{k}\sum_j a_j$ and the spread of the $a_j$.
4. **Repeated**: do it $r$ times with other shuffles and average all $kr$ accuracies, so that one lucky cut
   weighs less.

```mermaid
flowchart LR
    D[16 passengers, 9 survived] --> F1[fold 1: 1, 5, 9, 12]
    D --> F2[fold 2: 2, 11, 15, 16]
    D --> F3[fold 3: 4, 6, 10, 13]
    D --> F4[fold 4: 3, 7, 8, 14]
    F1 & F2 & F3 --> M4[fit] --> S4[score on fold 4]
```

### Worked example

With $k = 4$ and seed 67, scikit-learn's `StratifiedKFold` cuts the sixteen passengers into the four folds
of the diagram, with 2, 2, 2 and 3 survivors: the nine survivors and seven others are each spread as evenly
as four folds allow. The rule by sex, fitted on three folds at a time, scores 1, 0.75, 1 and 1: on fold 2 it
misses Master Puddingham, a boy who survived. The mean is 0.9375.

### Cost

$kr$ fits of the whole pipeline. On the 891 passengers of the competition, 5 folds repeated 5 times take
from a fraction of a second (logistic regression) to about seven seconds (a forest of 300 trees).

### What the spread says

The $a_j$ are not independent: any two training parts share most of their passengers. Their standard
deviation shows how much one cut can move the score, but $s/\sqrt{kr}$ is not the error of $\bar a$, and two
models whose means differ by less than a spread are not told apart by these folds. On the competition, the
best four models lie within 0.6 points of each other with a spread of about 3 points.

## The models compared

Every model reads the same encoded features:

- **logistic regression**: $P(y = 1 \mid x) = \sigma(w^\top x + b)$, with an L2 penalty on $w$; linear in
  the features, so a family of six can only be treated through `family_size` and `family`.
- **k nearest neighbours**: the majority among the $k$ closest training passengers, by Euclidean distance on
  the scaled features; scaling decides what "close" means.
- **support vector machine** with an RBF kernel: a maximum-margin boundary in the space of the kernel
  $K(x, x') = \exp(-\gamma \lVert x - x' \rVert^2)$.
- **decision tree**: questions on one feature at a time, chosen to make the groups purer, at most 5 deep.
- **random forest**: many trees, each grown on a bootstrap sample of passengers and choosing among a random
  subset of features at each split; the forest votes.
- **gradient boosting**: trees added one by one, each fitted to the gradient of the loss of the sum of the
  trees so far, scaled by a learning rate.

## Choosing settings without fooling oneself

A model has settings (the depth of trees, the penalty $C$). A **random search** tries $B$ settings drawn from
given distributions, the **budget**, and keeps the one with the best cross-validated score. That best score
is optimistic: among $B$ noisy estimates, the largest is likely to be one of the lucky ones. **Nested
cross-validation** measures the whole procedure: in each outer fold, the search runs on the outer training
part only (with its own inner folds) and the setting it picks is scored once on the outer validation fold.

```mermaid
flowchart TB
    O[outer fold j held out] --> I[search on the rest: B settings x inner k-fold]
    I --> P[best setting, refitted on the rest]
    P --> E[score on fold j]
```

On the competition (`python -m titanic tune`), gradient boosting scores 0.8306 with its default setting; the
best of 20 settings scores 0.8328 on the folds that chose it, and the nested estimate is 0.8316. The search
gains less than the spread of the folds.

## Reading a learning curve

A **learning curve** plots training and validation accuracy as the training part grows. A large gap that
closes as rows are added says the model would gain from more data; two curves that meet low say it is too
simple. For gradient boosting on the competition, the gap falls from 24 points with 71 passengers to 8 with
712, while validation still rises: more passengers would likely help, and there are no more.

## Permutation importance

How much does a model rely on a column? Shuffle that column among the passengers of a validation fold,
breaking its link with the outcome, and measure the drop in accuracy:

$$
I_c = a - \frac{1}{R}\sum_{r=1}^{R} a_{c,r}
$$

where $a$ is the accuracy on the fold and $a_{c,r}$ the accuracy after the $r$-th shuffle of column $c$.
A column the model never reads, as the ticket here, has $I_c = 0$ exactly. Two columns that carry the same
information share it: on the competition, shuffling the name costs gradient boosting 17 points, since the
title comes from it, but shuffling the sex costs only 2.5, because the title still tells Mr from Mrs.

## Common mistakes

- Filling, scaling or encoding the whole table before cross-validation; the score then includes leakage.
  Put every step in the pipeline.
- Reporting the best score of a search as the score of the model; use a nested estimate.
- Reading the order of models whose means differ by less than the spread of the folds as a ranking.
- Building features from the training and test lists together (counts of shared tickets, for instance):
  the test list then shapes the training.
- Taking a small permutation importance as "unused": a correlated column may be carrying the same
  information.

## Check yourself

1. Why does the rule by sex score exactly what the majority class scores among the men?
2. In the worked example of leakage, which passengers decide Miss Fizzwick's filled age when fold 1 is held
   out? Check with `FeatureBuilder().fit` on the other three folds.
3. With $k = n$ (leave-one-out), what are the possible values of each $a_j$, and why is their standard
   deviation useless here?
4. Run `python -m titanic tune --model svm --budget 5` on the Gravy Boat (`--synthetic`) and compare the
   inner and the nested score.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
  Chapter 7, Model Assessment and Selection, for cross-validation and how not to leak into it; chapters 10,
  15 and 12 for boosting, random forests and support vector machines.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed.
  Springer, 2021. Chapter 5, Resampling Methods, for k-fold cross-validation, at an introductory level.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 2006. Why the best score of a search is optimistic, and nested cross-validation.
- BREIMAN, L. Random Forests. Machine Learning, 45(1), 2001. Random forests and the permutation measure of
  importance.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics,
  29(5), 2001.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory,
  13(1), 1967.
- scikit-learn 1.9: Cross-validation, Tuning the hyper-parameters of an estimator, Pipelines and composite
  estimators, Permutation feature importance.

The ISBNs, DOIs and links are in the [machine learning references](../../docs/references/machine-learning.md).
