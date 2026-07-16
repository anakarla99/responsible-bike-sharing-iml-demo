# First Baseline Model Results

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## What Was Trained

The first baseline models were trained on the processed proxy bicycle-theft risk table:

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

The target was:

```text
is_high_risk
```

where:

```text
is_high_risk = 1 when bicycle_theft_count >= 2
```

This is a proxy target for high bicycle-theft area/month risk. It is not yet the final ResponsibleBikeSharing target.

## Split

Training data:

```text
2024-01 to 2024-09
1,980 rows
540 positive rows
```

Test data:

```text
2024-10 to 2024-12
660 rows
168 positive rows
```

## Models Compared

1. Majority baseline: predict all rows as low risk.
2. Rule baseline: predict high risk based on prior three-month theft count.
3. Logistic regression: probabilistic classifier using time, location, and lag features.

## Test Results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Average Precision | Precision@Top20% | Recall@Top20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority low risk | 0.745 | 0.000 | 0.000 | 0.000 | n/a | n/a | n/a | n/a |
| Rule baseline | 0.645 | 0.403 | 0.815 | 0.539 | 0.774 | 0.521 | 0.561 | 0.440 |
| Logistic regression | 0.724 | 0.473 | 0.732 | 0.575 | 0.813 | 0.571 | 0.629 | 0.494 |

## Interpretation

The majority baseline has decent accuracy only because most rows are low risk. It completely fails at the real task because it detects zero high-risk rows.

The rule baseline is useful: it finds many high-risk rows, but it also produces many false positives.

Logistic regression is the best first model:

- better F1 than the rule baseline;
- better ROC-AUC;
- better average precision;
- better precision in the top 20% highest-risk rows;
- still simple and explainable.

## Most Important Logistic Regression Signals

Top absolute coefficients:

| Feature | Coefficient | Interpretation |
| --- | ---: | --- |
| `cumulative_prior_theft_count` | 0.804 | More historical theft in the same cell increases risk. |
| `month_number` | -0.677 | Later months in this sample trend lower after other features are included. |
| `distance_to_sample_center_km` | -0.361 | More central cells are riskier in this sample. |
| `prior_3_month_theft_count` | 0.356 | Recent theft history increases risk. |
| `season_spring` | -0.174 | Spring is lower risk than the reference season in this model. |

## Why This Supports The Project

The model is not yet predicting real app incidents, but it shows the workflow is plausible:

1. collect context data;
2. create a risk label;
3. avoid demographic features;
4. train a simple probabilistic model;
5. rank higher-risk contexts;
6. connect the score to product actions.

For the app, the future target should be:

```text
unsafe_return_event
```

using ResponsibleBikeSharing reservation outcomes.

## Files Created

Metrics:

```text
outputs/first_baseline_model/metrics.csv
```

Predictions:

```text
outputs/first_baseline_model/test_predictions.csv
```

Coefficients:

```text
outputs/first_baseline_model/logistic_coefficients.csv
```

Saved model:

```text
models/logistic_regression_risk_baseline.pkl
```

Training script:

```text
scripts/train_first_baselines.py
```

## Next Modeling Step

Add MLflow tracking and train a stronger model such as Random Forest or Gradient Boosting. The first stronger model should still be evaluated against the same chronological test split.

