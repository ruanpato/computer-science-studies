"""Hourly series in TimescaleDB: window queries compared with pandas, decomposition, smoothing and forecasts.

- decomposition: the classical decomposition, loess, STL and STL for several cycles;
- smoothing: Holt-Winters from its recursions, its search and the growth of its error;
- models: the naive forecasts, Holt-Winters, an ARIMA and a regression on lags, behind one interface;
- backtest: the rolling origin, the measures of error and the coverage of the intervals;
- database: the hypertable, the load that can be repeated and the queries of sql/;
- windows: each query beside the same calculation in pandas;
- synthetic, ons, sources: the invented series, the public one, and their names;
- analysis: the decompositions by hours and by days that the interface shows;
- cli, plots, demo: the commands, the charts and the scripted session;
- neighbours: the works of this repository that this one imports.
"""
