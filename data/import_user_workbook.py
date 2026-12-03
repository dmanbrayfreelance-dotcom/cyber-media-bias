"""Import the supplied CyberNewsDataURLs.xlsx without requiring openpyxl."""
from __future__ import annotations

import argparse
import json
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
EPOCH = datetime(1899, 12, 30, tzinfo=timezone.utc)


def value_from_cell(cell: ET.Element, shared: list[str]) -> str:
    node = cell.find("m:v", NS)
    value = node.text if node is not None and node.text is not None else ""
    if cell.attrib.get("t") == "s" and value:
        value = shared[int(value)]
    return value.strip()


def parse_workbook(path: Path) -> list[dict]:
    with zipfile.ZipFile(path) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            shared = ["".join(item.itertext()) for item in root.findall(".//m:si", NS)]
        root = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        rows = root.findall(".//m:sheetData/m:row", NS)

    parsed = []
    for row in rows:
        cells = [value_from_cell(cell, shared) for cell in row.findall("m:c", NS)]
        if cells:
            parsed.append(cells)
    if not parsed:
        return []
    headers = parsed[0]
    records = []
    for values in parsed[1:]:
        values = (values + [""] * len(headers))[:len(headers)]
        record = dict(zip(headers, values, strict=True))
        raw_date = record.get("crd69_eventdate", "")
        try:
            date = (EPOCH + timedelta(days=float(raw_date))).isoformat().replace("+00:00", "Z")
        except (ValueError, TypeError):
            date = raw_date
        significance = record.get("crd69_significance", "")
        try:
            significance_value = max(0, min(5, int(float(significance))))
        except (ValueError, TypeError):
            significance_value = 0
        records.append({
            "id": record.get("crd69_cyberid", ""),
            "title": record.get("crd69_title", ""),
            "url": record.get("crd69_url", ""),
            "publication_date": date,
            "attack_type": record.get("crd69_attacktype", ""),
            "country": record.get("crd69_impactedcountry", ""),
            "affected_industry": record.get("crd69_industry", ""),
            "location": record.get("crd69_location", ""),
            "significance_score": significance_value,
            "source_domain": (urlparse(record.get("crd69_url", "")).hostname or "").lower().removeprefix("www."),
            "source": (urlparse(record.get("crd69_url", "")).hostname or "").lower().removeprefix("www."),
            "data_provenance": "CyberNewsDataURLs.xlsx supplied by project owner",
        })
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records = parse_workbook(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"records": len(records), "output": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
