"""Finite Markov chains, random walks and the Poisson process, each simulated beside its exact result.

- chain: states, transition matrix, checks, files, trajectories, classes, period and a Mermaid diagram;
- stationary: the stationary distribution by linear solve and by power iteration, the distance to it, and how
  far the frequencies of a trajectory may be from it;
- absorbing: the fundamental matrix: where a chain ends, and after how many steps;
- ruin: the gambler's ruin, by formula, as an absorbing chain and game by game;
- pagerank: links between pages, the random surfer, damping, and pages without links;
- search: BM25 of information-retrieval/retrieval-models with PageRank added to the score;
- walks: random walks on a grid of one, two or three dimensions, and their returns to the origin;
- poisson: arrivals at random times, their gaps and their counts;
- compare: a simulated value, the exact one, and the standard error that says how far apart they may be;
- render, cli and demo: the tables and the terminal interface; plots: the charts.

Every random draw comes from numpy.random.default_rng(seed). OpenBLAS, which NumPy calls, uses one thread
unless the variable is already set: the matrices here are small.
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
