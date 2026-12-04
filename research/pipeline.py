"""BubbleWatch research pipeline CLI.

Usage:
    python -m research.pipeline collect --chapter all
    python -m research.pipeline process --chapter all
    python -m research.pipeline analyze --chapter all
    python -m research.pipeline validate
    python -m research.pipeline export
    python -m research.pipeline run --chapter all        # end-to-end
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

CHAPTERS = {"dotcom", "housing", "china_property", "ai", "all"}


def _print_banner(msg: str) -> None:
    print(f"\n==== {msg} " + "=" * (max(0, 70 - len(msg))), flush=True)


def cmd_collect(args: argparse.Namespace) -> None:
    chapters = {args.chapter} if args.chapter != "all" else {"dotcom", "housing", "china_property", "ai"}

    # FRED/World Bank/BIS/SEC/Epoch are shared across chapters; we collect them all unless
    # the user picks a chapter that doesn't benefit (which is rare).
    if args.dry_run:
        print("[dry-run] Would collect FRED, World Bank, BIS, SEC, Epoch AI, China references")
        return

    _print_banner("FRED")
    from research.collectors import fred
    fred.collect(force=args.force)

    _print_banner("World Bank")
    from research.collectors import worldbank
    worldbank.collect(force=args.force)

    _print_banner("BIS")
    from research.collectors import bis
    bis.collect(force=args.force)

    _print_banner("SEC EDGAR")
    from research.collectors import sec
    sec.collect(force=args.force)

    _print_banner("AI industry (Epoch AI)")
    from research.collectors import ai_industry
    ai_industry.collect(force=args.force)

    _print_banner("China reference registry")
    from research.collectors import china
    china.collect(force=args.force)


def cmd_process(args: argparse.Namespace) -> None:
    """Rebuild corporate panel + chapter evidence from cached raw/processed sources."""
    import polars as pl
    from research.analysis.corporate import build_annual_panel, add_derived_metrics
    from research.common import DATA_PROCESSED

    _print_banner("Corporate panel from SEC XBRL")
    facts = pl.read_parquet(DATA_PROCESSED / "global" / "sec_financials.parquet")
    panel = add_derived_metrics(build_annual_panel(facts))
    panel.write_parquet(DATA_PROCESSED / "global" / "corporate_annual_panel.parquet", compression="zstd")
    print(f"  panel rows: {len(panel)}")

    _print_banner("Evidence timelines")
    from research.evidence import build as evid_build
    s = evid_build.build()
    for chap, info in s.items():
        print(f"  {chap:<16} events={info['events']} errors={len(info['errors'])}")

    _print_banner("Chapter-specific processed slices")
    from research import process as chap_process
    for sl in chap_process.write_all():
        total = sum(w["bytes"] for w in sl["written"]) // 1024
        print(f"  {sl['chapter']:<16} {len(sl['written'])} files, {total} KB")


def cmd_analyze(args: argparse.Namespace) -> None:
    import polars as pl
    from research.analysis.drawdown import drawdown_metrics
    from research.analysis.change_points import detect_changepoints
    from research.common import DATA_PROCESSED

    _print_banner("Analysis spot-checks")
    fred = pl.read_parquet(DATA_PROCESSED / "global" / "fred_observations.parquet")
    for sid in ["NASDAQCOM", "CSUSHPINSA", "SP500"]:
        m = drawdown_metrics(fred, sid)
        if not m.get("available"): continue
        print(f"  {sid}: peak {m['peak_date']} ({m['peak_value']:.1f}) → trough {m['trough_date']} ({m['trough_value']:.1f}) = {m['max_drawdown']*100:.1f}%  (recovery: {m['recovery_date']})")
    print()
    for sid in ["CSUSHPINSA", "NASDAQCOM"]:
        c = detect_changepoints(fred.filter(pl.col("series_id") == sid), n_bkps=3, min_size=12)
        print(f"  {sid}: change-points {c.get('breakpoints')}")


def cmd_validate(args: argparse.Namespace) -> None:
    from research.validation import checks
    r = checks.run()
    print("Validation summary:")
    sizes = r["sizes"]["sizes"]
    print(f"  Exports: {sizes['exports_mb']} MB  Processed: {sizes['processed_mb']} MB  Raw: {sizes['raw_mb']} MB")
    any_issue = False
    for k, v in r.items():
        if k in {"generated_at", "sizes"}: continue
        iss = v.get("issues", []) if isinstance(v, dict) else []
        if "invalid" in v: iss = v["invalid"]
        if iss:
            any_issue = True
            print(f"  [!] {k}: {len(iss)} issue(s)")
            for it in iss[:3]: print(f"      {it}")
    if not any_issue:
        print("  No validation issues found.")


def cmd_export(args: argparse.Namespace) -> None:
    _print_banner("Frontend exports")
    from research import export
    s = export.export_all()
    print(f"  files: {s['total_files']}  total bytes: {s['total_bytes']}")


def cmd_run(args: argparse.Namespace) -> None:
    cmd_collect(args)
    cmd_process(args)
    cmd_analyze(args)
    cmd_export(args)
    cmd_validate(args)


def main() -> None:
    p = argparse.ArgumentParser(prog="research.pipeline", description="BubbleWatch research pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("collect", "process", "analyze", "validate", "export", "run"):
        sp = sub.add_parser(name)
        sp.add_argument("--chapter", choices=sorted(CHAPTERS), default="all")
        sp.add_argument("--force", action="store_true", help="bypass raw-file cache")
        sp.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    t0 = time.time()
    handler = {"collect": cmd_collect, "process": cmd_process, "analyze": cmd_analyze,
               "validate": cmd_validate, "export": cmd_export, "run": cmd_run}[args.cmd]
    handler(args)
    print(f"\nElapsed: {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
