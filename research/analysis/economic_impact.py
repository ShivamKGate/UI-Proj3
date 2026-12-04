"""Economic-impact calculations on World Bank annual data.

For each (country, indicator) we compute:
  - pre- and post-crisis values
  - percentage-point change (for rate indicators)
  - percentage change (for level indicators)
  - 3-year trailing average smoothing where noisy
"""
from __future__ import annotations

import polars as pl


# indicators whose natural change is a percentage POINT difference (already percentages)
POINT_INDICATORS = {"NY.GDP.MKTP.KD.ZG", "SL.UEM.TOTL.ZS", "FP.CPI.TOTL.ZG",
                    "FS.AST.PRVT.GD.ZS", "FB.AST.NPER.ZS"}
# indicators whose natural change is a percentage change of a level
LEVEL_INDICATORS = {"NY.GDP.MKTP.CD", "BX.KLT.DINV.CD.WD", "NE.EXP.GNFS.CD",
                    "NE.IMP.GNFS.CD", "CM.MKT.LCAP.CD"}


def value_at(wb: pl.DataFrame, country_iso3: str, indicator: str, year: int) -> float | None:
    sub = wb.filter(
        (pl.col("country_iso3") == country_iso3)
        & (pl.col("indicator") == indicator)
        & (pl.col("year") == year)
    )
    if sub.is_empty() or sub["value"][0] is None:
        return None
    return float(sub["value"][0])


def compare_periods(wb: pl.DataFrame, country_iso3: str, indicator: str, pre_year: int, post_year: int) -> dict:
    pre = value_at(wb, country_iso3, indicator, pre_year)
    post = value_at(wb, country_iso3, indicator, post_year)
    change = None
    change_mode = "unknown"
    if pre is not None and post is not None:
        if indicator in POINT_INDICATORS:
            change = post - pre
            change_mode = "percentage_points"
        elif indicator in LEVEL_INDICATORS and pre != 0:
            change = (post / pre - 1) * 100
            change_mode = "percent"
        else:
            change = post - pre
            change_mode = "raw_difference"
    return {
        "country": country_iso3,
        "indicator": indicator,
        "pre_year": pre_year,
        "post_year": post_year,
        "pre_value": pre,
        "post_value": post,
        "change": change,
        "change_mode": change_mode,
    }
