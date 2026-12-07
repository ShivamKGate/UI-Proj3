# BubbleWatch

An immersive, Apple-inspired interactive documentary about four major economic
bubbles — the dot-com bubble, the global housing crisis, the Chinese property
crisis, and the AI investment boom.

This repository contains the **research and data pipeline** for BubbleWatch
plus the **Svelte + pure WebGL** frontend under `web/` (no Three.js).
The UI consumes JSON datasets under `data/exports/` and does not touch
source filings. See `web/README.md` for the frontend and remaining TODOs.

## Quick start

```bash
python -m venv .venv
.venv/bin/pip install -r research/requirements.txt
.venv/bin/python -m research.pipeline run --chapter all
```

That single command runs everything: collect raw data, process it, run
analyses, produce the frontend JSON exports under `data/exports/`, and run
validation. See `research/pipeline.py` for the sub-commands.

## Repository layout

```
research/
  collectors/          # FRED, World Bank, SEC, BIS, Epoch AI, China reference
  parsers/             # (reserved for PDF-extraction helpers)
  analysis/            # drawdown, corporate panel, change points, economic impact
  evidence/            # curated chapter timelines + build script
  validation/          # end-to-end checks (schema, sizes, coverage)
  config/              # canonical series/indicator/company lists
  pipeline.py          # CLI entrypoint
  export.py            # generates data/exports/
  common.py            # shared HTTP, manifests, paths
data/
  raw/                 # gitignored download cache
  processed/           # compressed parquet
  evidence/            # chapter events
  exports/             # frontend-ready JSON (committed)
  manifests/           # one manifest JSON per collector + validation_report
docs/research/         # methodology, data dictionary, sources, limitations, ai usage
```

## Documentation

- `docs/research/methodology.md` — design decisions and reproducibility.
- `docs/research/frontend_integration.md` — JSON contract for the teammate.
- `docs/research/data_dictionary.md` — canonical ids for series, indicators,
  concepts, companies.
- `docs/research/sources.md` — annotated primary-source URL list.
- `docs/research/limitations.md` — what's missing and why.
- `docs/research/ai_usage.md` — class-documentation record of AI contributions.

## Sizes (as of last run)

- Exports (shipped to frontend): ~9 MB
- Processed parquet (committed): ~7 MB
- Raw cache (gitignored): ~195 MB

## Licensing

Research code is under the project's academic use. Data redistribution
respects each source's license — see `data/manifests/*.json` for per-dataset
license strings and `docs/research/sources.md` for a summary.
