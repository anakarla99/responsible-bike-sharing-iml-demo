# Dataset Decision

Date: 2026-07-14

Project: ResponsibleBikeSharing loss and theft risk scoring

## Selected Dataset For First Prototype

UK Police street-level crime API, `bicycle-theft` category.

API docs:

- https://data.police.uk/docs/method/crime-street/
- https://data.police.uk/docs/method/crime-categories/

## Why This Dataset

The first prototype needs event-level or area-level bicycle-theft data that can be downloaded quickly and used for model training.

The UK Police API is selected because it provides:

- bicycle-theft as a documented crime category;
- monthly data;
- approximate latitude and longitude;
- JSON API access;
- enough data volume to build a first model;
- a clear limitation statement around anonymized/approximate locations.

## What It Can Support

It can support:

- exploratory data analysis of bicycle theft concentration;
- area-month aggregation;
- hotspot/risk scoring;
- binary classification of high-risk grid-month cells;
- model comparison with MLflow;
- a demo risk tier for proposed return points.

## What It Cannot Support

It cannot directly prove:

- actual risk in Lausanne;
- risk for a P2P bike-sharing product;
- whether a specific ResponsibleBikeSharing renter will return a bike safely;
- exact address-level risk;
- causal impact of deposits or return guidance.

These limits are acceptable for the course if they are explained honestly.

## Backup Dataset Options

### Toronto Bicycle Theft Open Data

Potentially useful if we want richer bike-theft incident attributes from a city open-data portal.

Status:

- Keep as backup.
- Use only if it is easier to download and provides better fields.

### Swiss Federal / Cantonal Statistics

Useful for domain context if bicycle theft totals are available, but likely less useful for modeling if data is only aggregated and not location/time event-level.

Status:

- Use for research context if a good source is found.
- Do not use as the first modeling dataset unless granular data is available.

### PubliBike / Shared Mobility Data

Useful for comparing with Swiss bike-share operations and station geography.

Status:

- Use as product/domain context.
- Not selected as the main modeling dataset because station availability is not the same as theft/loss labels.

## First Modeling Target

For the first prototype, create a grid-month classification target:

```text
is_high_bicycle_theft_risk = 1
```

when a grid-month cell is in the top risk group by bicycle-theft count or normalized bicycle-theft share.

Otherwise:

```text
is_high_bicycle_theft_risk = 0
```

This is a proxy target.

The future production target should be:

```text
not_safely_returned = 1
```

from ResponsibleBikeSharing reservation outcomes.

## First Download Scope

Use a small first slice so the pipeline stays simple:

- City area: central London sample polygon.
- Category: `bicycle-theft`.
- Months: latest available or a fixed historical range such as 2024-01 to 2024-12.

After the first script works, expand to more months or a wider area.

## Download Result

Downloaded on 2026-07-14:

```text
2,850 bicycle-theft records
2024-01 to 2024-12
central London sample polygon
```

Files:

```text
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.csv
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.jsonl
data/raw/uk_police_bicycle_theft_2024-01_to_2024-12_metadata.json
```
