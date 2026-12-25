"""A tiny cost-aware backtest on SYNTHETIC prices.

The prices are generated from a seeded random walk. They are not market data,
and nothing here says anything about a real strategy. The point is to show how
costs, execution timing and lookahead change a result.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def synthetic_prices(n_days: int = 2520, seed: int = 7, annual_drift: float = 0.06,
                     annual_vol: float = 0.18, start: float = 100.0) -> pd.Series:
    """Daily closes from a geometric random walk on business days."""
    rng = np.random.default_rng(seed)
    dt = 1.0 / 252.0
    shocks = rng.normal((annual_drift - 0.5 * annual_vol**2) * dt,
                        annual_vol * np.sqrt(dt), n_days)
    idx = pd.bdate_range("2016-01-04", periods=n_days)
    return pd.Series(start * np.exp(np.cumsum(shocks)), index=idx, name="close")


def trend_signal(close: pd.Series, window: int = 50) -> pd.Series:
    """1 when the close is above its ``window``-day average, else 0.

    Uses only data up to and including each day.
    """
    avg = close.rolling(window, min_periods=window).mean()
    sig = (close > avg).astype(float)
    sig[avg.isna()] = np.nan
    return sig


def peeking_signal(close: pd.Series, window: int = 50) -> pd.Series:
    """A deliberately broken signal: it uses TOMORROW's close. For demonstration only."""
    return trend_signal(close, window).shift(-1)


def run(close: pd.Series, signal: pd.Series, cost_bps: float = 5.0,
        execution_lag: int = 1) -> pd.DataFrame:
    """Apply a 0/1 signal with a lag and a cost per unit of turnover.

    ``execution_lag=1`` means a signal known at the close of day t earns the
    return from day t to day t+1 at the earliest through the position held on
    day t+1. ``execution_lag=0`` applies the signal to the same day's return,
    which is only legitimate if the signal was known before that return happened.
    ``cost_bps`` is charged per side on the change in position.
    """
    ret = close.pct_change().fillna(0.0)
    pos = signal.fillna(0.0).shift(execution_lag).fillna(0.0)
    turnover = pos.diff().abs().fillna(pos.abs())
    cost = turnover * cost_bps / 1e4
    gross = pos * ret
    net = gross - cost
    return pd.DataFrame({"position": pos, "gross": gross, "net": net, "cost": cost})


def summarize(returns: pd.Series) -> dict:
    """CAGR, annualized Sharpe (rf = 0) and max drawdown of a daily return series."""
    equity = (1.0 + returns).cumprod()
    years = len(returns) / 252.0
    cagr = equity.iloc[-1] ** (1.0 / years) - 1.0 if equity.iloc[-1] > 0 else -1.0
    sd = returns.std(ddof=1)
    sharpe = float(returns.mean() / sd * np.sqrt(252)) if sd > 0 else float("nan")
    max_dd = float((equity / equity.cummax() - 1.0).min())
    return {"cagr": float(cagr), "sharpe": sharpe, "max_dd": max_dd}
