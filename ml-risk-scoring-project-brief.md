# ResponsibleBikeSharing ML Project Brief

Date: 2026-07-13

Course: Industrial Machine Learning

Working title: Loss and Theft Risk Scoring for P2P Bike Sharing

## 1. What The Teacher Wants

The class is not asking us to start directly from "which model should I train?" The expected process is:

1. Define a business or research project.
2. Formalize the business goal.
3. Convert the business goal into a valid math problem statement.
4. Explain the model usage scenario in the product or process.
5. Research the domain enough to understand the real-world constraints.
6. Pick a dataset that can illustrate the problem.
7. Estimate the potential economic effect before building the full system.
8. Prepare a 15-minute project pitch covering all of the above.

The main lesson from the class is that the math metric only matters if it supports the business goal. A model can have good accuracy and still be useless if the usage scenario or economic effect is wrong.

## 2. Project Context

ResponsibleBikeSharing is a peer-to-peer bike sharing app for Lausanne, Switzerland. Bike owners list their own bikes, renters reserve them through the app, unlock them, ride, and return them inside a geofenced zone.

The platform is different from station-based bike sharing because the platform does not own the bikes. If a bike is stolen, lost, or not safely returned, the owner loses property and the platform loses trust.

The app already has useful product hooks for this ML project:

- Reservations with `reserved_at`, `returned_at`, status, return latitude, return longitude, and return photo.
- Bike ownership and current responsibility through `owner_id`, `responsible_id`, and `responsibility_log`.
- Return-zone validation through `return_zones`.
- Caution/deposit logic through `required_caution` and `pricing_config`.
- Defect reporting through `defects`.

This means the ML project can become a real product feature instead of only a notebook.

## 3. Business Goal

Reduce bike loss, theft, and unsafe returns per 1,000 reservations while keeping the platform usable for renters and attractive for owners.

The goal is not only to predict risk. The goal is to use risk estimates to prevent bad outcomes.

Potential business actions:

- Suggest safer return zones when the proposed return location looks risky.
- Ask for a return photo or extra verification for higher-risk returns.
- Adjust the required caution/deposit based on risk.
- Flag high-risk situations for admin review.
- Give owners more confidence to list bikes on the platform.

## 4. Math Problem Statement

### Target Event

The target event is:

`not_safely_returned = 1`

This means a reservation ended with one of the following outcomes:

- Bike not returned.
- Bike returned outside a valid return zone.
- Bike returned but owner/admin later reports theft or loss.
- Bike returned with a serious unresolved defect or suspicious condition.
- Bike remains under renter responsibility beyond the allowed responsibility window.

Normal successful returns are:

`not_safely_returned = 0`

### Near-Term Problem

Because the platform does not yet have enough historical reservations, the first version should be a risk-factor scoring model.

Goal:

Rank return contexts by expected loss/theft risk using external data and domain-informed features.

This is useful for a demo and for collecting better platform data.

### Later Supervised Problem

Once the platform has enough reservation history, the final supervised problem becomes:

`P(not_safely_returned | reservation_context, bike_features, renter_features, return_context)`

Recommended model type:

- Binary classification.
- Probabilistic output.
- Ranking-friendly evaluation.

This lets the app say: "This reservation/return context has low, medium, or high risk."

## 5. Model Usage Scenario

The model should run during the reservation and return flow.

### At Reservation Time

Input:

- Bike location.
- Bike value or required caution.
- Time and day.
- User history, if available.
- Historical risk around the planned return area, if available.

Output:

- Risk tier: low, medium, high.
- Suggested caution/deposit.

Product action:

- Keep normal flow for low risk.
- Require higher caution or owner confirmation for high risk.

### At Return Time

Input:

- Proposed return latitude and longitude.
- Distance to allowed return zone center.
- Time of day.
- Day of week.
- Local theft/loss proxy risk.
- Bike/reservation history.
- Whether return photo is provided.

Output:

- Return risk score.
- Suggested action.

Product action:

- Low risk: accept return normally.
- Medium risk: accept return with photo.
- High risk: suggest a safer nearby return spot or request extra verification.

## 6. Features To Start With

Features that can exist before the platform has much history:

- Hour of day.
- Day of week.
- Weekend vs weekday.
- Season or month.
- Bike size category.
- Lights and bell availability.
- Bike value or required caution.
- Distance from bike origin or allowed zone.
- Return zone radius.
- Local proxy theft-risk level near the return point.
- Nearby public transport or high-traffic area indicator, if available.

Features that can be added later:

- Renter previous reservations.
- Renter previous late returns.
- Owner previous incident rate.
- Bike previous defect reports.
- Number of previous safe returns for the bike.
- Time since bike was listed.
- Actual lock GPS events, once smart lock integration exists.

## 7. Dataset Plan

### Immediate Dataset For Course Demo

Use an external public bicycle-theft or street-crime dataset as a proxy for location/time risk.

The proxy data does not perfectly represent Lausanne P2P bike sharing. That limitation is acceptable if we state it clearly:

- It is used to demonstrate the modeling workflow.
- It helps build a first risk-factor model.
- It will later be replaced by ResponsibleBikeSharing reservation outcomes.

Possible data sources:

- UK Police street-level crime API with bicycle-theft category.
- Toronto bicycle theft open data.
- Swiss or Lausanne open data if a suitable bike theft, mobility, or incident dataset is available.
- OpenStreetMap features for contextual location features.

### Future Platform Dataset

The platform should collect one row per reservation:

- Reservation ID.
- Bike ID.
- User ID.
- Reservation timestamp.
- Unlock timestamp.
- Lock timestamp.
- Return timestamp.
- Return latitude and longitude.
- Return zone ID.
- Whether return was accepted.
- Whether return photo was provided.
- Defect severity, if any.
- Responsibility duration.
- Final outcome label: safely returned or not safely returned.

## 8. Economic Effect Estimation

The economic effect should estimate whether the ML feature is worth building and operating.

### Variables

- `N`: number of reservations per month.
- `p0`: current unsafe return/loss rate without model.
- `p1`: unsafe return/loss rate after model actions.
- `L`: average financial loss per unsafe return.
- `C_model`: monthly cost to build, run, and maintain the model feature.
- `C_action`: extra monthly cost of interventions, such as manual reviews or photo checks.
- `F`: lost profit from added renter friction, if deposits or checks reduce usage.

### Monthly Economic Effect

```text
monthly_effect = N * (p0 - p1) * L - C_model - C_action - F
```

The project is economically useful if:

```text
monthly_effect > 0
```

### Example Scenario

This is only a placeholder example for the pitch:

```text
N = 1,000 reservations/month
p0 = 1.5% unsafe return/loss rate
p1 = 1.0% unsafe return/loss rate
L = 300 CHF average loss
C_model + C_action + F = 500 CHF/month

monthly_effect = 1,000 * (0.015 - 0.010) * 300 - 500
monthly_effect = 1,500 - 500
monthly_effect = 1,000 CHF/month
```

This means even a small reduction in unsafe returns can matter if the average bike loss is expensive.

## 9. Model Evaluation

Because unsafe returns will be rare, plain accuracy is not a good metric.

Recommended metrics:

- Precision at top K risk reservations.
- Recall at top K risk reservations.
- Precision-recall AUC.
- ROC-AUC as a secondary metric.
- Calibration error, because the output is used as a risk probability.
- Business metric: estimated CHF saved.

Recommended validation:

- Use a chronological train/validation/test split.
- Do not use random split once real platform data exists, because this is time-ordered behavior.
- Compare against a no-model baseline.
- Compare against a simple rule-based baseline.

## 10. Baseline And Model Plan

### Baseline 1: No Model

Every reservation uses the same caution/deposit and the same return flow.

### Baseline 2: Rule-Based Risk Score

Example:

- Higher risk at night.
- Higher risk in locations with high historical bicycle theft.
- Higher risk for expensive bikes.
- Higher risk for very large return zones.

### Model 1: Logistic Regression

Use as the first ML baseline because it is interpretable and works well for binary classification.

### Model 2: Random Forest Or Gradient Boosting

Use as a stronger model for non-linear interactions.

### Experiment Tracking

Use MLflow to log:

- Dataset version.
- Feature set.
- Model type.
- Hyperparameters.
- Metrics.
- Confusion matrix or top-K table.
- Saved model artifact.

This matches the experiment-management style shown in the class notebooks.

## 11. Success Criteria

Technical success:

- Build a reproducible dataset pipeline.
- Train at least one baseline model and one stronger model.
- Track experiments in MLflow.
- Show model metrics on a holdout test set.
- Produce a risk score for sample return locations.

Product success:

- Show how the risk score changes the app behavior.
- Demonstrate one simple risk-aware return or caution/deposit recommendation.
- Explain how the feature reduces losses without blocking normal users.

Pitch success:

- The business goal is clear.
- The math problem matches the business goal.
- The dataset is realistic enough for a first version.
- The economic effect formula is explicit.
- The demo makes the project feel like a real product.

## 12. Main Risks And Limitations

- External theft data may not match Lausanne or P2P bike sharing behavior.
- Incident labels will be rare, so evaluation must focus on ranking and precision at top risk.
- A risk model can create user friction if caution/deposits are too aggressive.
- The model must not punish users unfairly based on weak proxy features.
- Location data must be handled carefully because it can be sensitive.
- The first model should be presented as decision support, not as a final automated punishment system.

## 13. July 13 Deliverable

Today we should finish:

- One clear project brief.
- Business goal.
- Math problem statement.
- Usage scenario.
- Success criteria.
- Economic-effect formula.
- Dataset direction.
- First model plan.

The next workday should focus on domain research and choosing/downloading the dataset.

