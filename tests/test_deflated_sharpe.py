import math

import pytest

from backtest_tools.deflated_sharpe import (
    deflated_sharpe_ratio,
    expected_max_sharpe,
    probabilistic_sharpe_ratio,
)


def test_psr_is_one_half_when_sharpe_equals_benchmark():
    assert probabilistic_sharpe_ratio(0.05, 0.05, 500) == pytest.approx(0.5)


def test_psr_matches_normal_formula_for_normal_returns():
    # With skew 0 and kurtosis 3 the denominator is sqrt(1 + SR^2 / 2).
    sr, n = 0.10, 253
    z = sr * math.sqrt(n - 1) / math.sqrt(1 + sr * sr / 2)
    expected = 0.5 * (1 + math.erf(z / math.sqrt(2)))
    assert probabilistic_sharpe_ratio(sr, 0.0, n) == pytest.approx(expected)


def test_psr_rises_with_sample_length():
    short = probabilistic_sharpe_ratio(0.08, 0.0, 100)
    long = probabilistic_sharpe_ratio(0.08, 0.0, 2000)
    assert long > short > 0.5


def test_expected_max_is_zero_for_one_trial():
    assert expected_max_sharpe(1, 0.01) == 0.0


def test_expected_max_grows_with_trials_and_variance():
    assert expected_max_sharpe(100, 0.01) > expected_max_sharpe(10, 0.01) > 0
    assert expected_max_sharpe(10, 0.04) > expected_max_sharpe(10, 0.01)


def test_expected_max_two_trials_closed_form():
    from statistics import NormalDist

    g = 0.5772156649015329
    nd = NormalDist()
    want = math.sqrt(0.02) * ((1 - g) * nd.inv_cdf(1 - 1 / 2) + g * nd.inv_cdf(1 - 1 / (2 * math.e)))
    assert expected_max_sharpe(2, 0.02) == pytest.approx(want)


def test_dsr_falls_as_more_trials_are_counted():
    sr = 1.0 / math.sqrt(252)
    var = (0.5 / math.sqrt(252)) ** 2
    vals = [deflated_sharpe_ratio(sr, 1000, n, var) for n in (1, 10, 100)]
    assert vals[0] > vals[1] > vals[2]


def test_dsr_equals_psr_against_zero_for_one_trial():
    sr = 0.06
    assert deflated_sharpe_ratio(sr, 750, 1, 0.01) == pytest.approx(
        probabilistic_sharpe_ratio(sr, 0.0, 750)
    )


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        probabilistic_sharpe_ratio(0.1, 0.0, 1)
    with pytest.raises(ValueError):
        expected_max_sharpe(0, 0.01)
