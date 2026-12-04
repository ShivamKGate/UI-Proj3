"""Collect targeted BIS datasets via the BIS Statistics SDMX REST API.

Endpoint pattern (SDMX 2.0 CSV):
    https://stats.bis.org/api/v1/data/BIS,<DATAFLOW>,<VERSION>/<KEY>?format=csvfile

License: BIS data is made available free of charge for non-commercial use with attribution.
The brief restricts us to targeted datasets; we avoid LBS/CBS large bank-bank matrices.
"""
from __future__ import annotations

import io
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

BIS_BASE = "https://stats.bis.org/api/v1/data"
RAW_DIR = DATA_RAW / "bis"
OUT_DIR = DATA_PROCESSED / "global"

# dataset_id -> (dataflow, version, description, chapters)
BIS_DATASETS: dict[str, dict] = {
    "credit_gap":   {"dataflow": "WS_CREDIT_GAP", "version": "1.0", "description": "Credit-to-GDP gaps (residual-adjusted)", "chapters": ["housing", "china_property", "ai"]},
    "residential_prices": {"dataflow": "WS_SPP", "version": "1.0", "description": "Selected residential property prices (long series)", "chapters": ["housing", "china_property"]},
    "total_credit": {"dataflow": "WS_TC", "version": "2.0", "description": "Total credit to the non-financial sector", "chapters": ["housing", "china_property", "ai"]},
    "debt_service_ratio": {"dataflow": "WS_DSR", "version": "1.0", "description": "Debt service ratios for the private non-financial sector", "chapters": ["housing", "china_property"]},
    "policy_rates": {"dataflow": "WS_CBPOL", "version": "1.0", "description": "Central bank policy rates (daily/monthly)", "chapters": ["dotcom", "housing", "ai"]},
    "central_bank_total_assets": {"dataflow": "WS_CBTA", "version": "1.0", "description": "Central bank total assets", "chapters": ["housing", "ai"]},
    "global_liquidity": {"dataflow": "WS_GLI", "version": "1.0", "description": "Global liquidity indicators (international credit aggregates)", "chapters": ["housing", "ai"]},
}


def fetch_csv(session, dataflow: str, version: str, key: str = "all", timeout: int = 180) -> bytes:
    url = f"{BIS_BASE}/BIS,{dataflow},{version}/{key}"
    r = session.get(
        url,
        headers={"Accept": "application/vnd.sdmx.data+csv;version=2.0.0"},
        params={"format": "csvfile", "detail": "dataonly"},
        timeout=timeout,
    )
    r.raise_for_status()
    return r.content


def parse_csv(raw: bytes) -> pl.DataFrame:
    df = pl.read_csv(io.BytesIO(raw), infer_schema_length=5000, null_values=["", "NA"])
    return df


def collect(datasets: dict | None = None, force: bool = False) -> dict:
    datasets = datasets or BIS_DATASETS
    ensure_dir(RAW_DIR)
    ensure_dir(OUT_DIR)
    session = build_session(rate_per_sec=1.0)  # BIS prefers gentle pacing
    manifest = Manifest("bis")

    summaries: list[dict] = []
    failed: list[tuple[str, str]] = []

    for dataset_id, meta in datasets.items():
        raw_path = RAW_DIR / f"{dataset_id}.csv"
        if raw_path.exists() and not force:
            raw = raw_path.read_bytes()
            print(f"  [cache] {dataset_id}: {raw_path.name} ({len(raw)//1024} KB)", flush=True)
        else:
            print(f"  [fetch] {dataset_id}: {meta['description']}", flush=True)
            try:
                raw = fetch_csv(session, meta["dataflow"], meta["version"])
                raw_path.write_bytes(raw)
                print(f"    {len(raw)//1024} KB", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"    FAILED: {e}", flush=True)
                failed.append((dataset_id, str(e)))
                continue

        try:
            df = parse_csv(raw)
        except Exception as e:  # noqa: BLE001
            print(f"    parse failed: {e}", flush=True)
            failed.append((dataset_id, f"parse: {e}"))
            continue

        out_path = OUT_DIR / f"bis_{dataset_id}.parquet"
        df.write_parquet(out_path, compression="zstd")
        summaries.append({
            "dataset": dataset_id,
            "rows": len(df),
            "parquet_bytes": out_path.stat().st_size,
            "raw_bytes": raw_path.stat().st_size,
        })

        tp_col = "TIME_PERIOD" if "TIME_PERIOD" in df.columns else None
        coverage_start = str(df[tp_col].min()) if tp_col and len(df) else None
        coverage_end = str(df[tp_col].max()) if tp_col and len(df) else None

        manifest.upsert(
            dataset_id,
            ManifestEntry(
                source="BIS Statistics SDMX API",
                series_or_id=dataset_id,
                url=f"{BIS_BASE}/BIS,{meta['dataflow']},{meta['version']}/all?format=csvfile",
                local_path=str(raw_path.relative_to(raw_path.parents[2])),
                retrieved_at=now_iso(),
                description=meta["description"],
                coverage_start=coverage_start,
                coverage_end=coverage_end,
                record_count=len(df),
                file_size_bytes=raw_path.stat().st_size,
                license="BIS — free for non-commercial use with attribution (https://www.bis.org/terms_conditions.htm).",
                sha256=sha256_bytes(raw),
                extra={"chapters": meta.get("chapters", []), "dataflow": meta["dataflow"]},
            ),
        )

    manifest.save()
    return {"datasets_ok": summaries, "datasets_failed": failed, "manifest_path": str(manifest.path)}


if __name__ == "__main__":
    force = "--force" in sys.argv
    t0 = time.time()
    summary = collect(force=force)
    print("\nBIS summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
