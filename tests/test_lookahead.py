import pandas as pd

from backtest_tools.lookahead import lookahead_violations, off_schedule_changes
from backtest_tools.toy_backtest import synthetic_prices, trend_signal


def _data():
    return synthetic_prices(n_days=200).to_frame()


def test_trailing_signal_passes():
    data = _data()
    assert lookahead_violations(lambda df: trend_signal(df["close"]), data, range(55, 200, 5)) == []


def test_centered_average_is_caught():
    data = _data()
    fn = lambda df: df["close"].rolling(11, center=True, min_periods=1).mean()
    bad = lookahead_violations(fn, data, range(10, 190, 5))
    assert len(bad) > 0


def test_future_shift_is_caught():
    data = _data()
    fn = lambda df: df["close"].shift(-1)
    bad = lookahead_violations(fn, data, range(0, 199, 5))
    assert len(bad) == len(range(0, 199, 5))


def test_full_sample_normalization_is_caught():
    data = _data()
    fn = lambda df: df["close"] / df["close"].max()
    assert len(lookahead_violations(fn, data)) > 0


def test_weekly_rule_only_changes_at_week_end():
    close = synthetic_prices(n_days=260)
    week = pd.Series(close.index.to_period("W"), index=close.index)
    last_of_week = week.ne(week.shift(-1))
    weekly = trend_signal(close).where(last_of_week).ffill()
    assert off_schedule_changes(weekly, last_of_week) == []


def test_midweek_change_is_caught():
    idx = pd.bdate_range("2020-01-06", periods=10)  # starts on a Monday
    sig = pd.Series([0, 0, 1, 1, 1, 1, 1, 0, 0, 0], index=idx, dtype=float)
    week = pd.Series(idx.to_period("W"), index=idx)
    last_of_week = week.ne(week.shift(-1))
    bad = off_schedule_changes(sig, last_of_week)
    assert bad == [idx[2], idx[7]]  # Wednesday and the next Wednesday


def test_nan_runs_are_not_changes():
    idx = pd.bdate_range("2020-01-06", periods=5)
    sig = pd.Series([float("nan")] * 3 + [1.0, 1.0], index=idx)
    allowed = pd.Series([False] * 5, index=idx)
    assert off_schedule_changes(sig, allowed) == [idx[3]]
