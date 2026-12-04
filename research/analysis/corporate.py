"""Corporate financial analysis from SEC XBRL facts.

Reduces the raw (ticker, concept, unit, start, end, value, form, ...) frame into
annual time series per company for the key metrics listed in the project brief.
"""
from __future__ import annotations

import polars as pl


# Canonical concepts to canonical metric names, in priority order per metric.
# The first matching concept wins when multiple are available.
METRIC_PRIORITY: dict[str, list[str]] = {
    "revenue": [
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "SalesRevenueNet",
    ],
    "cost_of_revenue": ["CostOfRevenue"],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss"],
    "total_assets": ["Assets"],
    "total_liabilities": ["Liabilities"],
    "stockholders_equity": ["StockholdersEquity"],
    "long_term_debt": ["LongTermDebtNoncurrent", "LongTermDebt"],
    "short_term_borrowings": ["ShortTermBorrowings"],
    "cash_and_equivalents": ["CashAndCashEquivalentsAtCarryingValue"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    # Amazon (and some others) swapped PPE for the broader ProductiveAssets concept
    # mid-cycle. Prefer the broader one when present.
    "capex": ["PaymentsToAcquireProductiveAssets", "PaymentsToAcquirePropertyPlantAndEquipment"],
    "interest_expense": ["InterestExpense"],
    "inventory": ["InventoryNet"],
    "shares_outstanding": ["CommonStockSharesOutstanding"],
    "rd_expense": ["ResearchAndDevelopmentExpense"],
}


def _annual_values_for_concept(df: pl.DataFrame, concept: str) -> pl.DataFrame:
    """Return one row per (ticker, fiscal-year-end) for a given concept, drawn from 10-K/20-F filings.

    For stock/balance-sheet concepts there's no start date. For income/cash-flow concepts
    we filter to full-year spans (>=330 days) to avoid accidentally aggregating quarters.
    """
    sub = df.filter(pl.col("concept") == concept).filter(pl.col("form").is_in(["10-K", "10-K/A", "20-F", "20-F/A"]))
    if sub.is_empty():
        return sub
    sub = sub.with_columns(
        pl.col("end").str.to_date(strict=False).alias("end_dt"),
        pl.col("start").str.to_date(strict=False).alias("start_dt"),
    )
    # If a 'start' is present (flow concepts), require a full-year span.
    sub = sub.with_columns(
        (pl.col("end_dt") - pl.col("start_dt")).dt.total_days().alias("span_days")
    )
    full_year = sub.filter(pl.col("span_days").is_null() | (pl.col("span_days") >= 330))
    # Keep the latest-filed restatement for each (ticker, end).
    full_year = full_year.sort(["ticker", "end_dt", "filed"]).unique(
        subset=["ticker", "end_dt"], keep="last", maintain_order=True
    )
    return full_year


def build_annual_panel(facts: pl.DataFrame, companies_meta: dict | None = None) -> pl.DataFrame:
    """Wide-format annual panel: one row per (ticker, fiscal_year_end) with canonical metrics.

    Units are retained as currencies; we only consider the most-reported unit per (ticker, concept).
    """
    out_frames = []
    tickers = facts["ticker"].unique().to_list()
    for ticker in tickers:
        tdf = facts.filter(pl.col("ticker") == ticker)
        # Prefer USD. For TSM we fall back to local currency.
        preferred_unit = "USD" if tdf.filter(pl.col("unit") == "USD").height > 0 else (
            tdf["unit"].mode().item(0) if tdf.height else None
        )
        tdf_u = tdf.filter(pl.col("unit") == preferred_unit)

        per_ticker: dict[str, pl.DataFrame] = {}
        fiscal_ends: set = set()
        for metric, concepts in METRIC_PRIORITY.items():
            # Union of annual values across all alternative concepts, then
            # coalesce by priority so earlier-listed concepts win when both
            # report the same fiscal year end.
            merged: pl.DataFrame | None = None
            for idx, concept in enumerate(concepts):
                rows = _annual_values_for_concept(tdf_u, concept)
                if rows.is_empty():
                    continue
                keep = rows.select(["end_dt", "value", "accn"]).rename({
                    "end_dt": "fiscal_year_end",
                    "value": f"__{metric}_c{idx}",
                    "accn": f"__{metric}_c{idx}_accn",
                })
                merged = keep if merged is None else merged.join(keep, on="fiscal_year_end", how="full", coalesce=True)
            if merged is None:
                continue
            val_cols = [c for c in merged.columns if c.startswith(f"__{metric}_c") and not c.endswith("_accn")]
            accn_cols = [c for c in merged.columns if c.endswith("_accn") and c.startswith(f"__{metric}_c")]
            merged = merged.with_columns(
                pl.coalesce(val_cols).alias(metric),
                pl.coalesce(accn_cols).alias(f"{metric}_accn"),
            ).select(["fiscal_year_end", metric, f"{metric}_accn"])
            fiscal_ends.update(merged["fiscal_year_end"].to_list())
            per_ticker[metric] = merged

        if not fiscal_ends:
            continue
        base = pl.DataFrame({
            "ticker": [ticker] * len(fiscal_ends),
            "fiscal_year_end": sorted(fiscal_ends),
            "currency": [preferred_unit] * len(fiscal_ends),
        })
        for metric in METRIC_PRIORITY:
            if metric in per_ticker:
                base = base.join(per_ticker[metric], on="fiscal_year_end", how="left")
        out_frames.append(base)

    if not out_frames:
        return pl.DataFrame()
    wide = pl.concat(out_frames, how="diagonal_relaxed").sort(["ticker", "fiscal_year_end"])
    return wide


def add_derived_metrics(panel: pl.DataFrame) -> pl.DataFrame:
    """Derived ratios: gross margin, operating margin, net margin, FCF, leverage, growth."""
    if panel.is_empty():
        return panel
    p = panel.with_columns(
        (pl.col("gross_profit") / pl.col("revenue")).alias("gross_margin"),
        (pl.col("operating_income") / pl.col("revenue")).alias("operating_margin"),
        (pl.col("net_income") / pl.col("revenue")).alias("net_margin"),
        (pl.col("operating_cash_flow") - pl.col("capex")).alias("free_cash_flow"),
        ((pl.coalesce(["long_term_debt", "short_term_borrowings"])) / pl.col("stockholders_equity")).alias("debt_to_equity"),
        ((pl.col("long_term_debt").fill_null(0) + pl.col("short_term_borrowings").fill_null(0)) / pl.col("total_assets")).alias("debt_to_assets"),
        (pl.col("cash_and_equivalents") / pl.col("long_term_debt")).alias("cash_to_debt"),
        (pl.col("operating_income") / pl.col("interest_expense")).alias("interest_coverage"),
        (pl.col("capex") / pl.col("revenue")).alias("capex_to_revenue"),
    )
    # YoY growth within ticker
    p = p.sort(["ticker", "fiscal_year_end"]).with_columns(
        (pl.col("revenue").pct_change().over("ticker")).alias("revenue_yoy"),
        (pl.col("net_income").pct_change().over("ticker")).alias("net_income_yoy"),
        (pl.col("capex").pct_change().over("ticker")).alias("capex_yoy"),
        (pl.col("operating_cash_flow").pct_change().over("ticker")).alias("ocf_yoy"),
    )
    return p
