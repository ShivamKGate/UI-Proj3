"""Materialise the curated chapter timelines into data/evidence/ JSON files.

Also runs light validation:
  - dates parse as ISO
  - source URLs are absolute http(s)
  - there is at least one source per event
  - event IDs are unique within a chapter
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

from research.common import DATA_EVIDENCE, ensure_dir, now_iso, write_json
from research.evidence.timelines import ALL_CHAPTERS


def validate_event(e: dict) -> list[str]:
    errs: list[str] = []
    required = ["id", "date", "title", "description", "category", "sources", "verification"]
    for k in required:
        if k not in e:
            errs.append(f"missing field: {k}")
    try:
        dt.date.fromisoformat(e.get("date", ""))
    except Exception:
        errs.append(f"bad date: {e.get('date')!r}")
    srcs = e.get("sources", [])
    if not srcs:
        errs.append("no sources")
    for s in srcs:
        url = s.get("url", "")
        if not url.startswith(("http://", "https://")):
            errs.append(f"non-http URL: {url!r}")
    return errs


def build(chapters: dict | None = None) -> dict:
    chapters = chapters or ALL_CHAPTERS
    ensure_dir(DATA_EVIDENCE)
    summary = {}
    all_errors: list[str] = []

    for chapter, events in chapters.items():
        ids: set[str] = set()
        chapter_errors: list[dict] = []
        for e in events:
            errs = validate_event(e)
            if e.get("id") in ids:
                errs.append("duplicate id")
            ids.add(e.get("id", ""))
            if errs:
                chapter_errors.append({"id": e.get("id"), "errors": errs})

        out = DATA_EVIDENCE / chapter / "events.json"
        write_json(out, {
            "chapter": chapter,
            "generated_at": now_iso(),
            "event_count": len(events),
            "events": sorted(events, key=lambda ev: ev.get("date", "")),
        })
        summary[chapter] = {
            "events": len(events),
            "errors": chapter_errors,
            "path": str(out),
            "verified_count": sum(1 for e in events if e.get("verification") == "verified"),
            "needs_review_count": sum(1 for e in events if e.get("verification") == "needs_review"),
        }
        all_errors.extend([f"{chapter}:{err['id']}:{','.join(err['errors'])}" for err in chapter_errors])

    write_json(DATA_EVIDENCE / "_validation.json", {"generated_at": now_iso(), "errors": all_errors})
    return summary


if __name__ == "__main__":
    s = build()
    print("Chapter timelines:")
    for chap, info in s.items():
        print(f"  {chap:<16} events={info['events']:<3} verified={info['verified_count']:<3} needs_review={info['needs_review_count']} errors={len(info['errors'])}")
        if info["errors"]:
            for e in info["errors"][:3]:
                print(f"     {e}")
