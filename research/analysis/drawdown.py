"""Asset-price analysis: cumulative growth, peak/trough detection, drawdown, volatility.

Operates on long-format (series_id, date, value) frames — the FRED output layout.
"""
from __future__ import annotations

import polars as pl


def drawdown_metrics(df: pl.DataFrame, series_id: str, *, price_col: str = "value", date_col: str = "date") -> dict:
    """Compute peak, trough, max drawdown, and durations for one series.

    Peak = highest observed value up to each date (running max). Drawdown is the
    percentage decline from that running peak. Max drawdown is the deepest point.
    """
    s = (
        df.filter(pl.col("series_id") == series_id)
        .filter(pl.col(price_col).is_not_null())
        .sort(date_col)
    )
    if s.is_empty():
        return {"series_id": series_id, "available": False}

    s = s.with_columns(
        pl.col(price_col).cum_max().alias("running_peak"),
    ).with_columns(
        ((pl.col(price_col) / pl.col("running_peak")) - 1).alias("drawdown")
    )

    mdd_row = s.sort("drawdown").head(1)
    mdd = float(mdd_row["drawdown"][0]) if len(mdd_row) else 0.0
    trough_date = mdd_row[date_col][0] if len(mdd_row) else None

    # Peak that led to this trough: last running peak reached on/before the trough.
    peak_at_trough = float(mdd_row["running_peak"][0]) if len(mdd_row) else None
    pre_trough = s.filter(pl.col(date_col) <= trough_date) if trough_date else s
    peak_row = pre_trough.filter(pl.col(price_col) == peak_at_trough).head(1)
    peak_date = peak_row[date_col][0] if len(peak_row) else None

    # Recovery: first date after the trough at which the series reclaims the peak value.
    post_trough = s.filter(pl.col(date_col) > trough_date) if trough_date else pl.DataFrame()
    recovery_date = None
    if not post_trough.is_empty() and peak_at_trough is not None:
        rec = post_trough.filter(pl.col(price_col) >= peak_at_trough).head(1)
        if not rec.is_empty():
            recovery_date = rec[date_col][0]

    n = len(s)
    first_date = s[date_col][0]
    last_date = s[date_col][n - 1]
    first_value = float(s[price_col][0])
    last_value = float(s[price_col][n - 1])
    cum_growth = (last_value / first_value) - 1 if first_value != 0 else None

    return {
        "series_id": series_id,
        "available": True,
        "coverage_start": str(first_date),
        "coverage_end": str(last_date),
        "observations": n,
        "first_value": first_value,
        "last_value": last_value,
        "cumulative_growth": cum_growth,
        "peak_date": str(peak_date) if peak_date else None,
        "peak_value": peak_at_trough,
        "trough_date": str(trough_date) if trough_date else None,
        "trough_value": float(mdd_row[price_col][0]) if len(mdd_row) else None,
        "max_drawdown": mdd,
        "recovery_date": str(recovery_date) if recovery_date else None,
        "expansion_days": (trough_date - peak_date).days if peak_date and trough_date and hasattr(peak_date, "year") and hasattr(trough_date, "year") else None,
        "recovery_days": (recovery_date - trough_date).days if recovery_date and trough_date and hasattr(recovery_date, "year") and hasattr(trough_date, "year") else None,
    }


def normalize_to_base(df: pl.DataFrame, series_id: str, base_date: str, *, price_col: str = "value", date_col: str = "date") -> pl.DataFrame:
    """Return a long frame with an extra `normalized` column indexed to 100 at base_date.

    If the exact base_date isn't present (common for daily/weekly series), we use the
    first observation on or after that date.
    """
    s = (
        df.filter(pl.col("series_id") == series_id)
        .filter(pl.col(price_col).is_not_null())
        .sort(date_col)
    )
    if s.is_empty():
        return s
    # first date >= base_date
    anchor = s.filter(pl.col(date_col) >= pl.lit(base_date).str.to_date()).head(1)
    if anchor.is_empty():
        return s.with_columns(pl.lit(None, dtype=pl.Float64).alias("normalized"))
    base_value = float(anchor[price_col][0])
    base_actual = anchor[date_col][0]
    return s.with_columns(
        (pl.col(price_col) / base_value * 100).alias("normalized"),
        pl.lit(str(base_actual)).alias("normalization_base_date"),
    )


def rolling_volatility(df: pl.DataFrame, series_id: str, window: int = 30, *, price_col: str = "value", date_col: str = "date") -> pl.DataFrame:
    """Annualised rolling standard deviation of log returns."""
    import math

    s = (
        df.filter(pl.col("series_id") == series_id)
        .filter(pl.col(price_col).is_not_null())
        .sort(date_col)
    )
    if len(s) < window + 1:
        return pl.DataFrame({date_col: [], "rolling_vol": []})

    s = s.with_columns(
        (pl.col(price_col).log() - pl.col(price_col).shift(1).log()).alias("log_return")
    )
    s = s.with_columns(
        (pl.col("log_return").rolling_std(window) * math.sqrt(252)).alias("rolling_vol")
    )
    return s.select([date_col, "rolling_vol"]).filter(pl.col("rolling_vol").is_not_null())
