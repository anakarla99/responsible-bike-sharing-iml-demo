# MLflow Model Comparison Results

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## What Was Done

Added MLflow experiment tracking and compared three machine-learning models on the same chronological split:

- logistic regression;
- random forest;
- gradient boosting.

The experiment uses the processed proxy dataset:

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

Train:

```text
2024-01 to 2024-09
```

Test:

```text
2024-10 to 2024-12
```

## MLflow Tracking

Tracking backend:

```text
mlflow/mlflow.db
```

Artifact folder:

```text
mlflow/artifacts/
```

Experiment name:

```text
ResponsibleBikeSharing risk scoring
```

Run script:

```text
scripts/train_mlflow_model_comparison.py
```

## Test Results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Average Precision | Precision@Top20% | Recall@Top20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic regression | 0.724 | 0.473 | 0.732 | 0.575 | 0.813 | 0.571 | 0.629 | 0.494 |
| Random forest | 0.648 | 0.408 | 0.839 | 0.549 | 0.794 | 0.542 | 0.576 | 0.452 |
| Gradient boosting | 0.744 | 0.497 | 0.554 | 0.524 | 0.786 | 0.538 | 0.583 | 0.458 |

## Best First Model

Recommended first model:

```text
logistic_regression
```

Why:

- highest F1;
- highest ROC-AUC;
- highest average precision;
- highest precision among the top 20% highest-risk rows;
- easiest model to explain in the pitch;
- aligns with the product need for an interpretable risk score.

## Interpretation

Random forest catches more high-risk rows, but it creates more false positives. That means more user friction if used directly in the app.

Gradient boosting has the highest accuracy, but lower recall and lower ranking quality than logistic regression.

Logistic regression is the best balance for this first project stage. It is not only competitive; it is also more explainable, which matters because the model could influence deposits, verification, and return friction.

## Most Consistent Feature Signals

The strongest recurring signals across models are:

- cumulative prior theft count in the same grid cell;
- prior three-month theft count;
- location/grid position;
- distance to the sampled area center.

This supports the idea that context risk can be learned from historical area patterns without using demographic features.

## Outputs

Metrics:

```text
outputs/mlflow_model_comparison/model_comparison_metrics.csv
```

Predictions:

```text
outputs/mlflow_model_comparison/model_comparison_predictions.csv
```

Feature importances:

```text
outputs/mlflow_model_comparison/all_feature_importances.csv
```

Summary:

```text
outputs/mlflow_model_comparison/mlflow_comparison_summary.json
```

Models:

```text
models/logistic_regression.pkl
models/random_forest.pkl
models/gradient_boosting.pkl
```

## How To Open MLflow UI

From the project folder, run:

```bash
python -m mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --host 127.0.0.1 --port 5000
```

Then open:

```text
http://127.0.0.1:5000
```

## Pitch Sentence

The model comparison showed that a simple logistic regression gives the best first risk-ranking performance, outperforming random forest and gradient boosting on average precision and top-risk precision. This is good for the product because the first risk model should be explainable, not only accurate.

