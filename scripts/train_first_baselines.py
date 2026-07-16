"""Train first baseline models for the bicycle-theft proxy risk table."""

from __future__ import annotations

import argparse
import json
import math
import pickle
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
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
DEFAULT_OUTPUT_DIR = "../outputs/first_baseline_model"
DEFAULT_MODEL_DIR = "../models"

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
    parser.add_argument("--train-end-month", default="2024-09")
    parser.add_argument("--test-start-month", default="2024-10")
    return parser.parse_args()


def precision_recall_at_top_fraction(y_true: pd.Series, scores: pd.Series, fraction: float = 0.20) -> dict:
    if len(y_true) == 0:
        return {"precision_at_top20": None, "recall_at_top20": None, "top20_rows": 0}

    top_n = max(1, int(math.ceil(len(y_true) * fraction)))
    ranked = pd.DataFrame({"y_true": y_true.to_numpy(), "score": scores.to_numpy()})
    ranked = ranked.sort_values("score", ascending=False).head(top_n)
    positives_in_top = int(ranked["y_true"].sum())
    total_positives = int(y_true.sum())

    precision_at_top = positives_in_top / top_n
    recall_at_top = positives_in_top / total_positives if total_positives else 0.0
    return {
        "precision_at_top20": precision_at_top,
        "recall_at_top20": recall_at_top,
        "top20_rows": top_n,
    }


def classification_metrics(model_name: str, y_true: pd.Series, y_pred: pd.Series, scores: pd.Series | None) -> dict:
    metrics = {
        "model": model_name,
        "rows": int(len(y_true)),
        "positive_rows": int(y_true.sum()),
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics.update({"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)})

    if scores is not None:
        metrics["roc_auc"] = roc_auc_score(y_true, scores)
        metrics["average_precision"] = average_precision_score(y_true, scores)
        metrics.update(precision_recall_at_top_fraction(y_true, scores, fraction=0.20))
    else:
        metrics["roc_auc"] = None
        metrics["average_precision"] = None
        metrics["precision_at_top20"] = None
        metrics["recall_at_top20"] = None
        metrics["top20_rows"] = None

    return metrics


def tune_rule_threshold(train: pd.DataFrame) -> int:
    best_threshold = 1
    best_f1 = -1.0
    max_value = int(train["prior_3_month_theft_count"].max())
    for threshold in range(1, max_value + 1):
        y_pred = (train["prior_3_month_theft_count"] >= threshold).astype(int)
        score = f1_score(train[TARGET], y_pred, zero_division=0)
        if score > best_f1:
            best_f1 = score
            best_threshold = threshold
    return best_threshold


def build_logistic_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_FEATURES),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "model",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]
    )


def extract_logistic_coefficients(model: Pipeline) -> pd.DataFrame:
    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["model"]
    feature_names = list(preprocessor.get_feature_names_out())
    coefficients = classifier.coef_[0]
    rows = [
        {
            "feature": feature_name,
            "coefficient": coefficient,
            "abs_coefficient": abs(coefficient),
        }
        for feature_name, coefficient in zip(feature_names, coefficients)
    ]
    return pd.DataFrame(rows).sort_values("abs_coefficient", ascending=False)


def main() -> None:
    args = parse_args()
    input_path = Path(args.input).resolve()
    output_dir = Path(args.output_dir).resolve()
    model_dir = Path(args.model_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    data = pd.read_csv(input_path)
    data = data.sort_values(["month", "grid_cell_id"]).reset_index(drop=True)

    train = data[data["month"] <= args.train_end_month].copy()
    test = data[data["month"] >= args.test_start_month].copy()

    if train.empty or test.empty:
        raise ValueError("Train/test split produced an empty dataset")

    y_train = train[TARGET]
    y_test = test[TARGET]

    metrics: list[dict] = []

    majority_pred = pd.Series(0, index=test.index)
    metrics.append(classification_metrics("majority_low_risk", y_test, majority_pred, None))

    rule_threshold = tune_rule_threshold(train)
    rule_pred = (test["prior_3_month_theft_count"] >= rule_threshold).astype(int)
    rule_scores = test["prior_3_month_theft_count"].astype(float)
    metrics.append(
        {
            **classification_metrics("rule_prior_3_month", y_test, rule_pred, rule_scores),
            "rule_threshold": rule_threshold,
        }
    )

    logistic = build_logistic_pipeline()
    logistic.fit(train[NUMERIC_FEATURES + CATEGORICAL_FEATURES], y_train)
    logistic_scores = pd.Series(
        logistic.predict_proba(test[NUMERIC_FEATURES + CATEGORICAL_FEATURES])[:, 1],
        index=test.index,
    )
    logistic_pred = (logistic_scores >= 0.5).astype(int)
    metrics.append(classification_metrics("logistic_regression", y_test, logistic_pred, logistic_scores))

    metrics_df = pd.DataFrame(metrics)
    metrics_path = output_dir / "metrics.csv"
    metrics_df.to_csv(metrics_path, index=False)

    predictions = test.copy()
    predictions["majority_low_risk_pred"] = majority_pred
    predictions["rule_prior_3_month_score"] = rule_scores
    predictions["rule_prior_3_month_pred"] = rule_pred
    predictions["logistic_score"] = logistic_scores
    predictions["logistic_pred"] = logistic_pred
    predictions_path = output_dir / "test_predictions.csv"
    predictions.to_csv(predictions_path, index=False)

    coefficients = extract_logistic_coefficients(logistic)
    coefficients_path = output_dir / "logistic_coefficients.csv"
    coefficients.to_csv(coefficients_path, index=False)

    model_path = model_dir / "logistic_regression_risk_baseline.pkl"
    with model_path.open("wb") as model_file:
        pickle.dump(logistic, model_file)

    summary = {
        "input_file": str(input_path),
        "train_months": [str(train["month"].min()), str(train["month"].max())],
        "test_months": [str(test["month"].min()), str(test["month"].max())],
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "train_positive_rows": int(y_train.sum()),
        "test_positive_rows": int(y_test.sum()),
        "target": TARGET,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "leakage_excluded_features": ["bicycle_theft_count"],
        "rule_threshold_prior_3_month_theft_count": rule_threshold,
        "outputs": {
            "metrics": str(metrics_path),
            "test_predictions": str(predictions_path),
            "logistic_coefficients": str(coefficients_path),
            "model": str(model_path),
        },
    }
    summary_path = output_dir / "run_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(metrics_df.to_string(index=False))
    print(f"Saved metrics: {metrics_path}")
    print(f"Saved predictions: {predictions_path}")
    print(f"Saved coefficients: {coefficients_path}")
    print(f"Saved model: {model_path}")
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()

