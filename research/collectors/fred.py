"""Collect FRED series as CSV through the public fredgraph endpoint (no API key required).

Public endpoint: https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES_ID>

FRED/ALFRED series are produced by the St. Louis Fed and generally redistributable under
their terms of use (attribution required, some series have provider-specific restrictions —
S&P 500 historical coverage is limited to the trailing decade on the free endpoint).
We store raw CSV plus a normalized long-format parquet.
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
from research.config.series import FRED_SERIES

FRED_BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv"
RAW_DIR = DATA_RAW / "fred"
OUT_PARQUET = DATA_PROCESSED / "global" / "fred_observations.parquet"


def fetch_series(session, series_id: str, timeout: int = 120) -> bytes:
    """Fetch one FRED series as raw CSV bytes."""
    r = session.get(FRED_BASE, params={"id": series_id}, timeout=timeout)
    r.raise_for_status()
    ct = r.headers.get("content-type", "")
    if "csv" not in ct and "text" not in ct:
        raise RuntimeError(f"Unexpected content-type for {series_id}: {ct}")
    if len(r.content) < 40:
        raise RuntimeError(f"Response for {series_id} is too small ({len(r.content)} bytes)")
    return r.content


def parse_series(raw: bytes, series_id: str) -> pl.DataFrame:
    """Parse FRED CSV into a long-format DataFrame: (series_id, date, value)."""
    df = pl.read_csv(
        io.BytesIO(raw),
        try_parse_dates=True,
        null_values=[".", "", "NA", "NaN"],
    )
    # FRED emits either "DATE,<SERIES>" (older) or "observation_date,<SERIES>" (current).
    date_col = df.columns[0]
    value_col = series_id if series_id in df.columns else df.columns[1]
    df = df.rename({date_col: "date", value_col: "value"})
    df = df.with_columns(
        pl.lit(series_id).alias("series_id"),
        pl.col("value").cast(pl.Float64, strict=False),
    )
    df = df.select(["series_id", "date", "value"])
    # FRED can emit non-numeric placeholders; polars null-values handles most but cast handles leftover.
    return df


def collect(series: dict | None = None, force: bool = False) -> dict:
    """Download all configured FRED series, write raw CSV, and emit combined parquet.

    Args:
        series: optional override mapping of series_id -> config. Defaults to FRED_SERIES.
        force: if False, skip series whose raw CSV already exists.
    """
    series = series or FRED_SERIES
    ensure_dir(RAW_DIR)
    ensure_dir(OUT_PARQUET.parent)

    session = build_session(rate_per_sec=4.0)  # polite pacing
    manifest = Manifest("fred")
    frames: list[pl.DataFrame] = []
    failed: list[tuple[str, str]] = []

    for sid, meta in series.items():
        raw_path = RAW_DIR / f"{sid}.csv"
        if raw_path.exists() and not force:
            raw = raw_path.read_bytes()
            print(f"  [cache] {sid}: {raw_path.name} ({len(raw)} B)", flush=True)
        else:
            print(f"  [fetch] {sid}: {meta['description']}", flush=True)
            try:
                raw = fetch_series(session, sid)
                raw_path.write_bytes(raw)
            except Exception as e:  # noqa: BLE001
                print(f"    FAILED: {e}", flush=True)
                failed.append((sid, str(e)))
                continue

        try:
            df = parse_series(raw, sid)
        except Exception as e:  # noqa: BLE001
            print(f"    parse failed: {e}", flush=True)
            failed.append((sid, f"parse: {e}"))
            continue

        non_null = df.filter(pl.col("value").is_not_null())
        coverage_start = non_null["date"].min() if len(non_null) else None
        coverage_end = non_null["date"].max() if len(non_null) else None

        frames.append(df)
        manifest.upsert(
            sid,
            ManifestEntry(
                source="FRED (fredgraph CSV)",
                series_or_id=sid,
                url=f"{FRED_BASE}?id={sid}",
                local_path=str(raw_path.relative_to(raw_path.parents[2])),
                retrieved_at=now_iso(),
                description=meta["description"],
                coverage_start=str(coverage_start) if coverage_start else None,
                coverage_end=str(coverage_end) if coverage_end else None,
                record_count=len(non_null),
                file_size_bytes=raw_path.stat().st_size,
                units=meta.get("units"),
                frequency=meta.get("frequency"),
                license="FRED Terms of Use — attribution St. Louis Fed; provider restrictions may apply (see individual series pages).",
                sha256=sha256_bytes(raw),
                extra={"chapters": meta.get("chapters", [])},
            ),
        )

    if frames:
        combined = pl.concat(frames, how="vertical_relaxed")
        combined = combined.sort(["series_id", "date"])
        combined.write_parquet(OUT_PARQUET, compression="zstd")
        print(f"\nWrote {OUT_PARQUET} ({OUT_PARQUET.stat().st_size // 1024} KB, {len(combined):,} rows)", flush=True)

    manifest.save()

    summary = {
        "series_total": len(series),
        "series_ok": len(frames),
        "series_failed": failed,
        "parquet_path": str(OUT_PARQUET) if frames else None,
        "manifest_path": str(manifest.path),
    }
    return summary


if __name__ == "__main__":
    force = "--force" in sys.argv
    t0 = time.time()
    summary = collect(force=force)
    print("\nFRED collection summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
