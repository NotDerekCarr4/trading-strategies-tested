"""Run the three examples on synthetic data and print the results."""

from __future__ import annotations

import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from backtest_tools.deflated_sharpe import deflated_sharpe_ratio, expected_max_sharpe
from backtest_tools.lookahead import lookahead_violations, off_schedule_changes
from backtest_tools.toy_backtest import (
    peeking_signal,
    run,
    summarize,
    synthetic_prices,
    trend_signal,
)


def example_costs() -> None:
    print("1) Costs and execution timing (synthetic prices, seed 7)")
    close = synthetic_prices()
    sig = trend_signal(close)
    rows = {
        "buy and hold": summarize(close.pct_change().fillna(0.0)),
        "trend, next day, no costs": summarize(run(close, sig, 0.0)["gross"]),
        "trend, next day, 5 bps/side": summarize(run(close, sig, 5.0)["net"]),
        "trend, same-day fill (lookahead)": summarize(run(close, sig, 5.0, execution_lag=0)["net"]),
        "peeking signal, next day": summarize(run(close, peeking_signal(close), 5.0)["net"]),
    }
    print(f"   {'case':34s} {'CAGR':>8s} {'Sharpe':>7s} {'max DD':>8s}")
    for name, m in rows.items():
        print(f"   {name:34s} {m['cagr']:8.2%} {m['sharpe']:7.2f} {m['max_dd']:8.2%}")


def example_lookahead() -> None:
    print("\n2) Lookahead and schedule checks (synthetic prices)")
    close = synthetic_prices(n_days=300)
    data = close.to_frame()
    spots = range(60, 300, 7)

    def good(df: pd.DataFrame) -> pd.Series:
        return trend_signal(df["close"])

    def centered(df: pd.DataFrame) -> pd.Series:
        # A centered rolling mean uses rows after the current one.
        return df["close"].rolling(11, center=True, min_periods=1).mean()

    def peek(df: pd.DataFrame) -> pd.Series:
        return peeking_signal(df["close"])

    for name, fn in [("trailing 50-day trend signal", good),
                     ("centered 11-day average", centered),
                     ("signal shifted to use tomorrow", peek)]:
        bad = lookahead_violations(fn, data, spots)
        status = "PASS" if not bad else f"FAIL ({len(bad)} of {len(list(spots))} checked rows)"
        print(f"   {name:34s} {status}")

    # A weekly rule that may only change at the week's last trading day.
    week = pd.Series(close.index.to_period("W"), index=close.index)
    last_of_week = week.ne(week.shift(-1))
    weekly = trend_signal(close).where(last_of_week).ffill()
    bad_weekly = off_schedule_changes(weekly, last_of_week)
    bad_daily = off_schedule_changes(trend_signal(close).fillna(0.0), last_of_week)
    print(f"   {'weekly rule held between week ends':34s} "
          + ("PASS" if not bad_weekly else f"FAIL ({len(bad_weekly)})"))
    print(f"   {'daily signal checked against weekly schedule':34s} "
          + ("PASS" if not bad_daily else f"FAIL ({len(bad_daily)} off-schedule changes, as expected)"))


def example_deflated_sharpe() -> None:
    print("\n3) Deflated Sharpe ratio (made-up inputs, daily Sharpe units)")
    n_obs = 1000
    daily_sr = 1.0 / np.sqrt(252)  # an annualized Sharpe of 1.0
    print(f"   observed annualized Sharpe 1.00 over {n_obs} days")
    print(f"   {'trials':>8s} {'trial SR std (ann.)':>20s} {'hurdle SR (ann.)':>17s} {'DSR':>6s}")
    for n_trials, sd_ann in [(1, 0.5), (10, 0.5), (100, 0.5), (100, 1.0)]:
        var = (sd_ann / np.sqrt(252)) ** 2
        hurdle = expected_max_sharpe(n_trials, var) * np.sqrt(252)
        dsr = deflated_sharpe_ratio(daily_sr, n_obs, n_trials, var)
        print(f"   {n_trials:8d} {sd_ann:20.2f} {hurdle:17.2f} {dsr:6.3f}")


if __name__ == "__main__":
    example_costs()
    example_lookahead()
    example_deflated_sharpe()
