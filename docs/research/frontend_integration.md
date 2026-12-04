# Frontend Integration Contract

This document is the authoritative description of the JSON files under
`data/exports/`. If you are building the React/Three.js frontend, treat the
schemas below as the source of truth.

## File layout

```
data/exports/
  manifest.json            # inventory of all exported files + sizes
  sources.json             # registry of source organisations (resolves source ids)
  companies.json           # 21 SEC-tracked companies + 6 Chinese developers
  countries.json           # World Bank country + aggregate reference list
  dotcom/
    chapter.json           # chapter narrative + sections
    timeline.json          # historical events
    nasdaq_vs_fed_funds.json
    nasdaq_drawdown.json
    nasdaq_rolling_vol.json
    corporate_revenue_dotcom.json
  housing/
    chapter.json
    timeline.json
    fed_funds_and_mortgage.json
    case_shiller_index.json
    mortgage_delinquencies.json
    fed_balance_sheet.json
    bank_leverage_pre_crisis.json
    gdp_unemployment_change.json
  china_property/
    chapter.json
    timeline.json
    china_credit_gap.json
    china_property_prices.json
  ai/
    chapter.json
    timeline.json
    nvda_revenue.json
    hyperscaler_capex.json
    hyperscaler_fcf.json
    hyperscaler_capex_to_revenue.json
    ai_model_compute_over_time.json
  comparison/
    normalized_boom_comparison.json
```

## JSON schema (informal)

### `chapter.json`

```ts
type Chapter = {
  chapter: 'dotcom' | 'housing' | 'china_property' | 'ai' | 'comparison';
  generated_at: string;        // ISO UTC
  title: string;
  subtitle: string;
  period: { start: string; end: string | null };
  intro: string;
  sections: Array<{ id: string; heading: string; chart: string /* chart_id */ }>;
  caveats: string[];
};
```

### `timeline.json`

```ts
type Timeline = {
  chapter: string;
  generated_at: string;
  event_count: number;
  events: Array<{
    id: string;
    date: string;                          // ISO date (may be approximate)
    date_precision: 'day'|'month'|'quarter'|'year';
    title: string;
    description: string;
    category: 'formation'|'expansion'|'warning'|'trigger'|'collapse'|'transmission'|'intervention'|'recovery'|'current';
    countries: string[];
    companies: string[];
    related_indicators: string[];
    significance: 'low'|'medium'|'high';
    sources: Array<{ title: string; url: string; publisher: string }>;
    verification: 'verified' | 'needs_review';
    notes?: string;
  }>;
};
```

### Chart files (all other `*.json` under a chapter folder)

```ts
type Chart = {
  chart_id: string;
  chapter: string;
  title: string;
  description: string;
  type: 'line'|'bar'|'scatter'|'area_overlay';
  x_axis: { name: string; unit?: string; type: 'temporal'|'quantitative'|'nominal' };
  y_axis: { name: string; unit?: string; type: 'temporal'|'quantitative'|'nominal'; log_scale?: boolean };
  frequency?: 'D'|'W'|'M'|'Q'|'A';
  series: Array<{ id: string; label: string; unit?: string; base_date?: string; actual_base_date?: string }>;
  observations: Array<{ series_id: string; x: string|number; y: number|null; [k: string]: unknown }>;
  // Some chart types include:
  animation_normalized?: Array<{ series_id: string; x: string|number; y_norm: number|null }>;
  metrics?: Record<string, unknown>;      // e.g., drawdown metrics
  sources: string[];                       // resolve against sources.json
  methodology: string;
  last_updated: string;
  missing_values?: number;
};
```

### `sources.json`

```ts
type Sources = {
  generated_at: string;
  sources: Record<string, { name: string; url: string; license: string }>;
};
```

### `companies.json`

```ts
type Companies = {
  generated_at: string;
  count: number;
  companies: Array<{
    id: string;
    ticker?: string;     // SEC universe
    cik?: string;        // SEC universe
    stock_code?: string; // HKEX universe
    exchange?: string;   // HKEX universe
    name: string;
    chapter: string;
  }>;
};
```

## Animation hints

Where a chart carries `animation_normalized`, each series is independently
scaled to `[0, 1]` via `(v - min) / (max - min)`. These are the values to drive
Three.js / GSAP tweens (bubble size, particle fragmentation, etc.). The raw
values are always kept under `observations` for accurate axis labelling and
tooltips.

## Caveats & data gaps

- **BAMLH0A0HYM2** (high-yield spread) is restricted to the trailing few years
  on the free FRED endpoint. For dot-com-era credit stress, cite the FCIC
  Report instead.
- **Chinese developer financials** are not downloaded in bulk. The data bundle
  references HKEXnews URLs. If you need a specific developer's P&L, follow the
  URL and read the PDF.
- **Private AI companies** (OpenAI, Anthropic) have no SEC filings. Third-party
  valuation estimates are referenced in the AI chapter's timeline rather than
  presented as audited financials.
- **SP500** on FRED only covers the trailing decade. For longer histories,
  `NASDAQCOM` is used as the tech-weighted US-market proxy.

## Loading pattern (recommended)

```ts
const manifest = await fetch('/exports/manifest.json').then(r => r.json());
const chapter   = await fetch('/exports/dotcom/chapter.json').then(r => r.json());
const timeline  = await fetch('/exports/dotcom/timeline.json').then(r => r.json());
const chart     = await fetch(`/exports/dotcom/${chapter.sections[0].chart}.json`).then(r => r.json());
```

Charts are independent files so the browser can lazy-load them per scene.
