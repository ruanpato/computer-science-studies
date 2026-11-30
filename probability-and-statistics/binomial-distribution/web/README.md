**English** · [Português](README.pt-BR.md)

# Binomial calculator for the web

The [binomial calculator](../cli/README.md) as a page in the browser: a form for the number of trials $n$,
the number of successes $x$ and the probability of success $p$ that shows, as they are typed, the five
probabilities around $x$, the mean, the variance and a chart of the distribution. It computes with
logarithms, so $n$ goes up to 1000.

| | |
|---|---|
| Area | [Probability and statistics](../../README.md) |
| Language and tools | TypeScript 6 in strict mode, HTML and CSS, without a framework; tsc, the test runner of Node.js; prettier, eslint with typescript-eslint, html-validate and csstree-validator for the checks |
| Runs in | `node` |

The page is TypeScript without a framework: it keeps the language of the work, and tsc, which the `node`
image holds, builds it without the network.

## What it asks

The functions of the programs in C and Fortran, in the browser.

- fields for $n$, a whole number from 1 to 1000, for $x$, from 0 to $n$, and for $p$, from 0 to 1, written as
  `0.42`, `0,42` or `42%`; the page shows $q = 1 - p$;
- a choice of the successes counted: exactly $x$, at most $x$, fewer than $x$, at least $x$ or more than $x$;
- the answer in a sentence, and a table of the five probabilities $P(X = x)$, $P(X \le x)$, $P(X < x)$,
  $P(X \ge x)$ and $P(X > x)$, with six decimals, as the terminal programs print, and as percentages;
- a message under each field that cannot be used, saying what to type instead.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/binomial-distribution/web test     # build, check the sources and run the tests and the shared cases
./run probability-and-statistics/binomial-distribution/web build    # build build/page/index.html
./run probability-and-statistics/binomial-distribution/web demo     # play the examples of the page in the terminal
./run probability-and-statistics/binomial-distribution/web shell    # open a shell in the node image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. After the build, open
`probability-and-statistics/binomial-distribution/web/build/page/index.html` in a browser, straight from the
disk: the page needs no web server and no network.

### Natively

| System | Requirements | Build, test and run |
|---|---|---|
| Linux | Node.js 22 or newer; TypeScript 6.0.3, for example through `npx`; Python 3 for the shared cases | `npx -p typescript@6.0.3 tsc -p tsconfig.json`, `node scripts/bundle.js`, then open `build/page/index.html`; `node --test "tests/*.test.js"`; `node scripts/demo.js`; `python3 ../tests/compare.py --versions web` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | the same, with `uv run --no-project python ../tests/compare.py --versions web` or `py` in place of `python3` |

The whole build and test were run in the container (Node.js 26.13, TypeScript 6.0.3). On Windows, with
Node.js 24.20 and the build from the container, `node --test "tests/*.test.js"`, `node scripts/demo.js` and
the shared cases pass; tsc was not run natively, and nothing was run on Linux or macOS outside the container.
The page was opened by hand in one browser.

### Example

Step 2 of the demo:

```text
$ ./run probability-and-statistics/binomial-distribution/web demo
...
== Step 2. The Sleepy Sloths' goalkeeper
   The goalkeeper of the Sleepy Sloths Football Club stops one penalty in ten. In a shoot-out of five penalties, how likely is it that she stops at least two?
   n = 5, x = 2, p = 0.1, q = 0.900000

   P(X = 2)     exactly 2 successes            0.072900    7.29%
   P(X ≤ 2)     at most 2 successes            0.991440   99.14%
   P(X < 2)     fewer than 2 successes         0.918540   91.85%
-> P(X ≥ 2)     at least 2 successes           0.081460    8.15%
   P(X > 2)     more than 2 successes          0.008560    0.86%
   mean 0.5000, variance 0.4500, standard deviation 0.6708

   0 | ---------------------------------------- 0.590490
   1 | ----------------------                   0.328050
   2 | #####                                    0.072900
   3 | #                                        0.008100

   P(X ≥ 2) matches its exact value to ten significant digits; # marks the bars it adds up.
...
All 6 steps passed.
```

## Concepts

- **The distribution from logarithms.** `src/binomial.ts` computes each term as
  $\exp\big(\ln n! - \ln k! - \ln (n-k)! + k \ln p + (n-k) \ln (1-p)\big)$, with the $\ln k!$ added up once in
  a table. Neither $\binom{n}{k}$, which passes $10^{299}$ for $n = 1000$, nor $p^k$, which falls below the
  smallest double, is ever formed on its own. $p = 0$ and $p = 1$ are taken apart, because their logarithm
  is $-\infty$. One distribution costs $O(n)$.
- **The five probabilities** are sums of those terms over the successes each one counts, as in the programs
  in C and Fortran; $P(X \ge x)$ adds the terms from $x$ to $n$ instead of taking $1 - P(X < x)$, so a small
  tail keeps its digits.
- **A chart of what matters.** `src/chart.ts` draws the terms from the first to the last that reach a
  ten-thousandth of the largest, and always $x$; for $n = 1000$ and $p = 0.5$ that is 135 bars of the
  1001. The bars the chosen probability adds up are marked.
- **One script from several modules.** tsc writes one ES module per file of `src/` into `build/js`, where
  the tests and the demo import them. A browser does not load modules from a `file://` address, so
  `scripts/bundle.js` joins them into one classic script, `build/page/binomial.js`: it drops the imports
  between the modules and the word `export`, and stops at any other import or export.

The full explanation of the distribution, with the computation from logarithms, is in
[binomial distribution](../../notes/binomial-distribution.md).

## Tests

`tests/run-tests.sh` runs after the build and has 7 checks; each passes when its command exits with 0, and
shows what the command printed when it fails:

- `format`, `lint`, `types`, `html` and `css`: prettier, eslint, `tsc --noEmit` in strict mode, html-validate
  with `html-validate:standard`, and csstree-validator find nothing;
- `unit`: the 19 tests of `tests/`, with the test runner of Node.js:
  - `binomial.test.js`: every term for $n \le 20$ and seven values of $p$ against exact arithmetic with
    `BigInt`, within a relative $10^{-12}$; the terms for $n = 1000$ within $10^{-10}$; the sum of the terms,
    the mean and the variance; the symmetry between $p$ and $1 - p$; the pairs of probabilities that add up
    to 1; and $p = 0$ and $p = 1$;
  - `inputs.test.js`: what the three fields accept and the message for each one they refuse;
  - `chart.test.js`: the format of the numbers, the marked bars, the range drawn and the text chart;
  - `page.test.js`: from end to end, `build/page/binomial.js` runs in a sandbox with a stand-in for the
    document built from `public/index.html`, and the test types into the fields, changes the condition and
    clicks the examples;
- `shared-cases`: [`../tests/compare.py`](../README.md#shared-cases) checks the module against exact
  rational arithmetic on the 13 shared cases of the three versions and on 690 more inputs.

```sh
./run probability-and-statistics/binomial-distribution/web test
```

`./run probability-and-statistics/binomial-distribution/web demo` is a test too: it stops with exit status 1
when an answer differs from its exact value or the form accepts a wrong value.

## Limitations

- $n$ goes only up to 1000. The sums of logarithms lose a few digits as $n$ grows: up to $n = 20$ every term
  is within a relative $10^{-12}$ of its exact value, and for $n = 1000$ within $10^{-10}$.
- Terms below about $10^{-308}$, such as $P(X = 0)$ for $n = 1000$ and $p = 0.97$, come out as 0.
- The chart leaves out the numbers of successes whose probability is below a ten-thousandth of the largest,
  so a tail the chosen probability adds up can be too thin to see.
- There is no probability of a range $x_1 \le X \le x_2$.
- The page is in English only.
- The checks in the container run the page in a stand-in for the document, not in a browser; it was opened
  by hand in one browser, and not in others or on a phone.
- `scripts/bundle.js` joins only modules written with named imports from `./<name>.js` and exports of
  functions and constants; it stops with a message at anything else.

## Beyond the assignment

- **$n$ up to 1000**, with the computation from logarithms: try the example "Uncle Pimpão's lucky coin".
- **A chart of the distribution**, with the bars of the chosen probability marked, and the mean, the
  variance and the standard deviation beside the table.
- **Five invented examples** that fill the form with one click, each with its story.
- **$p$ written as `0.42`, `0,42` or `42%`**, and a message under each field that says what to type.
- **A demo in the terminal** that plays the examples with the same modules as the page and checks them
  against exact values: `./run probability-and-statistics/binomial-distribution/web demo`.
- **The page tested from end to end without a browser**, in `tests/page.test.js`.

## References

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.

Where and when each entry was checked is in the
[probability and statistics references](../../../docs/references/probability-and-statistics.md).
