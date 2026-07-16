# July 14 Deliverable Summary

Date: 2026-07-14

## Completed Today

Created a separate Industrial Machine Learning project workspace outside the BikeApp repository.

Added:

- `README.md`
- `docs/july-14-domain-research.md`
- `docs/dataset-decision.md`
- `docs/raw-data-dictionary.md`
- `docs/revised-project-direction.md`
- `docs/feature-and-fairness-plan.md`
- `docs/market-research-similar-services.md`
- `docs/processed-modeling-table-dictionary.md`
- `scripts/download_uk_police_bicycle_theft.py`
- `scripts/build_grid_month_modeling_table.py`
- raw downloaded dataset files under `data/raw/`
- processed modeling table under `data/processed/`

## Revised Framing

After discussion, the project is now framed as a feasibility study:

```text
Is a peer-to-peer bike-sharing app feasible in Switzerland, and can risk scoring make it safer for owners and acceptable for renters?
```

The ML model supports the feasibility study by estimating unsafe-return risk, but the project is not only a theft-prediction notebook.

The target is now broader:

```text
unsafe_return_event
```

including stolen bike, not returned, very late return, outside-zone return, serious damage, or responsibility window exceeded.

The model should avoid demographic features and use bike, trip, return, and platform-behavior features instead.

## Dataset Chosen

Selected the UK Police street-level crime API as the first proxy dataset.

Category:

```text
bicycle-theft
```

Scope:

```text
central London sample polygon
2024-01 to 2024-12
```

Source:

- https://data.police.uk/docs/method/crime-street/

## Downloaded Files

```text
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.csv
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.jsonl
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12_metadata.json
```

## Sanity Check

Downloaded records:

```text
2,850 rows
13 columns
```

Monthly counts:

```text
2024-01    221
2024-02    212
2024-03    206
2024-04    211
2024-05    249
2024-06    251
2024-07    289
2024-08    266
2024-09    276
2024-10    303
2024-11    208
2024-12    158
```

## Processed Modeling Table

Created:

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

Shape:

```text
2,640 rows
15 columns
```

Row meaning:

```text
one geographic grid cell in one month
```

High-risk proxy target:

```text
is_high_risk = 1 when bicycle_theft_count >= 2
```

Target balance:

```text
0    1,932 rows
1      708 rows
```

Important:

```text
bicycle_theft_count is the observed current-month count. Do not use it as a model input when predicting is_high_risk.
```

## Why This Is Good Enough For The Course Prototype

The dataset gives us enough data to:

- show a real data pipeline;
- aggregate theft counts by place and month;
- create a high-risk vs low-risk proxy label;
- train a first baseline model;
- connect the model output to the ResponsibleBikeSharing product idea.

## What We Must Say Honestly

This dataset is not Lausanne data and it is not ResponsibleBikeSharing reservation data.

It is a proxy dataset for a first industrial ML prototype. The final product model should later use actual platform data:

```text
reservation outcome = safely returned / not safely returned
```

## July 15 Next Step

Create a processed modeling table:

```text
grid_cell_id
month
center_lat
center_lon
bicycle_theft_count
season
month_number
is_high_risk
```

Then train:

1. rule-based baseline;
2. logistic regression;
3. random forest or gradient boosting;
4. track the experiments with MLflow.
