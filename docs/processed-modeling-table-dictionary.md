# Processed Modeling Table Dictionary

Date: 2026-07-14

Table:

```text
data/processed/grid_month_bicycle_theft_risk_2024.csv
```

Script:

```text
scripts/build_grid_month_modeling_table.py
```

## Purpose

Create a first proxy modeling table from raw bicycle-theft events.

The table is not yet ResponsibleBikeSharing reservation data. It is an area/month risk table that lets us train and compare simple models for the course prototype.

## Row Meaning

One row represents:

```text
one geographic grid cell in one month
```

## Columns

- `grid_cell_id` - stable ID for the grid cell.
- `month` - calendar month, `YYYY-MM`.
- `month_number` - month number, 1 to 12.
- `quarter` - quarter number, 1 to 4.
- `season` - winter, spring, summer, or autumn.
- `grid_row` - row index in the sample grid.
- `grid_col` - column index in the sample grid.
- `center_lat` - latitude of the grid-cell center.
- `center_lon` - longitude of the grid-cell center.
- `distance_to_sample_center_km` - distance from this grid-cell center to the center of the sampled area.
- `prior_month_theft_count` - bicycle theft count in this grid cell in the previous month.
- `prior_3_month_theft_count` - bicycle theft count in this grid cell across the previous three months.
- `cumulative_prior_theft_count` - cumulative bicycle theft count in this grid cell before the current month.
- `bicycle_theft_count` - observed bicycle theft count in the current month.
- `is_high_risk` - proxy target label.

## Target Label

```text
is_high_risk = 1
```

when the current grid-month has a bicycle theft count at or above the selected high-risk threshold.

```text
is_high_risk = 0
```

otherwise.

## Leakage Warning

When training a model to predict `is_high_risk`, do not use `bicycle_theft_count` as an input feature. It directly defines the target.

Good first feature set:

- `month_number`
- `quarter`
- `season`
- `grid_row`
- `grid_col`
- `center_lat`
- `center_lon`
- `distance_to_sample_center_km`
- `prior_month_theft_count`
- `prior_3_month_theft_count`
- `cumulative_prior_theft_count`

Target:

- `is_high_risk`

