# Economic Effect Results

Date: 2026-07-14

Project: ResponsibleBikeSharing feasibility and risk scoring

## Goal

Estimate whether the risk-scoring feature could be economically useful.

The ML model does not create value by itself. It creates value only if its risk ranking helps the app prevent unsafe returns, theft, damage, or late returns.

## Formula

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

## Link To Model Result

Use the logistic regression model because it was the best first model in the MLflow comparison.

Model ranking metric:

```text
recall@top20% = 0.494
precision@top20% = 0.629
```

Interpretation:

If the app applies extra return verification to the top 20% riskiest rentals/returns, the model captures about 49.4% of high-risk events in the proxy test set.

## Product Intervention Assumption

For flagged high-risk rentals/returns, the app may:

- require a return photo;
- suggest a safer return point;
- require stronger lock confirmation;
- increase caution/deposit for expensive bikes;
- request owner/admin confirmation in very high-risk cases.

The scenarios assume these interventions prevent only a fraction of the identified unsafe events.

## Scenario Results

| Scenario | Reservations / month | Unsafe rate before model | Avg loss | Prevented events / month | Avoided loss | Total cost | Net effect | ROI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conservative | 500 | 0.8% | 250 CHF | 0.59 | 148 CHF | 400 CHF | -252 CHF | -0.63 |
| Base | 1,000 | 1.5% | 350 CHF | 3.33 | 1,167 CHF | 800 CHF | 367 CHF | 0.46 |
| Optimistic | 2,000 | 2.0% | 450 CHF | 11.86 | 5,336 CHF | 1,550 CHF | 3,786 CHF | 2.44 |

## Interpretation

The feature is not automatically worth building at very small scale or very low loss rates. In the conservative scenario, the expected avoided loss is too small to cover the operating cost and user friction.

In the base scenario, the feature becomes economically positive:

```text
net_effect = +367 CHF / month
```

In the optimistic scenario, the effect is much stronger:

```text
net_effect = +3,786 CHF / month
```

This means the feasibility depends on:

- enough rental volume;
- enough real unsafe-return risk;
- meaningful bike value at risk;
- interventions that actually prevent a portion of incidents;
- keeping friction and operations cost low.

## Break-Even Insight

In the base scenario, the feature breaks even if the average avoided loss is around:

```text
240 CHF per prevented unsafe event
```

The assumed average loss is:

```text
350 CHF
```

So the base scenario has room to be economically useful.

In the conservative scenario, break-even average loss is around:

```text
675 CHF
```

That is too high for many ordinary bikes, which is why the conservative case is negative.

## Pitch Conclusion

Risk scoring is economically promising only if ResponsibleBikeSharing reaches meaningful rental volume and owner loss exposure. The model is most useful as a targeted friction tool: apply extra checks to the top-risk 20%, not to everyone.

This supports the product strategy:

```text
normal flow for low risk;
extra verification for high risk.
```

That protects owners without making every renter experience heavy friction.

## Outputs

Scenario table:

```text
outputs/economic_effect/economic_effect_scenarios.csv
```

Scenario JSON:

```text
outputs/economic_effect/economic_effect_scenarios.json
```

Script:

```text
scripts/economic_effect_scenarios.py
```

