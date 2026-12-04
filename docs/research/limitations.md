# Limitations and unresolved questions

This document is deliberately candid about where the BubbleWatch dataset is
incomplete, approximate, or interpretive.

## Data gaps

### Pre-XBRL US filings (dot-com and housing chapters)

SEC XBRL-structured reporting was phased in starting 2009. For pre-2009 filings
from Lehman Brothers, Bear Stearns, Countrywide and (partially) Yahoo, the
companyfacts API returns no structured data. The pipeline records this in the
SEC manifest via `xbrl_available: false` and falls back to filing-list metadata
only. Dot-com-era revenue/earnings for pre-2009 years are NOT in the corporate
panel.

### FRED series restrictions

- `BAMLH0A0HYM2` (ICE BofA high-yield OAS) is restricted on the free fredgraph
  endpoint to the trailing few years. For pre-2024 credit-spread context, cite
  the FCIC Report.
- `SP500` is similarly restricted to the trailing decade.

### Chinese data

- `data.stats.gov.cn` (NBS China) blocks non-domestic traffic. All China
  macro coverage relies on World Bank, BIS, and IMF.
- HKEXnews filings are referenced by URL; we do not redistribute the PDFs.

### AI private companies

- OpenAI and Anthropic are private; no SEC financials exist. The chapter uses
  third-party reported figures only when explicitly cited as reported, not
  audited.

### TSMC

- TSMC files Form 20-F and reports in IFRS / TWD. The extractor retrieves its
  companyfacts JSON but the structured-concept coverage is thinner (~133 rows)
  because our concept priority list targets US-GAAP concept names. For any
  TSMC-specific analysis, consult the 20-F directly.

## Interpretive limits

### Causation vs correlation

Change-point detection identifies candidate structural changes in time series;
it does not assert a cause. The chapter narratives distinguish documented
events from inferred causal relationships.

### Comparability of growth eras

Normalising index values to 100 at a chosen base date allows visual comparison
but is sensitive to the base choice. Charts carry the actual anchor date used.

### AI chapter has no outcome

The AI chapter does NOT include a "collapse" event or forecast. The included
2025 events (DeepSeek-R1 release, NVIDIA customer concentration, Stargate
announcement) are historical facts, not predictions.

## Known issues flagged for review

Events flagged `verification: needs_review` in
`data/evidence/*/events.json`:

- `housing-hsbc-warning` — HSBC's historical IR press release page has
  moved; cite the FCIC Report (Chapter 11) in parallel.
- `china-shadow-banking-2013` — the specific PBoC notice URL may have moved.
- `china-pboc-cut-2022` — PBoC English-site URLs change frequently.
- `china-stimulus-2024` — PBoC press-briefing URLs similarly volatile.

## Reproducibility risks

The pipeline is deterministic given the raw cache. If the user forces
re-download (`--force`), some upstream sources may have updated data since
the last run, so numbers can change. The manifest's `retrieved_at` timestamp
is the authoritative record of when each dataset was fetched.
