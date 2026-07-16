# Risk Scoring Product Demo Plan

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## Goal

Show how the trained model could become a product feature.

The demo should answer:

```text
If a user tries to return a bike here and now, what does the app do?
```

## Inputs

For the current proxy demo:

- return latitude;
- return longitude;
- return month;
- historical area risk features from the processed grid table.

For the future real app:

- bike value or caution;
- pickup point;
- return point;
- return-zone distance;
- reservation and return time;
- lock status;
- return photo status;
- user platform behavior;
- bike history.

## Output

The model returns:

```text
risk_score
risk_tier
recommended_action
```

## Risk Tiers

Low risk:

```text
normal return flow
```

Medium risk:

```text
accept return with photo and clear responsibility reminder
```

High risk:

```text
suggest safer return spot, require return photo, verify lock closure, keep caution until owner/admin confirmation if needed
```

## Threshold Logic

Use test-set logistic regression scores:

- medium threshold = median score;
- high threshold = 80th percentile score.

This matches the economic-effect logic:

```text
apply extra checks to the top 20% riskiest cases
```

## Script

```text
scripts/score_return_risk_demo.py
```

## Outputs

```text
outputs/risk_scoring_demo/sample_return_risk_scores.csv
outputs/risk_scoring_demo/risk_thresholds.json
outputs/risk_scoring_demo/sample_return_risk_payload.json
```

## Important Limitation

This is a product-behavior demo using the proxy London theft model.

It should not be presented as a real Lausanne risk engine. The production version must be trained on ResponsibleBikeSharing reservation outcomes.

