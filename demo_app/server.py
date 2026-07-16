"""ResponsibleBikeSharing demo backend.

This serves a small frontend plus API endpoints for tomorrow's
presentation/demo. It uses the trained logistic regression model when
scikit-learn is available. If the runtime cannot unpickle the model, it falls
back to the saved MLflow prediction table so the demo still works locally.
"""

from __future__ import annotations

import argparse
import json
import math
import mimetypes
import os
import pickle
from datetime import datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = Path(__file__).resolve().parent
STATIC_DIR = DEMO_DIR / "static"

MODEL_PATH = ROOT / "models" / "logistic_regression.pkl"
PROCESSED_PATH = ROOT / "data" / "processed" / "grid_month_bicycle_theft_risk_2024.csv"
PREDICTIONS_PATH = ROOT / "outputs" / "mlflow_model_comparison" / "model_comparison_predictions.csv"
METRICS_PATH = ROOT / "outputs" / "mlflow_model_comparison" / "model_comparison_metrics.csv"
ECONOMICS_PATH = ROOT / "outputs" / "economic_effect" / "economic_effect_scenarios.csv"
THRESHOLDS_PATH = ROOT / "outputs" / "risk_scoring_demo" / "risk_thresholds.json"
SAMPLE_PAYLOAD_PATH = ROOT / "outputs" / "risk_scoring_demo" / "sample_return_risk_payload.json"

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

LOCATION_PRESETS = [
    {
        "id": "residential-park",
        "name": "Residential park return zone",
        "description": "Quiet return point with low recent incident history.",
        "lat": 51.4825,
        "lon": -0.1625,
        "proxy_month": "2024-12",
    },
    {
        "id": "campus-office",
        "name": "Campus / office return zone",
        "description": "Moderate activity area where light verification is useful.",
        "lat": 51.4925,
        "lon": -0.0825,
        "proxy_month": "2024-11",
    },
    {
        "id": "central-station",
        "name": "Central station / nightlife return zone",
        "description": "Busy return point with high historical bike-theft signal.",
        "lat": 51.5125,
        "lon": -0.1275,
        "proxy_month": "2024-10",
    },
]

LOCATION_BY_ID = {location["id"]: location for location in LOCATION_PRESETS}


def clean_float(value: float, digits: int = 4) -> float:
    return round(float(value), digits)


def month_number(month: str) -> int:
    return int(str(month)[-2:])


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
    return max(0, min(row, n_rows - 1)), max(0, min(col, n_cols - 1))


def risk_tier(score: float, thresholds: dict) -> str:
    if score >= thresholds["high_threshold"]:
        return "high"
    if score >= thresholds["medium_threshold"]:
        return "medium"
    return "low"


def product_action(tier: str) -> str:
    if tier == "high":
        return (
            "Suggest safer return spot, require return photo, verify lock closure, "
            "and keep caution until owner/admin confirmation if needed."
        )
    if tier == "medium":
        return "Accept return with return photo and a clear responsibility reminder."
    return "Accept normal return flow."


def time_context(return_datetime: str | None) -> dict:
    if not return_datetime:
        return {
            "display": "Presentation demo time",
            "bucket": "not provided",
            "is_weekend": False,
            "note": "Timing is captured as a production feature. The proxy model currently uses historical month/season and local risk signals.",
        }

    try:
        parsed = datetime.fromisoformat(return_datetime)
    except ValueError:
        return {
            "display": return_datetime,
            "bucket": "custom",
            "is_weekend": False,
            "note": "Could not parse the date/time, so it is shown but not used for model features.",
        }

    hour = parsed.hour
    if 5 <= hour < 12:
        bucket = "morning"
    elif 12 <= hour < 17:
        bucket = "afternoon"
    elif 17 <= hour < 22:
        bucket = "evening"
    else:
        bucket = "night"

    return {
        "display": parsed.strftime("%a %d %b %Y, %H:%M"),
        "bucket": bucket,
        "hour": hour,
        "is_weekend": parsed.weekday() >= 5,
        "note": "Shown as an app feature for production. The current proxy model is trained on 2024 historical location/month risk.",
    }


def safe_records(frame: pd.DataFrame, limit: int | None = None) -> list[dict]:
    if limit is not None:
        frame = frame.head(limit)
    rows = []
    for row in frame.to_dict(orient="records"):
        cleaned = {}
        for key, value in row.items():
            if pd.isna(value):
                cleaned[key] = None
            elif isinstance(value, float):
                cleaned[key] = float(value)
            else:
                cleaned[key] = value
        rows.append(cleaned)
    return rows


class DemoState:
    def __init__(self) -> None:
        self.processed = pd.read_csv(PROCESSED_PATH)
        self.predictions = pd.read_csv(PREDICTIONS_PATH)
        self.metrics = pd.read_csv(METRICS_PATH)
        self.economics = pd.read_csv(ECONOMICS_PATH)
        self.thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
        self.sample_payload = json.loads(SAMPLE_PAYLOAD_PATH.read_text(encoding="utf-8"))
        self.model = None
        self.model_source = "saved_mlflow_prediction_table"
        self.model_error = None
        self._load_model()

    def _load_model(self) -> None:
        try:
            with MODEL_PATH.open("rb") as model_file:
                self.model = pickle.load(model_file)
            self.model_source = "live_pickle_model"
        except Exception as exc:  # pragma: no cover - environment dependent
            self.model = None
            self.model_error = f"{exc.__class__.__name__}: {exc}"

    def context_from_point(self, lat: float, lon: float, month: str) -> pd.Series:
        grid_row, grid_col = row_col_for_point(lat, lon)
        match = self.processed[
            (self.processed["month"] == month)
            & (self.processed["grid_row"] == grid_row)
            & (self.processed["grid_col"] == grid_col)
        ]
        if not match.empty:
            return match.iloc[0].copy()

        same_cell = self.processed[
            (self.processed["grid_row"] == grid_row)
            & (self.processed["grid_col"] == grid_col)
        ].sort_values("month")
        if same_cell.empty:
            raise ValueError("Point did not map to a known grid cell.")

        context = same_cell.iloc[-1].copy()
        m = month_number(month)
        context["month"] = month
        context["month_number"] = m
        context["quarter"] = ((m - 1) // 3) + 1
        context["season"] = season_for_month(m)
        return context

    def score_from_predictions(self, context: pd.Series) -> float:
        exact = self.predictions[
            (self.predictions["grid_cell_id"] == context["grid_cell_id"])
            & (self.predictions["month"] == context["month"])
        ]
        if not exact.empty:
            return float(exact.iloc[0]["logistic_regression_score"])

        same_cell = self.predictions[self.predictions["grid_cell_id"] == context["grid_cell_id"]]
        if not same_cell.empty:
            same_cell = same_cell.copy()
            target_month = month_number(str(context["month"]))
            same_cell["month_distance"] = same_cell["month"].map(lambda value: abs(month_number(value) - target_month))
            return float(same_cell.sort_values("month_distance").iloc[0]["logistic_regression_score"])

        enriched = self.predictions.merge(
            self.processed[["grid_cell_id", "month", "center_lat", "center_lon"]],
            on=["grid_cell_id", "month"],
            how="left",
        )
        enriched["distance"] = (
            (enriched["center_lat"] - float(context["center_lat"])) ** 2
            + (enriched["center_lon"] - float(context["center_lon"])) ** 2
        )
        return float(enriched.sort_values("distance").iloc[0]["logistic_regression_score"])

    def score(self, lat: float, lon: float, month: str, return_datetime: str | None = None, location_id: str | None = None) -> dict:
        location = LOCATION_BY_ID.get(location_id or "")
        if location is not None:
            lat = float(location["lat"])
            lon = float(location["lon"])
            month = str(location["proxy_month"])

        context = self.context_from_point(lat, lon, month)
        timing = time_context(return_datetime)

        if self.model is not None:
            score = float(self.model.predict_proba(pd.DataFrame([context[FEATURES]]))[0, 1])
            source = "live trained logistic regression model"
        else:
            score = self.score_from_predictions(context)
            source = "saved MLflow prediction table"

        tier = risk_tier(score, self.thresholds)
        return {
            "risk_score": score,
            "risk_score_percent": clean_float(score * 100, 1),
            "risk_tier": tier,
            "recommended_action": product_action(tier),
            "model_source": source,
            "model_load_error": self.model_error,
            "model_proxy_month": str(context["month"]),
            "historical_data_note": "The trained model uses complete 2024 proxy data. The chosen return date/time represents how the production app would collect newer live events.",
            "return_datetime": return_datetime,
            "time_context": timing,
            "selected_location": location
            or {
                "id": "custom",
                "name": "Custom coordinate",
                "description": "Manual coordinate mapped to the historical proxy grid.",
                "lat": lat,
                "lon": lon,
                "proxy_month": str(context["month"]),
            },
            "grid_cell_id": str(context["grid_cell_id"]),
            "return_lat": clean_float(float(context["center_lat"]), 5),
            "return_lon": clean_float(float(context["center_lon"]), 5),
            "features": {
                "prior_month_theft_count": int(context["prior_month_theft_count"]),
                "prior_3_month_theft_count": int(context["prior_3_month_theft_count"]),
                "cumulative_prior_theft_count": int(context["cumulative_prior_theft_count"]),
                "distance_to_sample_center_km": clean_float(float(context["distance_to_sample_center_km"]), 3),
                "season": str(context["season"]),
            },
            "thresholds": self.thresholds,
        }

    def demo_cases(self) -> list[dict]:
        cases = []
        for case in self.sample_payload["cases"]:
            cases.append(
                {
                    "label": case["demo_case"].replace(" example", "").title(),
                    "month": case["return_month"],
                    "lat": case["return_lat"],
                    "lon": case["return_lon"],
                    "score": case["risk_score"],
                    "tier": case["risk_tier"],
                    "action": case["recommended_action"],
                }
            )
        return cases

    def locations(self) -> list[dict]:
        return LOCATION_PRESETS

    def metric_summary(self) -> dict:
        rows = self.metrics.copy()
        rows["display_model"] = rows["model"].map(lambda value: value.replace("_", " ").title())
        best = rows.sort_values(["average_precision", "precision_at_top20"], ascending=False).iloc[0]
        return {
            "best_model": str(best["model"]),
            "selection_reason": "Best balance of ranking quality and interpretability for a risk score that changes user friction.",
            "rows": safe_records(rows),
        }

    def economics_summary(self) -> dict:
        columns = [
            "name",
            "monthly_reservations",
            "unsafe_return_rate_without_model",
            "avoided_loss_chf",
            "total_cost_chf",
            "net_effect_chf",
            "roi",
        ]
        return {"rows": safe_records(self.economics[columns])}


STATE = DemoState()


class DemoHandler(SimpleHTTPRequestHandler):
    server_version = "ResponsibleBikeSharingDemo/1.0"

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api_get(parsed.path, parse_qs(parsed.query))
            return
        self.serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/score":
            length = int(self.headers.get("content-length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            try:
                payload = json.loads(raw)
                self.send_json(self.score_payload(payload))
            except Exception as exc:
                self.send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return
        self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def handle_api_get(self, path_name: str, query: dict) -> None:
        try:
            if path_name == "/api/health":
                self.send_json(
                    {
                        "status": "ok",
                        "project": "ResponsibleBikeSharing risk scoring demo",
                        "model_source": STATE.model_source,
                        "model_error": STATE.model_error,
                    }
                )
            elif path_name == "/api/summary":
                self.send_json(
                    {
                        "domain": "P2P bike sharing in Switzerland",
                        "problem": "Private bike owners need protection against unsafe returns, damage, late return, and theft.",
                        "solution": "Use an interpretable risk score to target return verification only where needed.",
                        "target": "unsafe_return_event, proxied for this course project with high-risk bicycle-theft grid-months.",
                        "limitation": "The demo uses London proxy data. Production needs ResponsibleBikeSharing reservation outcomes.",
                    }
                )
            elif path_name == "/api/demo-cases":
                self.send_json({"cases": STATE.demo_cases()})
            elif path_name == "/api/locations":
                self.send_json({"locations": STATE.locations()})
            elif path_name == "/api/score":
                self.send_json(self.score_payload({key: values[0] for key, values in query.items()}))
            elif path_name == "/api/metrics":
                self.send_json(STATE.metric_summary())
            elif path_name == "/api/economics":
                self.send_json(STATE.economics_summary())
            elif path_name == "/api/mlflow":
                self.send_json(
                    {
                        "tracking": "MLflow was used to compare logistic regression, random forest, and gradient boosting.",
                        "experiment_name": "ResponsibleBikeSharing risk scoring",
                        "tracking_db": "mlflow/mlflow.db",
                        "metrics_artifact": "outputs/mlflow_model_comparison/model_comparison_metrics.csv",
                        "models": [
                            "models/logistic_regression.pkl",
                            "models/random_forest.pkl",
                            "models/gradient_boosting.pkl",
                        ],
                        "metrics": STATE.metric_summary()["rows"],
                    }
                )
            else:
                self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self.send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)

    def score_payload(self, payload: dict) -> dict:
        location_id = payload.get("location_id") or payload.get("locationId")
        location = LOCATION_BY_ID.get(str(location_id)) if location_id else None
        lat = float(payload.get("lat", location["lat"] if location else 51.5125))
        lon = float(payload.get("lon", location["lon"] if location else -0.1275))
        month = str(payload.get("month", location["proxy_month"] if location else "2024-10"))
        return_datetime = payload.get("return_datetime") or payload.get("returnDatetime")
        return STATE.score(lat=lat, lon=lon, month=month, return_datetime=return_datetime, location_id=str(location_id) if location_id else None)

    def serve_static(self, path_name: str) -> None:
        if path_name in ("", "/"):
            path_name = "/index.html"

        safe_path = Path(path_name.lstrip("/"))
        file_path = (STATIC_DIR / safe_path).resolve()
        if not str(file_path).startswith(str(STATIC_DIR.resolve())) or not file_path.exists():
            file_path = STATIC_DIR / "index.html"

        content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        content = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    address = (args.host, args.port)
    httpd = ThreadingHTTPServer(address, DemoHandler)
    print(f"ResponsibleBikeSharing demo running at http://{args.host}:{args.port}")
    print(f"Model source: {STATE.model_source}")
    if STATE.model_error:
        print(f"Model fallback reason: {STATE.model_error}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()

