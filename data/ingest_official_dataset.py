"""Opt-in download and validation workflow for the public CyberNews workbooks."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

OFFICIAL_REPOSITORY = "https://github.com/DrSufi/CyberNews"
WORKBOOK_URLS = {
    "CyberNews.xlsx": "https://github.com/DrSufi/CyberNews/raw/refs/heads/main/CyberNews.xlsx",
    "crd69_cybersDatav2.xlsx": "https://github.com/DrSufi/CyberNews/raw/refs/heads/main/crd69_cybersDatav2.xlsx",
}
MAX_DOWNLOAD_BYTES = 512 * 1024 * 1024

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def download(url: str, destination: Path) -> None:
    request = Request(url, headers={"User-Agent": "CyberBiasLens dataset validator"})
    with urlopen(request, timeout=30) as response, destination.open("wb") as handle:
        total = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_DOWNLOAD_BYTES:
                raise RuntimeError("Download exceeds the 512 MiB safety limit.")
            handle.write(chunk)

def inspect_workbook(path: Path) -> dict:
    try:
        import pandas as pd
    except ImportError as exc:
        raise RuntimeError("pandas is required for workbook inspection.") from exc
    sheets = pd.read_excel(path, sheet_name=None)
    report = {"file": path.name, "sha256": sha256(path), "sheets": {}}
    for name, frame in sheets.items():
        dates = []
        for column in frame.columns:
            if "date" in str(column).lower() or "time" in str(column).lower():
                parsed = pd.to_datetime(frame[column], errors="coerce", utc=True).dropna()
                if not parsed.empty:
                    dates.extend([parsed.min().isoformat(), parsed.max().isoformat()])
        report["sheets"][str(name)] = {
            "rows": int(len(frame)),
            "columns": [str(column) for column in frame.columns],
            "missing_values": {str(column): int(value) for column, value in frame.isna().sum().items()},
            "duplicate_rows": int(frame.duplicated().sum()),
            "date_range_candidates": sorted(dates),
        }
    return report

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("data") / "external")
    parser.add_argument("--file", choices=sorted(WORKBOOK_URLS), action="append")
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    selected = args.file or list(WORKBOOK_URLS)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    reports = {"repository": OFFICIAL_REPOSITORY, "download_enabled": args.download, "files": []}
    for filename in selected:
        destination = args.output_dir / filename
        if args.download:
            download(WORKBOOK_URLS[filename], destination)
        if not destination.exists():
            raise FileNotFoundError(f"{destination} is missing; review the source terms before using --download.")
        reports["files"].append(inspect_workbook(destination))
    (args.output_dir / "provenance_report.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    print(json.dumps(reports, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
