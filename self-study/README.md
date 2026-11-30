**English** · [Português](README.pt-BR.md)

# Self-study

Small programs and a first REST API, written while learning: the subsets of a word,
the Fibonacci numbers, troops shared among commanders, a news scraper and an API in Flask on PostgreSQL;
and a study of Bayesian updating, from the binomial to the Beta-Binomial model.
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

[algorithms-basics](algorithms-basics/README.md) is the folder where these programs started: it keeps the
naming rules of that time.

From the root of the repository:

```sh
./run self-study/subsets test                        # build and check one work
echo "Ana Banana" | ./run self-study/subsets run     # run a program on one line of input
./run self-study/flask-restful-api test              # start the PostgreSQL service and check the API
./run self-study/bayesian-and-stochastic/beta-binomial demo   # play the Bayesian update, scene by scene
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

The books, the paper and the manuals are in the [self-study references](../docs/references/self-study.md).
