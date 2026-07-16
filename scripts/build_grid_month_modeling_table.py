"""Build a grid-month modeling table from raw bicycle-theft events.

The raw UK Police file contains theft events only. This script creates a
balanced grid-by-month table, including cells with zero reported thefts, so we
can build a first proxy risk model.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd


DEFAULT_INPUT = "../data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.csv"
DEFAULT_OUTPUT = "../data/processed/grid_month_bicycle_theft_risk_2024.csv"

# Same central London sample polygon used by the downloader.
DEFAULT_BOUNDS = {
    "min_lat": 51.480,
    "max_lat": 51.532,
    "min_lon": -0.170,
    "max_lon": -0.070,
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0088
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def season_for_month(month_number: int) -> str:
    if month_number in (12, 1, 2):
        return "winter"
    if month_number in (3, 4, 5):
        return "spring"
    if month_number in (6, 7, 8):
        return "summer"
    return "autumn"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--cell-size-deg", type=float, default=0.005)
    parser.add_argument("--high-risk-quantile", type=float, default=0.80)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(input_path)
    required_columns = {"month", "latitude", "longitude"}
    missing = required_columns.difference(raw.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    raw = raw.copy()
    raw["latitude"] = pd.to_numeric(raw["latitude"], errors="coerce")
    raw["longitude"] = pd.to_numeric(raw["longitude"], errors="coerce")
    raw = raw.dropna(subset=["month", "latitude", "longitude"])

    min_lat = DEFAULT_BOUNDS["min_lat"]
    max_lat = DEFAULT_BOUNDS["max_lat"]
    min_lon = DEFAULT_BOUNDS["min_lon"]
    max_lon = DEFAULT_BOUNDS["max_lon"]
    cell_size = args.cell_size_deg

    n_rows = math.ceil((max_lat - min_lat) / cell_size)
    n_cols = math.ceil((max_lon - min_lon) / cell_size)

    raw["grid_row"] = ((raw["latitude"] - min_lat) // cell_size).astype(int).clip(0, n_rows - 1)
    raw["grid_col"] = ((raw["longitude"] - min_lon) // cell_size).astype(int).clip(0, n_cols - 1)
    raw["grid_cell_id"] = raw["grid_row"].astype(str).str.zfill(2) + "_" + raw["grid_col"].astype(str).str.zfill(2)

    event_counts = (
        raw.groupby(["month", "grid_row", "grid_col", "grid_cell_id"], as_index=False)
        .size()
        .rename(columns={"size": "bicycle_theft_count"})
    )

    months = sorted(raw["month"].unique())
    all_rows = []
    center_lat = (min_lat + max_lat) / 2
    center_lon = (min_lon + max_lon) / 2

    for month in months:
        month_number = int(month[-2:])
        for grid_row in range(n_rows):
            for grid_col in range(n_cols):
                cell_center_lat = min_lat + (grid_row + 0.5) * cell_size
                cell_center_lon = min_lon + (grid_col + 0.5) * cell_size
                all_rows.append(
                    {
                        "month": month,
                        "month_number": month_number,
                        "quarter": ((month_number - 1) // 3) + 1,
                        "season": season_for_month(month_number),
                        "grid_row": grid_row,
                        "grid_col": grid_col,
                        "grid_cell_id": f"{grid_row:02d}_{grid_col:02d}",
                        "center_lat": round(cell_center_lat, 6),
                        "center_lon": round(cell_center_lon, 6),
                        "distance_to_sample_center_km": round(
                            haversine_km(cell_center_lat, cell_center_lon, center_lat, center_lon),
                            4,
                        ),
                    }
                )

    grid_month = pd.DataFrame(all_rows)
    grid_month = grid_month.merge(
        event_counts,
        on=["month", "grid_row", "grid_col", "grid_cell_id"],
        how="left",
    )
    grid_month["bicycle_theft_count"] = grid_month["bicycle_theft_count"].fillna(0).astype(int)

    grid_month = grid_month.sort_values(["grid_cell_id", "month"]).reset_index(drop=True)
    grouped = grid_month.groupby("grid_cell_id", group_keys=False)
    grid_month["prior_month_theft_count"] = grouped["bicycle_theft_count"].shift(1).fillna(0).astype(int)
    grid_month["prior_3_month_theft_count"] = (
        grouped["bicycle_theft_count"]
        .apply(lambda series: series.shift(1).rolling(window=3, min_periods=1).sum())
        .fillna(0)
        .astype(int)
        .reset_index(level=0, drop=True)
    )
    grid_month["cumulative_prior_theft_count"] = (
        grouped["bicycle_theft_count"].cumsum() - grid_month["bicycle_theft_count"]
    ).astype(int)

    threshold = int(math.ceil(grid_month["bicycle_theft_count"].quantile(args.high_risk_quantile)))
    threshold = max(threshold, 1)
    grid_month["is_high_risk"] = (grid_month["bicycle_theft_count"] >= threshold).astype(int)

    # Keep target/count columns, but model training should use lag/context features
    # when predicting future or current-month risk.
    ordered_columns = [
        "grid_cell_id",
        "month",
        "month_number",
        "quarter",
        "season",
        "grid_row",
        "grid_col",
        "center_lat",
        "center_lon",
        "distance_to_sample_center_km",
        "prior_month_theft_count",
        "prior_3_month_theft_count",
        "cumulative_prior_theft_count",
        "bicycle_theft_count",
        "is_high_risk",
    ]
    grid_month = grid_month[ordered_columns]
    grid_month.to_csv(output_path, index=False)

    metadata = {
        "source_file": str(input_path),
        "output_file": str(output_path),
        "row_count": int(len(grid_month)),
        "grid_rows": n_rows,
        "grid_cols": n_cols,
        "month_count": len(months),
        "cell_size_degrees": cell_size,
        "high_risk_quantile": args.high_risk_quantile,
        "high_risk_count_threshold": threshold,
        "positive_target_rows": int(grid_month["is_high_risk"].sum()),
        "target_definition": (
            "is_high_risk = 1 when bicycle_theft_count is greater than or equal "
            "to the selected quantile threshold."
        ),
        "leakage_warning": (
            "Do not use bicycle_theft_count as a feature when training a model "
            "to predict is_high_risk. Use lag/context features instead."
        ),
        "limitations": [
            "This is a proxy risk table based on reported bicycle thefts in London.",
            "It is not Lausanne data.",
            "It is not ResponsibleBikeSharing reservation outcome data.",
            "Locations are approximate according to the source API.",
        ],
    }
    metadata_path = output_path.with_name(output_path.stem + "_metadata.json")
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"Saved {len(grid_month)} rows to {output_path}")
    print(f"High-risk threshold: bicycle_theft_count >= {threshold}")
    print(f"High-risk rows: {metadata['positive_target_rows']}")
    print(f"Metadata: {metadata_path}")


if __name__ == "__main__":
    main()

