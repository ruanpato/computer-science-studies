**English** · [Português](time-series.pt-BR.md)

# Time series: from the table to the forecast

A time series is a list of values in the order in which they happened: the load of a power system hour by hour, the
bread sold day by day. The order is what makes it different from other data. Near values resemble each other, the same
hour of another day resembles this one, and the past may explain the future but not the other way round. This note
follows one series from the table where it is stored to a forecast with an interval, and to the test that says if the
forecast was worth the trouble.

**Before reading:** the mean, the variance and the standard deviation; `GROUP BY` in SQL; least squares, from
[Linear regression three ways](linear-regression.md); and the idea of leakage, from
[Model validation](model-validation.md#leakage).
**In this repository:** [time series stored in a database](../machine-learning/time-series/README.md); the tables and
the indexes under it are in [the databases area](../../databases/README.md).

```mermaid
flowchart LR
    F[files] -->|load, again and again| H[(hypertable)]
    H --> W[window queries]
    H --> A[(continuous aggregate)]
    H -->|gaps filled from the past| S[hourly series]
    S --> D[decomposition]
    S --> M[models]
    M --> B[backtest with a rolling origin]
    B --> V{better than copying last week?}
```

## A series in a table

One row per measurement: which series, when, how much. Three decisions are made here, and each one avoids a problem
later.

**The instant is in UTC, and the clock on the wall is for showing.** Where the clock changes twice a year, an hour of
the wall can happen twice, or never. "23:00 on 17 February 2018" is two different hours in São Paulo, and "00:00 on 4
November 2018" is none. In UTC each hour is one, and the difference between two rows is the time that passed. The wall
matters when people do: they eat at seven by the wall. So a day of the daily table goes from one local midnight to the
next, and has 23, 24 or 25 hours.

**The key is the series and the instant.** Loading a file again finds the keys there, and adds nothing; a corrected
value finds its key with another number, and replaces it:

```sql
INSERT INTO load_reading AS kept (region_code, instant, megawatts)
SELECT region_code, instant, megawatts
FROM incoming
ON CONFLICT (region_code, instant) DO UPDATE
SET megawatts = excluded.megawatts
WHERE kept.megawatts IS DISTINCT FROM excluded.megawatts;
```

A load that can be repeated needs no memory of what was loaded before: when in doubt, load again.

**A missing hour has no row.** It is not a row with zero, which says that nobody used electricity, and not a row with
the value of the neighbour, which says that somebody measured it. Filling comes later, where it is seen.

### A table in pieces

A **hypertable** of TimescaleDB is one table for who queries it, and many for who stores it: each piece, a *chunk*,
holds a stretch of time, 90 days in the work. New rows go to the newest chunk, whose index is small. A query with a
condition on the instant reads only the chunks that it touches: one week of a series of two years reads one chunk or
two.

## Windows

`GROUP BY` turns many rows into one. A **window** keeps every row, and adds to each one something about its neighbours:
the mean of the last 24 hours, the value of one week before.

### Worked example: what "the last 24" means

A meter reads 10 MW during 24 hours, breaks for 24 hours, and comes back with 50 MW. What is the mean of the last 24
hours at that reading?

| Frame | The readings it holds | Mean |
|---|---|---:|
| `ROWS BETWEEN 23 PRECEDING AND CURRENT ROW` | 23 of the day before yesterday, and this one | (23 · 10 + 50) / 24 = 11.67 |
| `RANGE BETWEEN INTERVAL '23 hours' PRECEDING AND CURRENT ROW` | this one | 50 |

Both are correct answers, to different questions. `ROWS` counts rows, and after a gap they come from further back than a
day. `RANGE` measures time, and after a gap it holds fewer readings. The count beside the mean says how many, and a mean
of one reading is no mean.

`lag(megawatts, 168)` has the same trap: it is the row 168 places before. It is the same hour of the week before only
when there is a row for every hour, so the gaps are filled first.

### Filling gaps, and who may use the result

`time_bucket_gapfill` makes a row for every hour, with an empty value where nothing was measured. What to write there
depends on who reads it.

| Filling | How | Uses the future |
|---|---|---|
| carried forward (`locf`) | the last value before the gap | no |
| the week before (`lag(…, 168)`) | the same hour, 7 days earlier | no |
| interpolation (`interpolate`) | a line between the two ends of the gap | **yes** |

Take 10, 10, –, –, 40. The line gives 20 and 30, and it looks better in a chart. Now stand at the first missing hour and
forecast the next ones. The 20 was calculated with the 40, which did not happen yet: the model receives a piece of the
answer. A forecast may start only from the first two kinds.

### A continuous aggregate

The daily table of four years is asked for often and changes little. A **continuous aggregate** stores its rows, and
knows which stretches of the hypertable changed since they were calculated. A refresh calculates those again and leaves
the others alone.

Between a change and its refresh, the stored row is old. In the demonstration of the work, the highest load of a day is
758.8 MW. A correction writes 9,999 MW on one of its hours, and the aggregate goes on saying 758.8 until the refresh. A
stored result always raises the question of when it was true.

### In the code

The queries are the files of `sql/`, and `timeseries/windows.py` calculates each one again with pandas from the same
rows. The two must agree to the rounding, with gaps and on the days of 23 and 25 hours.

## Taking a series apart

Many series are a slow movement, cycles, and the rest:

```math
y_t = T_t + S_t + R_t .
```

The parts add up when the cycles have the same size all along. When they grow with the level, as in sales that double
every year, their logarithms add up.

### The classical way

1. The **trend** is a moving average as long as the period, centred: over a whole cycle the season cancels out.
2. The **season** is the mean, at each place of the cycle, of what is left without the trend, moved to add up to zero.
3. The **remainder** is what neither of them explains.

### Worked example

The series is 1, 1, 1, 4, 4, 4, 7, 7, 7, and the period is 3. It looks like a staircase.

| t | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| $y$ | 1 | 1 | 1 | 4 | 4 | 4 | 7 | 7 | 7 |
| $T$, the mean of three | – | 1 | 2 | 3 | 4 | 5 | 6 | 7 | – |
| $y - T$ | – | 0 | −1 | 1 | 0 | −1 | 1 | 0 | – |

The first place of the cycle has the differences 1 and 1, the second has 0, 0 and 0, the third has −1 and −1. The season
is (1, 0, −1), the trend is the line $t$, and the remainder is zero. The staircase was a ramp with a wave.

With an even period no window is centred, so it takes one value more, and counts the two at its ends as halves.

The classical way has two weak points. There is no trend at the ends, where a forecast starts, and the season is the
same from the first cycle to the last.

### STL: the same idea with local lines

**Loess**, local regression, smooths by drawing a line at each place through the nearest values, the near ones weighing
more. The weight of a value at a distance $d$, with the farthest one at $h$, is

```math
w(d) = \left(1 - (d/h)^3\right)^3 .
```

Take the five values 4, 1, 7, 1, 4 and the middle one. The neighbours at distance 1 weigh $(1 - 1/8)^3 = 0.67$, and
those at distance 2 weigh 0. The two sides are the same, so the line is flat, and its value is
$(0.67 + 7 + 0.67) / (0.67 + 1 + 0.67) = 3.56$. A line exists at the ends too, with the neighbours of one side only.

**STL** uses loess in both places of the classical way, again and again:

```mermaid
flowchart TD
    A["series − trend"] --> B["smooth each place of the cycle over the years"]
    B --> C["take out what is slow in it"]
    C --> D[season]
    D --> E["series − season"]
    E --> F[smooth it]
    F --> G[trend]
    G --> A
```

Each place of the cycle, such as all the Januaries, is a small series of its own, smoothed along the years: the season
can change slowly. The **robust** form looks at the remainder, gives less weight to the values that nothing explains,
and repeats. One wild hour then stays in the remainder, and does not bend the trend around it.

**Several cycles.** An hourly load has a day and a week, and the daily load has a week and a year. The work takes out
one cycle at a time, the shortest first, with STL on the series without the others, and goes around twice (MSTL).

**How strong is a cycle?** Compare the remainder with and without it:

```math
F_S = \max\left(0,\ 1 - \frac{\mathrm{Var}(R)}{\mathrm{Var}(S + R)}\right) .
```

Near 1, almost everything that moves there is the cycle. Near 0, it is noise that fell into the shape of one.

### In the code

`timeseries/decomposition.py` has `classical`, `loess`, `stl`, `mstl` and `strength`. The synthetic series of the work
was made from parts that are known, so the demonstration can say how far the decomposition is from them.

## Exponential smoothing

The simplest way to follow a level: after each value, move the level by a part of the error,
$\ell \leftarrow \ell + \alpha e$. With $\alpha = 1$ the level is the last value. With a small $\alpha$ it is a long
memory, where the value of $j$ steps back still weighs $\alpha(1-\alpha)^j$. **Holt-Winters** does the same for a slope
and for a season of $m$ places. At each value:

```math
\begin{aligned}
e_t &= y_t - (\ell + b + s_t) \cr
\ell &\leftarrow \ell + b + \alpha e_t \cr
b &\leftarrow b + \alpha\beta e_t \cr
s_t &\leftarrow s_t + \gamma e_t
\end{aligned}
```

The forecast $h$ steps ahead is the level, $h$ slopes, and the season of that place. The weights $\alpha$, $\beta$ and
$\gamma$ are those with the smallest squared error one step ahead over the history.

### Worked example

Level 10, slope 1, and a season of two places, $(2, -2)$. The weights are $\alpha = 0.5$, $\beta = 0.2$ and
$\gamma = 0.1$. The forecast is $10 + 1 + 2 = 13$, and 17 arrives, so $e = 4$.

| Part | Before | After |
|---|---:|---:|
| level | 10 | $10 + 1 + 0.5 \cdot 4 = 13$ |
| slope | 1 | $1 + 0.5 \cdot 0.2 \cdot 4 = 1.4$ |
| season of this place | 2 | $2 + 0.1 \cdot 4 = 2.4$ |
| season of the other place | −2 | −2 |

The next two forecasts are $13 + 1.4 - 2 = 12.4$ and $13 + 2.8 + 2.4 = 18.2$.

### How wide is the interval?

Let $\sigma$ be the size of the errors one step ahead. Two steps ahead there is the error of that step, and what the
error of the first one did to the level, the slope and the season. An error leaves this much $j$ steps later:

```math
c_j = \alpha(1 + \beta j) + \gamma\ [\, j \text{ is a multiple of } m \,],
\qquad
\sigma_h^2 = \sigma^2 \left(1 + \sum_{j=1}^{h-1} c_j^2\right) .
```

In the example, $c_1 = 0.5 \cdot 1.2 = 0.6$ and $c_2 = 0.5 \cdot 1.4 + 0.1 = 0.8$, so $`\sigma_2^2 = 1.36\,\sigma^2`$
and $`\sigma_3^2 = 2\,\sigma^2`$. If the errors follow the normal curve, 95% of the values fall within
$`1.96\,\sigma_h`$ of the forecast.

### Cost

One pass over the history per set of weights, a few operations per value whatever the period is, and a few dozen passes
in the search.

## ARIMA

An **autoregression** says that a value remembers the one before: $d_t = \varphi d_{t-1} + e_t$, with
$\lvert\varphi\rvert < 1$. It works for a series that stays around a constant, and a load with its days and weeks does
not. The **I** of ARIMA is the cure: take differences until what is left stays around zero. For an hourly load the
useful difference is the one with the week before, $d_t = y_t - y_{t-168}$, which says how unusual this hour is.

The unusual lasts. If this hour is above last week's, the next one probably is too, and so is the same hour tomorrow.
The model that the work uses has those two memories, and is written ARIMA $(1, 0, 0)(1, 0, 0)_{24}$ on $d$:

```math
(1 - \varphi B)(1 - \Phi B^{24})\, d_t = e_t
\quad\Longleftrightarrow\quad
d_t = \varphi d_{t-1} + \Phi d_{t-24} - \varphi\Phi d_{t-25} + e_t ,
```

where $B$ means "one step back". The other two letters of the name count memories of the errors, the moving-average
terms, which the work compares and did not need. The weights are found by maximum likelihood, and this is the one model
that the work takes ready from a library.

### Worked example

Let $\varphi = 0.5$ and $\Phi = 0$. This hour had 8 MW more than the one of last week. The next three differences are
forecast as 4, 2 and 1, so the forecast is last week plus 4, plus 2 and plus 1: it comes back to the usual week by
halves. The variance is $1$, then $1 + 0.5^2 = 1.25$, then $1.25 + 0.25^2 = 1.3125$ times $\sigma^2$, and never goes
past $1 / (1 - 0.25) = 1.33$: far ahead, the uncertainty is that of the usual differences between two weeks.

## A regression on the past

The least squares of [linear regression](linear-regression.md) become a forecaster with a table. Each row is an hour,
the columns are the values 1, 2, 24, 168… hours before it, the **lags**, and the target is its value:

```math
\hat y_t = w_0 + w_1 y_{t-1} + w_2 y_{t-2} + w_{24}\, y_{t-24} + \dots
```

One step ahead everything on the right is known. Two steps ahead $y_{t-1}$ is missing, and the forecast of the first
step takes its place, and so on: the model goes on with its own words.

The ARIMA above is one of these lines. Write $d_t$ as $y_t - y_{t-168}$, and move everything to one side:

```math
y_t = y_{t-168} + \varphi\,(y_{t-1} - y_{t-169}) + \Phi\,(y_{t-24} - y_{t-192}) - \varphi\Phi\,(y_{t-25} - y_{t-193}) + e_t .
```

It is a regression on seven lags where two numbers decide the seven weights. The regression of the work uses those
seven and five more, and each has a weight of its own. It can say more, and with a short history it can also learn more
of what will not happen again.

### Worked example

With $\hat y_t = 1 + 0.5 y_{t-1} + 0.25 y_{t-2}$ and the history ending in 8, 4: the forecasts are $1 + 2 + 2 = 5$, then
$1 + 2.5 + 1 = 4.5$, then $1 + 2.25 + 1.25 = 4.5$. An error of 1 at the first step leaves $0.5$ in the second, and
$0.5 \cdot 0.5 + 0.25 = 0.5$ in the third, so the variances are $1$, $1.25$ and $1.5$ times $\sigma^2$.

## Is it any good?

### Against what

A forecast is compared with those that cost nothing:

- the **naive** one: the next hours are like this one;
- the **seasonal naive** one: the next hours are like the same hours of the week before.

Many models with a name lose to the second one, in the work too. When that happens, the copy of last week is the model
to use.

### From where: the rolling origin

Cutting the rows at random, as in [cross-validation](model-validation.md), puts hours of the future in the training set.
An hour is so near its neighbours that the model would only have to find them. The test of a forecast repeats what will
be done with it: stand at a moment of the past, the **origin**, learn from what came before, forecast, compare with what
came after, and go to the next origin.

```text
origin 1   [====== history ======][forecast]
origin 2           [====== history ======][forecast]
origin 3                   [====== history ======][forecast]
           ------------------------------------------------> time
```

One origin is one day of luck. The work uses 45 of them, eight days apart, so that each weekday is there, over a year
with its seasons.

**The future leaks in through small holes**: a gap filled by interpolation, a mean or a scale taken over the whole
series, lags chosen by looking at the stretch that is reported. The work adds 1000 MW to everything from an origin on,
and no digit of a forecast may change. It also changes the values after a gap, and what fills the gap must stay. Against
the third hole, the orders and the lags are chosen on the year before.

### How far: MAE, RMSE, MASE

The mean absolute error, **MAE**, is in megawatts. The **RMSE** squares the errors first, so that a large one counts
more. Neither says if 100 MW is a lot. The **MASE** divides the MAE by the MAE that the seasonal naive had inside the
history:

```math
\mathrm{MASE} = \frac{\text{mean of } \lvert y_{t} - \hat y_{t}\rvert \text{ in the forecast}}
{\text{mean of } \lvert y_t - y_{t-168}\rvert \text{ in the history}} .
```

With forecasts that miss by 100, 150 and 50 MW, and weeks that differ by 200 MW from one to the next, the MASE is
$100 / 200 = 0.5$. It can be compared between a large region and a small one. The seasonal naive itself does not have
exactly 1: the days after the origin may be harder than those before it.

### How sure: coverage

An interval of 80% promises to hold 80% of what happens. The promise can be checked: count. In the work it is often
broken, and for reasons that repeat:

- the width comes from the errors inside the history, where the model was fitted, and those are smaller;
- the normal curve has thin tails, and a holiday is not in them;
- the errors of a day come together: when the first hours are wrong, the others are too.

A wide interval is easy to keep and says little, so the coverage is read beside the mean width. And 1,080 hours of 45
days are not 1,080 independent answers. They are nearer 45, so a difference of a few points between two models says
little.

## Common mistakes

- Storing the clock of the wall, and finding out in February that two rows have the same time.
- Counting rows where time was meant: `ROWS`, or `lag`, over a series with gaps.
- Filling gaps with a line, and forecasting from them.
- Cutting a series at random to test a model.
- Comparing a model only with the naive forecast, which is easy to beat in anything with a daily cycle.
- Choosing the order of a model on the same stretch that is reported.
- Reporting the forecast without an interval, or an interval without its coverage.
- Reading the last point of a trend as the direction of the future. It is the place with the fewest neighbours.

## Check yourself

1. In a day of 25 hours, how many rows does `time_bucket('1 day', instant)` without a time zone give to each bucket?
   (24: its days are those of UTC. The local day needs the time zone in the third argument.)
2. The series is 2, 4, 6, 2, 4, 6, and the period is 3. What are the trend, the season and the remainder? (4; −2, 0, 2;
   0.)
3. With $\alpha = 1$, $\beta = 0$, $\gamma = 0$ and a season of zeros, which forecast does Holt-Winters become, and how
   does its interval grow? (The naive one with a drift, the slope; the variance is $h\sigma^2$.)
4. Which two weights make the ARIMA of this note the seasonal naive forecast? ($\varphi = \Phi = 0$.)
5. A model has an MAE of 90 MW, the seasonal naive has 100, and the model wins at 22 of 45 origins. Would you change?
   (It loses more often than it wins, and wins by more when it does. Look at which days those are.)
6. Run `./run self-study/machine-learning/time-series run load`, and then `run query moving_averages --limit 30`. At
   which rows is `day_readings` below 24, and why?

## References

- HYNDMAN, R. J.; ATHANASOPOULOS, G. Forecasting: Principles and Practice. 3. ed. OTexts, 2021. Chapter 3 on
  decomposition, 5 on the simple forecasts and the measures, 8 on exponential smoothing and 9 on ARIMA.
- HYNDMAN, R. J.; KOEHLER, A. B.; ORD, J. K.; SNYDER, R. D. Forecasting with Exponential Smoothing: The State Space
  Approach. Springer, 2008. The form with the error, and where the intervals come from.
- BOX, G. E. P.; JENKINS, G. M.; REINSEL, G. C. Time Series Analysis. Wiley, 2008. ARIMA and its seasonal form.
- HOLT, C. C. Forecasting seasonals and trends by exponentially weighted moving averages. International Journal of
  Forecasting, 20(1), 2004. The slope and the season.
- WINTERS, P. R. Forecasting sales by exponentially weighted moving averages. Management Science, 6(3), 1960.
- CLEVELAND, W. S. Robust locally weighted regression and smoothing scatterplots. Journal of the American Statistical
  Association, 74(368), 1979. Loess and its robust form.
- TAYLOR, J. W. Short-term electricity demand forecasting using double seasonal exponential smoothing. Journal of the
  Operational Research Society, 54(8), 2003. Smoothing with a day and a week at once, which the work does not do.
- TASHMAN, L. J. Out-of-sample tests of forecasting accuracy: an analysis and review. International Journal of
  Forecasting, 16(4), 2000. The rolling origin.
- HYNDMAN, R. J.; KOEHLER, A. B. Another look at measures of forecast accuracy. International Journal of Forecasting,
  22(4), 2006. The MASE.

The ISBNs, the DOIs, the manuals of TimescaleDB, PostgreSQL, pandas and statsmodels, and where each one was checked, are
in the [self-study references](../../docs/references/self-study.md).
