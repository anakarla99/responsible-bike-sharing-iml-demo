# Economic Effect Plan

Date: 2026-07-14

Project: ResponsibleBikeSharing risk scoring

## Goal

Estimate whether a risk-scoring feature could produce enough value to justify building it.

The model should not be evaluated only by ML metrics. It should be connected to business value:

```text
Can the model reduce unsafe returns enough to offset costs and user friction?
```

## Core Formula

```text
net_effect =
  avoided_loss
  - intervention_cost
  - model_operating_cost
  - user_friction_cost
```

Where:

```text
avoided_loss =
  prevented_unsafe_events * average_loss_per_event
```

## Model Link

Use the logistic regression model's `recall@top20%` to estimate how many unsafe events are captured if the app applies extra checks to the top 20% riskiest rentals/returns.

From the model comparison:

```text
recall@top20% = 0.494
precision@top20% = 0.629
```

Interpretation:

- If the app flags the top 20% riskiest contexts, it captures about 49.4% of high-risk events in the proxy test set.
- The flagged group is much riskier than average, so it is the natural place to apply extra verification.

## Product Intervention

The model does not prevent loss by itself. It enables interventions:

- require return photo;
- suggest safer return zone;
- increase caution/deposit for expensive bikes;
- require stronger lock/return confirmation;
- ask admin/owner confirmation for very high-risk cases.

## Scenario Variables

- `monthly_reservations`
- `unsafe_return_rate_without_model`
- `average_loss_chf`
- `intervention_success_rate`
- `intervention_cost_per_flagged_return_chf`
- `model_operating_cost_chf`
- `monthly_user_friction_cost_chf`

## Script

```text
scripts/economic_effect_scenarios.py
```

## Output

```text
outputs/economic_effect/economic_effect_scenarios.csv
outputs/economic_effect/economic_effect_scenarios.json
```

