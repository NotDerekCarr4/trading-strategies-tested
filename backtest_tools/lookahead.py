"""Checks that catch lookahead and off-schedule rule changes.

Both checks are meant to run on synthetic or historical data BEFORE any
performance numbers are looked at.
"""

from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
import pandas as pd

SignalFn = Callable[[pd.DataFrame], pd.Series]


def lookahead_violations(
    signal_fn: SignalFn,
    data: pd.DataFrame,
    check_positions: Sequence[int] | None = None,
    atol: float = 1e-12,
) -> list:
    """Return the index labels where a signal uses information from later rows.

    The signal is computed once on the full data. Then, for each checked row t,
    it is recomputed on the data up to and including row t only. If the value at
    t changes when later rows are removed, the signal at t depended on the future.

    ``signal_fn`` takes a DataFrame and returns a Series with the same index.
    NaN is treated as equal to NaN.
    """
    full = signal_fn(data)
    if not full.index.equals(data.index):
        raise ValueError("signal_fn must return a Series indexed like its input")
    n = len(data)
    if check_positions is None:
        check_positions = range(n)
    bad = []
    for t in check_positions:
        if not 0 <= t < n:
            raise IndexError(f"position {t} is outside the data")
        partial = signal_fn(data.iloc[: t + 1])
        a = full.iloc[t]
        b = partial.iloc[-1]
        if pd.isna(a) and pd.isna(b):
            continue
        if pd.isna(a) != pd.isna(b):
            bad.append(data.index[t])
            continue
        if isinstance(a, (bool, np.bool_)) or isinstance(b, (bool, np.bool_)):
            if bool(a) != bool(b):
                bad.append(data.index[t])
            continue
        if not np.isclose(float(a), float(b), atol=atol, rtol=0):
            bad.append(data.index[t])
    return bad


def off_schedule_changes(signal: pd.Series, allowed_change: pd.Series) -> list:
    """Return labels where ``signal`` changes on a row where a change is not allowed.

    Example: a rule that may only switch at the last trading day of each week.
    ``allowed_change`` is True on rows where the signal is allowed to change
    (for example, the week's last trading day). The first row is never counted.
    """
    if not signal.index.equals(allowed_change.index):
        raise ValueError("signal and allowed_change must share an index")
    prev = signal.shift(1)
    # NaN compared with NaN is "unchanged"; a move into or out of NaN is a change.
    both_nan = signal.isna() & prev.isna()
    changed = ~(signal.eq(prev) | both_nan)
    changed.iloc[0] = False
    bad = changed & ~allowed_change.astype(bool)
    return list(signal.index[bad])
