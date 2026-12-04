"""Collect AI-industry datasets from Epoch AI's public data portal.

Epoch AI publishes structured CSVs under https://epoch.ai/data. These cover notable
AI models (parameters, compute, dataset), ML hardware, AI supercomputers, and
frontier large-scale models — all directly relevant to the Chapter 4 investigation.

License: Epoch AI publishes these datasets under CC BY 4.0. Attribution preserved in
the manifest.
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

EPOCH_DATASETS: dict[str, dict] = {
    "notable_ai_models": {
        "url": "https://epoch.ai/data/notable_ai_models.csv",
        "description": "Epoch AI — notable AI models with parameters, training compute, dataset size.",
    },
    "large_scale_ai_models": {
        "url": "https://epoch.ai/data/large_scale_ai_models.csv",
        "description": "Epoch AI — frontier/large-scale AI models.",
    },
    "ml_hardware": {
        "url": "https://epoch.ai/data/ml_hardware.csv",
        "description": "Epoch AI — ML hardware specs (release date, price, FLOP/s, memory).",
    },
    "ai_supercomputers": {
        "url": "https://epoch.ai/data/ai_supercomputers.csv",
        "description": "Epoch AI — AI supercomputer tracker (location, owner, chips, power).",
    },
}

RAW_DIR = DATA_RAW / "ai"
OUT_DIR = DATA_PROCESSED / "ai"


def collect(datasets: dict | None = None, force: bool = False) -> dict:
    datasets = datasets or EPOCH_DATASETS
    ensure_dir(RAW_DIR)
    ensure_dir(OUT_DIR)
    session = build_session(rate_per_sec=2.0)
    manifest = Manifest("ai_industry")

    summaries, failed = [], []
    for name, meta in datasets.items():
        raw_path = RAW_DIR / f"{name}.csv"
        if raw_path.exists() and not force:
            raw = raw_path.read_bytes()
            print(f"  [cache] {name}: {len(raw)//1024} KB", flush=True)
        else:
            print(f"  [fetch] {name}: {meta['description']}", flush=True)
            try:
                r = session.get(meta["url"], timeout=120)
                r.raise_for_status()
                raw = r.content
                raw_path.write_bytes(raw)
                print(f"    {len(raw)//1024} KB", flush=True)
            except Exception as e:  # noqa: BLE001
                failed.append((name, str(e)))
                print(f"    FAILED: {e}", flush=True)
                continue

        try:
            # Epoch CSVs can have embedded newlines/quotes; let polars be lenient.
            df = pl.read_csv(io.BytesIO(raw), infer_schema_length=5000, ignore_errors=True, try_parse_dates=True)
        except Exception as e:  # noqa: BLE001
            print(f"    parse failed: {e}", flush=True)
            failed.append((name, f"parse: {e}"))
            continue

        out_path = OUT_DIR / f"epoch_{name}.parquet"
        df.write_parquet(out_path, compression="zstd")
        summaries.append({"dataset": name, "rows": len(df), "cols": len(df.columns), "parquet_bytes": out_path.stat().st_size})

        manifest.upsert(
            name,
            ManifestEntry(
                source="Epoch AI",
                series_or_id=name,
                url=meta["url"],
                local_path=str(raw_path.relative_to(raw_path.parents[2])),
                retrieved_at=now_iso(),
                description=meta["description"],
                record_count=len(df),
                file_size_bytes=raw_path.stat().st_size,
                license="Epoch AI — Creative Commons Attribution 4.0 (CC BY 4.0).",
                sha256=sha256_bytes(raw),
                extra={"chapters": ["ai"]},
            ),
        )

    manifest.save()
    return {"datasets_ok": summaries, "datasets_failed": failed, "manifest_path": str(manifest.path)}


if __name__ == "__main__":
    t0 = time.time()
    summary = collect(force="--force" in sys.argv)
    print("\nAI industry summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
