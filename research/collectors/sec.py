"""Collect SEC company facts (XBRL) and submission metadata via data.sec.gov.

SEC fair-access policy requires:
  - Descriptive User-Agent with contact info (set in research.common)
  - <= 10 requests/second (we rate-limit to 6/s to be polite)

Endpoints:
  - https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json
  - https://data.sec.gov/submissions/CIK##########.json

Older filings (pre-2009) predate XBRL. For those issuers companyfacts may be missing or
sparse — we record the gap in the manifest rather than silently dropping them.
Public Domain (US government work); redistribution permitted.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import polars as pl

from research.common import (
    DATA_PROCESSED,
    DATA_RAW,
    Manifest,
    ManifestEntry,
    build_session,
    ensure_dir,
    now_iso,
    sha256_bytes,
)
from research.config.series import SEC_COMPANIES, US_GAAP_CONCEPTS

SEC_FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
SEC_SUB_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
RAW_DIR = DATA_RAW / "sec"
OUT_FACTS = DATA_PROCESSED / "global" / "sec_financials.parquet"
OUT_FILINGS = DATA_PROCESSED / "global" / "sec_filings.parquet"


def fetch_json(session, url: str, timeout: int = 90) -> dict | None:
    r = session.get(url, timeout=timeout)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()


def _pad_cik(cik: str) -> str:
    """CIKs on data.sec.gov are 10-digit zero-padded."""
    return str(int(cik)).zfill(10)


def _extract_concepts(facts_json: dict, wanted: dict[str, str]) -> list[dict]:
    """Flatten the nested companyfacts payload into (concept, period, value, unit, filing) rows.

    Only concepts in `wanted` are retained. Both us-gaap and ifrs-full taxonomies are scanned.
    """
    out: list[dict] = []
    facts = facts_json.get("facts", {}) if isinstance(facts_json, dict) else {}
    cik = facts_json.get("cik")
    entity = facts_json.get("entityName")
    for taxonomy_name, taxonomy in facts.items():
        if taxonomy_name not in {"us-gaap", "ifrs-full", "dei"}:
            continue
        for concept, payload in taxonomy.items():
            if concept not in wanted and taxonomy_name != "dei":
                continue
            units = payload.get("units", {})
            for unit, obs in units.items():
                for entry in obs:
                    out.append({
                        "cik": cik,
                        "entity": entity,
                        "taxonomy": taxonomy_name,
                        "concept": concept,
                        "unit": unit,
                        "value": entry.get("val"),
                        "fy": entry.get("fy"),
                        "fp": entry.get("fp"),
                        "form": entry.get("form"),
                        "start": entry.get("start"),
                        "end": entry.get("end"),
                        "filed": entry.get("filed"),
                        "accn": entry.get("accn"),
                        "frame": entry.get("frame"),
                    })
    return out


def _summarize_filings(sub_json: dict) -> list[dict]:
    """Flatten recent submissions into rows with accession numbers, form types, and filing URLs."""
    out: list[dict] = []
    if not isinstance(sub_json, dict):
        return out
    cik = sub_json.get("cik")
    name = sub_json.get("name")
    recent = sub_json.get("filings", {}).get("recent", {})
    if not recent:
        return out
    keys = ["accessionNumber", "form", "filingDate", "reportDate", "primaryDocument", "primaryDocDescription", "size", "isXBRL", "isInlineXBRL"]
    # The recent block provides parallel arrays.
    n = len(recent.get("accessionNumber", []))
    for i in range(n):
        row = {k: recent[k][i] if k in recent and i < len(recent[k]) else None for k in keys}
        accn_nodash = (row.get("accessionNumber") or "").replace("-", "")
        row["cik"] = cik
        row["entity"] = name
        if accn_nodash:
            row["filing_url"] = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accn_nodash}/{row.get('primaryDocument')}" if row.get("primaryDocument") else None
            row["index_url"] = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accn_nodash}/"
        out.append(row)
    return out


def collect(companies: dict | None = None, force: bool = False) -> dict:
    companies = companies or SEC_COMPANIES
    ensure_dir(RAW_DIR)
    ensure_dir(OUT_FACTS.parent)
    session = build_session(rate_per_sec=6.0)
    manifest = Manifest("sec")

    facts_frames: list[pl.DataFrame] = []
    filings_frames: list[pl.DataFrame] = []
    failed: list[tuple[str, str]] = []
    companies_summary: list[dict] = []

    for ticker, meta in companies.items():
        cik = _pad_cik(meta["cik"])
        facts_raw_path = RAW_DIR / f"CIK{cik}_facts.json"
        subs_raw_path = RAW_DIR / f"CIK{cik}_submissions.json"

        print(f"  {ticker} ({meta['name']}) CIK={cik}", flush=True)

        # --- Submissions ---
        try:
            if subs_raw_path.exists() and not force:
                sub_json = json.loads(subs_raw_path.read_text())
            else:
                sub_json = fetch_json(session, SEC_SUB_URL.format(cik=cik))
                if sub_json is not None:
                    subs_raw_path.write_text(json.dumps(sub_json))
        except Exception as e:  # noqa: BLE001
            sub_json = None
            failed.append((f"{ticker}:submissions", str(e)))
            print(f"    submissions failed: {e}", flush=True)

        sub_rows = _summarize_filings(sub_json) if sub_json else []
        n_filings = len(sub_rows)
        if sub_rows:
            filings_frames.append(pl.DataFrame(sub_rows, infer_schema_length=1000))

        # --- Companyfacts ---
        try:
            if facts_raw_path.exists() and not force:
                facts_json = json.loads(facts_raw_path.read_text())
            else:
                facts_json = fetch_json(session, SEC_FACTS_URL.format(cik=cik))
                if facts_json is not None:
                    facts_raw_path.write_text(json.dumps(facts_json))
        except Exception as e:  # noqa: BLE001
            facts_json = None
            failed.append((f"{ticker}:facts", str(e)))
            print(f"    facts failed: {e}", flush=True)

        n_facts = 0
        xbrl_available = False
        if facts_json:
            xbrl_available = True
            rows = _extract_concepts(facts_json, US_GAAP_CONCEPTS)
            # Tag with ticker/chapter for downstream filtering.
            for r in rows:
                r["ticker"] = ticker
                r["chapter"] = meta["chapter"]
            if rows:
                facts_frames.append(pl.DataFrame(rows, infer_schema_length=2000))
            n_facts = len(rows)

        print(f"    filings: {n_filings}  xbrl concept-rows: {n_facts}  xbrl_available: {xbrl_available}", flush=True)

        companies_summary.append({
            "ticker": ticker,
            "cik": cik,
            "name": meta["name"],
            "chapter": meta["chapter"],
            "filings": n_filings,
            "xbrl_concept_rows": n_facts,
            "xbrl_available": xbrl_available,
        })

        if facts_raw_path.exists():
            manifest.upsert(
                f"{ticker}:facts",
                ManifestEntry(
                    source="SEC data.sec.gov companyfacts",
                    series_or_id=f"{ticker}:facts",
                    url=SEC_FACTS_URL.format(cik=cik),
                    local_path=str(facts_raw_path.relative_to(facts_raw_path.parents[2])),
                    retrieved_at=now_iso(),
                    description=f"XBRL company facts for {meta['name']} (CIK {cik})",
                    record_count=n_facts,
                    file_size_bytes=facts_raw_path.stat().st_size,
                    license="Public Domain (US government work)",
                    sha256=sha256_bytes(facts_raw_path.read_bytes()),
                    extra={"chapter": meta["chapter"], "cik": cik, "xbrl_available": xbrl_available},
                ),
            )
        if subs_raw_path.exists():
            manifest.upsert(
                f"{ticker}:submissions",
                ManifestEntry(
                    source="SEC data.sec.gov submissions",
                    series_or_id=f"{ticker}:submissions",
                    url=SEC_SUB_URL.format(cik=cik),
                    local_path=str(subs_raw_path.relative_to(subs_raw_path.parents[2])),
                    retrieved_at=now_iso(),
                    description=f"Submission metadata for {meta['name']} (CIK {cik})",
                    record_count=n_filings,
                    file_size_bytes=subs_raw_path.stat().st_size,
                    license="Public Domain (US government work)",
                    sha256=sha256_bytes(subs_raw_path.read_bytes()),
                    extra={"chapter": meta["chapter"], "cik": cik},
                ),
            )

    if facts_frames:
        facts = pl.concat(facts_frames, how="vertical_relaxed")
        # Dedup must preserve distinct spans (annual vs quarterly) that share an end date,
        # AND distinct form types (10-K vs 10-Q vs DEF 14A) — a proxy statement restating
        # a prior-year number must not displace the authoritative 10-K.
        facts = facts.sort(["ticker", "concept", "unit", "start", "end", "form", "filed"]).unique(
            subset=["ticker", "concept", "unit", "start", "end", "form"], keep="last", maintain_order=True
        )
        facts.write_parquet(OUT_FACTS, compression="zstd")
        print(f"\nWrote {OUT_FACTS} ({OUT_FACTS.stat().st_size // 1024} KB, {len(facts):,} rows)")

    if filings_frames:
        filings = pl.concat(filings_frames, how="vertical_relaxed")
        filings.write_parquet(OUT_FILINGS, compression="zstd")
        print(f"Wrote {OUT_FILINGS} ({OUT_FILINGS.stat().st_size // 1024} KB, {len(filings):,} rows)")

    manifest.save()
    return {
        "companies_total": len(companies),
        "companies_summary": companies_summary,
        "failed": failed,
        "facts_parquet": str(OUT_FACTS) if facts_frames else None,
        "filings_parquet": str(OUT_FILINGS) if filings_frames else None,
        "manifest_path": str(manifest.path),
    }


if __name__ == "__main__":
    force = "--force" in sys.argv
    t0 = time.time()
    summary = collect(force=force)
    print("\nSEC summary:")
    for k, v in summary.items():
        if k == "companies_summary":
            continue
        print(f"  {k}: {v}")
    print("  companies:")
    for c in summary["companies_summary"]:
        print(f"    {c['ticker']:<6} filings={c['filings']:<4} xbrl_rows={c['xbrl_concept_rows']:<6} xbrl_available={c['xbrl_available']}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
