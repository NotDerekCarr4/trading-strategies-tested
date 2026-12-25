"""Deflated Sharpe ratio (Bailey and Lopez de Prado, 2014).

Reference: David H. Bailey and Marcos Lopez de Prado, "The Deflated Sharpe Ratio:
Correcting for Selection Bias, Backtest Overfitting and Non-Normality",
Journal of Portfolio Management, 2014.
https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf

All Sharpe ratios here are per period (not annualized), and the variance of the
trial Sharpe ratios must be measured in the same units.
"""

from __future__ import annotations

import math
from statistics import NormalDist

EULER_MASCHERONI = 0.5772156649015329
_N = NormalDist()


def probabilistic_sharpe_ratio(
    sharpe: float,
    benchmark_sharpe: float,
    n_obs: int,
    skew: float = 0.0,
    kurtosis: float = 3.0,
) -> float:
    """Probability that the true Sharpe ratio is above ``benchmark_sharpe``.

    ``kurtosis`` is the ordinary (non-excess) kurtosis, so 3.0 for normal returns.
    """
    if n_obs < 2:
        raise ValueError("n_obs must be at least 2")
    variance_term = 1.0 - skew * sharpe + (kurtosis - 1.0) / 4.0 * sharpe * sharpe
    if variance_term <= 0:
        raise ValueError("skew/kurtosis combination gives a non-positive variance term")
    z = (sharpe - benchmark_sharpe) * math.sqrt(n_obs - 1) / math.sqrt(variance_term)
    return _N.cdf(z)


def expected_max_sharpe(n_trials: int, trial_sharpe_variance: float) -> float:
    """Expected best Sharpe ratio among ``n_trials`` independent trials with no skill."""
    if n_trials < 1:
        raise ValueError("n_trials must be at least 1")
    if trial_sharpe_variance < 0:
        raise ValueError("trial_sharpe_variance cannot be negative")
    if n_trials == 1 or trial_sharpe_variance == 0:
        return 0.0
    a = _N.inv_cdf(1.0 - 1.0 / n_trials)
    b = _N.inv_cdf(1.0 - 1.0 / (n_trials * math.e))
    return math.sqrt(trial_sharpe_variance) * (
        (1.0 - EULER_MASCHERONI) * a + EULER_MASCHERONI * b
    )


def deflated_sharpe_ratio(
    sharpe: float,
    n_obs: int,
    n_trials: int,
    trial_sharpe_variance: float,
    skew: float = 0.0,
    kurtosis: float = 3.0,
) -> float:
    """Probabilistic Sharpe ratio against the expected maximum of ``n_trials`` trials."""
    sr0 = expected_max_sharpe(n_trials, trial_sharpe_variance)
    return probabilistic_sharpe_ratio(sharpe, sr0, n_obs, skew, kurtosis)
