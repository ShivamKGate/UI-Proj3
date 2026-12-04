# AI usage log (class documentation requirement)

This file records what was done by Claude (an AI assistant) and what remains
subject to human verification.

## What Claude generated

- All Python code under `research/` (collectors, analysis modules, exports,
  validation, pipeline CLI). Each file was written to the user's
  specifications in a single session on 2026-12-03.
- All chapter narratives (`chapter.json` intros), `docs/research/*.md`
  documentation, and the curated timelines in
  `research/evidence/timelines.py`.
- The reference registry of Chinese developer HKEXnews URLs
  (`data/evidence/china_developers.json`) was AI-authored; the three
  verified URLs were then checked by automated HEAD requests, and the seven
  URLs that failed verification were removed rather than left as dead links.

## What was collected automatically

- All raw data under `data/raw/` was fetched from public APIs/CSV endpoints.
  The pipeline's SHA-256 checksums in `data/manifests/*.json` identify each
  file.
- Corporate panel values were extracted from SEC XBRL companyfacts (public
  government data); no AI inference was involved in the numeric values.

## What requires human verification

1. **Timeline sources with `verification: needs_review`** — a human researcher
   should confirm these URLs still point to the intended primary documents and
   replace any that have moved. Current list: housing-hsbc-warning,
   china-shadow-banking-2013, china-pboc-cut-2022, china-stimulus-2024.

2. **Timeline narrative text** — each event's short `description` is factual to
   the best of the AI's knowledge, but non-primary details (e.g. exact fund
   names, exact dollar amounts) should be cross-read against the cited primary
   source before being quoted in the final documentary.

3. **Chapter intros** — the written intros are essayistic; a human should edit
   them for voice and audit any specific numbers (e.g., "$5 trillion erased")
   against the chart data.

4. **Metric priority lists** — Claude chose which US-GAAP concept wins for each
   canonical metric (`research/analysis/corporate.py`, `METRIC_PRIORITY`). The
   spot-check in `research/validation/checks.py` verifies NVDA FY24 revenue
   and AMZN FY20 net income, but broader sanity-checks against each company's
   10-K are a reasonable next step.

## How AI contributed to the project

- **Research scope** was specified by the user; Claude translated it into a
  concrete repo structure, collector set, and schema.
- **Code implementation**: Claude wrote and ran all pipeline code. Where
  defaults were wrong (e.g., SEC dedup losing form-distinct rows; polars
  schema inference failing on sparse WB values), Claude identified and fixed
  the bug mid-run.
- **No numeric generation**: Every financial figure in the exports comes from
  a cited public source. Claude did not synthesise financial data.

## What Claude explicitly declined to do

- Did not fabricate HKEXnews document URLs when the guessed accession pattern
  failed to resolve. Seven initially proposed URLs were removed from the
  registry when they 404'd on verification.
- Did not include speculative "collapse" or forecast events in the AI
  chapter.
- Did not scrape sites with restrictive TOS.

## Reproducibility

Every claim in the pipeline can be regenerated from scratch with:

```bash
python -m research.pipeline run --chapter all
```
