# Model Feature Set V1

Date: 2026-07-14

Project: ResponsibleBikeSharing risk scoring

## Goal

Train the first baseline model using the processed grid-month bicycle-theft risk table.

This is a proxy model for the course prototype. It does not yet predict actual ResponsibleBikeSharing reservation outcomes.

## Data File

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

## Row Meaning

One row is:

```text
one geographic grid cell in one month
```

## Target

```text
is_high_risk
```

Definition:

```text
1 if bicycle_theft_count >= 2 in the current grid-month
0 otherwise
```

## Do Not Use As Feature

```text
bicycle_theft_count
```

Reason:

It directly defines the target and would create data leakage.

## Chronological Split

Training:

```text
2024-01 to 2024-09
```

Test:

```text
2024-10 to 2024-12
```

Reason:

The class recommends not using a random split for time-ordered behavior. A chronological split better represents how the model would be used later: train on earlier data, score future contexts.

## Feature Set

### Time Features

- `month_number`
- `quarter`
- `season`

Why:

Bike theft risk can change by season and month.

### Location Grid Features

- `grid_row`
- `grid_col`
- `center_lat`
- `center_lon`
- `distance_to_sample_center_km`

Why:

The first proxy model learns spatial risk patterns. In the real app, these would later become return-zone or map-area features.

### Historical Risk Features

- `prior_month_theft_count`
- `prior_3_month_theft_count`
- `cumulative_prior_theft_count`

Why:

These are safe lag features. They use past observations to predict current/future risk.

## First Models

### Baseline 0: Majority Class

Predict every row as low risk.

Purpose:

Show what happens if the model does nothing useful.

### Baseline 1: Rule-Based Lag Model

Predict high risk when prior theft history in the same grid cell is above a threshold.

Purpose:

Create a simple explainable non-ML baseline.

### Model 1: Logistic Regression

Train a probabilistic classifier using the selected features.

Purpose:

Good first ML model because it is simple, interpretable, and aligned with a risk probability output.

## Evaluation Metrics

Use:

- accuracy;
- precision;
- recall;
- F1;
- ROC-AUC when probability scores are available;
- average precision when probability scores are available;
- precision@top20%;
- recall@top20%.

Why:

Unsafe return events are expected to be relatively rare in the real app. Accuracy alone would be misleading.

## How This Maps To Future App Data

Current proxy features:

- grid location;
- month;
- previous theft counts.

Future ResponsibleBikeSharing features:

- bike characteristics;
- pickup point;
- return point;
- return-zone distance;
- rental time;
- lock confirmation;
- return photo;
- user platform behavior;
- final safe/unsafe return outcome.

