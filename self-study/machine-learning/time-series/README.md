**English** · [Português](README.pt-BR.md)

# Time series stored in a database

The electricity of two invented villages and of the four subsystems of Brazil, hour by hour, in a hypertable of
TimescaleDB. Window queries in SQL are compared with pandas, gaps and changes of the clock included. The series are
taken apart into trend, cycles and remainder with code written from scratch, and six forecasts are tried from a rolling
origin, where no model sees the future. Two of them only copy the past, and some of the others lose to them.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy, SciPy and psycopg2; SQL of PostgreSQL 17 with TimescaleDB 2.32; pandas and statsmodels as references, and statsmodels for the ARIMA; the [linear regression](../linear-regression/README.md) of this repository; matplotlib for the charts; ruff; unittest |
| Runs in | `python`, with the `postgres` service and a public dataset fetched by `tools/fetch_dataset.py` |

Python has the reference libraries for both halves of the work, the tables and the models, and the queries stay in SQL
files that psql can also run.

## What it asks

A study of a series from the table to the forecast:

- an hourly series of a public source, whose files are fetched by a script and never committed, and an invented one
  whose parts are known;
- a hypertable, and a load that can be repeated without duplicates and that corrects what changed;
- moving averages, time buckets, gap filling and a continuous aggregate, each one equal to the same calculation in
  pandas, with gaps and with days of 23 and 25 hours;
- the decomposition into trend, season and remainder, and exponential smoothing, from scratch and compared with
  statsmodels; an ARIMA from the library;
- a regression on past values with the least squares of this repository;
- a backtest with a rolling origin, against the naive and the seasonal naive forecasts, that says when a model loses;
- prediction intervals, and how often they hold what happened.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup). The public
series is fetched once, into `data/`, which Git ignores:

```sh
uv run tools/fetch_dataset.py ons-load-curve-2016 ons-load-curve-2017 ons-load-curve-2018 ons-load-curve-2019   # 6.1 MB
./run self-study/machine-learning/time-series test                                 # ruff, the 66 tests and the demo
./run self-study/machine-learning/time-series demo                                 # nine scenes, each checked
./run self-study/machine-learning/time-series run load                             # the two villages
./run self-study/machine-learning/time-series run load --dataset ons               # the four subsystems
./run self-study/machine-learning/time-series run info                             # readings, gaps and chunks
./run self-study/machine-learning/time-series run query gap_filling --limit 4      # a query of sql/ and its first rows
./run self-study/machine-learning/time-series run windows --region SE              # each query beside pandas
./run self-study/machine-learning/time-series run decompose --region SE            # day, week and year
./run self-study/machine-learning/time-series run backtest --region SE             # the six forecasts, from 45 origins
./run self-study/machine-learning/time-series run choose --region N NE S SE        # orders and lags, on the year before
./run self-study/machine-learning/time-series run forecast --region SE --model arima   # one day, hour by hour
./run self-study/machine-learning/time-series run plot --region SE                 # four SVG charts in build/plots
./run self-study/machine-learning/time-series shell                                # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--region` is `VS` or `BP`, the villages, or `N`, `NE`,
`S` or `SE`, and without it the commands take `VS`. `backtest` has `--origins`, `--step` and `--horizon`; `forecast` has
`--back`, where 0 forecasts the hours after the last reading, and `--level`; `decompose` has `--weeks` and `--robust`;
`load --fresh` starts the database again. `--no-color` (before the command) or the `NO_COLOR` variable turns the colours
off, and `python -m timeseries <command> --help` lists the options. `choose` is the longest command, about three and a
half minutes for the four subsystems on the machine of the measures below.

Without the fetched files, everything works on the villages. `load --dataset ons` says how to fetch them, the four tests
that read them are skipped, and the demo skips its last scene.

The data stays in the database `time_series` of the service between runs, and the variable `TIME_SERIES_DATABASE` gives
it another name, which starts with `time_series`. psql opens it:

```sh
docker compose --profile postgres exec postgres psql -U study time_series
```

### Natively

The work needs a PostgreSQL server with the TimescaleDB extension, where the user can create databases. The service of
`compose.yaml` answers only inside the network of the containers.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy pandas statsmodels psycopg2-binary matplotlib`; PostgreSQL with TimescaleDB (2.32.1 in the container); ruff for the format and lint checks | `export PGHOST=localhost PGUSER=... PGPASSWORD=... PGDATABASE=...`, then `python3 -m timeseries load`, `python3 -m timeseries demo`, `python3 -m unittest discover -s tests -v` |
| macOS | the same | the same |
| Windows | the same, and `pip install tzdata`, in PowerShell | `$env:PGHOST = "localhost"` and the other three, then the same commands with `python` |

The work finds its neighbours in the repository by itself (`timeseries/neighbours.py`), so it needs the whole clone. The
whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2, statsmodels 0.15.0, matplotlib
3.11.2, PostgreSQL 17.12, TimescaleDB 2.32.1). Nothing was run natively on Linux, macOS or Windows, so the second column
is what the libraries ask for, and not a record of an installation.

### Example

```text
$ ./run self-study/machine-learning/time-series run backtest --region SE
SE: 24 hours ahead from 45 origins, 2019-01-13 01:00 to 2019-12-31 00:00
each history has 1,344 hours; the models learn again every 9 origins

model                              MAE      RMSE   MASE    wins   in 80%    width   in 95%    width
naive                          4,437.5   5,025.2  2.252    5/45    68.1%   13,085    90.6%   20,011
seasonal naive                 2,194.9   2,852.3  1.088       -    84.9%    8,209    94.6%   12,555
Holt-Winters (from scratch)    1,735.3   2,324.5  0.838   27/45    62.2%    3,979    79.6%    6,085
Holt-Winters (statsmodels)     1,766.1   2,338.1  0.851   25/45    60.6%    3,818    76.9%    5,840
ARIMA (statsmodels)            1,034.7   1,798.0  0.491   39/45    81.5%    3,197    88.7%    4,890
regression on lags             1,185.6   1,925.3  0.552   37/45    80.0%    3,522    88.6%    5,387

MAE, RMSE and width in MW. MASE: the error over that of the seasonal naive inside each history.
wins: the origins where the MAE is below that of the seasonal naive. in 80%, in 95%: the hours that fell
inside the interval of that level, which should be 80% and 95% of them, and its mean width.

By MAE, better than the seasonal naive: Holt-Winters (from scratch), Holt-Winters (statsmodels), ARIMA
(statsmodels), regression on lags; worse than it: naive.
```

## Data

| Dataset | What it is | Licence |
|---|---|---|
| `synthetic` | invented: two years of Vila Sossego, where the baker lights the ovens at four, and of Brejo do Pinguim, smaller, with a disco that opens on Saturdays only. A trend, a year, a week, a day and noise that remembers itself, with six gaps, one of 30 hours because a goat ate the cable of the meter; 34,987 readings | none, made from a seed |
| `ons` | the hourly load of the four subsystems of the Brazilian power system from 2016 to 2019, in mean megawatts: N (Norte), NE (Nordeste), S (Sul) and SE (Sudeste), 140,244 readings | CC BY |

The public series is the hourly load curve (*Curva de Carga Horária*) of ONS, the Operador Nacional do Sistema Elétrico,
published in its [open data portal](https://dados.ons.org.br/dataset/curva-carga). The four files are registered in
`datasets.toml`, and `timeseries/ons.py` checks their SHA-256 before it reads them. The terms are in the
[list of datasets](../../../docs/datasets.md).

What is changed in it here: the times, which follow the clock of Brasília, become instants in UTC, and the rows without
a value are not loaded. The files say nothing about the daylight saving time of those years, and this is what they have:

- when the clock went forward, the midnight that did not exist has a row with no value, or with zero. The 12 rows of
  that kind are dropped, and no hour is missing there;
- when it went back, the hour from 23:00 happened twice and has one row. Its value is taken as that of the first time:
  from it to the next row the load falls about as much as in two hours. The second time is a gap of one hour, four in
  each region. This is a conclusion from the numbers of the files.

Unusual days stay as they are. On 2018-03-21 the northeast goes from 10,674 MW at 15:00 to 665 MW at
16:00, and the north from 5,075 to 842 MW. On 2018-08-25 the northeast has about a third of the load of the Saturday
before at night, and half of it in the afternoon.

## Results

The MAE in megawatts over 45 origins of 2019, 24 hours ahead, with the MASE in brackets. The lowest of each row is in
bold:

| Subsystem | Naive | Seasonal naive | Holt-Winters, from scratch | Holt-Winters, statsmodels | ARIMA | Regression on lags |
|---|---:|---:|---:|---:|---:|---:|
| SE | 4,437.5 (2.25) | 2,194.9 (1.09) | 1,735.3 (0.84) | 1,766.1 (0.85) | **1,034.7 (0.49)** | 1,185.6 (0.55) |
| S | 1,751.9 (3.15) | 793.3 (1.13) | 612.4 (0.91) | 612.6 (0.91) | **380.6 (0.60)** | 451.9 (0.67) |
| NE | 815.4 (2.88) | 272.3 (0.89) | 308.6 (1.02) | 310.0 (1.02) | **188.4 (0.60)** | 227.1 (0.73) |
| N | 443.0 (2.61) | 173.1 (0.97) | 157.7 (0.90) | 160.5 (0.91) | 127.9 (0.73) | **127.3 (0.72)** |

- **Holt-Winters loses to the copy of last week in the northeast**, and in Vila Sossego, where its error is 1.65 times
  that of the copy. It has one level, one slope and a season of 168 hours, each of which learns once a week: after a
  holiday the same day of the next week is forecast as another one.
- **In Vila Sossego the ARIMA also loses**, by little (11.7 against 11.6 MW), and only the regression wins, also by
  little (11.1). The village repeats its week, with a noise that lasts few hours: the copy is hard to beat there.
- **Two weights beat thirteen.** The ARIMA has two weights, and is the same as a regression on seven lags tied to each
  other ([the note](../../notes/time-series.md#a-regression-on-the-past) shows how). The regression has twelve lags and
  an intercept, all free, and loses to it in three subsystems out of four.
- **Some intervals promise more than they keep**, as the second table shows. They assume errors from a normal curve,
  with the size that they had inside the history, and holidays follow neither. A test of the work on a series that
  follows its model finds the 80% and the 95%, so the formulas are not what is wrong.

The share of the hours inside the interval:

| Subsystem | 80%: seasonal naive | Holt-Winters, from scratch | ARIMA | Regression | 95%: seasonal naive | Holt-Winters, from scratch | ARIMA | Regression |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SE | 84.9% | 62.2% | 81.5% | 80.0% | 94.6% | 79.6% | 88.7% | 88.6% |
| S | 77.2% | 76.9% | 80.4% | 75.6% | 88.0% | 90.5% | 89.4% | 86.5% |
| NE | 88.2% | 76.5% | 91.3% | 85.3% | 95.2% | 89.0% | 95.4% | 93.0% |
| N | 83.7% | 76.6% | 86.8% | 83.0% | 93.5% | 91.1% | 96.1% | 91.7% |

Which orders and which lags to use was chosen on the 40 origins before those, from March 2018 to January 2019, by the
lowest mean MASE of the four subsystems (`run choose --region N NE S SE`):

| Candidate | Mean MASE |
|---|---:|
| **ARIMA (1, 0, 0)(1, 0, 0)** | **0.873** |
| ARIMA (2, 0, 1)(0, 0, 1) | 0.893 |
| ARIMA (1, 0, 1)(1, 0, 1) | 0.894 |
| ARIMA (2, 0, 1)(1, 0, 1) | 0.902 |
| ARIMA (2, 0, 0)(2, 0, 0) | 0.903 |
| **lags 1, 2, 24, 25, 26, 168, 169, 170, 192, 193, 336, 337** | **0.808** |
| lags 1, 2, 3, 24, 25, 48, 168, 169, 336 | 0.833 |
| lags 1 to 25, 48, 49, 168, 169, 170, 192, 193, 336, 337 | 0.834 |
| lags 1, 2, 24, 25, 168, 169 | 0.882 |

The stretch of 2019 was looked at once before this choice, with the ARIMA (2, 0, 1)(1, 0, 1) and the nine lags of the
table, which were first guesses. The choice used only the stretch before it, but the person who made the list of
candidates had seen 2019. The ranking also changed from one year to the next: in 2018 the regression was ahead of the
ARIMA.

Everything here is deterministic: the seeds of the villages are 158 and 851, and the models have no draws. The tables
were made in the container with the versions above, on a machine with an Intel Core i7-13620H. The last digits can
change with another version of the libraries.

## Concepts

- **Hypertable.** One table for who queries it, and one piece per 90 days for who stores it. A query with a condition on
  the instant reads only the pieces that it needs.
- **A load that can be repeated.** `INSERT … ON CONFLICT … DO UPDATE` on the key (region, instant): a row that is
  already there stays, and one with another value is corrected.
- **Window frames.** `RANGE` with an interval measures time, and `ROWS` counts rows. After a gap, only the first one is
  the last 24 hours.
- **Local days.** `time_bucket` with a time zone makes days of 23 and 25 hours when the clock changes.
- **Filling gaps from the past.** The models read a series where a missing hour takes the value of one week before, or
  the last reading. Interpolation uses the future, and no forecast starts from it.
- **Continuous aggregate.** The daily table kept ready, right at the moment of its last refresh.
- **Decomposition.** $y_t = T_t + S_t + R_t$, by the classical moving average, by STL with local lines, and by STL
  repeated for two cycles. Its cost grows with the length of the series times the spans of the smoothers.
- **Holt-Winters.** A level, a slope and a season that each move by a part of the error. One pass over the history per
  set of weights, and L-BFGS-B looks for the weights.
- **ARIMA and regression on lags.** The change from the week before remembers the last hour and the last day; a line on
  past values says the same with more freedom.
- **Rolling origin.** Learn from what came before a moment, forecast, compare with what came after, and go to the next
  one.
- **MASE and coverage.** The error over that of the seasonal naive, and the share of hours that an interval holds.

```mermaid
flowchart LR
    S[synthetic.py, ons.py] --> D[(load_reading)]
    D --> Q[sql/, windows.py]
    D --> A[(daily_load)]
    D --> H[series.sql: no gaps, only the past]
    H --> P[decomposition.py]
    H --> B[backtest.py]
    M[models.py] --> B
    W[smoothing.py] --> M
    L[linear-regression] --> M
```

The full explanation, with an example worked by hand for each idea, is in [Time series](../../notes/time-series.md).

## Tests

`tests/run-tests.sh` runs four checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, the 66 tests
of `tests/` with unittest, and the demo. Each test is named after what it shows:

- `test_database.py`: loading again adds nothing and a correction changes one row; a load that fails in the middle
  leaves nothing; one week reads one chunk or two; each query against pandas, with gaps and changes of the clock and on
  random gaps; the filling that does not see the future; the aggregate before and after a refresh;
- `test_decomposition.py`: examples by hand; the parts that made a series found again; the classical decomposition,
  loess, STL and MSTL against statsmodels;
- `test_smoothing.py`: one step by hand; the recursions, the search and the intervals against statsmodels; the growth of
  the error against a simulation;
- `test_backtest.py`: each model by hand; 1000 MW more from an origin on that change no forecast; the measures by hand;
  the coverage of a model that is the right one;
- `test_ons.py`: the clock of the files on invented rows; the messages for missing or changed files; and, when they were
  fetched, the gaps, the queries against pandas and the regression against both naive forecasts in each subsystem;
- `test_cli.py`: each command from end to end, and the messages for wrong requests.

```sh
./run self-study/machine-learning/time-series test
```

Two things were found in statsmodels 0.15.0, and the tests say where they are:

- the forecast of `ExponentialSmoothing` at the steps that are a multiple of the period uses the season from before its
  last change. There the test compares with `ETSModel`, of the same library, which agrees with this work at every step;
- the search of `ExponentialSmoothing` keeps $\alpha + \gamma$ up to 1. The search of this work lets each go up to
  0.9999, and ends with a squared error as small or smaller. From its own first guess the library stopped at poor
  weights in some origins, so here it starts from the same guess as the code from scratch.

## Limitations

- Everything is additive: the cycles do not grow with the level, and neither do the intervals.
- There are no holidays, no temperature and no calendar in the models. Christmas is a surprise every year.
- Holt-Winters has one season, the week. The forms with a day and a week at once are not here.
- A forecast goes 24 hours ahead in the tables. The ARIMA forecasts up to one week, because it adds the week before.
- The intervals come from formulas and a normal curve, for one hour at a time. They are not corrected by what the
  backtest finds, and say nothing of a whole day being inside.
- The models learn from eight weeks and have no yearly cycle. The yearly cycle of the decomposition of the villages
  comes from two years only, and it cannot tell the year from what happened once.
- 45 origins are 45 days. Their hours are not independent, and no test says which differences are more than chance.
- The clock of Brasília is written in the queries that need the local day, and in the continuous aggregate. A region
  with another clock would need its own.
- The four files were fetched in December 2026. ONS can correct published data, and then the checksum stops matching,
  and the message says so.
- The tests and the demo use databases with fixed names (`test_time_series…` and `time_series_demo`), which they create
  and drop, so two runs at the same time on one server disturb each other.

## Beyond the assignment

- **STL and MSTL from scratch**, robust form included, equal to statsmodels to about $10^{-12}$:
  `run decompose --robust`.
- **Choosing apart from reporting**: `run choose` compares orders and lags on the stretch before the one of `backtest`.
- **A demonstration** with a goat, a stale aggregate and a check that nobody looks at the future: `demo`.
- **Charts** of the parts, of one day by four models, and of the error by hours ahead: `run plot`.

## For other works

The decompositions, the models and the backtest read NumPy arrays and do not need the database:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/time-series")
from timeseries.backtest import Plan, backtest
from timeseries.decomposition import mstl
from timeseries.models import LagRegression, SeasonalNaive

parts = mstl(values, (24, 168))  # values: one per hour, without gaps
parts.trend, parts.seasonal, parts.remainder
results = backtest(values, [SeasonalNaive(), LagRegression()], Plan(origins=20))
results[1].mase, results[1].coverage(0.95)
```

The regression on lags uses `normal_equation` of the [linear regression](../linear-regression/README.md). The tables,
the keys and the triggers of PostgreSQL are in the [databases area](../../../databases/README.md), and the
[log-structured store](../../../databases/lsm-store/README.md) shows another way to take many writes that come in order
of time.

## References

- HYNDMAN, R. J.; ATHANASOPOULOS, G. Forecasting: Principles and Practice. 3. ed. OTexts, 2021.
- HYNDMAN, R. J.; KOEHLER, A. B.; ORD, J. K.; SNYDER, R. D. Forecasting with Exponential Smoothing: The State Space
  Approach. Springer, 2008.
- BOX, G. E. P.; JENKINS, G. M.; REINSEL, G. C. Time Series Analysis. Wiley, 2008.
- CLEVELAND, W. S. Robust locally weighted regression and smoothing scatterplots. Journal of the American Statistical
  Association, 74(368), 829–836, 1979.
- HYNDMAN, R. J.; KOEHLER, A. B. Another look at measures of forecast accuracy. International Journal of Forecasting,
  22(4), 679–688, 2006.
- TASHMAN, L. J. Out-of-sample tests of forecasting accuracy: an analysis and review. International Journal of
  Forecasting, 16(4), 437–450, 2000.
- SEABOLD, S.; PERKTOLD, J. Statsmodels: econometric and statistical modeling with Python. Proceedings of the 9th Python
  in Science Conference, 92–96, 2010.
- The manuals of TimescaleDB, PostgreSQL 17, pandas 3.1 and statsmodels 0.15.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
