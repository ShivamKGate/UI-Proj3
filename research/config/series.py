"""Canonical series/indicator lists per data source. Centralised so pipeline and docs stay in sync."""

# FRED CSV endpoint: https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES_ID>
# Each entry: series_id -> (description, unit hint, frequency hint, which chapters use it)
FRED_SERIES: dict[str, dict] = {
    "NASDAQCOM":   {"description": "NASDAQ Composite Index",                            "units": "Index",     "frequency": "D",  "chapters": ["dotcom", "ai"]},
    "SP500":       {"description": "S&P 500 (FRED copy, last 10 years)",                "units": "Index",     "frequency": "D",  "chapters": ["ai", "housing"]},
    "FEDFUNDS":    {"description": "Federal Funds Effective Rate",                       "units": "Percent",   "frequency": "M",  "chapters": ["dotcom", "housing", "ai"]},
    "UNRATE":      {"description": "US Unemployment Rate",                               "units": "Percent",   "frequency": "M",  "chapters": ["dotcom", "housing", "ai"]},
    "GDPC1":       {"description": "US Real GDP (chained 2017 USD)",                     "units": "Billions",  "frequency": "Q",  "chapters": ["dotcom", "housing", "ai"]},
    "INDPRO":      {"description": "Industrial Production Index",                        "units": "Index",     "frequency": "M",  "chapters": ["housing", "ai"]},
    "CPIAUCSL":    {"description": "CPI for All Urban Consumers: All Items",             "units": "Index",     "frequency": "M",  "chapters": ["dotcom", "housing", "ai"]},
    "M2SL":        {"description": "M2 Money Supply",                                    "units": "Billions",  "frequency": "M",  "chapters": ["dotcom", "ai"]},
    "CSUSHPINSA":  {"description": "Case-Shiller US National Home Price Index",          "units": "Index",     "frequency": "M",  "chapters": ["housing"]},
    "MORTGAGE30US":{"description": "30-Year Fixed Mortgage Average",                     "units": "Percent",   "frequency": "W",  "chapters": ["housing"]},
    "DRSFRMACBS":  {"description": "Delinquency Rate on Single-Family Residential Mortgages", "units": "Percent", "frequency": "Q", "chapters": ["housing"]},
    "TDSP":        {"description": "Household Debt Service Payments as % of DPI",        "units": "Percent",   "frequency": "Q",  "chapters": ["housing"]},
    "TOTBKCR":     {"description": "Bank Credit, All Commercial Banks",                  "units": "Billions",  "frequency": "W",  "chapters": ["housing"]},
    "VIXCLS":      {"description": "CBOE Volatility Index: VIX",                         "units": "Index",     "frequency": "D",  "chapters": ["dotcom", "housing", "ai"]},
    "WALCL":       {"description": "Federal Reserve Total Assets",                       "units": "Millions",  "frequency": "W",  "chapters": ["housing", "ai"]},
    "HOUST":       {"description": "Housing Starts: Total New Privately Owned",          "units": "Thousands", "frequency": "M",  "chapters": ["housing"]},
    "BAMLH0A0HYM2":{"description": "ICE BofA US High Yield Index Option-Adjusted Spread","units": "Percent",   "frequency": "D",  "chapters": ["housing", "ai"]},
}

# World Bank indicators. Each: code -> description, chapters.
WORLD_BANK_INDICATORS: dict[str, dict] = {
    "NY.GDP.MKTP.KD.ZG": {"description": "GDP growth (annual %)",                                "chapters": ["dotcom", "housing", "china_property", "ai"]},
    "NY.GDP.MKTP.CD":    {"description": "GDP (current US$)",                                    "chapters": ["dotcom", "housing", "china_property", "ai"]},
    "SL.UEM.TOTL.ZS":    {"description": "Unemployment, total (% of total labor force, ILO)",   "chapters": ["dotcom", "housing", "china_property"]},
    "FP.CPI.TOTL.ZG":    {"description": "Inflation, consumer prices (annual %)",                "chapters": ["dotcom", "housing", "china_property", "ai"]},
    "FS.AST.PRVT.GD.ZS": {"description": "Domestic credit to private sector (% of GDP)",        "chapters": ["housing", "china_property"]},
    "BX.KLT.DINV.CD.WD": {"description": "Foreign direct investment, net inflows (BoP, current US$)", "chapters": ["china_property", "ai"]},
    "NE.EXP.GNFS.CD":    {"description": "Exports of goods and services (current US$)",         "chapters": ["housing", "china_property"]},
    "NE.IMP.GNFS.CD":    {"description": "Imports of goods and services (current US$)",         "chapters": ["housing", "china_property"]},
    "CM.MKT.LCAP.CD":    {"description": "Market capitalization of listed domestic companies (current US$)", "chapters": ["dotcom", "ai"]},
    "FB.AST.NPER.ZS":    {"description": "Bank nonperforming loans to total gross loans (%)",   "chapters": ["housing", "china_property"]},
}

# SEC company universe. CIKs are the authoritative SEC identifiers. Sourced from SEC company_tickers.json.
# Each entry: ticker -> (CIK, company name, chapter).
SEC_COMPANIES: dict[str, dict] = {
    # --- Dot-com ---
    "AMZN":  {"cik": "0001018724", "name": "Amazon.com, Inc.",         "chapter": "dotcom"},
    "CSCO":  {"cik": "0000858877", "name": "Cisco Systems, Inc.",      "chapter": "dotcom"},
    "MSFT":  {"cik": "0000789019", "name": "Microsoft Corporation",     "chapter": "dotcom"},
    "INTC":  {"cik": "0000050863", "name": "Intel Corporation",         "chapter": "dotcom"},
    # Yahoo was acquired; CIK 1011006 for legacy filings
    "YHOO":  {"cik": "0001011006", "name": "Yahoo! Inc. (legacy)",      "chapter": "dotcom"},
    # --- Global financial crisis ---
    "AIG":   {"cik": "0000005272", "name": "American International Group", "chapter": "housing"},
    "C":     {"cik": "0000831001", "name": "Citigroup Inc.",            "chapter": "housing"},
    "GS":    {"cik": "0000886982", "name": "Goldman Sachs Group",       "chapter": "housing"},
    "FNMA":  {"cik": "0000310522", "name": "Federal National Mortgage Association (Fannie Mae)", "chapter": "housing"},
    "FMCC":  {"cik": "0001026214", "name": "Federal Home Loan Mortgage Corp (Freddie Mac)",      "chapter": "housing"},
    # Lehman Brothers Holdings Inc. — CIK 0000806085; may be delisted but historical facts are archived
    "LEH":   {"cik": "0000806085", "name": "Lehman Brothers Holdings (historical)", "chapter": "housing"},
    # Bear Stearns — CIK 0000777001
    "BSC":   {"cik": "0000777001", "name": "Bear Stearns Companies (historical)",    "chapter": "housing"},
    # Washington Mutual — CIK 0000933136
    "WAMU":  {"cik": "0000933136", "name": "Washington Mutual, Inc. (historical)",   "chapter": "housing"},
    # Countrywide Financial — CIK 0000025191
    "CFC":   {"cik": "0000025191", "name": "Countrywide Financial Corp (historical)","chapter": "housing"},
    # --- AI ---
    "NVDA":  {"cik": "0001045810", "name": "NVIDIA Corporation",        "chapter": "ai"},
    "GOOGL": {"cik": "0001652044", "name": "Alphabet Inc.",             "chapter": "ai"},
    "META":  {"cik": "0001326801", "name": "Meta Platforms, Inc.",      "chapter": "ai"},
    "AMD":   {"cik": "0000002488", "name": "Advanced Micro Devices",    "chapter": "ai"},
    "AVGO":  {"cik": "0001730168", "name": "Broadcom Inc.",             "chapter": "ai"},
    "ORCL":  {"cik": "0001341439", "name": "Oracle Corporation",        "chapter": "ai"},
    # TSMC files 20-F — CIK 1046179
    "TSM":   {"cik": "0001046179", "name": "Taiwan Semiconductor Mfg Co", "chapter": "ai"},
}

# A compact set of financial XBRL concepts (US-GAAP) we care about.
US_GAAP_CONCEPTS: dict[str, str] = {
    "Revenues": "Total revenue",
    "RevenueFromContractWithCustomerExcludingAssessedTax": "Revenue (post-ASC 606)",
    "SalesRevenueNet": "Net sales (pre-ASC 606)",
    "CostOfRevenue": "Cost of revenue",
    "GrossProfit": "Gross profit",
    "OperatingIncomeLoss": "Operating income",
    "NetIncomeLoss": "Net income",
    "Assets": "Total assets",
    "Liabilities": "Total liabilities",
    "StockholdersEquity": "Stockholders' equity",
    "LongTermDebtNoncurrent": "Long-term debt (noncurrent)",
    "LongTermDebt": "Long-term debt",
    "ShortTermBorrowings": "Short-term borrowings",
    "CashAndCashEquivalentsAtCarryingValue": "Cash and cash equivalents",
    "NetCashProvidedByUsedInOperatingActivities": "Operating cash flow",
    "PaymentsToAcquirePropertyPlantAndEquipment": "Capital expenditure",
    "PaymentsToAcquireProductiveAssets": "Capital expenditure (alt)",
    "InterestExpense": "Interest expense",
    "InventoryNet": "Inventory",
    "CommonStockSharesOutstanding": "Common shares outstanding",
    "ResearchAndDevelopmentExpense": "R&D expense",
}

# Chinese developer public filings — primary source is HKEXnews. We record stock codes rather than scraping.
# Each: code -> (name, exchange, stock_code, chapter).
CHINA_DEVELOPERS: dict[str, dict] = {
    "evergrande":   {"name": "China Evergrande Group",             "exchange": "HKEX", "stock_code": "3333", "chapter": "china_property"},
    "country_garden":{"name": "Country Garden Holdings",           "exchange": "HKEX", "stock_code": "2007", "chapter": "china_property"},
    "vanke_h":      {"name": "China Vanke Co., Ltd. (H-shares)",   "exchange": "HKEX", "stock_code": "2202", "chapter": "china_property"},
    "sunac":        {"name": "Sunac China Holdings",               "exchange": "HKEX", "stock_code": "1918", "chapter": "china_property"},
    "coli":         {"name": "China Overseas Land & Investment",   "exchange": "HKEX", "stock_code": "0688", "chapter": "china_property"},
    "longfor":      {"name": "Longfor Group Holdings",             "exchange": "HKEX", "stock_code": "0960", "chapter": "china_property"},
}
