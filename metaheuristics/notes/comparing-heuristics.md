**English** · [Português](comparing-heuristics.pt-BR.md)

# Comparing heuristics

A search that throws dice gives another answer each time, and one map can suit a search that is bad on most others. So "A is better than
B" is a sentence about many runs and many maps, and it needs more than two averages. This text goes from the plan of an experiment to
its conclusions: what to count as one observation, the rank tests for two and for many techniques, what to do about many comparisons, and
how to say how large a difference is.

**Before reading:** how the searches work and what their budget is, in [Search heuristics](search-heuristics.md); what a p-value and an
interval are, in [Confidence intervals and tests](../../probability-and-statistics/notes/intervals-and-tests.md).
**In this repository:** [statistical comparison of the search heuristics](../heuristic-comparison/README.md), whose commands run the examples
below.

## The plan

```mermaid
flowchart LR
    Q[question] --> P[plan: maps, budget,<br/>runs, tests, level]
    P --> R[runs]
    R --> O[one number per<br/>map and technique]
    O --> F{Friedman:<br/>any difference?}
    F -- no --> S[stop]
    F -- yes --> W[Wilcoxon<br/>for each pair]
    W --> H[Holm's correction]
    H --> E[how large?<br/>effects and intervals]
```

The plan is written before the runs. After seeing them, it is too easy to choose the summary, the maps or the test with which the favourite
wins, and not to notice. Almost every search wins on some maps, and the
[no free lunch](search-heuristics.md#comparing-fairly) theorems say why that is not an accident.

### What is one observation

The question is usually "which search should I use on a map that I have not seen?". The answer generalises from the maps that were tried to
others, so the *maps* are the sample. If there are 24 maps, there are 24 observations, however many runs each one had.

The runs on one map have the map in common. Fifteen runs say how long the tours of A are *on this map*, and fifteen more say it more
precisely. They cannot say what happens on other maps. Taking them for independent observations is *pseudoreplication*, the name that
Hurlbert gave to it in ecology. Fifteen leaves of one tree are not fifteen trees.

So: many runs, then one number for each map and technique, such as the median, and then the test on these numbers. In a simulation with two
searches that are equally good over all maps, and each one better on some, this is how often a test at the level of 5% says that they
differ:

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

More runs make the wrong way worse. The tests become more and more sure about a difference that exists, on these 24 maps and not in general.

## Two techniques: the signed ranks

### How it works

On each map, take the difference $d_i$ between the two techniques. Wilcoxon's test uses the signs of the differences and the *order* of their
sizes:

1. rank the sizes $`\lvert d_i \rvert`$ from 1 up; equal sizes share the mean of their ranks;
2. add up the ranks of the positive differences, $W^+$, and of the negative ones, $W^-$;
3. if the techniques are equal, each rank has its sign by the toss of a coin. The p-value is the probability that $2^n$ equally likely tosses
   put the sums at least as far apart.

The pairs are by map, which takes the size and the difficulty of the map out of the comparison. No normal distribution is needed. What is
needed is that, without a difference between the techniques, $d_i$ and $-d_i$ are equally likely.

### Worked example

On six maps, A was 4, 1, 6, 2 and 5 shorter, and once 3 longer:

| Map | $d$ | rank of $`\lvert d \rvert`$ | sign |
|---|---:|---:|:---:|
| 1 | −4 | 4 | − |
| 2 | −1 | 1 | − |
| 3 | 3 | 3 | + |
| 4 | −6 | 6 | − |
| 5 | −2 | 2 | − |
| 6 | −5 | 5 | − |

$W^+ = 3$ and $W^- = 18$. The positive ranks are some subset of $`\{1, 2, 3, 4, 5, 6\}`$, and there are $2^6 = 64$. Those with a sum of at most
3 are $`\{\}`$, $`\{1\}`$, $`\{2\}`$, $`\{3\}`$ and $`\{1, 2\}`$: five, and five more are as far on the other side. The p-value is
$10/64 = 0.156$. Five wins in six are not much evidence.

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

Even six wins in six give only $2/64 = 0.031$, and five in five $2/32 = 0.0625$. With five maps, no result reaches the level of 5%.

### Counting without listing

For 24 maps there are 16,777,216 subsets. Their sums are counted by adding one rank at a time, as change is counted with coins. Let $`c_r(s)`$ be
the number of subsets of the first $r$ ranks with the sum $s$. A subset either has the rank $r$ or not:

```math
c_r(s) = c_{r-1}(s) + c_{r-1}(s - r) , \qquad c_0(0) = 1 .
```

This works for shared ranks too. They end in one half, so the program counts in halves. For many pairs the sum is nearly normal, with mean
$n(n+1)/4$ and variance $n(n+1)(2n+1)/24$ without ties, and tables and programs use that.

### A difference of zero

Two searches often find the same tour, and zero has no sign. There are two usual rules. *Wilcoxon's* takes the zeros away first and ranks the
others from 1. *Pratt's* ranks everything, and then takes the zeros away, so that the smallest real difference has the rank after theirs.
With the differences 0, 2, −3 and 5 the first gives the ranks 1, 2, 3 and the second 2, 3, 4. Wilcoxon's rule has an odd property: a zero that
turns into a small positive difference can make the evidence for a positive shift *weaker*, because every other rank changes. With 0, −4, −6, 10,
−9 and 11, the sum of the positive ranks is at least as large in $13/32 = 0.406$ of the ways, and with 0.5 in the place of the zero in
$27/64 = 0.422$. The work uses Pratt's, and `run choices` shows that here the conclusions are the same with both.

## Many techniques: Friedman

### How it works

With $k$ techniques, rank them on each map, with 1 for the shortest tour. If they are all equal, every order is equally likely, and the mean
ranks $`\bar R_1, \dots, \bar R_k`$ over $n$ maps are close to $(k + 1)/2$. The statistic measures how far they are:

```math
\chi^2_F = \frac{12\, n}{k(k+1)} \sum_{j=1}^{k} \left(\bar R_j - \frac{k+1}{2}\right)^2
```

It is compared with a chi-square of $k - 1$ degrees of freedom. Divided by its largest possible value, $n(k - 1)$, it is *Kendall's W*: 0 when
the maps do not agree at all, and 1 when all of them have the same order.

### Worked example

Three techniques on four maps:

| Map | A | B | C | ranks |
|---|---:|---:|---:|:---:|
| 1 | 10 | 12 | 15 | 1, 2, 3 |
| 2 | 20 | 21 | 29 | 1, 2, 3 |
| 3 | 33 | 31 | 40 | 2, 1, 3 |
| 4 | 41 | 44 | 50 | 1, 2, 3 |

The mean ranks are 1.25, 1.75 and 3, around 2. So

```math
\chi^2_F = \frac{12 \cdot 4}{3 \cdot 4} \left( 0.75^2 + 0.25^2 + 1^2 \right) = 4 \cdot 1.625 = 6.5 , \qquad W = \frac{6.5}{4 \cdot 2} = 0.81 .
```

A chi-square with 2 degrees of freedom is at least 6.5 with probability $e^{-3.25} = 0.039$. Listing the $6^4 = 1296$ ways to order the four rows
gives exactly $54 / 1296 = 0.042$: the approximation is good already for small tables.

The test says that *some* technique differs. Which ones is the next question.

## Many pairs: Holm

Eight techniques make $8 \cdot 7 / 2 = 28$ pairs. If nothing differs and each pair is tested at 5%, something is found in many experiments: with
28 independent tests it would be in $`1 - 0.95^{28} = 76\%`$ of them. The level should be for the whole *family* of claims.

*Bonferroni's* correction tests each of $m$ pairs at $\alpha / m$. *Holm's* does better with the same promise. It goes from the smallest p-value up
and compares the first with $\alpha / m$, the second with $\alpha / (m - 1)$, and so on, and stops at the first that is too large.

Why it works: look at the true hypotheses, $m_0$ of them, and at the first of these that the procedure meets. Before it there were at most
$m - m_0$ others, so it was compared with $\alpha / m_0$ at most. The probability that any of $m_0$ p-values is that small is at most
$`m_0 \cdot \alpha / m_0 = \alpha`$, also when the tests depend on each other, as pairs with a technique in common do.

**Worked example.** The p-values 0.01, 0.04, 0.03 and 0.005. In order, they are multiplied by 4, 3, 2 and 1:

| p | times | product | adjusted: no smaller than the one before |
|---:|---:|---:|---:|
| 0.005 | 4 | 0.02 | 0.02 |
| 0.01 | 3 | 0.03 | 0.03 |
| 0.03 | 2 | 0.06 | 0.06 |
| 0.04 | 1 | 0.04 | 0.06 |

At 5%, the first two are claimed. The last one is below 0.05 alone, and is not claimed all the same, because the third one was not.

## How large is the difference

A p-value mixes the size of a difference with the number of maps. With 24 maps, winning on all of them gives $2/2^{24}$, by a hair or by a mile.
Three numbers say more:

- **wins, ties and losses** over the maps;
- the **rank-biserial correlation**, $`(W^- - W^+) / (W^- + W^+)`$: the part of the ranks that speaks for A, less the part that speaks for B.
  It is $15/21 = 0.71$ in the example of six maps;
- the **estimate of Hodges and Lehmann**: the median of the means of every two differences, each one with itself too. It is the shift that makes
  the two sums of ranks as equal as they can be. The shifts that the test does not reject are its interval.

For tours, take the logarithms of the costs first. The difference of two logarithms is a ratio, so a shift of 0.0039 says "0.39% longer" on
small and on large maps.

Two searches that are close, map by map, with everything that the test adds up:

```text
$ python -m comparison pair annealing local
annealing against local, instance by instance, from the smallest difference up
  instance          annealing   local   ratio  annealing longer  annealing shorter
  uniform-50-102        5,929   5,929  +0.00%
  clusters-50-104       1,261   1,261  +0.00%
  clusters-100-111      3,497   3,498  -0.03%                                    3
  uniform-100-109       7,833   7,829  +0.05%                 4
  uniform-125-113       8,649   8,639  +0.12%                 5
  clusters-75-107       2,837   2,842  -0.18%                                    6
  uniform-150-117       9,280   9,302  -0.24%                                    7
  clusters-75-108       2,968   2,978  -0.34%                                    8
  clusters-100-112      4,202   4,218  -0.38%                                    9
  uniform-150-118       9,120   9,156  -0.39%                                   10
  uniform-100-110       8,103   8,069  +0.42%                11
  uniform-75-106        6,689   6,727  -0.56%                                   12
  uniform-125-114       8,951   9,006  -0.61%                                   13
  clusters-50-103       1,267   1,277  -0.78%                                   14
  clusters-125-115      4,773   4,812  -0.81%                                   15
  uniform-200-122      10,634  10,721  -0.81%                                   16
  clusters-125-116      5,284   5,330  -0.86%                                   17
  uniform-75-105        6,260   6,193  +1.08%                18
  uniform-200-121      10,757  10,896  -1.28%                                   19
  clusters-200-124      5,742   5,826  -1.44%                                   20
  clusters-150-120      4,682   4,758  -1.60%                                   21
  uniform-50-101        5,877   5,781  +1.66%                22
  clusters-200-123      6,129   6,258  -2.06%                                   23
  clusters-150-119      4,635   4,733  -2.07%                                   24

  The ranks add up to 60 where annealing is longer and to 237 where it is shorter. 2 instances had the same median: ranked, and without a sign.
  p = 0.0100 exactly, and 0.0114 by the normal approximation.
  With the other pairs, Holm makes it 0.0300: they differ.
  The tours of annealing are 0.43% shorter than those of local.
  Alone, the 95% interval goes from -0.82% to -0.14%.
```

Annealing wins on 17 maps, loses on 5, and its largest wins are larger than its largest losses. The p-value alone is 0.01, and with the other 27
pairs in view it is 0.03. The difference is under one per cent.

## Critical differences

A popular picture puts the mean ranks on a line and joins the techniques that are closer than the *critical difference* of Nemenyi's test:

```math
CD = \frac{q_\alpha}{\sqrt 2} \sqrt{\frac{k(k+1)}{6n}}
```

Here $q_\alpha$ is the size that the range of $k$ standard normal numbers passes with probability $\alpha$. For 8 techniques and 24 maps it is
$CD = 2.14$ ranks.

The picture is easy to read, and it has a catch that Benavoli, Corani and Mangili point out. The mean rank of A depends on who else is in the table. Add
techniques that sometimes fall between A and B, and their mean ranks move apart, though nothing about A and B changed. The signed ranks
look only at the two. In the experiment of the work, the two tests do not agree about 12 of the 28 pairs (`run diagram`).

## What a test cannot say

- **Anything about maps that are unlike those of the sample.** The 24 maps come from two generators.
- **Anything about another budget.** Curves cross: a search that has to cool down stays at its first tour for a while and is near the top at the end
  (`run curves`).
- **That two techniques are equal.** Not finding a difference can mean that there were too few maps. The interval says what is still possible.
- **That one is better everywhere.** In the experiment, the nearest neighbour beats evolution with $p = 0.03$ after the correction. Evolution is
  shorter on 7 of the 8 smallest maps, and longer on all the maps of 125 cities and more. The test added up two different stories.
- **That the idea is better.** The experiment compares programs with parameters. Hooker argues for another kind of experiment, which asks
  *why* a search works, by changing one thing at a time.

## Common mistakes

- Taking every run for an observation. The number of pairs should be the number of maps.
- Pairing the runs by their seeds. The seed 7 in two different programs has nothing in common.
- Testing all the pairs without a correction, or only the pair that looked best.
- Choosing the parameters of one's own technique on the maps of the comparison, and not those of the others.
- Giving a p-value without the size of the difference, or "significant" in the sense of "large".
- Using the t test on the costs themselves: the largest maps decide, and one bad run moves a mean a lot.
- Choosing the rule for zeros, the summary or the maps after the results.

## Check yourself

1. With 10 maps, what is the smallest p-value that the signed ranks can give? Is it enough for 28 pairs with Holm's correction at 5%? And with 11?
2. Compute the p-value of the differences 2, 3, −1 and 4 by listing the subsets, and check it with `run signs 2 3 -1 4`.
3. Why does multiplying all the costs of one map by 1000 not change Friedman's test? What would it do to the test on the plain
   differences, and why do the logarithms repair it?
4. Run `run pitfall --spread 0`. Why is it fine now to take the runs for pairs?
5. Run `run pair nearest evolution`. Write the conclusion that you would put in a report.
6. The three p-values of a family are 0.02, 0.02 and 0.02. What does Holm say at 5%?

## References

- WILCOXON, F. Individual Comparisons by Ranking Methods. *Biometrics Bulletin*, 1(6), 1945. DOI 10.2307/3001968. The signed ranks.
- PRATT, J. W. Remarks on Zeros and Ties in the Wilcoxon Signed Rank Procedures. *Journal of the American Statistical Association*, 54(287), 1959.
  DOI 10.1080/01621459.1959.10501526. The zeros.
- FRIEDMAN, M. The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. *Journal of the American Statistical
  Association*, 32(200), 1937. DOI 10.1080/01621459.1937.10503522. The test for many techniques.
- AICKIN, M.; GENSLER, H. Adjusting for multiple testing when reporting research results: the Bonferroni vs Holm methods. *American Journal of
  Public Health*, 86(5), 1996. DOI 10.2105/AJPH.86.5.726. Holm's correction and why to prefer it.
- HOLLANDER, M.; WOLFE, D. A.; CHICKEN, E. Nonparametric Statistical Methods. 3. ed. Wiley, 2014. All the rank tests, the estimate and the
  interval.
- KERBY, D. S. The Simple Difference Formula. *Comprehensive Psychology*, 3, 2014. DOI 10.2466/11.IT.3.1. The rank-biserial correlation.
- DERRAC, J. et al. A practical tutorial on the use of nonparametric statistical tests as a methodology for comparing evolutionary and swarm
  intelligence algorithms. *Swarm and Evolutionary Computation*, 1(1), 2011. DOI 10.1016/j.swevo.2011.02.002. The whole road, for searches.
- BENAVOLI, A.; CORANI, G.; MANGILI, F. Should we really use post-hoc tests based on mean-ranks? *arXiv*, 2015. DOI 10.48550/arXiv.1505.02288.
  Against comparing pairs by mean ranks.
- HURLBERT, S. H. Pseudoreplication and the Design of Ecological Field Experiments. *Ecological Monographs*, 54(2), 1984. DOI 10.2307/1942661. Leaves
  and trees.
- HOOKER, J. N. Testing heuristics: We have it all wrong. *Journal of Heuristics*, 1(1), 1995. DOI 10.1007/BF02430364. Experiments that explain.
