import pandas as pd
import pytest

from backtest_tools.toy_backtest import run, summarize, synthetic_prices, trend_signal


def test_synthetic_prices_are_reproducible():
    pd.testing.assert_series_equal(synthetic_prices(seed=3), synthetic_prices(seed=3))
    assert not synthetic_prices(seed=3).equals(synthetic_prices(seed=4))


def test_position_is_yesterdays_signal():
    close = synthetic_prices(n_days=200)
    sig = trend_signal(close)
    out = run(close, sig)
    assert out["position"].iloc[0] == 0
    expected = sig.fillna(0.0).shift(1).fillna(0.0)
    pd.testing.assert_series_equal(out["position"], expected, check_names=False)


def test_costs_never_help():
    close = synthetic_prices(n_days=500)
    sig = trend_signal(close)
    free = run(close, sig, cost_bps=0.0)
    paid = run(close, sig, cost_bps=5.0)
    assert (paid["net"] <= free["gross"] + 1e-15).all()
    assert paid["cost"].sum() > 0


def test_cost_is_charged_per_side():
    idx = pd.bdate_range("2020-01-01", periods=4)
    close = pd.Series([100.0, 100.0, 100.0, 100.0], index=idx)
    sig = pd.Series([1.0, 1.0, 0.0, 0.0], index=idx)
    out = run(close, sig, cost_bps=10.0)
    # Enter on day 2 (after signal on day 1), exit on day 4 (after signal on day 3).
    assert out["cost"].tolist() == pytest.approx([0.0, 0.001, 0.0, 0.001])


def test_buy_and_hold_summary_matches_prices():
    close = synthetic_prices(n_days=253)
    ret = close.pct_change().fillna(0.0)
    m = summarize(ret)
    total = close.iloc[-1] / close.iloc[0] * (1 + ret.iloc[0])
    assert (1 + m["cagr"]) ** (len(ret) / 252) == pytest.approx(total, rel=1e-9)
