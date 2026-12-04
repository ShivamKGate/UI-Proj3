"""Generate the frontend-ready JSON bundle under data/exports/.

This is the public contract with the frontend. All exported JSON follows the
schema documented in docs/research/frontend_integration.md and validated by
research/validation/schema.py.

Design principles:
  - Numbers are plain floats; missing values are null. Never NaN or Infinity.
  - All units/frequencies are explicit.
  - Each chart has its own file so the frontend can lazy-load.
  - Every chart carries a `methodology` string and a `sources` list of IDs that
    resolve against sources.json.
  - Animation hints (normalized values 0..1) are provided ALONGSIDE the raw values.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import polars as pl

from research.analysis.drawdown import drawdown_metrics, normalize_to_base
from research.analysis.economic_impact import compare_periods
from research.common import (
    DATA_EVIDENCE,
    DATA_EXPORTS,
    DATA_PROCESSED,
    ensure_dir,
    now_iso,
    read_json,
    write_json,
)
from research.config.series import FRED_SERIES, SEC_COMPANIES, WORLD_BANK_INDICATORS
from research.evidence.timelines import ALL_CHAPTERS


# ----- utilities -----------------------------------------------------------------


def _safe_num(v):
    """JSON-safe number (replace NaN/Inf with None)."""
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _records(df: pl.DataFrame) -> list[dict]:
    rows = df.to_dicts()
    out = []
    for r in rows:
        clean = {}
        for k, v in r.items():
            if isinstance(v, float):
                clean[k] = _safe_num(v)
            elif isinstance(v, (int, str)) or v is None:
                clean[k] = v
            elif hasattr(v, "isoformat"):
                clean[k] = v.isoformat()
            else:
                clean[k] = str(v)
        out.append(clean)
    return out


def _normalise_series_01(values: list[float | None]) -> list[float | None]:
    """Map a numeric series to [0, 1] using min/max; missing values preserved."""
    vals = [v for v in values if v is not None]
    if not vals:
        return values
    lo, hi = min(vals), max(vals)
    if hi == lo:
        return [0.5 if v is not None else None for v in values]
    return [None if v is None else (v - lo) / (hi - lo) for v in values]


# ----- source registry -----------------------------------------------------------


SOURCE_REGISTRY: dict[str, dict] = {
    "fred":        {"name": "FRED, Federal Reserve Bank of St. Louis", "url": "https://fred.stlouisfed.org/", "license": "FRED Terms of Use (attribution required)"},
    "sec":         {"name": "SEC EDGAR / data.sec.gov",                 "url": "https://data.sec.gov/",       "license": "Public Domain (US government work)"},
    "worldbank":   {"name": "World Bank Open Data",                     "url": "https://data.worldbank.org/", "license": "CC BY 4.0"},
    "bis":         {"name": "Bank for International Settlements",       "url": "https://data.bis.org/",       "license": "Free for non-commercial use with attribution"},
    "epoch_ai":    {"name": "Epoch AI",                                 "url": "https://epoch.ai/data",       "license": "CC BY 4.0"},
    "hkexnews":    {"name": "Hong Kong Exchanges and Clearing — HKEXnews", "url": "https://www.hkexnews.hk/", "license": "Publicly accessible; redistribution restricted (URL references only)"},
    "fcic":        {"name": "Financial Crisis Inquiry Commission Report", "url": "https://www.govinfo.gov/content/pkg/GPO-FCIC/pdf/GPO-FCIC.pdf", "license": "Public Domain (US government work)"},
    "federal_reserve": {"name": "Federal Reserve",                      "url": "https://www.federalreserve.gov/", "license": "Public Domain (US government work)"},
    "treasury":    {"name": "U.S. Department of the Treasury",          "url": "https://home.treasury.gov/",  "license": "Public Domain (US government work)"},
    "imf":         {"name": "International Monetary Fund",              "url": "https://www.imf.org/",        "license": "Attribution; see IMF data policy"},
    "pboc":        {"name": "People's Bank of China",                    "url": "http://www.pbc.gov.cn/en/",   "license": "Attribution (official source)"},
    "openai":      {"name": "OpenAI",                                   "url": "https://openai.com/",         "license": "Attribution"},
    "microsoft":   {"name": "Microsoft Corporation",                     "url": "https://news.microsoft.com/",  "license": "Attribution"},
    "arxiv":       {"name": "arXiv",                                     "url": "https://arxiv.org/",          "license": "arXiv perpetual non-exclusive licence"},
}


def export_sources() -> Path:
    path = DATA_EXPORTS / "sources.json"
    write_json(path, {"generated_at": now_iso(), "sources": SOURCE_REGISTRY})
    return path


# ----- companies & countries -----------------------------------------------------


def export_companies() -> Path:
    comps = []
    for ticker, meta in SEC_COMPANIES.items():
        comps.append({
            "id": ticker,
            "ticker": ticker,
            "cik": meta["cik"],
            "name": meta["name"],
            "chapter": meta["chapter"],
        })
    # Add Chinese developers
    from research.config.series import CHINA_DEVELOPERS
    for key, meta in CHINA_DEVELOPERS.items():
        comps.append({
            "id": key,
            "stock_code": meta["stock_code"],
            "exchange": meta["exchange"],
            "name": meta["name"],
            "chapter": meta["chapter"],
        })
    path = DATA_EXPORTS / "companies.json"
    write_json(path, {"generated_at": now_iso(), "count": len(comps), "companies": comps})
    return path


def export_countries() -> Path:
    wb_countries = read_json(DATA_PROCESSED / "global" / "worldbank_countries.json")
    countries = [c for c in wb_countries if not c["is_aggregate"]]
    aggregates = [c for c in wb_countries if c["is_aggregate"]]
    path = DATA_EXPORTS / "countries.json"
    write_json(path, {
        "generated_at": now_iso(),
        "country_count": len(countries),
        "aggregate_count": len(aggregates),
        "countries": countries,
        "aggregates": aggregates,
    })
    return path


# ----- chart builders -----------------------------------------------------------


def _fred_series_chart(fred: pl.DataFrame, series_id: str, chart_id: str, chapter: str, title: str, chart_type: str = "line") -> dict:
    s = fred.filter(pl.col("series_id") == series_id).filter(pl.col("value").is_not_null()).sort("date")
    rows = _records(s.select(["date", "value"]))
    values = [r["value"] for r in rows]
    dates = [r["date"] for r in rows]
    meta = FRED_SERIES.get(series_id, {})
    return {
        "chart_id": chart_id,
        "chapter": chapter,
        "title": title,
        "description": meta.get("description", ""),
        "type": chart_type,
        "x_axis": {"name": "date", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "value", "unit": meta.get("units", ""), "type": "quantitative"},
        "frequency": meta.get("frequency"),
        "series": [{
            "id": series_id,
            "label": meta.get("description", series_id),
            "unit": meta.get("units", ""),
        }],
        "observations": [{"series_id": series_id, "x": d, "y": v} for d, v in zip(dates, values)],
        "missing_values": s.height - sum(1 for v in values if v is not None),
        "sources": ["fred"],
        "methodology": "Direct download from the public FRED fredgraph CSV endpoint with no transformations.",
        "last_updated": now_iso(),
    }


def _normalized_multi_line(
    fred: pl.DataFrame,
    series_configs: list[dict],
    chart_id: str,
    chapter: str,
    title: str,
) -> dict:
    """Overlay multiple FRED series as indices normalised to 100 at each series' base date.

    Each series_configs entry: {series_id, base_date, label}
    """
    out_obs = []
    series_defs = []
    for cfg in series_configs:
        sid = cfg["series_id"]
        base_date = cfg["base_date"]
        norm = normalize_to_base(fred, sid, base_date)
        if norm.is_empty():
            continue
        series_defs.append({
            "id": sid,
            "label": cfg.get("label", sid),
            "base_date": base_date,
            "actual_base_date": norm["normalization_base_date"][0] if "normalization_base_date" in norm.columns else base_date,
        })
        for d, v in zip(norm["date"].to_list(), norm["normalized"].to_list()):
            out_obs.append({"series_id": sid, "x": str(d), "y": _safe_num(v)})

    return {
        "chart_id": chart_id,
        "chapter": chapter,
        "title": title,
        "description": "Index values normalised to 100 at each series' chapter-specific base date.",
        "type": "line",
        "x_axis": {"name": "date", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "normalized", "unit": "index (base=100)", "type": "quantitative"},
        "series": series_defs,
        "observations": out_obs,
        "sources": ["fred"],
        "methodology": "value_t / value_at_base_date * 100. Base date uses first observation on or after the chosen anchor.",
        "last_updated": now_iso(),
    }


def _corporate_metrics_chart(panel: pl.DataFrame, tickers: list[str], metric: str, chart_id: str, chapter: str, title: str, unit: str = "USD") -> dict:
    """Line chart of a single metric for multiple companies, with normalized overlay."""
    sub = panel.filter(pl.col("ticker").is_in(tickers)).select(["ticker", "fiscal_year_end", metric]).sort(["ticker", "fiscal_year_end"])
    rows = _records(sub)
    series_defs = []
    for t in tickers:
        meta = SEC_COMPANIES.get(t, {})
        series_defs.append({"id": t, "label": meta.get("name", t), "unit": unit})
    observations = [{"series_id": r["ticker"], "x": r["fiscal_year_end"], "y": _safe_num(r[metric])} for r in rows if r[metric] is not None]
    # Normalize across each series to [0,1] for animation
    norm_obs: list[dict] = []
    for t in tickers:
        t_rows = [r for r in rows if r["ticker"] == t and r[metric] is not None]
        vals = [r[metric] for r in t_rows]
        n01 = _normalise_series_01(vals)
        for r, v01 in zip(t_rows, n01):
            norm_obs.append({"series_id": t, "x": r["fiscal_year_end"], "y_norm": _safe_num(v01)})
    return {
        "chart_id": chart_id,
        "chapter": chapter,
        "title": title,
        "description": f"Annual {metric} by company, drawn from SEC XBRL filings (10-K / 20-F).",
        "type": "line",
        "x_axis": {"name": "fiscal_year_end", "unit": "date", "type": "temporal"},
        "y_axis": {"name": metric, "unit": unit, "type": "quantitative"},
        "frequency": "A",
        "series": series_defs,
        "observations": observations,
        "animation_normalized": norm_obs,
        "sources": ["sec"],
        "methodology": "Latest-filed value per fiscal_year_end from SEC companyfacts; concepts are coalesced across US-GAAP variants (see METRIC_PRIORITY).",
        "last_updated": now_iso(),
    }


def _event_annotations(chapter: str) -> list[dict]:
    """Minimal set of event annotations for charts in a given chapter."""
    events = ALL_CHAPTERS.get(chapter, [])
    return [{
        "id": e["id"],
        "date": e["date"],
        "title": e["title"],
        "category": e["category"],
        "significance": e.get("significance", "medium"),
    } for e in events if e.get("significance") in {"high", "medium"}]


# ----- chapter builders ---------------------------------------------------------


def _chapter_meta(chapter: str) -> dict:
    """Narrative metadata that frontend uses to render chapter intros."""
    meta = {
        "dotcom": {
            "title": "The Dot-Com Bubble",
            "subtitle": "1995–2004",
            "period": {"start": "1995-01-01", "end": "2004-12-31"},
            "intro": "Between 1995 and 2000, the NASDAQ Composite rose nearly ninefold as investors capitalised the internet's imagined future. By October 2002 that same index had surrendered three-quarters of its peak — a seventy-seven percent drawdown that erased roughly $5 trillion of market value. Here we rebuild the arithmetic.",
            "sections": [
                {"id": "formation",   "heading": "A new medium arrives",          "chart": "nasdaq_vs_fed_funds"},
                {"id": "expansion",   "heading": "Capital rushes in",             "chart": "corporate_revenue_dotcom"},
                {"id": "warning",     "heading": "Signals that were there",       "chart": "nasdaq_rolling_vol"},
                {"id": "collapse",    "heading": "The 77% retrace",               "chart": "nasdaq_drawdown"},
                {"id": "recovery",    "heading": "Thirteen years to new highs",   "chart": "nasdaq_vs_fed_funds"},
            ],
        },
        "housing": {
            "title": "The Global Housing Crisis",
            "subtitle": "2000–2012",
            "period": {"start": "2000-01-01", "end": "2012-12-31"},
            "intro": "A decade-long housing expansion met a derivative-powered financial system and detonated in September 2008. US home prices fell 27% from their 2006 peak; the bill for taxpayer interventions was counted in trillions.",
            "sections": [
                {"id": "formation",   "heading": "Cheap money, long memory",  "chart": "fed_funds_and_mortgage"},
                {"id": "expansion",   "heading": "Houses as collateral",       "chart": "case_shiller_index"},
                {"id": "warning",     "heading": "Delinquencies rising",       "chart": "mortgage_delinquencies"},
                {"id": "collapse",    "heading": "Lehman weekend",             "chart": "bank_leverage_pre_crisis"},
                {"id": "intervention","heading": "Zero-bound and TARP",        "chart": "fed_balance_sheet"},
                {"id": "recovery",    "heading": "Measured in pp",             "chart": "gdp_unemployment_change"},
            ],
        },
        "china_property": {
            "title": "China's Property Reckoning",
            "subtitle": "2005–present",
            "period": {"start": "2005-01-01", "end": None},
            "intro": "China's real-estate sector drove roughly a quarter of national GDP at its peak. 'Three Red Lines' met Evergrande in late 2020; by 2024 Hong Kong's High Court had ordered the largest developer in the world wound up.",
            "sections": [
                {"id": "formation",   "heading": "Infrastructure after 2008",          "chart": "china_credit_gap"},
                {"id": "expansion",   "heading": "Developer leverage",                  "chart": "china_property_prices"},
                {"id": "warning",     "heading": "Three red lines",                     "chart": "china_credit_gap"},
                {"id": "trigger",     "heading": "Evergrande and the cascade",          "chart": "china_property_prices"},
                {"id": "current",     "heading": "A shrinking developer sector",        "chart": "china_property_prices"},
            ],
        },
        "ai": {
            "title": "The AI Investment Boom",
            "subtitle": "2015–present (investigation, not prediction)",
            "period": {"start": "2015-01-01", "end": None},
            "intro": "ChatGPT crossed 100 million users in two months. NVIDIA passed $3 trillion in market capitalisation. Hyperscalers are committing more than a trillion dollars of capex. Whether that is a durable buildout or a bubble depends on cash flows yet unrealised — this chapter shows the evidence on both sides.",
            "sections": [
                {"id": "formation",    "heading": "Deep learning emerges",         "chart": "ai_model_compute_over_time"},
                {"id": "expansion",    "heading": "Chatbots and chips",             "chart": "nvda_revenue"},
                {"id": "capex_boom",   "heading": "Hyperscaler capex explodes",     "chart": "hyperscaler_capex"},
                {"id": "fcf_pressure", "heading": "Where free cash flow is going",  "chart": "hyperscaler_fcf"},
                {"id": "comparisons",  "heading": "How it rhymes — and how it does not", "chart": "normalized_boom_comparison"},
                {"id": "current",      "heading": "What we don't know yet",         "chart": "nvda_revenue"},
            ],
        },
    }
    return meta[chapter]


def export_chapter_dotcom(fred: pl.DataFrame, panel: pl.DataFrame) -> list[Path]:
    paths = []
    chapter = "dotcom"
    out_dir = DATA_EXPORTS / chapter
    ensure_dir(out_dir)

    # chapter.json
    paths.append(write_chapter_json(chapter, _chapter_meta(chapter)))
    # timeline
    paths.append(write_timeline(chapter))
    # NASDAQ vs Fed funds
    paths.append(_write(out_dir / "nasdaq_vs_fed_funds.json",
        _normalized_multi_line(
            fred,
            [
                {"series_id": "NASDAQCOM", "base_date": "1995-01-02", "label": "NASDAQ Composite (indexed)"},
                {"series_id": "FEDFUNDS",  "base_date": "1995-01-01", "label": "Federal Funds Rate (indexed)"},
            ],
            chart_id="nasdaq_vs_fed_funds",
            chapter=chapter,
            title="NASDAQ vs Fed Funds Rate (indexed to 1995)",
        )))
    # NASDAQ drawdown chart (contains running peak + drawdown)
    paths.append(_write(out_dir / "nasdaq_drawdown.json", _drawdown_chart(fred, "NASDAQCOM", chart_id="nasdaq_drawdown", chapter=chapter)))
    # Rolling volatility
    from research.analysis.drawdown import rolling_volatility
    vol = rolling_volatility(fred, "NASDAQCOM", window=60)
    paths.append(_write(out_dir / "nasdaq_rolling_vol.json", {
        "chart_id": "nasdaq_rolling_vol",
        "chapter": chapter,
        "title": "NASDAQ 60-day annualised volatility",
        "description": "Rolling 60-day standard deviation of daily log returns, annualised by √252.",
        "type": "line",
        "x_axis": {"name": "date", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "rolling_vol", "unit": "annualised σ", "type": "quantitative"},
        "frequency": "D",
        "series": [{"id": "NASDAQCOM", "label": "NASDAQ 60-day realised vol"}],
        "observations": _records(vol.rename({"date": "x", "rolling_vol": "y"}).with_columns(pl.lit("NASDAQCOM").alias("series_id"))),
        "sources": ["fred"],
        "methodology": "60-day rolling std of ln(P_t/P_{t-1}) × √252.",
        "last_updated": now_iso(),
    }))
    # Corporate revenue: dotcom survivors
    paths.append(_write(out_dir / "corporate_revenue_dotcom.json",
        _corporate_metrics_chart(panel, ["MSFT", "CSCO", "INTC", "AMZN", "YHOO"], "revenue",
                                  chart_id="corporate_revenue_dotcom", chapter=chapter,
                                  title="Annual revenue — dot-com era companies (1997–)", unit="USD")))
    return paths


def export_chapter_housing(fred: pl.DataFrame, panel: pl.DataFrame, wb: pl.DataFrame, bis_dsr: pl.DataFrame) -> list[Path]:
    chapter = "housing"
    out_dir = DATA_EXPORTS / chapter
    ensure_dir(out_dir)
    paths = []
    paths.append(write_chapter_json(chapter, _chapter_meta(chapter)))
    paths.append(write_timeline(chapter))
    paths.append(_write(out_dir / "fed_funds_and_mortgage.json",
        _normalized_multi_line(
            fred,
            [
                {"series_id": "FEDFUNDS",     "base_date": "2000-01-01", "label": "Fed Funds Rate"},
                {"series_id": "MORTGAGE30US", "base_date": "2000-01-07", "label": "30y Mortgage"},
            ],
            chart_id="fed_funds_and_mortgage", chapter=chapter,
            title="Fed Funds vs 30y Mortgage (indexed to 2000)",
        )))
    paths.append(_write(out_dir / "case_shiller_index.json",
        _fred_series_chart(fred, "CSUSHPINSA", chart_id="case_shiller_index", chapter=chapter,
                            title="S&P/Case-Shiller US National Home Price Index")))
    paths.append(_write(out_dir / "mortgage_delinquencies.json",
        _fred_series_chart(fred, "DRSFRMACBS", chart_id="mortgage_delinquencies", chapter=chapter,
                            title="Delinquency rate on single-family residential mortgages")))
    paths.append(_write(out_dir / "fed_balance_sheet.json",
        _fred_series_chart(fred, "WALCL", chart_id="fed_balance_sheet", chapter=chapter,
                            title="Federal Reserve total assets")))

    # Bank leverage pre-crisis using equity/assets from panel
    bank_tickers = ["C", "GS", "AIG", "FNMA", "FMCC"]
    sub = panel.filter(pl.col("ticker").is_in(bank_tickers)).sort(["ticker", "fiscal_year_end"])
    rows = _records(sub.select(["ticker", "fiscal_year_end", "total_assets", "stockholders_equity", "debt_to_assets"]))
    observations = [{"series_id": r["ticker"], "x": r["fiscal_year_end"], "y": _safe_num(r["debt_to_assets"])} for r in rows]
    paths.append(_write(out_dir / "bank_leverage_pre_crisis.json", {
        "chart_id": "bank_leverage_pre_crisis",
        "chapter": chapter,
        "title": "Debt-to-assets at crisis-era financials",
        "description": "Short-term + long-term debt as a fraction of total assets, 10-K reported.",
        "type": "line",
        "x_axis": {"name": "fiscal_year_end", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "debt_to_assets", "unit": "ratio", "type": "quantitative"},
        "series": [{"id": t, "label": SEC_COMPANIES.get(t, {}).get("name", t)} for t in bank_tickers],
        "observations": observations,
        "sources": ["sec"],
        "methodology": "(long_term_debt + short_term_borrowings) / total_assets from SEC XBRL (10-K).",
        "last_updated": now_iso(),
    }))

    # GDP + unemployment response: percentage-point changes across major economies
    rows = []
    for iso in ["USA", "GBR", "DEU", "FRA", "JPN", "ESP"]:
        for ind in ["NY.GDP.MKTP.KD.ZG", "SL.UEM.TOTL.ZS"]:
            rows.append(compare_periods(wb, iso, ind, 2007, 2009))
    paths.append(_write(out_dir / "gdp_unemployment_change.json", {
        "chart_id": "gdp_unemployment_change",
        "chapter": chapter,
        "title": "2007 → 2009 economic impact by country",
        "description": "Change in annual GDP growth rate and in unemployment rate, in percentage points.",
        "type": "bar",
        "x_axis": {"name": "country", "type": "nominal"},
        "y_axis": {"name": "change", "unit": "percentage points", "type": "quantitative"},
        "series": [{"id": "gdp_growth", "label": "GDP growth Δ"},
                   {"id": "unemployment", "label": "Unemployment Δ"}],
        "observations": [
            {"series_id": "gdp_growth" if r["indicator"].endswith("ZG") else "unemployment",
             "x": r["country"], "y": _safe_num(r["change"])} for r in rows
        ],
        "sources": ["worldbank"],
        "methodology": "value_at(2009) - value_at(2007) for rate indicators.",
        "last_updated": now_iso(),
    }))
    return paths


def export_chapter_china(wb: pl.DataFrame, bis_credit_gap: pl.DataFrame, bis_spp: pl.DataFrame) -> list[Path]:
    chapter = "china_property"
    out_dir = DATA_EXPORTS / chapter
    ensure_dir(out_dir)
    paths = []
    paths.append(write_chapter_json(chapter, _chapter_meta(chapter)))
    paths.append(write_timeline(chapter))

    # China credit-to-GDP gap: filter the BIS credit_gap parquet
    # BIS schema: STRUCTURE, STRUCTURE_ID, FREQ, BORROWERS_CTY, TC_BORROWERS, TC_LENDERS, CG_DTYPE, TIME_PERIOD, OBS_VALUE
    # CG_DTYPE: A=actual credit-to-GDP ratio, B=long-run trend, C=credit gap (A - B). We want the gap.
    cg = (
        bis_credit_gap
        .filter(pl.col("BORROWERS_CTY") == "CN")
        .filter(pl.col("TC_BORROWERS") == "P")
        .filter(pl.col("CG_DTYPE") == "C")
        .sort("TIME_PERIOD")
    )
    obs = _records(cg.select(["TIME_PERIOD", "OBS_VALUE"]).rename({"TIME_PERIOD": "x", "OBS_VALUE": "y"}).with_columns(pl.lit("china_credit_gap").alias("series_id")))
    paths.append(_write(out_dir / "china_credit_gap.json", {
        "chart_id": "china_credit_gap",
        "chapter": chapter,
        "title": "China private-sector credit-to-GDP gap (BIS)",
        "description": "Residual-adjusted gap between credit-to-GDP and its long-run trend (percentage points).",
        "type": "line",
        "x_axis": {"name": "quarter", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "credit_gap", "unit": "percentage points", "type": "quantitative"},
        "frequency": "Q",
        "series": [{"id": "china_credit_gap", "label": "China credit-to-GDP gap (non-financial private sector)"}],
        "observations": obs,
        "sources": ["bis"],
        "methodology": "BIS Dataflow WS_CREDIT_GAP, BORROWERS_CTY=CN, TC_BORROWERS=P (private non-financial sector).",
        "last_updated": now_iso(),
    }))

    # China property prices from BIS WS_SPP. VALUE='N' = nominal; UNIT_MEASURE=628 = index.
    sp = (
        bis_spp
        .filter(pl.col("REF_AREA") == "CN")
        .filter(pl.col("VALUE") == "N")
        .filter(pl.col("UNIT_MEASURE") == 628)
        .sort("TIME_PERIOD")
    )
    sp_rows = _records(
        sp.select(["TIME_PERIOD", "OBS_VALUE"])
          .rename({"TIME_PERIOD": "x", "OBS_VALUE": "y"})
          .with_columns(pl.lit("china_rpp").alias("series_id"))
    )
    paths.append(_write(out_dir / "china_property_prices.json", {
        "chart_id": "china_property_prices",
        "chapter": chapter,
        "title": "China residential property prices (BIS Selected)",
        "description": "BIS selected residential property price index for China.",
        "type": "line",
        "x_axis": {"name": "quarter", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "index", "unit": "nominal index", "type": "quantitative"},
        "series": [{"id": "china_rpp", "label": "China RPP (BIS Selected)"}],
        "observations": sp_rows,
        "sources": ["bis"],
        "methodology": "BIS WS_SPP filtered to China's nominal residential series.",
        "last_updated": now_iso(),
    }))

    return paths


def export_chapter_ai(fred: pl.DataFrame, panel: pl.DataFrame, epoch_models: pl.DataFrame) -> list[Path]:
    chapter = "ai"
    out_dir = DATA_EXPORTS / chapter
    ensure_dir(out_dir)
    paths = []
    paths.append(write_chapter_json(chapter, _chapter_meta(chapter)))
    paths.append(write_timeline(chapter))

    # NVDA revenue
    paths.append(_write(out_dir / "nvda_revenue.json",
        _corporate_metrics_chart(panel, ["NVDA"], "revenue", chart_id="nvda_revenue", chapter=chapter,
                                  title="NVIDIA annual revenue (10-K)", unit="USD")))

    # Hyperscaler capex
    paths.append(_write(out_dir / "hyperscaler_capex.json",
        _corporate_metrics_chart(panel, ["MSFT", "GOOGL", "META", "AMZN", "ORCL"], "capex", chart_id="hyperscaler_capex", chapter=chapter,
                                  title="Hyperscaler annual capex (10-K)", unit="USD")))

    # Hyperscaler FCF
    paths.append(_write(out_dir / "hyperscaler_fcf.json",
        _corporate_metrics_chart(panel, ["MSFT", "GOOGL", "META", "AMZN", "ORCL"], "free_cash_flow",
                                  chart_id="hyperscaler_fcf", chapter=chapter,
                                  title="Hyperscaler annual free cash flow (OCF − Capex)", unit="USD")))

    # Capex to revenue ratio
    paths.append(_write(out_dir / "hyperscaler_capex_to_revenue.json",
        _corporate_metrics_chart(panel, ["MSFT", "GOOGL", "META", "AMZN", "ORCL"], "capex_to_revenue",
                                  chart_id="hyperscaler_capex_to_revenue", chapter=chapter,
                                  title="Hyperscaler capex / revenue", unit="ratio")))

    # AI model compute over time
    em = epoch_models.filter(pl.col("Training compute (FLOP)").is_not_null() & pl.col("Publication date").is_not_null())
    em = em.sort("Publication date").select(["Publication date", "Model", "Organization", "Training compute (FLOP)", "Domain"])
    rows = _records(em)
    paths.append(_write(out_dir / "ai_model_compute_over_time.json", {
        "chart_id": "ai_model_compute_over_time",
        "chapter": chapter,
        "title": "Training compute of notable AI models over time (Epoch AI)",
        "description": "Each point is a model; y is log10(training compute in FLOP). Includes vision/language/multimodal.",
        "type": "scatter",
        "x_axis": {"name": "Publication date", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "Training compute (FLOP)", "unit": "FLOP", "type": "quantitative", "log_scale": True},
        "series": [{"id": "models", "label": "Notable AI models"}],
        "observations": [{"series_id": "models", "x": r["Publication date"], "y": r["Training compute (FLOP)"], "label": r["Model"], "organization": r["Organization"], "domain": r["Domain"]} for r in rows],
        "sources": ["epoch_ai"],
        "methodology": "Epoch AI notable_ai_models.csv, filtered to rows with both a publication date and training compute.",
        "last_updated": now_iso(),
    }))

    return paths


def export_chapter_comparison(fred: pl.DataFrame) -> list[Path]:
    chapter = "comparison"
    out_dir = DATA_EXPORTS / chapter
    ensure_dir(out_dir)
    paths = []

    # Normalised growth across all 4 chapters' headline indices
    # Dot-com: NASDAQ from 1995
    # Housing: Case-Shiller from 2000
    # China: BIS residential property prices from 2010 (handled separately)
    # AI: NASDAQ from 2015 (proxy for AI-era tech)
    series_defs = [
        {"series_id": "NASDAQCOM",  "base_date": "1995-01-02", "label": "Dot-com: NASDAQ (1995=100)"},
        {"series_id": "CSUSHPINSA", "base_date": "2000-01-01", "label": "Housing: Case-Shiller (2000=100)"},
        {"series_id": "NASDAQCOM",  "base_date": "2015-01-02", "label": "AI: NASDAQ (2015=100)"},
    ]
    paths.append(_write(out_dir / "normalized_boom_comparison.json", _normalized_multi_line(
        fred, series_defs, chart_id="normalized_boom_comparison", chapter=chapter,
        title="Normalised asset prices across three US-visible booms")))
    return paths


# ----- generic writers ---------------------------------------------------------


def _write(path: Path, obj: dict) -> Path:
    write_json(path, obj)
    return path


def write_chapter_json(chapter: str, meta: dict) -> Path:
    path = DATA_EXPORTS / chapter / "chapter.json"
    out = {
        "chapter": chapter,
        "generated_at": now_iso(),
        **meta,
        "caveats": {
            "dotcom":         ["BAMLH0A0HYM2 is restricted to recent history on the free FRED endpoint."],
            "housing":        ["BAMLH0A0HYM2 is restricted to recent history on the free FRED endpoint; use the FCIC report for pre-2024 credit-spread context."],
            "china_property": ["NBS China blocks non-domestic traffic; macro aggregates rely on World Bank and BIS. HKEXnews URLs are referenced, not redistributed."],
            "ai":             ["Private AI companies (OpenAI, Anthropic) are NOT represented in SEC data. Treat third-party valuation figures as reported, not audited.",
                                "No forecast or collapse event is present in this chapter. All events are historical."],
        }.get(chapter, []),
    }
    write_json(path, out)
    return path


def write_timeline(chapter: str) -> Path:
    evidence_path = DATA_EVIDENCE / chapter / "events.json"
    events = read_json(evidence_path)["events"]
    out = {
        "chapter": chapter,
        "generated_at": now_iso(),
        "event_count": len(events),
        "events": events,
    }
    path = DATA_EXPORTS / chapter / "timeline.json"
    write_json(path, out)
    return path


def _drawdown_chart(fred: pl.DataFrame, series_id: str, chart_id: str, chapter: str) -> dict:
    s = fred.filter(pl.col("series_id") == series_id).filter(pl.col("value").is_not_null()).sort("date")
    s = s.with_columns(
        pl.col("value").cum_max().alias("running_peak"),
    ).with_columns(
        ((pl.col("value") / pl.col("running_peak")) - 1).alias("drawdown")
    )
    obs = _records(s.select(["date", "value", "drawdown"]))
    metrics = drawdown_metrics(fred, series_id)
    return {
        "chart_id": chart_id,
        "chapter": chapter,
        "title": f"{series_id} price and drawdown",
        "description": "Price series overlaid with running peak and percentage drawdown from running peak.",
        "type": "area_overlay",
        "x_axis": {"name": "date", "unit": "date", "type": "temporal"},
        "y_axis": {"name": "value", "type": "quantitative"},
        "series": [
            {"id": "price",     "label": f"{series_id} price"},
            {"id": "drawdown",  "label": "Drawdown from running peak", "unit": "fraction"},
        ],
        "observations": [{"series_id": "price", "x": r["date"], "y": r["value"]} for r in obs] +
                        [{"series_id": "drawdown", "x": r["date"], "y": r["drawdown"]} for r in obs],
        "metrics": metrics,
        "sources": ["fred"],
        "methodology": "running_peak = cummax(price); drawdown = price / running_peak - 1.",
        "last_updated": now_iso(),
    }


# ----- orchestrator -------------------------------------------------------------


def export_all() -> dict:
    ensure_dir(DATA_EXPORTS)
    summary = {"files": [], "generated_at": now_iso()}

    print("  loading parquet...", flush=True)
    fred = pl.read_parquet(DATA_PROCESSED / "global" / "fred_observations.parquet")
    panel = pl.read_parquet(DATA_PROCESSED / "global" / "corporate_annual_panel.parquet")
    wb = pl.read_parquet(DATA_PROCESSED / "global" / "worldbank_observations.parquet")
    bis_credit_gap = pl.read_parquet(DATA_PROCESSED / "global" / "bis_credit_gap.parquet")
    bis_spp = pl.read_parquet(DATA_PROCESSED / "global" / "bis_residential_prices.parquet")
    bis_dsr = pl.read_parquet(DATA_PROCESSED / "global" / "bis_debt_service_ratio.parquet")
    epoch_models = pl.read_parquet(DATA_PROCESSED / "ai" / "epoch_notable_ai_models.parquet")

    print("  sources.json / companies.json / countries.json", flush=True)
    summary["files"].append(str(export_sources()))
    summary["files"].append(str(export_companies()))
    summary["files"].append(str(export_countries()))

    print("  chapter: dotcom", flush=True)
    summary["files"].extend([str(p) for p in export_chapter_dotcom(fred, panel)])
    print("  chapter: housing", flush=True)
    summary["files"].extend([str(p) for p in export_chapter_housing(fred, panel, wb, bis_dsr)])
    print("  chapter: china_property", flush=True)
    summary["files"].extend([str(p) for p in export_chapter_china(wb, bis_credit_gap, bis_spp)])
    print("  chapter: ai", flush=True)
    summary["files"].extend([str(p) for p in export_chapter_ai(fred, panel, epoch_models)])
    print("  chapter: comparison", flush=True)
    summary["files"].extend([str(p) for p in export_chapter_comparison(fred)])

    # Manifest
    manifest_entries = []
    for p in sorted(DATA_EXPORTS.rglob("*.json")):
        rel = p.relative_to(DATA_EXPORTS)
        manifest_entries.append({
            "path": str(rel),
            "size_bytes": p.stat().st_size,
        })
    total_bytes = sum(e["size_bytes"] for e in manifest_entries)
    manifest = {
        "generated_at": now_iso(),
        "total_files": len(manifest_entries),
        "total_bytes": total_bytes,
        "entries": manifest_entries,
    }
    write_json(DATA_EXPORTS / "manifest.json", manifest)
    summary["total_files"] = len(manifest_entries)
    summary["total_bytes"] = total_bytes
    return summary


if __name__ == "__main__":
    t0 = time.time()
    s = export_all()
    print(f"\nExported {s['total_files']} files, {s['total_bytes']//1024} KB total")
    print(f"Elapsed: {time.time()-t0:.1f}s")
