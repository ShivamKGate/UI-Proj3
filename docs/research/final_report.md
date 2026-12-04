# BubbleWatch — Final Research Report

**Generated:** 2026-12-03
**Branch:** main
**Pipeline:** `python -m research.pipeline run --chapter all`

## 1. What was successfully implemented

A complete, reproducible Python research pipeline with:

- **6 collectors** (FRED, World Bank, SEC EDGAR, BIS, Epoch AI, China reference registry).
- **4 analysis modules** (drawdown, corporate panel, change-point detection, economic impact).
- **4 chapter timelines** with 63 total curated historical events.
- **5 chapter export bundles** (dotcom, housing, china_property, ai, comparison) with 30 JSON files, 9.0 MB total.
- **Validation pipeline** with 8 automated checks (JSON validity, schema, source resolution, size budgets, coverage, HTTP URLs, timeline integrity, corporate spot-checks).
- **CLI** (`research/pipeline.py`) with `collect`, `process`, `analyze`, `validate`, `export`, `run` sub-commands.
- **9 documentation files** under `docs/research/`.

## 2. Datasets downloaded (actual record counts)

| Source      | Records   | Processed size | Raw size |
|-------------|-----------|----------------|----------|
| FRED        | 41,285 observations across 17 series | 226 KB | 772 KB |
| World Bank  | 95,760 observations across 10 indicators × 217 countries + 79 aggregates | 497 KB | 24 MB |
| SEC EDGAR   | 21,182 XBRL facts + 49,278 filing metadata rows across 21 companies | 2.1 MB | 90 MB |
| BIS         | 7 datasets, ~1.17 million rows total | 4.0 MB | 76 MB |
| Epoch AI    | 1,102 notable models + 538 large-scale + 183 ML hardware + 482 supercomputers | 1.3 MB | 3.7 MB |
| China ref.  | 6 developers + 3 verified HKEXnews document URLs | (reference only) | - |
| **Total**   | **~1.2M observations** | **7.4 MB** | **194 MB** |

## 3. Storage usage

- `data/exports/` (frontend-shipped): **9.0 MB** — budget 20 MB — **OK**.
- `data/processed/` (committed parquet): **7.4 MB** — budget 200 MB — **OK**.
- `data/raw/` (gitignored cache): **194 MB** — budget 250 MB — **OK**.
- `data/evidence/`: 92 KB.
- `data/manifests/`: 88 KB.
- **No individual exported file exceeds the 50 MB file limit.**

## 4. Companies successfully investigated

### Dot-com (5)
AMZN, CSCO, MSFT, INTC, YHOO.

### Housing (9)
AIG, C, GS, FNMA, FMCC, LEH, BSC, WAMU, CFC.
XBRL available for all except LEH, BSC, CFC (pre-2009 filings, no XBRL).

### AI (7)
NVDA, GOOGL, META, AMD, AVGO, ORCL, TSM.

### Chinese developers (6, by reference)
Evergrande, Country Garden, China Vanke, Sunac, COLI, Longfor.

## 5. Historical coverage

- **Dot-com**: 17 events spanning 1995–2003. All verified.
- **Housing**: 17 events spanning 2003–2012. 16 verified, 1 flagged for review (HSBC IR URL moved).
- **China property**: 14 events spanning 2008–2024. 11 verified, 3 flagged for review (PBoC URLs).
- **AI**: 15 events spanning 2012–2025. All verified. No speculative/forecast events included.

## 6. Analysis results (headline, cross-checked against primary sources)

- NASDAQ dot-com drawdown: peak 2000-03-10 at 5,048.62, trough 2002-10-09 at 1,114.11, **−77.9%**. Recovery 2015-04-23.
- Case-Shiller housing drawdown: peak 2006-07 at 184.6, trough 2012-02 at 134.1, **−27.4%**. Recovery Jan 2017.
- USA 2007→2009 GDP growth change: **−4.58 pp** (2.00 → −2.58).
- USA 2007→2010 unemployment change: **+5.01 pp** (4.62 → 9.63).
- Spain 2007→2010 unemployment change: **+9.63 pp**.
- NVIDIA FY26 revenue: $215.9 bn (FY23 was $27.0 bn — 8× in 3 years).
- Oracle FY26 capex/revenue: **83%**, FCF **−$23.7 bn** — most extreme capex-ahead-of-returns among the hyperscaler set.
- China BIS residential price index: peaked ~2021-Q3, down to 112.9 by 2026-Q2.

## 7. Verified findings

All corporate spot-checks pass (NVDA FY24 revenue in band 58–65 bn; AMZN FY20 net income in band 20–23 bn).

## 8. Failed downloads

- 7 of 10 initially guessed HKEXnews document URLs 404'd; they were removed rather than left as dead links. 3 remain verified: Evergrande 2021-12-03 default notice, Sunac 2023-09-20 restructuring, Longfor 2024-04-25 annual report.
- BIS WS_TC version `1.0` returns 404; `2.0` works and is used.
- FRED `BAMLH0A0HYM2` is restricted by the public endpoint to the trailing few years; documented in the manifest.

## 9. Missing financial records

- Pre-2009 XBRL data for LEH, BSC, CFC: not available on data.sec.gov. Noted in SEC manifest.
- TSMC thin coverage (133 XBRL rows): uses IFRS taxonomy; our priority list is US-GAAP-centric. Noted.
- GS and AIG revenue null in panel: investment banks and insurers don't report "Revenues" or "RevenueFromContract". Expected.

## 10. Licensing restrictions respected

- FRED attribution preserved.
- World Bank attribution preserved (CC BY 4.0).
- BIS non-commercial attribution preserved.
- Epoch AI CC BY 4.0 preserved.
- HKEXnews: URLs referenced, not redistributed.
- SEC: Public Domain (US government work).

## 11. Assumptions documented

- `research/analysis/corporate.py:METRIC_PRIORITY` encodes the concept-selection priorities per metric.
- `research/analysis/economic_impact.py` encodes which indicators use pp vs % changes.
- Drawdowns use nominal prices (not inflation-adjusted) throughout.
- Normalisation anchors are explicit per chart.

## 12. Unresolved causal questions

- Which specific channel will dominate if the AI boom unwinds — capex overhang, customer concentration, private-market valuation, or an external shock — is not forecastable from the dataset we have.
- The exact contribution of local-government fiscal structure to the Chinese property boom's duration is hard to isolate from aggregate data alone.

## 13. Validation results

**All 8 checks pass.** See `data/manifests/validation_report.json`.

## 14. Commands to reproduce the research

```bash
# From a fresh clone
python -m venv .venv
.venv/bin/pip install -r research/requirements.txt

# End-to-end
.venv/bin/python -m research.pipeline run --chapter all

# Or step by step
.venv/bin/python -m research.pipeline collect --chapter all
.venv/bin/python -m research.pipeline process  --chapter all
.venv/bin/python -m research.pipeline analyze  --chapter all
.venv/bin/python -m research.pipeline export
.venv/bin/python -m research.pipeline validate
```

## 15. Exact files the teammate should use

The teammate should ONLY read files under `data/exports/`:

```
data/exports/
  manifest.json
  sources.json
  companies.json
  countries.json
  dotcom/{chapter,timeline,nasdaq_vs_fed_funds,nasdaq_drawdown,nasdaq_rolling_vol,corporate_revenue_dotcom}.json
  housing/{chapter,timeline,fed_funds_and_mortgage,case_shiller_index,mortgage_delinquencies,fed_balance_sheet,bank_leverage_pre_crisis,gdp_unemployment_change}.json
  china_property/{chapter,timeline,china_credit_gap,china_property_prices}.json
  ai/{chapter,timeline,nvda_revenue,hyperscaler_capex,hyperscaler_fcf,hyperscaler_capex_to_revenue,ai_model_compute_over_time}.json
  comparison/normalized_boom_comparison.json
```

The JSON contract is in `docs/research/frontend_integration.md`.

## 16. Recommended next steps

1. **Verify the 4 `needs_review` events** against current PBoC / HSBC URLs.
2. **Add a China property chapter chart** for developer-specific financials, pending access to HKEXnews filings (either manual download or academic data provider).
3. **Add Stanford AI Index extracts** as a complement to Epoch AI — several chart series would benefit (private AI investment, compute price trend).
4. **Downsample daily FRED series to weekly** for the frontend if chart rendering becomes sluggish; currently 2–3 MB per high-resolution chart is acceptable but reducible by ~5× with no visual loss at documentary scale.
5. **Extend timeline coverage** on China property pre-2020 (currently light on events 2010–2019) and on AI pre-2022 (currently light on model-scaling-milestone events).
6. **Second-pass human review** of chapter narrative text in `docs/research/<chapter>.md` for tone and specific numbers.
