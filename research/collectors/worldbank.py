"""Collect World Bank indicators through the public REST API with pagination.

Endpoint pattern:
    https://api.worldbank.org/v2/country/all/indicator/<INDICATOR>?format=json&per_page=20000&date=1990:2026

The World Bank Open Data license (CC BY 4.0) permits redistribution with attribution.
Country metadata is cached separately; regional/income aggregates are flagged so analyses
can exclude them.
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
    write_json,
)
from research.config.series import WORLD_BANK_INDICATORS

WB_BASE = "https://api.worldbank.org/v2"
RAW_DIR = DATA_RAW / "worldbank"
OUT_PARQUET = DATA_PROCESSED / "global" / "worldbank_observations.parquet"
COUNTRIES_JSON = DATA_PROCESSED / "global" / "worldbank_countries.json"


def fetch_countries(session) -> list[dict]:
    """Fetch the World Bank country reference list (one page is enough)."""
    params = {"format": "json", "per_page": 400}
    r = session.get(f"{WB_BASE}/country", params=params, timeout=90)
    r.raise_for_status()
    body = r.json()
    if not isinstance(body, list) or len(body) < 2:
        raise RuntimeError(f"Unexpected country payload: {body[:1] if isinstance(body, list) else body}")
    meta, rows = body[0], body[1]
    # Attach a flag that distinguishes true countries from aggregates.
    cleaned = []
    for row in rows:
        region = (row.get("region") or {}).get("value")
        income = (row.get("incomeLevel") or {}).get("value")
        cleaned.append({
            "iso2": row.get("iso2Code"),
            "iso3": row.get("id"),
            "name": row.get("name"),
            "region": region,
            "income_level": income,
            "capital_city": row.get("capitalCity"),
            "longitude": row.get("longitude"),
            "latitude": row.get("latitude"),
            # Aggregates use region="Aggregates"; individual countries have a real region.
            "is_aggregate": region == "Aggregates",
        })
    return cleaned


def fetch_indicator(session, indicator: str, date_range: str = "1990:2026", per_page: int = 20000) -> tuple[list[dict], bytes]:
    """Fetch all observations for one indicator across every country, handling pagination."""
    rows: list[dict] = []
    page = 1
    raw_pages: list[bytes] = []
    while True:
        params = {"format": "json", "per_page": per_page, "date": date_range, "page": page}
        r = session.get(f"{WB_BASE}/country/all/indicator/{indicator}", params=params, timeout=120)
        r.raise_for_status()
        raw_pages.append(r.content)
        body = r.json()
        if not isinstance(body, list) or len(body) < 2 or body[1] is None:
            break
        meta, data = body[0], body[1]
        rows.extend(data)
        pages = meta.get("pages", 1)
        if page >= pages:
            break
        page += 1
    combined_raw = b"\n".join(raw_pages)
    return rows, combined_raw


def to_frame(rows: list[dict], indicator: str) -> pl.DataFrame:
    """Convert API rows to a tidy long frame."""
    if not rows:
        return pl.DataFrame({
            "indicator": pl.Series([], dtype=pl.Utf8),
            "country_iso3": pl.Series([], dtype=pl.Utf8),
            "country_name": pl.Series([], dtype=pl.Utf8),
            "year": pl.Series([], dtype=pl.Int32),
            "value": pl.Series([], dtype=pl.Float64),
        })
    recs = []
    for row in rows:
        country = row.get("country") or {}
        countryiso3 = row.get("countryiso3code") or row.get("country", {}).get("id")
        year = row.get("date")
        value = row.get("value")
        try:
            year_i = int(year) if year is not None else None
        except (TypeError, ValueError):
            year_i = None
        try:
            val_f = float(value) if value is not None else None
        except (TypeError, ValueError):
            val_f = None
        recs.append({
            "indicator": indicator,
            "country_iso3": countryiso3,
            "country_name": country.get("value"),
            "year": year_i,
            "value": val_f,
        })
    return pl.DataFrame(
        recs,
        schema={
            "indicator": pl.Utf8,
            "country_iso3": pl.Utf8,
            "country_name": pl.Utf8,
            "year": pl.Int32,
            "value": pl.Float64,
        },
    )


def collect(indicators: dict | None = None, force: bool = False, date_range: str = "1990:2026") -> dict:
    indicators = indicators or WORLD_BANK_INDICATORS
    ensure_dir(RAW_DIR)
    ensure_dir(OUT_PARQUET.parent)
    session = build_session(rate_per_sec=4.0)

    countries_path = RAW_DIR / "countries.json"
    if countries_path.exists() and not force:
        countries = json.loads(countries_path.read_text())
        print(f"  [cache] countries list: {len(countries)} rows", flush=True)
    else:
        print(f"  [fetch] countries list ...", flush=True)
        countries = fetch_countries(session)
        countries_path.write_text(json.dumps(countries, indent=2))
    write_json(COUNTRIES_JSON, countries)
    n_countries = sum(1 for c in countries if not c["is_aggregate"])
    n_aggregates = len(countries) - n_countries
    print(f"  countries: {n_countries} real, {n_aggregates} aggregates", flush=True)

    manifest = Manifest("worldbank")
    manifest.upsert(
        "countries",
        ManifestEntry(
            source="World Bank Open Data API",
            series_or_id="countries",
            url=f"{WB_BASE}/country?format=json&per_page=400",
            local_path=str(countries_path.relative_to(countries_path.parents[2])),
            retrieved_at=now_iso(),
            description="World Bank country and aggregate reference list",
            record_count=len(countries),
            file_size_bytes=countries_path.stat().st_size,
            license="CC BY 4.0 — World Bank Open Data (attribution required)",
            sha256=sha256_bytes(countries_path.read_bytes()),
        ),
    )

    frames: list[pl.DataFrame] = []
    failed: list[tuple[str, str]] = []
    for code, meta in indicators.items():
        raw_path = RAW_DIR / f"{code}.json"
        if raw_path.exists() and not force:
            rows = json.loads(raw_path.read_text())
            raw_bytes = raw_path.read_bytes()
            print(f"  [cache] {code}: {len(rows)} rows", flush=True)
        else:
            print(f"  [fetch] {code}: {meta['description']}", flush=True)
            try:
                rows, raw_bytes = fetch_indicator(session, code, date_range=date_range)
                raw_path.write_bytes(json.dumps(rows).encode())
                print(f"    {len(rows)} rows", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"    FAILED: {e}", flush=True)
                failed.append((code, str(e)))
                continue

        df = to_frame(rows, code)
        non_null = df.filter(pl.col("value").is_not_null())
        coverage_start = non_null["year"].min() if len(non_null) else None
        coverage_end = non_null["year"].max() if len(non_null) else None
        frames.append(df)

        manifest.upsert(
            code,
            ManifestEntry(
                source="World Bank Open Data API",
                series_or_id=code,
                url=f"{WB_BASE}/country/all/indicator/{code}?format=json&date={date_range}",
                local_path=str(raw_path.relative_to(raw_path.parents[2])),
                retrieved_at=now_iso(),
                description=meta["description"],
                coverage_start=str(coverage_start) if coverage_start else None,
                coverage_end=str(coverage_end) if coverage_end else None,
                record_count=len(non_null),
                file_size_bytes=raw_path.stat().st_size,
                frequency="A",
                license="CC BY 4.0 — World Bank Open Data (attribution required)",
                sha256=sha256_bytes(raw_bytes),
                extra={"chapters": meta.get("chapters", [])},
            ),
        )

    if frames:
        combined = pl.concat(frames, how="vertical_relaxed").sort(["indicator", "country_iso3", "year"])
        combined.write_parquet(OUT_PARQUET, compression="zstd")
        print(f"\nWrote {OUT_PARQUET} ({OUT_PARQUET.stat().st_size // 1024} KB, {len(combined):,} rows)", flush=True)

    manifest.save()
    return {
        "indicators_total": len(indicators),
        "indicators_ok": len(frames),
        "indicators_failed": failed,
        "parquet_path": str(OUT_PARQUET) if frames else None,
        "manifest_path": str(manifest.path),
    }


if __name__ == "__main__":
    force = "--force" in sys.argv
    t0 = time.time()
    summary = collect(force=force)
    print("\nWorld Bank summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
