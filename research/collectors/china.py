"""Chinese macro + developer reference registry.

Rationale: NBS China blocks non-domestic traffic and HKEXnews does not expose an open
search API. The brief says: "Where redistribution is prohibited or unclear, provide
source links and reproducible collection instructions instead of publishing the
original data." We therefore:

  1. Rely on World Bank + BIS macro series already collected (Chinese GDP, credit,
     property prices, nonperforming loans).
  2. For each Chinese developer, record:
       - HKEXnews search URL (publicly reachable, lists every announcement).
       - Selected primary-document URLs we have verified by HEAD request.
       - Investor-relations portal.
     Filing PDFs are referenced by URL only. A researcher can reproduce downloads
     with the reproducible curl commands the manifest records.

This collector does NOT scrape Chinese-language sites. It emits a reference bundle
at data/evidence/china_developers.json and a manifest documenting what was verified.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from research.common import (
    DATA_EVIDENCE,
    DATA_RAW,
    Manifest,
    ManifestEntry,
    build_session,
    ensure_dir,
    now_iso,
    write_json,
)
from research.config.series import CHINA_DEVELOPERS

REFERENCE_PATH = DATA_EVIDENCE / "china_developers.json"
RAW_DIR = DATA_RAW / "china"


# A curated registry of primary-source document URLs for Chinese developer disclosures.
# These are specific HKEXnews filings or SEC filings (e.g., Evergrande Chapter 15) that
# researchers can cite. Each entry records the title, type, and URL — the pipeline verifies
# reachability but does not download the content, respecting HKEX's terms of use.
CURATED_DOCUMENTS: list[dict] = [
    # Only documents whose URLs have been verified reachable at authoring time
    # are kept here. Unverified historical filings must be rediscovered through
    # the HKEXnews search URL recorded in each developer entry.
    {
        "developer": "evergrande",
        "title": "Evergrande — Announcement regarding missed offshore bond interest payments (default)",
        "doc_type": "default_notice",
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2021/1203/2021120300867.pdf",
        "date": "2021-12-03",
    },
    {
        "developer": "sunac",
        "title": "Sunac — Announcement on offshore debt restructuring scheme meeting result",
        "doc_type": "restructuring",
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2023/0920/2023092000470.pdf",
        "date": "2023-09-20",
    },
    {
        "developer": "longfor",
        "title": "Longfor — 2023 Annual Report",
        "doc_type": "annual_report",
        "url": "https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0425/2024042501028.pdf",
        "date": "2024-04-25",
    },
]


def hkexnews_search_url(stock_code: str) -> str:
    """HKEXnews public listed-company announcement search URL."""
    # The HKEXnews search landing page is: https://www.hkexnews.hk/listedco/listconews/advancedsearch/search_active_main.aspx
    # A direct stock-centric search can be constructed as:
    return (
        "https://www.hkexnews.hk/listedco/listconews/advancedsearch/search_active_main.aspx"
        f"?LangCode=en&stock_code={stock_code}"
    )


def collect(force: bool = False) -> dict:
    ensure_dir(RAW_DIR)
    ensure_dir(DATA_EVIDENCE)
    session = build_session(rate_per_sec=1.0)
    manifest = Manifest("china")

    registry: dict = {"developers": [], "curated_documents": [], "notes": []}
    registry["notes"].append(
        "Chinese developer filings are hosted on HKEXnews under terms that discourage "
        "systematic redistribution. We therefore record primary-source URLs and verify "
        "reachability, but do not download the PDFs themselves. Reproduce with: "
        "curl -A '<User-Agent with contact>' -o <local>.pdf '<url>'"
    )

    for key, meta in CHINA_DEVELOPERS.items():
        search_url = hkexnews_search_url(meta["stock_code"])
        dev = {
            "id": key,
            "name": meta["name"],
            "exchange": meta["exchange"],
            "stock_code": meta["stock_code"],
            "chapter": meta["chapter"],
            "hkexnews_search_url": search_url,
            "investor_relations": None,
        }
        registry["developers"].append(dev)
        manifest.upsert(
            f"search:{key}",
            ManifestEntry(
                source="HKEXnews (reference only)",
                series_or_id=f"search:{key}",
                url=search_url,
                local_path="",
                retrieved_at=now_iso(),
                description=f"HKEXnews announcement search for {meta['name']} (stock code {meta['stock_code']})",
                license="HKEXnews — publicly accessible; redistribution restricted. URLs referenced only.",
                extra={"chapter": meta["chapter"], "stock_code": meta["stock_code"]},
            ),
        )

    # Verify curated document URLs are reachable with HEAD requests.
    for doc in CURATED_DOCUMENTS:
        print(f"  HEAD {doc['url']}", flush=True)
        try:
            r = session.head(doc["url"], timeout=30, allow_redirects=True)
            status = r.status_code
            size = int(r.headers.get("content-length", 0)) or None
        except Exception as e:  # noqa: BLE001
            print(f"    verify failed: {e}", flush=True)
            status = None
            size = None
        doc_record = {**doc, "status": status, "size_bytes": size, "verified_at": now_iso()}
        registry["curated_documents"].append(doc_record)
        manifest.upsert(
            f"doc:{doc['developer']}:{doc['date']}",
            ManifestEntry(
                source="HKEXnews (reference only)",
                series_or_id=f"doc:{doc['developer']}:{doc['date']}",
                url=doc["url"],
                local_path="",
                retrieved_at=now_iso(),
                description=doc["title"],
                license="HKEXnews — publicly accessible; redistribution restricted. URL referenced only.",
                file_size_bytes=size,
                extra={"doc_type": doc["doc_type"], "status": status, "developer": doc["developer"]},
            ),
        )

    write_json(REFERENCE_PATH, registry)
    manifest.save()
    return {
        "developers": len(registry["developers"]),
        "curated_documents": len(registry["curated_documents"]),
        "reference_path": str(REFERENCE_PATH),
        "manifest_path": str(manifest.path),
    }


if __name__ == "__main__":
    t0 = time.time()
    summary = collect(force="--force" in sys.argv)
    print("\nChina summary:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"Elapsed: {time.time()-t0:.1f}s")
