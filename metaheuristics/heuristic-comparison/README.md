**English** · [Português](README.pt-BR.md)

# Statistical comparison of the search heuristics

The eight searches of [travelling-salesman](../travelling-salesman/README.md) throw dice, so one of them can look better by luck.
This work runs all of them many times on many maps, by a plan that was written down first, and asks what the results really
support: Friedman's test for all of them at once, Wilcoxon's signed-rank test for each pair with Holm's correction, effect sizes,
convergence curves and box plots. The tests are written here and compared with SciPy.

| | |
|---|---|
| Area | [Metaheuristics](../README.md) |
| Language and tools | Python 3.12 or newer, with the standard library for the tests, NumPy for a simulation and matplotlib for the charts; SciPy in the tests; ruff; unittest; the `tsp` command, in C++, in [experiment](experiment/README.md) |
| Runs in | `python`, and `c-cpp` for the experiment |

It is written in Python because its fractions make the exact p-values exact, and because SciPy is there to compare with. The
modules `wilcoxon`, `friedman` and `correction` need only the standard library and know nothing about tours, so other works can
import them.

## What it asks

- define an experiment: instances, techniques, budget, number of runs and seeds;
- run it with one command and keep the raw results as CSV;
- compare the techniques with the signed-rank test for pairs and with Friedman's test for all of them, with a correction for doing
  many comparisons;
- draw the convergence curves, with the median and a band over the runs, and the final costs as box plots;
- say in words what the tests support and what they do not.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run metaheuristics/heuristic-comparison test                            # ruff and the 50 tests
./run metaheuristics/heuristic-comparison demo                            # ten scenes, each one checked
./run metaheuristics/heuristic-comparison run plan                        # the experiment and the rules of the analysis
./run metaheuristics/heuristic-comparison run ranks                       # the mean ranks, and Friedman's test
./run metaheuristics/heuristic-comparison run pairs                       # the 28 pairs
./run metaheuristics/heuristic-comparison run pair annealing local        # one pair, instance by instance
./run metaheuristics/heuristic-comparison run diagram                     # the ranks on a line, with the groups
./run metaheuristics/heuristic-comparison run boxes uniform-200-121       # the runs on one instance, as box plots
./run metaheuristics/heuristic-comparison run curves                      # the best tour after each part of the budget
./run metaheuristics/heuristic-comparison run choices                     # the same analysis with one choice changed
./run metaheuristics/heuristic-comparison run signs -4 -1 3 -6 -2 -5      # the test for differences that you type
./run metaheuristics/heuristic-comparison run pitfall                     # a simulation of the usual mistake
./run metaheuristics/heuristic-comparison run plot                        # five SVG charts in build/plots
./run metaheuristics/heuristic-comparison/experiment test                 # run the experiment again, and compare the files
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR` variable turns
the colours off, and `python -m comparison --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy matplotlib` for the tests and `plot`; ruff for the format and lint checks | `python3 -m comparison ranks`, `python3 -m comparison demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m comparison demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). Nothing was run natively.

### Example

Six maps, on which one search was shorter five times and longer once:

```text
$ python -m comparison signs -4 -1 3 -6 -2 -5
Wilcoxon's signed ranks for 6 differences, zeros by pratt
  difference  rank  sign
  -4             4     -
  -1             1     -
  3              3     +
  -6             6     -
  -2             2     -
  -5             5     -

  The ranks add up to 3 with a plus and 18 with a minus.
  Of the 2^6 = 64 ways to give them signs, 10 are as far apart: p = 5/32 = 0.1562.
  effect -0.71; shift -3, 95% interval from -6 to 3
```

## The experiment

[`experiment/plan.toml`](experiment/plan.toml) was committed before the first run of it, with the rules of the analysis.

| What | Value |
|---|---|
| instances | 24, from `tsp generate`: two of each size (50, 75, 100, 125, 150 and 200 cities) and kind (uniform and in groups) |
| techniques | the eight of `tsp`, with the parameters that they have there |
| budget | 20,000 cost computations for each run, counted in looks at a distance ([the rules](../travelling-salesman/README.md#the-budget)) |
| runs | 15 of each technique on each instance, with the seeds 1 to 15: 2,880 |
| observation | one number for each technique and instance: the median cost of the 15 runs |
| first test | Friedman, at the level 0.05; if it finds nothing, no pair is looked at |
| pairs | Wilcoxon's signed ranks, two-sided and exact, on the logarithms of the medians |
| correction | Holm, over the 28 pairs |

Three of these choices need a reason:

- **One observation is one instance.** The question is about maps that were not tried, so what has to be independent is the maps.
  The 15 runs of a search on one map share the map: they say how that search does *there*, very precisely, and nothing about other
  maps. Their median is one observation, and the number of pairs is 24 and not 360. `run pitfall` shows what happens otherwise.
- **Logarithms.** A tour of a large map is longer, and a difference of 100 means something else there. The logarithm of the ratio of two
  costs is a difference in per cent, whatever the size of the map. The ranks of Friedman's test need no such thing.
- **Zeros by Pratt's rule.** Two searches often find the same tour on a small map, and a difference of zero has no sign. Wilcoxon took
  the zeros away before he ranked. Pratt ranks them with the others and takes them away after, so that the other ranks do not change
  when a zero becomes a tiny difference. `signed_ranks` has both rules.

The instances are not those on which the parameters of the techniques were chosen. The README of `tsp` already had a table of
medians on other instances when the plan was written, so the order of the techniques was not a surprise.

The files are in [experiment](experiment/README.md), a work of its own because `tsp` needs a C++ compiler. Its `test` runs
everything again and fails if one byte of the CSV files is different.

## Results

### All the techniques

```text
$ python -m comparison ranks
The 8 techniques on 24 instances
  technique  mean rank  best on  median gap         middle half
  memetic         1.19       23       0.62%      0.10% to 1.05%
  annealing       2.17        4       1.06%      0.41% to 1.71%
  local           2.83        3       1.29%      0.77% to 2.52%
  tabu            4.08        1       2.89%      1.26% to 4.44%
  ants            4.81        0       3.37%      2.15% to 5.41%
  nearest         6.38        0      13.85%     9.55% to 19.68%
  evolution       6.54        0      19.39%     7.93% to 46.96%
  random          8.00        0     629.36%  440.98% to 878.41%

  The gap is how far the median run of an instance is above the lower bound of it. The shortest tour
  is somewhere between, so the gap to it is smaller.

  Friedman: statistic 159.10 with 7 degrees of freedom, p = 5e-31, Kendall's W = 0.95.
  The techniques do not all do equally well.
```

### The pairs

```text
$ python -m comparison pairs
The 28 pairs, by Wilcoxon's signed ranks with Holm's correction
  better rank  worse rank   w-t-l   W        p     Holm  effect   longer       interval, %  differ
  memetic      random      24-0-0   0  1.2e-07  3.3e-06   +1.00  617.02%  411.51 to 896.80     yes
  annealing    random      24-0-0   0  1.2e-07  3.3e-06   +1.00  612.92%  407.85 to 891.56     yes
  local        random      24-0-0   0  1.2e-07  3.3e-06   +1.00  610.84%  408.32 to 881.17     yes
  tabu         random      24-0-0   0  1.2e-07  3.3e-06   +1.00  603.68%  400.14 to 875.01     yes
  ants         random      24-0-0   0  1.2e-07  3.3e-06   +1.00  592.78%  401.75 to 852.47     yes
  nearest      random      24-0-0   0  1.2e-07  3.3e-06   +1.00  531.61%  361.65 to 764.15     yes
  evolution    random      24-0-0   0  1.2e-07  3.3e-06   +1.00  467.55%  338.40 to 613.05     yes
  memetic      evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   25.48%     8.25 to 50.25     yes
  annealing    evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   24.84%     8.07 to 49.02     yes
  local        evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   24.09%     7.83 to 48.32     yes
  tabu         evolution   24-0-0   0  1.2e-07  3.3e-06   +1.00   22.60%     6.72 to 46.27     yes
  memetic      nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   13.66%     9.73 to 17.51     yes
  annealing    nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   13.05%     9.32 to 16.77     yes
  local        nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   12.59%     8.99 to 15.95     yes
  tabu         nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   11.01%     7.83 to 14.35     yes
  ants         nearest     24-0-0   0  1.2e-07  3.3e-06   +1.00   10.00%     6.97 to 13.17     yes
  memetic      ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    3.21%      1.79 to 4.48     yes
  annealing    ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    2.66%      1.24 to 3.99     yes
  local        ants        24-0-0   0  1.2e-07  3.3e-06   +1.00    2.07%      1.22 to 3.30     yes
  memetic      tabu        23-1-0   0  2.4e-07  3.3e-06   +1.00    2.13%      1.22 to 3.25     yes
  annealing    tabu        23-1-0   0  2.4e-07  3.3e-06   +1.00    1.65%      0.89 to 2.61     yes
  ants         evolution   22-0-2   3    6e-07  4.2e-06   +0.98   21.51%     5.89 to 45.89     yes
  memetic      local       21-3-0   0  9.5e-07  5.7e-06   +1.00    0.92%      0.35 to 1.51     yes
  memetic      annealing   20-3-1   8  5.7e-06  2.9e-05   +0.95    0.39%      0.12 to 0.82     yes
  local        tabu        19-3-2  11  1.2e-05    5e-05   +0.93    1.21%      0.35 to 2.11     yes
  annealing    local       17-2-5  60   0.0100   0.0300   +0.60    0.43%     -0.10 to 1.12     yes
  nearest      evolution   15-0-9  67   0.0164   0.0328   +0.55   10.48%    -2.17 to 30.20     yes
  tabu         ants        17-1-6  76   0.0353   0.0353   +0.49    0.65%     -0.28 to 2.32     yes

  28 of the 28 pairs differ at the level 0.05 of the whole family.
  w-t-l    on how many instances the first one is shorter, as long and longer
  effect   the rank-biserial correlation: +1 is shorter everywhere, 0 is neither
  longer   how much longer the tours of the second one are, by the estimate of Hodges and Lehmann;
           the 28 intervals hold together with probability 0.95 or more
```

### What the tests support

For maps made by these two generators, of 50 to 200 cities, with this budget and these parameters:

- **The order is not luck.** Kendall's W of 0.95 says that the 24 maps rank the eight searches almost in the same way.
- **The memetic algorithm finds the shortest tours.** It is first on 23 of the 24 maps, and the only search with a shorter median
  on any of them is annealing, on one. Its lead on annealing is sure and small: 0.39%, and between 0.12% and 0.82% with all the intervals together.
- **A p-value says how sure, and not how much.** The first 19 rows have the same p-value, $2/2^{24}$, the smallest that 24 pairs can
  give. The effect goes from 2% to 617% in them.
- **Evolution with a recombination alone is worse than every search that uses 2-opt** and than the ants. The local search on one child
  in ten makes the difference between the second-last place and the first.

### What they do not support

- **The last three pairs are weak.** All 28 differ at the level of 5%, and these three would not at 1%: annealing and the local search,
  the nearest neighbour and evolution, tabu search and the ants. Their intervals hold the zero. `run choices` changes one choice of
  the plan at a time, and two of the three verdicts go away when the median of the runs is replaced by the mean or the worst:

```text
$ python -m comparison choices
The same analysis with one choice changed
  choice                                 pairs that differ  verdicts changed  turned around
  the plan: median, pratt, 24 instances                 28                 0              0
  the mean of the runs                                  26                 2              0
  the best of the runs                                  26                 2              0
  the worst of the runs                                 26                 2              0
  zeros dropped, by Wilcoxon's rule                     28                 0              0
  only clusters, 12 instances                           27                 1              0
  only uniform, 12 instances                            25                 3              0

  The verdicts that changed:
  the mean of the runs: annealing-local, tabu-ants
  the best of the runs: local-tabu, nearest-evolution
  the worst of the runs: annealing-local, tabu-ants
  only clusters, 12 instances: nearest-evolution
  only uniform, 12 instances: annealing-local, nearest-evolution, tabu-ants

  Only the first line is the plan. The others say how much hangs on its choices.
```

- **"The nearest neighbour is better than evolution" is a sentence about this mix of sizes.** Evolution is shorter on 7 of the 8 maps
  with 50 and 75 cities, and longer on the 12 maps with 125 and more (`run pair nearest evolution`). With other sizes the test would
  say the opposite, and it would be right as well. One p-value over maps that behave differently hides the most interesting part.
- **Nothing about another budget.** The curves cross. After a fifth of the budget, annealing is still at the tour it started from, and it
  overtakes the local search late. Who has less time should not choose by the last column.
- **Nothing about the ideas themselves.** Annealing here is one program with one set of parameters, chosen by hand on four other
  instances for this budget. Better values may exist for each of the eight.
- **Nothing about maps of other kinds,** such as real cities, grids or the instances of TSPLIB, and nothing about more than 200 cities.
- **"Not shown to differ" is not "equal".** It would mean that 24 maps were too few to tell.

### The ranks on a line

```text
$ python -m comparison diagram
The mean ranks, with a line under techniques that were not shown to differ
  1         2         3         4          5         6         7         8
  +---------+---------+---------+----------+---------+---------+---------+
    *         *      *           *       *               **              *

  Wilcoxon's signed ranks with Holm's correction, the plan:
  no line, because every pair differs

  The test of Nemenyi, for which mean ranks differ when they are 2.14 apart or more:
    ==================
              ====================
                     =====================
                                         ==================
                                                         =================

   1.19  memetic
   2.17  annealing
   2.83  local
   4.08  tabu
   4.81  ants
   6.38  nearest
   6.54  evolution
   8.00  random

  The two tests do not agree about 12 pairs of 28. The second one looks only at
  the ranks among all the techniques, and not at how long the tours are.
```

This is the diagram of critical differences that many papers have. The test of Nemenyi compares mean ranks among *all* the techniques,
so its verdict about two of them depends on which others are in the table, and it has less power here: it does not see that
the memetic algorithm beats annealing on 20 maps and loses on one. That is why the plan has the signed ranks for the pairs.

### The charts

`run plot` writes five SVG files in `build/plots`:

- `curves-uniform-200-121.svg` and `curves-clusters-200-123.svg`: one panel for each technique, with the median of its 15 runs after
  each twentieth of the budget, the middle half of the runs, all of them, and the medians of the other techniques in grey;
- `medians.svg`: one box for each technique, with its 24 medians;
- `runs.svg`: one panel for each instance, with one box for the 15 runs of each technique;
- `ranks.svg`: the diagram of critical differences.

The gaps are above the lower bound of Held and Karp, which `tsp bound` computes, because the shortest tours are not known. The median
box plot, in the terminal:

```text
$ python -m comparison boxes
The gaps of the 24 medians of each technique
                                                                              median
  random                                                  |--[=#=]-|         629.36%
  nearest                         |----[=#=]|                                 13.85%
  local      |-----------[==#==]-|                                             1.29%
  tabu       |-------------[====#==]|                                          2.89%
  annealing  |-------[====#==]-|                                               1.06%
  ants                 |------[==#==]|                                         3.37%
  evolution                |----------[====#====]---|                         19.39%
  memetic    [=========#==]-|                                                  0.62%
             0.1%         1%           10%          100%         1000%

  |--[==#==]--| is the least, the first quartile, the median, the third quartile and the most.
  The axis is logarithmic. What is less than 0.1% is drawn at 0.1%.
```

## Concepts

**Wilcoxon's signed-rank test.** Rank the sizes of the differences, and add up the ranks of each sign. If nothing separates the two
techniques, each difference is as likely to be above zero as below, so the $2^n$ ways to give signs to the ranks are equally likely. The
p-value is the part of them whose sums are at least as far apart. `distribution` counts them by adding one rank at a time, in
$O(n^3)$ steps, also with ties.

**Friedman's test.** Rank the $k$ techniques on each of the $n$ instances, and ask if the mean ranks $`\bar R_j`$ are further apart than
luck explains. This number is nearly a chi-square with $k - 1$ degrees of freedom, and with ties it is divided by what they take from
the variance:

```math
\chi^2_F = \frac{12\, n}{k(k+1)} \sum_{j=1}^{k} \left(\bar R_j - \frac{k+1}{2}\right)^2
```

**Holm's correction.** 28 tests at 5% would often find something false where there is no difference at all. The smallest p-value has
to be at most $\alpha / 28$, the next one at most $\alpha / 27$, and so on until one is not. The probability of *any* false claim
stays at most $\alpha$.

**Effect sizes.** The rank-biserial correlation is the part of the ranks for one side less the part for the other. The estimate of
Hodges and Lehmann, the median of the means of every two differences, says how much longer the tours are, and the interval has the
shifts that the test does not reject.

The full explanation, with each test worked by hand, is in [Comparing heuristics](../notes/comparing-heuristics.md).

## The usual mistake

`run pitfall` draws two searches that are equally good over all the maps. On each map one of them is better by luck of the map, by
about as much as one run differs from another. Then it tests them, with the median of each map as one pair, and with every run as a
pair:

```text
$ python -m comparison pitfall
Two techniques that are equally good, on 24 instances, 4,000 times
  runs  pairs: medians  false alarms  pairs: every run  false alarms
     1              24          4.7%                24          4.7%
     5              24          5.1%               120         18.8%
    15              24          4.9%               360         40.4%
    50              24          4.7%              1200         63.6%

  None is better over all the instances. A test at the level of 5% may say that they differ in 5% of the
  experiments; with 24 pairs the exact one does in 4.91%.
  Here each one is better on some instances. Taking every run for a pair breaks the promise, and more
  runs make it worse: they say more and more about the same 24 instances, and nothing about others.
```

With 15 runs, and maps that favour one search as much as this, the second way calls equal techniques different in 40% of the
experiments.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 50 tests of
`tests/` with unittest, each named after what it shows:

- `test_wilcoxon.py`: an example by hand; the p-value against every way to give signs, for lists with ties and zeros and both rules;
  SciPy's exact, permutation and normal versions; the interval against the test that it comes from;
- `test_friedman.py`: an example by hand; SciPy's statistic, its p-value, its chi-square and its studentized range; the chi-square against every
  order of 6 rows of 3 techniques; its level for 24 rows of 8; Holm against the closed testing that defines it;
- `test_experiment.py`: the stored files against the plan, files that are wrong in nine ways, the whole analysis done again
  with SciPy, what must not change the result (the order, the unit), and the false alarms of the simulation;
- `test_cli.py`: every report against `tests/expected/`, wrong values, colours, the demo, the charts, and the blocks of this README
  and of the note, which are run again in both languages.

```sh
./run metaheuristics/heuristic-comparison test
```

[experiment](experiment/README.md) has its own test, which runs the 2,880 runs again.

## Limitations

- 24 instances of two generators. They are draws of the generators, but nobody drew the generators, or the six sizes, from anything.
- The signed-rank test asks if the differences are symmetric around zero. When small maps favour one search and large ones the other, a
  small p-value can come from that, and not from one being better everywhere.
- The p-value of Friedman's test is the approximation by a chi-square. For 24 rows of 8 equal techniques its true level is about 4.7%
  and not 5%, by simulation. Very small values, such as the $5 \cdot 10^{-31}$ above, are only "very small".
- The intervals of `pairs` are exact for differences without ties. With zeros and ties they are close.
- The seeds 1 to 15 are used on every instance, and the four techniques that start from the nearest neighbour start from the same city
  when they have the same seed. The analysis takes the medians, and does not use that.
- The curves of only two instances are stored, and at 20 points. The others can be made with `tsp compare --curves`.
- The critical difference of Nemenyi is for comparison only. Two techniques exactly at the limit could fall on either side by
  rounding.

## Beyond the assignment

- **Effect sizes and intervals** beside each p-value: `run pairs`.
- **A diagram of critical differences**, with the two tests in it: `run diagram`, and `ranks.svg`.
- **How much hangs on the choices of the plan**: `run choices`.
- **A simulation of runs that are taken for pairs**: `run pitfall`, with `--spread`, `--runs` and `--instances`.
- **One pair, instance by instance**, with the ranks that the test adds up: `run pair tabu ants`.
- **The test for your own numbers**, with the count of ways behind the p-value: `run signs 12 -3 4.5 8`.
- **A scripted demo** in ten scenes, each one checked: `demo`.

The searches go down step by step on a landscape without slopes. Where there are slopes, the same question of how fast one goes down
with a given budget is the one of [gradient descent](../../self-study/machine-learning/linear-regression/README.md), which follows
them.

## References

- WILCOXON, F. Individual Comparisons by Ranking Methods. Biometrics Bulletin, 1(6), 1945. DOI 10.2307/3001968.
- PRATT, J. W. Remarks on Zeros and Ties in the Wilcoxon Signed Rank Procedures. Journal of the American Statistical Association,
  54(287), 1959. DOI 10.1080/01621459.1959.10501526.
- FRIEDMAN, M. The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. Journal of the American
  Statistical Association, 32(200), 1937. DOI 10.1080/01621459.1937.10503522.
- AICKIN, M.; GENSLER, H. Adjusting for multiple testing when reporting research results: the Bonferroni vs Holm methods. American
  Journal of Public Health, 86(5), 1996. DOI 10.2105/AJPH.86.5.726.
- HOLLANDER, M.; WOLFE, D. A.; CHICKEN, E. Nonparametric Statistical Methods. 3. ed. Wiley, 2014.
- KERBY, D. S. The Simple Difference Formula. Comprehensive Psychology, 3, 2014. DOI 10.2466/11.IT.3.1.
- DERRAC, J. et al. A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and
  swarm intelligence algorithms. Swarm and Evolutionary Computation, 1(1), 2011. DOI 10.1016/j.swevo.2011.02.002.
- BENAVOLI, A.; CORANI, G.; MANGILI, F. Should we really use post-hoc tests based on mean-ranks? arXiv, 2015. DOI
  10.48550/arXiv.1505.02288.
- HURLBERT, S. H. Pseudoreplication and the Design of Ecological Field Experiments. Ecological Monographs, 54(2), 1984. DOI
  10.2307/1942661.
- HOOKER, J. N. Testing heuristics: We have it all wrong. Journal of Heuristics, 1(1), 1995. DOI 10.1007/BF02430364.

See the [metaheuristics references](../../docs/references/metaheuristics.md).
