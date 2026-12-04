# Data dictionary

Canonical identifiers used across the research pipeline and the frontend
exports.

## Series identifiers

### FRED series (see `research/config/series.py:FRED_SERIES`)

| Series ID       | Description                                          | Units   | Freq | Chapters |
|-----------------|------------------------------------------------------|---------|------|----------|
| NASDAQCOM       | NASDAQ Composite Index                              | Index   | D    | dotcom, ai |
| SP500           | S&P 500 (FRED copy, last 10 years)                  | Index   | D    | ai, housing |
| FEDFUNDS        | Federal Funds Effective Rate                         | %       | M    | dotcom, housing, ai |
| UNRATE          | US Unemployment Rate                                 | %       | M    | dotcom, housing, ai |
| GDPC1           | US Real GDP (chained 2017 USD)                       | Billions| Q    | all |
| INDPRO          | Industrial Production Index                          | Index   | M    | housing, ai |
| CPIAUCSL        | CPI All Urban Consumers: All Items                   | Index   | M    | all |
| M2SL            | M2 Money Supply                                      | Billions| M    | dotcom, ai |
| CSUSHPINSA      | Case-Shiller US National Home Price Index            | Index   | M    | housing |
| MORTGAGE30US    | 30-year fixed mortgage average                       | %       | W    | housing |
| DRSFRMACBS      | Delinquency rate on single-family residential loans  | %       | Q    | housing |
| TDSP            | Household debt-service payments / DPI                | %       | Q    | housing |
| TOTBKCR         | Bank credit, all commercial banks                    | Billions| W    | housing |
| VIXCLS          | CBOE Volatility Index: VIX                          | Index   | D    | all |
| WALCL           | Federal Reserve Total Assets                        | Millions| W    | housing, ai |
| HOUST           | Housing Starts: Total New Privately Owned            | Thousands| M   | housing |
| BAMLH0A0HYM2    | ICE BofA US High-Yield OAS (restricted on free endpoint) | % | D | housing, ai |

### World Bank indicators

Each code resolves at `https://api.worldbank.org/v2/country/all/indicator/<code>`.

| Indicator           | Description                                       |
|---------------------|---------------------------------------------------|
| NY.GDP.MKTP.KD.ZG   | GDP growth (annual %)                             |
| NY.GDP.MKTP.CD      | GDP (current US$)                                 |
| SL.UEM.TOTL.ZS      | Unemployment, total (% of labour force, ILO)      |
| FP.CPI.TOTL.ZG      | Inflation, CPI (annual %)                         |
| FS.AST.PRVT.GD.ZS   | Domestic credit to private sector (% of GDP)      |
| BX.KLT.DINV.CD.WD   | FDI net inflows (BoP, current US$)                |
| NE.EXP.GNFS.CD      | Exports of goods and services (current US$)       |
| NE.IMP.GNFS.CD      | Imports of goods and services (current US$)       |
| CM.MKT.LCAP.CD      | Market capitalization of listed domestic firms    |
| FB.AST.NPER.ZS      | Non-performing loans to gross loans (%)           |

### BIS datasets

Available as parquet under `data/processed/global/bis_<id>.parquet`.

| Local ID                 | BIS Dataflow      |
|--------------------------|-------------------|
| credit_gap               | WS_CREDIT_GAP 1.0 |
| residential_prices       | WS_SPP 1.0        |
| total_credit             | WS_TC 2.0         |
| debt_service_ratio       | WS_DSR 1.0        |
| policy_rates             | WS_CBPOL 1.0      |
| central_bank_total_assets| WS_CBTA 1.0       |
| global_liquidity         | WS_GLI 1.0        |

Key schema fields (BIS SDMX CSV 2.0): `STRUCTURE`, `STRUCTURE_ID`, `FREQ`,
`TIME_PERIOD`, `OBS_VALUE`, plus dataset-specific dimensions. For
`WS_CREDIT_GAP` the key dimensions are `BORROWERS_CTY` (country), `TC_BORROWERS`
(P = private non-financial sector), `TC_LENDERS` (A = all), `CG_DTYPE`
(A=actual ratio, B=trend, C=gap). For `WS_SPP` key dimensions are `REF_AREA`
(country), `VALUE` (N=nominal, R=real), `UNIT_MEASURE` (628=index).

### SEC corporate panel metrics

Column names in `data/processed/global/corporate_annual_panel.parquet`:

| Column              | Source concept (priority order)                                 |
|---------------------|-----------------------------------------------------------------|
| revenue             | Revenues → RevenueFromContract* → SalesRevenueNet               |
| cost_of_revenue     | CostOfRevenue                                                   |
| gross_profit        | GrossProfit                                                     |
| operating_income    | OperatingIncomeLoss                                             |
| net_income          | NetIncomeLoss                                                   |
| total_assets        | Assets                                                          |
| total_liabilities   | Liabilities                                                     |
| stockholders_equity | StockholdersEquity                                              |
| long_term_debt      | LongTermDebtNoncurrent → LongTermDebt                           |
| short_term_borrowings | ShortTermBorrowings                                           |
| cash_and_equivalents| CashAndCashEquivalentsAtCarryingValue                            |
| operating_cash_flow | NetCashProvidedByUsedInOperatingActivities                      |
| capex               | PaymentsToAcquireProductiveAssets → PaymentsToAcquirePropertyPlantAndEquipment |
| interest_expense    | InterestExpense                                                 |
| inventory           | InventoryNet                                                    |
| shares_outstanding  | CommonStockSharesOutstanding                                    |
| rd_expense          | ResearchAndDevelopmentExpense                                   |

Derived columns:

- gross_margin = gross_profit / revenue
- operating_margin = operating_income / revenue
- net_margin = net_income / revenue
- free_cash_flow = operating_cash_flow − capex
- debt_to_equity = (long_term_debt | short_term_borrowings) / stockholders_equity
- debt_to_assets = (long_term_debt + short_term_borrowings) / total_assets
- cash_to_debt = cash_and_equivalents / long_term_debt
- interest_coverage = operating_income / interest_expense
- capex_to_revenue = capex / revenue
- revenue_yoy, net_income_yoy, capex_yoy, ocf_yoy = within-ticker pct_change

### Chinese developers (HKEX stock codes)

| id             | Name                                 | Stock |
|----------------|--------------------------------------|-------|
| evergrande     | China Evergrande Group               | 3333  |
| country_garden | Country Garden Holdings              | 2007  |
| vanke_h        | China Vanke Co., Ltd. (H-shares)     | 2202  |
| sunac          | Sunac China Holdings                 | 1918  |
| coli           | China Overseas Land & Investment     | 0688  |
| longfor        | Longfor Group Holdings               | 0960  |

## Event categories

Used on timeline events:
`formation`, `expansion`, `warning`, `trigger`, `collapse`, `transmission`,
`intervention`, `recovery`, `current`.
