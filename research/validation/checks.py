"""End-to-end validation across exports, evidence, processed datasets, and size budgets.

Produces a JSON report under data/manifests/validation_report.json.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import polars as pl

from research.common import (
    DATA_EVIDENCE,
    DATA_EXPORTS,
    DATA_MANIFESTS,
    DATA_PROCESSED,
    DATA_RAW,
    REPO_ROOT,
    ensure_dir,
    now_iso,
    read_json,
    write_json,
)

SIZE_BUDGET_MB = {
    "exports_total":      20,
    "data_processed":    200,
    "data_raw":          250,  # raw is gitignored but budget prevents runaway downloads
    "repo_tracked":      500,
}

MAX_TRACKED_FILE_MB = 50


def _mb(n: int) -> float:
    return round(n / (1024 * 1024), 2)


def _dir_size(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def check_exports_valid_json() -> dict:
    issues = []
    files = list(DATA_EXPORTS.rglob("*.json"))
    for f in files:
        try:
            json.loads(f.read_text())
        except json.JSONDecodeError as e:
            issues.append({"file": str(f.relative_to(REPO_ROOT)), "error": str(e)})
    return {"files_checked": len(files), "invalid": issues}


def check_export_schema() -> dict:
    """Light schema check: every chart file has chart_id, chapter, type, sources, methodology."""
    issues = []
    for f in DATA_EXPORTS.rglob("*.json"):
        if f.name in {"manifest.json", "sources.json", "companies.json", "countries.json"} or f.name in {"chapter.json", "timeline.json"}:
            continue
        j = json.loads(f.read_text())
        for req in ["chart_id", "chapter", "title", "type", "sources", "methodology"]:
            if req not in j:
                issues.append({"file": str(f.relative_to(REPO_ROOT)), "missing": req})
    return {"issues": issues}


def check_sources_resolve() -> dict:
    """Every source id referenced in chart files must exist in sources.json."""
    sources = read_json(DATA_EXPORTS / "sources.json")["sources"]
    issues = []
    for f in DATA_EXPORTS.rglob("*.json"):
        if f.name in {"manifest.json", "sources.json", "companies.json", "countries.json", "chapter.json", "timeline.json"}:
            continue
        j = json.loads(f.read_text())
        for s in j.get("sources", []):
            if s not in sources:
                issues.append({"file": str(f.relative_to(REPO_ROOT)), "unresolved_source_id": s})
    return {"issues": issues}


def check_sizes() -> dict:
    sizes = {
        "exports_mb": _mb(_dir_size(DATA_EXPORTS)),
        "processed_mb": _mb(_dir_size(DATA_PROCESSED)),
        "raw_mb": _mb(_dir_size(DATA_RAW)),
    }
    issues = []
    if sizes["exports_mb"] > SIZE_BUDGET_MB["exports_total"]:
        issues.append(f"exports total {sizes['exports_mb']} MB exceeds budget {SIZE_BUDGET_MB['exports_total']} MB")
    if sizes["processed_mb"] > SIZE_BUDGET_MB["data_processed"]:
        issues.append(f"processed {sizes['processed_mb']} MB exceeds budget {SIZE_BUDGET_MB['data_processed']} MB")
    if sizes["raw_mb"] > SIZE_BUDGET_MB["data_raw"]:
        issues.append(f"raw {sizes['raw_mb']} MB exceeds budget {SIZE_BUDGET_MB['data_raw']} MB")

    # Oversized individual tracked files
    oversize = []
    for p in DATA_EXPORTS.rglob("*"):
        if p.is_file() and p.stat().st_size > MAX_TRACKED_FILE_MB * 1024 * 1024:
            oversize.append({"file": str(p.relative_to(REPO_ROOT)), "size_mb": _mb(p.stat().st_size)})
    if oversize:
        issues.append(f"{len(oversize)} exported files exceed {MAX_TRACKED_FILE_MB} MB")

    return {"sizes": sizes, "issues": issues, "oversize_files": oversize}


def check_fred_coverage() -> dict:
    fred = pl.read_parquet(DATA_PROCESSED / "global" / "fred_observations.parquet")
    issues = []
    sids = fred["series_id"].unique().to_list()
    for sid in sids:
        s = fred.filter(pl.col("series_id") == sid).filter(pl.col("value").is_not_null())
        if s.is_empty():
            issues.append({"series": sid, "problem": "all null"})
    return {"series_checked": len(sids), "issues": issues}


def check_evidence_sources_http() -> dict:
    issues = []
    for p in DATA_EVIDENCE.rglob("events.json"):
        j = json.loads(p.read_text())
        for e in j.get("events", []):
            for s in e.get("sources", []):
                url = s.get("url", "")
                if not url.startswith(("http://", "https://")):
                    issues.append({"file": str(p.relative_to(REPO_ROOT)), "event_id": e.get("id"), "bad_url": url})
    return {"issues": issues}


def check_timeline_counts() -> dict:
    out = {}
    for chapter in ["dotcom", "housing", "china_property", "ai"]:
        p = DATA_EVIDENCE / chapter / "events.json"
        if not p.exists():
            out[chapter] = {"missing": True}
            continue
        j = json.loads(p.read_text())
        out[chapter] = {"events": j.get("event_count", 0),
                        "verified": sum(1 for e in j["events"] if e.get("verification") == "verified"),
                        "needs_review": sum(1 for e in j["events"] if e.get("verification") == "needs_review")}
    return out


def check_corporate_panel() -> dict:
    """Spot-check well-known values in the corporate panel."""
    panel = pl.read_parquet(DATA_PROCESSED / "global" / "corporate_annual_panel.parquet")
    checks = []
    # NVDA FY ending Jan 2024 — revenue should be ~ $60.9B.
    nvda = panel.filter((pl.col("ticker") == "NVDA") & (pl.col("fiscal_year_end").cast(pl.Utf8) == "2024-01-28"))
    if not nvda.is_empty():
        rev = float(nvda["revenue"][0] or 0)
        checks.append({"ticker": "NVDA", "fy_end": "2024-01-28", "revenue": rev, "ok": 5.8e10 < rev < 6.5e10})
    # AMZN 2020 net income ~ $21.3B
    amz = panel.filter((pl.col("ticker") == "AMZN") & (pl.col("fiscal_year_end").cast(pl.Utf8) == "2020-12-31"))
    if not amz.is_empty():
        ni = float(amz["net_income"][0] or 0)
        checks.append({"ticker": "AMZN", "fy_end": "2020-12-31", "net_income": ni, "ok": 2.0e10 < ni < 2.3e10})
    issues = [c for c in checks if not c["ok"]]
    return {"checks": checks, "issues": issues}


def run() -> dict:
    report = {
        "generated_at": now_iso(),
        "sizes":               check_sizes(),
        "exports_valid_json":  check_exports_valid_json(),
        "export_schema":       check_export_schema(),
        "sources_resolve":     check_sources_resolve(),
        "fred_coverage":       check_fred_coverage(),
        "evidence_http_urls":  check_evidence_sources_http(),
        "timeline_counts":     check_timeline_counts(),
        "corporate_spot_check":check_corporate_panel(),
    }
    out = DATA_MANIFESTS / "validation_report.json"
    write_json(out, report)
    return report


if __name__ == "__main__":
    report = run()
    print("Validation report:")
    print(f"  sizes: {report['sizes']['sizes']}")
    for k, v in report.items():
        if k in {"generated_at", "sizes"}: continue
        if isinstance(v, dict):
            iss = v.get("issues", []) if isinstance(v.get("issues"), list) else []
            if "invalid" in v: iss = v["invalid"]
            print(f"  {k}: {len(iss)} issue(s)" + (f" — {iss[:2]}" if iss else ""))
    print(f"\nFull report: data/manifests/validation_report.json")
