"""The models and the rolling origin: what each one says, what it does not know, and how wide its intervals are."""

import unittest

import numpy as np

from timeseries import synthetic
from timeseries.backtest import Plan, backtest
from timeseries.forecast import Forecast
from timeseries.models import (
    DAY,
    WEEK,
    LagRegression,
    Naive,
    SeasonalArima,
    SeasonalNaive,
    all_models,
)

# isort: split
from regression import LinearModel

VILLAGE = synthetic.truth(synthetic.VILLAGES[0]).load


class ByHand(unittest.TestCase):
    def test_the_two_naive_forecasts(self):
        history = np.array([1.0, 2.0, 3.0, 5.0, 4.0, 6.0])
        naive, seasonal = Naive(), SeasonalNaive(period=3)
        self.assertEqual(naive.forecast(naive.fit(history), history, 2).mean.tolist(), [6.0, 6.0])
        self.assertAlmostEqual(naive.fit(history), np.sqrt((1 + 1 + 4 + 1 + 4) / 5))
        said = seasonal.forecast(seasonal.fit(history), history, 4)
        self.assertEqual(said.mean.tolist(), [5.0, 4.0, 6.0, 5.0])
        # The differences one cycle apart are 4, 2 and 3; a second cycle ahead adds a second one of them.
        np.testing.assert_allclose(said.deviation, np.sqrt(29 / 3) * np.sqrt([1, 1, 1, 2]))

    def test_the_regression_goes_on_with_its_own_forecasts(self):
        model = LagRegression(lags=(1, 2))
        line = LinearModel(np.array([0.5, 0.25]), 1.0)
        said = model.forecast((line, 2.0), np.array([8.0, 4.0]), 3)
        self.assertEqual(said.mean.tolist(), [5.0, 4.5, 4.5])
        # An error of 1 leaves 0.5 in the next value, and 0.5 * 0.5 + 0.25 in the one after.
        np.testing.assert_allclose(said.deviation, 2.0 * np.sqrt([1.0, 1.25, 1.5]))

    def test_the_regression_finds_the_weights_that_made_a_series(self):
        rng = np.random.default_rng(6)
        values = [10.0, 10.0]
        for shock in rng.normal(0.0, 1.0, 20_000).tolist():
            values.append(2.0 + 0.6 * values[-1] + 0.2 * values[-2] + shock)
        line, sigma = LagRegression(lags=(1, 2)).fit(np.array(values))
        np.testing.assert_allclose(line.coef_, [0.6, 0.2], atol=0.03)
        self.assertAlmostEqual(sigma, 1.0, places=1)

    def test_an_interval_of_95_percent_is_196_hundredths_of_the_deviation_to_each_side(self):
        low, high = Forecast(np.array([10.0]), np.array([2.0])).interval(0.95)
        self.assertAlmostEqual(low[0], 10 - 1.959964 * 2, places=5)
        self.assertAlmostEqual(high[0], 10 + 1.959964 * 2, places=5)


class NoLookAtTheFuture(unittest.TestCase):
    def test_changing_everything_from_the_origin_on_changes_no_forecast(self):
        plan = Plan(origins=4, refit=2)
        origins = plan.positions(len(VILLAGE))
        before = backtest(VILLAGE, all_models(), plan)
        for turn in (0, 2, 3):
            changed = VILLAGE.copy()
            changed[origins[turn] :] = np.random.default_rng(turn).normal(
                1e6, 1e5, len(VILLAGE) - origins[turn]
            )
            for honest, blind in zip(before, backtest(changed, all_models(), plan), strict=True):
                with self.subTest(model=honest.name, origin=turn):
                    np.testing.assert_array_equal(honest.mean[: turn + 1], blind.mean[: turn + 1])
                    np.testing.assert_array_equal(honest.deviation[: turn + 1], blind.deviation[: turn + 1])

    def test_a_model_that_spoils_its_history_does_not_touch_the_series(self):
        class Vandal(Naive):
            def forecast(self, learnt, history, horizon):
                history[:] = 0.0
                return super().forecast(learnt, history, horizon)

        kept = VILLAGE.copy()
        backtest(VILLAGE, [Vandal()], Plan(origins=2))
        np.testing.assert_array_equal(VILLAGE, kept)


class RollingOrigin(unittest.TestCase):
    def test_the_origins_are_a_step_apart_and_the_last_one_has_its_whole_horizon(self):
        plan = Plan(window=200, horizon=10, step=50, origins=3, refit=1)
        self.assertEqual(plan.positions(1000), [890, 940, 990])
        with self.assertRaisesRegex(ValueError, "needs 310 values, and the series has 309"):
            plan.positions(309)
        with self.assertRaisesRegex(ValueError, "1 or more"):
            Plan(step=0).positions(5000)

    def test_the_measures_of_a_forecast_by_hand(self):
        steps = np.arange(400.0)
        series = np.where(steps % WEEK == 0, 10.0, 0.0) + steps
        result = backtest(
            series, [SeasonalNaive()], Plan(window=350, horizon=2, step=10, origins=2, refit=1)
        )[0]
        # One week later everything is 168 more: the forecast is 168 short, and so it was inside the history.
        self.assertEqual((result.mae, result.rmse, result.mase), (168.0, 168.0, 1.0))
        self.assertEqual(result.coverage(0.80), 1.0)
        self.assertEqual(result.coverage(0.60), 0.0)
        self.assertEqual(result.by_step().tolist(), [168.0, 168.0])
        self.assertEqual(result.wins_over(result), 0)

    def test_twice_the_same_plan_gives_the_same_numbers(self):
        plan = Plan(origins=3)
        for first, again in zip(
            backtest(VILLAGE, all_models(), plan), backtest(VILLAGE, all_models(), plan), strict=True
        ):
            np.testing.assert_array_equal(first.mean, again.mean)


class Intervals(unittest.TestCase):
    def test_the_intervals_hold_what_they_promise_when_the_model_is_the_right_one(self):
        # A series that follows the regression exactly, so that only the sampling separates 80% from what is seen.
        rng = np.random.default_rng(21)
        values = rng.normal(0.0, 1.0, DAY).tolist()
        for shock in rng.normal(0.0, 1.0, 30_000).tolist():
            values.append(0.5 * values[-1] + 0.4 * values[-DAY] + shock)
        plan = Plan(window=2000, horizon=12, step=50, origins=500, refit=50)
        result = backtest(np.array(values), [LagRegression(lags=(1, DAY))], plan)[0]
        self.assertAlmostEqual(result.coverage(0.80), 0.80, delta=0.03)
        self.assertAlmostEqual(result.coverage(0.95), 0.95, delta=0.02)


class Arima(unittest.TestCase):
    def test_past_one_week_the_model_says_that_it_cannot(self):
        with self.assertRaisesRegex(ValueError, "up to 168 steps ahead, not 169"):
            SeasonalArima().forecast(np.zeros(6), VILLAGE[:1000], WEEK + 1)

    def test_with_two_weights_the_model_is_a_line_on_seven_lags(self):
        rng = np.random.default_rng(1)
        history = np.tile(rng.normal(0.0, 5.0, WEEK), 8) + rng.normal(0.0, 1.0, 8 * WEEK)
        hour, day = 0.7, 0.3
        said = SeasonalArima((1, 0, 0), (1, 0, 0)).forecast(np.array([hour, day, 1.0]), history, 1)
        lags = LagRegression(lags=(1, 24, 25, 168, 169, 192, 193))
        line = LinearModel(np.array([hour, day, -hour * day, 1.0, -hour, -day, hour * day]), 0.0)
        self.assertAlmostEqual(said.mean[0], lags.forecast((line, 1.0), history, 1).mean[0], places=9)

    def test_a_series_that_repeats_its_week_with_a_daily_echo_is_forecast_by_the_week_before(self):
        week = np.random.default_rng(3).normal(100.0, 10.0, WEEK)
        history = np.tile(week, 8) + np.random.default_rng(4).normal(0.0, 0.01, 8 * WEEK)
        model = SeasonalArima()
        said = model.forecast(model.fit(history), history, DAY)
        np.testing.assert_allclose(said.mean, week[:DAY], atol=0.1)


if __name__ == "__main__":
    unittest.main()
