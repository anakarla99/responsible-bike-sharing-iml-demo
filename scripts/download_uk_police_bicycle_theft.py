"""Download a first proxy bicycle-theft dataset from the UK Police API.

The dataset is for the Industrial Machine Learning course prototype, not for
production ResponsibleBikeSharing decisions.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_BASE = "https://data.police.uk/api/crimes-street"

# Small central London rectangle: enough volume for a first prototype without
# asking the API for an overly large area.
CENTRAL_LONDON_POLYGON = (
    "51.532,-0.170:"
    "51.532,-0.070:"
    "51.480,-0.070:"
    "51.480,-0.170"
)


def month_range(start_month: str, end_month: str) -> list[str]:
    start = datetime.strptime(start_month, "%Y-%m")
    end = datetime.strptime(end_month, "%Y-%m")
    if start > end:
        raise ValueError("start_month must be before or equal to end_month")

    months: list[str] = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1
    return months


def build_url(category: str, poly: str, month: str) -> str:
    query = urlencode({"poly": poly, "date": month})
    return f"{API_BASE}/{category}?{query}"


def fetch_json(url: str, retries: int = 3, sleep_seconds: float = 1.0) -> list[dict]:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            request = Request(url, headers={"User-Agent": "ResponsibleBikeSharing-IML-course-project/0.1"})
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError) as error:
            last_error = error
            if attempt < retries:
                time.sleep(sleep_seconds * attempt)
    raise RuntimeError(f"Could not fetch {url}: {last_error}")


def flatten_record(record: dict, source_url: str) -> dict:
    location = record.get("location") or {}
    street = location.get("street") or {}
    outcome = record.get("outcome_status") or {}
    return {
        "id": record.get("id"),
        "persistent_id": record.get("persistent_id"),
        "category": record.get("category"),
        "month": record.get("month"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude"),
        "street_id": street.get("id"),
        "street_name": street.get("name"),
        "location_type": record.get("location_type"),
        "location_subtype": record.get("location_subtype"),
        "outcome_category": outcome.get("category"),
        "outcome_date": outcome.get("date"),
        "source_url": source_url,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: list[dict]) -> None:
    fieldnames = [
        "id",
        "persistent_id",
        "category",
        "month",
        "latitude",
        "longitude",
        "street_id",
        "street_name",
        "location_type",
        "location_subtype",
        "outcome_category",
        "outcome_date",
        "source_url",
    ]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-month", default="2024-01")
    parser.add_argument("--end-month", default="2024-12")
    parser.add_argument("--category", default="bicycle-theft")
    parser.add_argument("--poly", default=CENTRAL_LONDON_POLYGON)
    parser.add_argument("--output-dir", default="../data/raw")
    args = parser.parse_args()

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    months = month_range(args.start_month, args.end_month)
    rows: list[dict] = []
    monthly_counts: dict[str, int] = {}

    for month in months:
        url = build_url(args.category, args.poly, month)
        records = fetch_json(url)
        monthly_counts[month] = len(records)
        rows.extend(flatten_record(record, url) for record in records)
        print(f"{month}: {len(records)} records")
        time.sleep(0.3)

    label = f"uk_police_{args.category.replace('-', '_')}_{args.start_month}_to_{args.end_month}"
    jsonl_path = output_dir / f"{label}.jsonl"
    csv_path = output_dir / f"{label}.csv"
    metadata_path = output_dir / f"{label}_metadata.json"

    write_jsonl(jsonl_path, rows)
    write_csv(csv_path, rows)
    metadata = {
        "source": "UK Police street-level crimes API",
        "source_docs": "https://data.police.uk/docs/method/crime-street/",
        "category": args.category,
        "poly": args.poly,
        "start_month": args.start_month,
        "end_month": args.end_month,
        "record_count": len(rows),
        "monthly_counts": monthly_counts,
        "limitations": [
            "Street-level locations are approximate, not exact incident locations.",
            "This is a proxy dataset for course modeling, not ResponsibleBikeSharing production data.",
            "Theft counts are not normalized by bike exposure in this raw extract.",
        ],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"Saved {len(rows)} records")
    print(jsonl_path)
    print(csv_path)
    print(metadata_path)


if __name__ == "__main__":
    main()

