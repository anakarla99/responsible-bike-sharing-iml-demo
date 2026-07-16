# Risk Scoring Product Demo Results

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## What Was Built

Created an app-facing demo that converts the model output into product behavior.

Script:

```text
scripts/score_return_risk_demo.py
```

Outputs:

```text
outputs/risk_scoring_demo/sample_return_risk_scores.csv
outputs/risk_scoring_demo/risk_thresholds.json
outputs/risk_scoring_demo/sample_return_risk_payload.json
```

## Goal

Show how ResponsibleBikeSharing could use a risk model in the return flow:

```text
return location + time/context -> risk score -> tier -> app action
```

## Risk Thresholds

The thresholds come from the logistic regression score distribution on the test set.

```text
medium threshold = 0.3639
high threshold   = 0.8134
```

Rules:

```text
low risk    = score < 0.3639
medium risk = score >= 0.3639 and < 0.8134
high risk   = score >= 0.8134
```

This matches the economic-effect logic:

```text
apply the strongest extra checks only to the top 20% riskiest cases
```

## Demo Cases

| Demo case | Month | Risk score | Tier | Recommended action |
| --- | --- | ---: | --- | --- |
| Low-risk example | 2024-12 | 0.0167 | low | Accept normal return flow. |
| Medium-risk example | 2024-11 | 0.3656 | medium | Accept return with return photo and clear responsibility reminder. |
| High-risk example | 2024-10 | 0.9999 | high | Suggest safer return spot, require return photo, verify lock closure, keep caution until owner/admin confirmation if needed. |

## Why The High-Risk Case Is High

The high-risk example has strong historical context signals:

```text
prior_month_theft_count = 9
prior_3_month_theft_count = 28
cumulative_prior_theft_count = 49
```

This is important for the pitch: the model is reacting to place/time risk and historical context, not demographics.

## Product Interpretation

The model should not punish users automatically.

It should adjust the return flow:

- low risk: keep the experience smooth;
- medium risk: add light verification;
- high risk: guide the user to a safer return and require stronger verification.

This connects the model to the app feasibility problem:

```text
protect owners without making every renter experience heavy friction
```

## Example Payload Shape

The app/backend could return:

```json
{
  "risk_score": 0.3656,
  "risk_tier": "medium",
  "recommended_action": "Accept return with return photo and clear responsibility reminder."
}
```

## Limitation

This is still a proxy demo using the London bicycle-theft model.

The real ResponsibleBikeSharing version should replace proxy risk features with:

- real reservation outcomes;
- bike features;
- return-zone distance;
- lock confirmation;
- return photo status;
- platform behavior;
- local Swiss/Lausanne risk context if available.

