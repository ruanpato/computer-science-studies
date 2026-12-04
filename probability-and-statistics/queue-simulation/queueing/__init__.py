"""A discrete-event simulation of queues, beside the formulas of queueing theory.

- events: the event list, a heap ordered by time, with a rule for ties;
- engine: the clock, the line, the servers and the event loop;
- workload: the files of the CPU scheduling simulator of this repository, as customers of a queue;
- theory: M/M/1, M/M/c with the Erlang C formula, M/G/1 with the Pollaczek-Khinchine formula, and how long a run has to be;
- transient: the exact mean of a queue that starts empty, at any instant;
- services: the distributions of the service times;
- recursion: the waiting times again, without events, for the comparison and for thousands of runs at once;
- experiment: independent replications, the warm-up, and intervals beside the theory;
- mistakes: five ways to make an interval from the same customers, and how often each one is right;
- report, cli, demo, animation and plots: the terminal interface and the charts.

events, engine and workload use the standard library only. The others need NumPy, and take the exponential and the Student t
from the work on Monte Carlo simulation, and the tables from the one on Markov chains.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NEIGHBOUR = str(ROOT / "probability-and-statistics/monte-carlo")
if NEIGHBOUR not in sys.path:
    sys.path.insert(0, NEIGHBOUR)

# Importing it puts the works that it uses on the path too.
import montecarlo  # noqa: F401
