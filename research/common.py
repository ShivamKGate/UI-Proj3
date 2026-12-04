"""Shared helpers: HTTP client with retries, disk cache, manifest writer, paths."""
from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_PROCESSED = REPO_ROOT / "data" / "processed"
DATA_EXPORTS = REPO_ROOT / "data" / "exports"
DATA_MANIFESTS = REPO_ROOT / "data" / "manifests"
DATA_EVIDENCE = REPO_ROOT / "data" / "evidence"

# SEC requires a descriptive User-Agent with contact info per their fair-access policy.
USER_AGENT = "BubbleWatch-UniversityProject nipunchandra3107@gmail.com"


def build_session(user_agent: str = USER_AGENT, rate_per_sec: float | None = None) -> requests.Session:
    """A requests Session with retries and a descriptive UA."""
    s = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=0.8,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD"],
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=10)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
    if rate_per_sec is not None:
        s._rate_per_sec = rate_per_sec  # type: ignore[attr-defined]
        s._last_request = 0.0  # type: ignore[attr-defined]
        _wrap_rate_limit(s)
    return s


def _wrap_rate_limit(session: requests.Session) -> None:
    original = session.request

    def throttled(method, url, **kwargs):
        rate = getattr(session, "_rate_per_sec", None)
        if rate:
            min_gap = 1.0 / rate
            now = time.monotonic()
            gap = now - getattr(session, "_last_request", 0.0)
            if gap < min_gap:
                time.sleep(min_gap - gap)
            session._last_request = time.monotonic()  # type: ignore[attr-defined]
        return original(method, url, **kwargs)

    session.request = throttled  # type: ignore[assignment]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class ManifestEntry:
    """Provenance record for one collected artifact."""
    source: str
    series_or_id: str
    url: str
    local_path: str
    retrieved_at: str
    description: str = ""
    coverage_start: str | None = None
    coverage_end: str | None = None
    record_count: int | None = None
    file_size_bytes: int | None = None
    units: str | None = None
    frequency: str | None = None
    license: str | None = None
    sha256: str | None = None
    notes: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


class Manifest:
    """Append-only JSON manifest per collector."""

    def __init__(self, name: str):
        self.name = name
        self.path = DATA_MANIFESTS / f"{name}.json"
        DATA_MANIFESTS.mkdir(parents=True, exist_ok=True)
        self.entries: list[dict[str, Any]] = []
        if self.path.exists():
            try:
                self.entries = json.loads(self.path.read_text())
            except json.JSONDecodeError:
                self.entries = []

    def add(self, entry: ManifestEntry) -> None:
        self.entries.append(asdict(entry))

    def save(self) -> None:
        self.path.write_text(json.dumps(self.entries, indent=2, default=str))

    def upsert(self, series_or_id: str, entry: ManifestEntry) -> None:
        self.entries = [e for e in self.entries if e.get("series_or_id") != series_or_id]
        self.add(entry)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str))


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())
