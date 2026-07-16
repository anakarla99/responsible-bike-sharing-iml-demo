# First Baseline Model Plan

Date: 2026-07-14

## Objective

Train the first risk-scoring baseline using the proxy grid-month bicycle-theft table.

## Data

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

## Split

Train:

```text
2024-01 to 2024-09
```

Test:

```text
2024-10 to 2024-12
```

## Models

### Majority Baseline

Predict every grid-month as low risk.

### Rule Baseline

Predict high risk when the previous three months of theft count in the same grid cell crosses a threshold.

The threshold is chosen on training data only.

### Logistic Regression

Uses time, location, and lagged theft features.

This is the first ML model because it is:

- simple;
- probabilistic;
- interpretable;
- good for explaining feature effects.

## Evaluation

Use:

- accuracy;
- precision;
- recall;
- F1;
- ROC-AUC;
- average precision;
- precision@top20%;
- recall@top20%.

## Expected Limitation

This is not yet a true app-risk model. It predicts proxy high bicycle-theft area/months using public London data.

The later production model should use ResponsibleBikeSharing reservation outcomes.

