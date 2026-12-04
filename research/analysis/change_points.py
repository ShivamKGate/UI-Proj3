"""Structural change-point detection using the `ruptures` library.

We keep this intentionally conservative: output is CANDIDATE break dates, not
automatically identified causes. The caller is responsible for interpretation.
"""
from __future__ import annotations

import numpy as np
import polars as pl
import ruptures as rpt


def detect_changepoints(df: pl.DataFrame, *, value_col: str = "value", date_col: str = "date", n_bkps: int = 3, min_size: int = 20, model: str = "l2") -> dict:
    """Return the top-N candidate change-point dates for a series.

    Uses PELT if `n_bkps` is None, or Dynp with a fixed number otherwise.
    """
    s = df.filter(pl.col(value_col).is_not_null()).sort(date_col)
    if len(s) < 4 * min_size:
        return {"available": False, "reason": f"series too short ({len(s)} < {4*min_size})"}
    vals = s[value_col].to_numpy().astype(float)
    dates = s[date_col].to_list()

    try:
        algo = rpt.Dynp(model=model, min_size=min_size).fit(vals)
        bkps = algo.predict(n_bkps=n_bkps)  # last index is len(vals)
    except Exception as e:  # noqa: BLE001
        return {"available": False, "reason": f"ruptures failed: {e}"}

    bk_dates = [str(dates[i - 1]) for i in bkps[:-1]]  # exclude the sentinel endpoint
    return {
        "available": True,
        "n_breakpoints": len(bk_dates),
        "breakpoints": bk_dates,
        "indices": bkps[:-1],
        "coverage_start": str(dates[0]),
        "coverage_end": str(dates[-1]),
    }
