"""Train and track model comparison experiments with MLflow."""

from __future__ import annotations

import argparse
import json
import math
import pickle
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.tracking import MlflowClient
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


DEFAULT_INPUT = "../data/processed/grid_month_bicycle_theft_risk_2024.csv"
DEFAULT_OUTPUT_DIR = "../outputs/mlflow_model_comparison"
DEFAULT_MODEL_DIR = "../models"
DEFAULT_MLFLOW_DIR = "../mlflow"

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
TARGET = "is_high_risk"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--model-dir", default=DEFAULT_MODEL_DIR)
    parser.add_argument("--mlflow-dir", default=DEFAULT_MLFLOW_DIR)
    parser.add_argument("--experiment-name", default="ResponsibleBikeSharing risk scoring")
    parser.add_argument("--train-end-month", default="2024-09")
    parser.add_argument("--test-start-month", default="2024-10")
    return parser.parse_args()


def precision_recall_at_top_fraction(y_true: pd.Series, scores: pd.Series, fraction: float = 0.20) -> dict:
    top_n = max(1, int(math.ceil(len(y_true) * fraction)))
    ranked = pd.DataFrame({"y_true": y_true.to_numpy(), "score": scores.to_numpy()})
    ranked = ranked.sort_values("score", ascending=False).head(top_n)
    positives_in_top = int(ranked["y_true"].sum())
    total_positives = int(y_true.sum())
    return {
        "precision_at_top20": positives_in_top / top_n,
        "recall_at_top20": positives_in_top / total_positives if total_positives else 0.0,
        "top20_rows": top_n,
    }


def calculate_metrics(model_name: str, y_true: pd.Series, y_pred: pd.Series, scores: pd.Series) -> dict:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics = {
        "model": model_name,
        "rows": int(len(y_true)),
        "positive_rows": int(y_true.sum()),
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, scores),
        "average_precision": average_precision_score(y_true, scores),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }
    metrics.update(precision_recall_at_top_fraction(y_true, scores))
    return metrics


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )


def build_models() -> dict[str, Pipeline]:
    return {
        "logistic_regression": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "model",
                    LogisticRegression(
                        class_weight="balanced",
                        max_iter=1000,
                        random_state=42,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=250,
                        max_depth=6,
                        min_samples_leaf=5,
                        class_weight="balanced",
                        random_state=42,
                    ),
                ),
            ]
        ),
        "gradient_boosting": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                (
                    "model",
                    GradientBoostingClassifier(
                        n_estimators=160,
                        learning_rate=0.04,
                        max_depth=3,
                        random_state=42,
                    ),
                ),
            ]
        ),
    }


def get_feature_names(model: Pipeline) -> list[str]:
    return list(model.named_steps["preprocessor"].get_feature_names_out())


def model_importance_table(model_name: str, model: Pipeline) -> pd.DataFrame | None:
    estimator = model.named_steps["model"]
    feature_names = get_feature_names(model)

    if hasattr(estimator, "coef_"):
        values = estimator.coef_[0]
        column = "coefficient"
    elif hasattr(estimator, "feature_importances_"):
        values = estimator.feature_importances_
        column = "importance"
    else:
        return None

    rows = []
    for feature, value in zip(feature_names, values):
        rows.append(
            {
                "model": model_name,
                "feature": feature,
                column: float(value),
                "abs_value": abs(float(value)),
            }
        )
    return pd.DataFrame(rows).sort_values("abs_value", ascending=False)


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).resolve()
    output_dir = Path(args.output_dir).resolve()
    model_dir = Path(args.model_dir).resolve()
    mlflow_dir = Path(args.mlflow_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)
    mlflow_dir.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(input_path).sort_values(["month", "grid_cell_id"]).reset_index(drop=True)
    train = data[data["month"] <= args.train_end_month].copy()
    test = data[data["month"] >= args.test_start_month].copy()

    x_train = train[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_train = train[TARGET]
    x_test = test[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_test = test[TARGET]

    mlflow_db = mlflow_dir / "mlflow.db"
    artifact_dir = mlflow_dir / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    tracking_uri = f"sqlite:///{mlflow_db.as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient(tracking_uri=tracking_uri)
    experiment = client.get_experiment_by_name(args.experiment_name)
    if experiment is None:
        client.create_experiment(args.experiment_name, artifact_location=artifact_dir.as_uri())
    mlflow.set_experiment(args.experiment_name)

    metrics_rows: list[dict] = []
    prediction_table = test[["grid_cell_id", "month", TARGET, "bicycle_theft_count"]].copy()
    importance_tables: list[pd.DataFrame] = []
    models = build_models()

    for model_name, model in models.items():
        with mlflow.start_run(run_name=model_name):
            mlflow.set_tag("project", "ResponsibleBikeSharing")
            mlflow.set_tag("dataset_type", "proxy_bicycle_theft_grid_month")
            mlflow.set_tag("split", "chronological")
            mlflow.log_param("train_month_start", str(train["month"].min()))
            mlflow.log_param("train_month_end", str(train["month"].max()))
            mlflow.log_param("test_month_start", str(test["month"].min()))
            mlflow.log_param("test_month_end", str(test["month"].max()))
            mlflow.log_param("target", TARGET)
            mlflow.log_param("numeric_features", ",".join(NUMERIC_FEATURES))
            mlflow.log_param("categorical_features", ",".join(CATEGORICAL_FEATURES))
            mlflow.log_param("excluded_leakage_feature", "bicycle_theft_count")

            estimator = model.named_steps["model"]
            mlflow.log_param("model_type", estimator.__class__.__name__)
            for key, value in estimator.get_params().items():
                if isinstance(value, (str, int, float, bool, type(None))):
                    mlflow.log_param(f"model__{key}", value)

            model.fit(x_train, y_train)
            scores = pd.Series(model.predict_proba(x_test)[:, 1], index=test.index)
            predictions = (scores >= 0.5).astype(int)
            metrics = calculate_metrics(model_name, y_test, predictions, scores)
            metrics_rows.append(metrics)

            for metric_name, metric_value in metrics.items():
                if metric_name not in {"model"}:
                    mlflow.log_metric(metric_name, metric_value)

            model_path = model_dir / f"{model_name}.pkl"
            with model_path.open("wb") as model_file:
                pickle.dump(model, model_file)
            mlflow.log_artifact(str(model_path), artifact_path="model_pickle")
            mlflow.sklearn.log_model(model, name="sklearn_model")

            prediction_table[f"{model_name}_score"] = scores
            prediction_table[f"{model_name}_pred"] = predictions

            importances = model_importance_table(model_name, model)
            if importances is not None:
                importance_path = output_dir / f"{model_name}_feature_importance.csv"
                importances.to_csv(importance_path, index=False)
                mlflow.log_artifact(str(importance_path), artifact_path="feature_importance")
                importance_tables.append(importances)

    metrics_df = pd.DataFrame(metrics_rows).sort_values(
        ["average_precision", "f1", "precision_at_top20"],
        ascending=False,
    )
    metrics_path = output_dir / "model_comparison_metrics.csv"
    metrics_df.to_csv(metrics_path, index=False)
    prediction_path = output_dir / "model_comparison_predictions.csv"
    prediction_table.to_csv(prediction_path, index=False)

    if importance_tables:
        all_importances = pd.concat(importance_tables, ignore_index=True)
        all_importances_path = output_dir / "all_feature_importances.csv"
        all_importances.to_csv(all_importances_path, index=False)
    else:
        all_importances_path = None

    summary = {
        "tracking_uri": tracking_uri,
        "artifact_location": artifact_dir.as_uri(),
        "experiment_name": args.experiment_name,
        "input_file": str(input_path),
        "train_months": [str(train["month"].min()), str(train["month"].max())],
        "test_months": [str(test["month"].min()), str(test["month"].max())],
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "train_positive_rows": int(y_train.sum()),
        "test_positive_rows": int(y_test.sum()),
        "best_model_by_average_precision": str(metrics_df.iloc[0]["model"]),
        "outputs": {
            "metrics": str(metrics_path),
            "predictions": str(prediction_path),
            "feature_importances": str(all_importances_path) if all_importances_path else None,
            "models": str(model_dir),
        },
    }
    summary_path = output_dir / "mlflow_comparison_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(metrics_df.round(4).to_string(index=False))
    print(f"MLflow tracking URI: {tracking_uri}")
    print(f"Saved metrics: {metrics_path}")
    print(f"Saved predictions: {prediction_path}")
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()
