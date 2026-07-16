"""Create an app-facing risk-scoring demo from the trained proxy model.

This script converts model scores into product actions:

- low risk: normal return flow
- medium risk: require a return photo
- high risk: suggest safer return guidance and stronger verification

The demo still uses the London bicycle-theft proxy dataset, not real
ResponsibleBikeSharing reservation outcomes.
"""

from __future__ import annotations

import argparse
import json
import math
import pickle
from pathlib import Path

import pandas as pd


DEFAULT_MODEL = "../models/logistic_regression.pkl"
DEFAULT_PROCESSED = "../data/processed/grid_month_bicycle_theft_risk_2024.csv"
DEFAULT_PREDICTIONS = "../outputs/mlflow_model_comparison/model_comparison_predictions.csv"
DEFAULT_OUTPUT_DIR = "../outputs/risk_scoring_demo"

NUMERIC_FEATURES = [
    "month_number",
    "quarter",
    "grid_row",
    "grid_col",
    "center_lat",
    "center_lon",
    "distance_to_sample_center_km",
    "prior_month_theft_count",
    "prior_3_month_theft_count",
    "cumulative_prior_theft_count",
]

CATEGORICAL_FEATURES = ["season"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

BOUNDS = {
    "min_lat": 51.480,
    "max_lat": 51.532,
    "min_lon": -0.170,
    "max_lon": -0.070,
}
CELL_SIZE_DEG = 0.005


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--processed", default=DEFAULT_PROCESSED)
    parser.add_argument("--predictions", default=DEFAULT_PREDICTIONS)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    return parser.parse_args()


def score_thresholds(predictions: pd.DataFrame) -> dict:
    scores = predictions["logistic_regression_score"]
    return {
        "medium_threshold": float(scores.quantile(0.50)),
        "high_threshold": float(scores.quantile(0.80)),
        "source": "test-set logistic_regression_score quantiles",
        "medium_rule": "score >= median test score",
        "high_rule": "score >= 80th percentile test score",
    }


def risk_tier(score: float, thresholds: dict) -> str:
    if score >= thresholds["high_threshold"]:
        return "high"
    if score >= thresholds["medium_threshold"]:
        return "medium"
    return "low"


def product_action(tier: str) -> str:
    if tier == "high":
        return "Suggest safer return spot, require return photo, verify lock closure, keep caution until owner/admin confirmation if needed."
    if tier == "medium":
        return "Accept return with return photo and clear responsibility reminder."
    return "Accept normal return flow."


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


def month_number(month: str) -> int:
    return int(month[-2:])


def season_for_month(value: int) -> str:
    if value in (12, 1, 2):
        return "winter"
    if value in (3, 4, 5):
        return "spring"
    if value in (6, 7, 8):
        return "summer"
    return "autumn"


def row_col_for_point(lat: float, lon: float) -> tuple[int, int]:
    n_rows = math.ceil((BOUNDS["max_lat"] - BOUNDS["min_lat"]) / CELL_SIZE_DEG)
    n_cols = math.ceil((BOUNDS["max_lon"] - BOUNDS["min_lon"]) / CELL_SIZE_DEG)
    row = int((lat - BOUNDS["min_lat"]) // CELL_SIZE_DEG)
    col = int((lon - BOUNDS["min_lon"]) // CELL_SIZE_DEG)
    row = max(0, min(row, n_rows - 1))
    col = max(0, min(col, n_cols - 1))
    return row, col


def build_context_from_point(processed: pd.DataFrame, lat: float, lon: float, month: str) -> pd.Series:
    grid_row, grid_col = row_col_for_point(lat, lon)
    match = processed[
        (processed["month"] == month)
        & (processed["grid_row"] == grid_row)
        & (processed["grid_col"] == grid_col)
    ]
    if not match.empty:
        return match.iloc[0].copy()

    # Fallback if a month is outside the processed table: use latest historical
    # row for the same cell and update the time features.
    same_cell = processed[
        (processed["grid_row"] == grid_row)
        & (processed["grid_col"] == grid_col)
    ].sort_values("month")
    if same_cell.empty:
        raise ValueError("Point did not map to a known grid cell")

    context = same_cell.iloc[-1].copy()
    m = month_number(month)
    context["month"] = month
    context["month_number"] = m
    context["quarter"] = ((m - 1) // 3) + 1
    context["season"] = season_for_month(m)
    return context


def representative_demo_points(predictions: pd.DataFrame, processed: pd.DataFrame) -> pd.DataFrame:
    score_column = "logistic_regression_score"
    enriched = predictions.merge(
        processed,
        on=["grid_cell_id", "month", "bicycle_theft_count", "is_high_risk"],
        how="left",
    )
    low = enriched.sort_values(score_column, ascending=True).iloc[0]
    median_order = (enriched[score_column] - enriched[score_column].median()).abs().argsort()
    medium = enriched.iloc[median_order].iloc[0]
    high = enriched.sort_values(score_column, ascending=False).iloc[0]

    samples = pd.DataFrame([low, medium, high]).copy()
    samples["demo_case"] = ["low-risk example", "medium-risk example", "high-risk example"]
    return samples


def main() -> None:
    args = parse_args()
    model_path = Path(args.model).resolve()
    processed_path = Path(args.processed).resolve()
    predictions_path = Path(args.predictions).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    with model_path.open("rb") as model_file:
        model = pickle.load(model_file)

    processed = pd.read_csv(processed_path)
    predictions = pd.read_csv(predictions_path)
    thresholds = score_thresholds(predictions)

    samples = representative_demo_points(predictions, processed)
    scored_rows = []

    for _, sample in samples.iterrows():
        context = build_context_from_point(
            processed,
            lat=float(sample["center_lat"]),
            lon=float(sample["center_lon"]),
            month=str(sample["month"]),
        )
        score = float(model.predict_proba(pd.DataFrame([context[FEATURES]]))[0, 1])
        tier = risk_tier(score, thresholds)
        scored_rows.append(
            {
                "demo_case": sample["demo_case"],
                "return_month": str(context["month"]),
                "return_lat": float(context["center_lat"]),
                "return_lon": float(context["center_lon"]),
                "grid_cell_id": str(context["grid_cell_id"]),
                "risk_score": score,
                "risk_tier": tier,
                "recommended_action": product_action(tier),
                "prior_month_theft_count": int(context["prior_month_theft_count"]),
                "prior_3_month_theft_count": int(context["prior_3_month_theft_count"]),
                "cumulative_prior_theft_count": int(context["cumulative_prior_theft_count"]),
                "observed_current_month_theft_count": int(context["bicycle_theft_count"]),
                "distance_to_sample_center_km": float(context["distance_to_sample_center_km"]),
            }
        )

    scored = pd.DataFrame(scored_rows).sort_values("risk_score")
    scored_path = output_dir / "sample_return_risk_scores.csv"
    scored.to_csv(scored_path, index=False)

    thresholds_path = output_dir / "risk_thresholds.json"
    thresholds_path.write_text(json.dumps(thresholds, indent=2), encoding="utf-8")

    demo_payload = {
        "important_limitation": "This demo uses a London proxy model, not real Lausanne/ResponsibleBikeSharing data.",
        "model": str(model_path),
        "thresholds": thresholds,
        "cases": scored.to_dict(orient="records"),
    }
    payload_path = output_dir / "sample_return_risk_payload.json"
    payload_path.write_text(json.dumps(demo_payload, indent=2), encoding="utf-8")

    print(scored[["demo_case", "return_month", "risk_score", "risk_tier", "recommended_action"]].to_string(index=False))
    print(f"Saved sample scores: {scored_path}")
    print(f"Saved thresholds: {thresholds_path}")
    print(f"Saved payload: {payload_path}")


if __name__ == "__main__":
    main()
