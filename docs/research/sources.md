# Primary sources used by BubbleWatch

All URLs below were reachable at the time of writing. The pipeline manifests
under `data/manifests/*.json` record exact retrieval timestamps.

## Macro and market data

- **FRED, Federal Reserve Bank of St. Louis** — https://fred.stlouisfed.org/
  — 17 US macro and market series (1950s–present). Free, attribution required.
- **World Bank Open Data** — https://api.worldbank.org/v2/ — 10 cross-country
  macro indicators (1990–2025), 217 countries + 79 aggregates. CC BY 4.0.
- **Bank for International Settlements (BIS) Statistics** —
  https://stats.bis.org/ — Credit-to-GDP gaps, residential property prices,
  total credit, debt-service ratios, policy rates, central bank total assets,
  global liquidity indicators. Free for non-commercial use with attribution.

## Corporate filings

- **SEC EDGAR / data.sec.gov** — https://data.sec.gov/ — XBRL companyfacts
  and submission metadata for 21 companies covering dot-com (AMZN, CSCO, MSFT,
  INTC, YHOO), housing (AIG, C, GS, FNMA, FMCC, LEH, BSC, WAMU, CFC), and AI
  (NVDA, GOOGL, META, AMD, AVGO, ORCL, TSM). Public Domain.

## Historical records (events and timelines)

- **Financial Crisis Inquiry Commission Report** —
  https://www.govinfo.gov/content/pkg/GPO-FCIC/pdf/GPO-FCIC.pdf
- **US Treasury — TARP** —
  https://home.treasury.gov/data/troubled-assets-relief-program
- **Federal Reserve press releases & FOMC statements** —
  https://www.federalreserve.gov/newsevents/pressreleases.htm
- **Federal Reserve Bank of New York — Maiden Lane disclosure** —
  https://www.newyorkfed.org/markets/maidenlane.html
- **FHFA — Fannie/Freddie conservatorship** —
  https://www.fhfa.gov/news/news-release/fhfa-director-lockhart-announces-decision-to-place-fannie-mae-and-freddie
- **FDIC Failed Bank List** —
  https://www.fdic.gov/bank/individual/failed/
- **CBO — ARRA impact analysis** —
  https://www.cbo.gov/publication/44953
- **9/11 Commission Report** —
  https://govinfo.library.unt.edu/911/report/911Report.pdf
- **IMF — People's Republic of China Article IV reports (2015, 2021, 2024)** —
  https://www.imf.org/en/Publications/CR/Issues/
- **People's Bank of China** — http://www.pbc.gov.cn/en/

## AI industry

- **Epoch AI** — https://epoch.ai/data — Notable AI models (1102 rows),
  large-scale AI models (538), ML hardware (183), AI supercomputers (482).
  CC BY 4.0.
- **Stanford AI Index** — https://hai.stanford.edu/ai-index (referenced; not
  machine-downloaded in this pipeline).
- **arXiv** — https://arxiv.org/ — primary technical references
  (AlexNet 2012, Attention Is All You Need 2017, GPT-3 2020, DeepSeek-R1 2025).
- **OpenAI, Microsoft news releases** — official corporate announcements of
  ChatGPT launch, Microsoft–OpenAI partnership, Stargate.

## Chinese developer filings (reference only)

- **HKEXnews** — https://www.hkexnews.hk/ — each developer's search URL is
  stored in `data/evidence/china_developers.json`. Three specific filings
  verified reachable at authoring time (Evergrande default notice 2021-12-03;
  Sunac restructuring 2023-09-20; Longfor 2023 annual report).

## Legal / regulatory

- **Public Law 107-204 (Sarbanes-Oxley)** —
  https://www.congress.gov/107/plaws/publ204/PLAW-107publ204.pdf
- **Public Law 111-203 (Dodd-Frank)** —
  https://www.congress.gov/111/plaws/publ203/PLAW-111publ203.pdf
- **Regulation (EU) 2024/1689 — AI Act** —
  https://eur-lex.europa.eu/eli/reg/2024/1689/oj
- **US BIS — advanced computing export controls** —
  https://www.bis.gov/
