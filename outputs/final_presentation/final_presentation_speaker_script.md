# ResponsibleBikeSharing IML Final Presentation Speaker Script

## Core message

ResponsibleBikeSharing is feasible as a Swiss P2P bike-sharing app only if owner protection is designed as a first-class product feature. The first machine learning model should be interpretable and should guide targeted verification, not punish users automatically.

## Slide-by-slide talk track

### 1. Project question

Today I am presenting a feasibility study for ResponsibleBikeSharing, a P2P bike-sharing app for Switzerland. The question is not only whether people can rent bikes through an app. The real question is whether private bike owners can trust the system enough to list their own bikes.

### 2. Recommendation

My recommendation is to build the app, but to make owner protection central from the beginning. Existing services show that users already understand app-based bike rental. The missing piece for P2P is trust. A risk score can help by adding extra verification only when the rental context looks risky.

### 3. Market research

The market research compares PubliBike, Donkey Republic, Spinlister, and Santander Cycles. PubliBike and Donkey Republic show that app rental and guided returns are normal. Spinlister shows that P2P bike rental is understandable as a marketplace. Santander Cycles shows that late return and damage rules are normal risk controls. For our app, the lesson is that the idea is understandable, but owner protection must be stronger.

### 4. Business problem

The target problem is unsafe return risk. This includes theft, but also returning late, returning outside the allowed zone, damage, or a responsibility window being exceeded. The business goal is to reduce unsafe returns per 1,000 reservations while still allowing normal users to rent easily.

### 5. ML statement

The model ranks rental contexts by the probability of an unsafe return event. The important design choice is that I avoid demographics such as nationality, gender, name, language, or home address. The model should learn from context and platform behavior, not identity.

### 6. Dataset

The first dataset uses UK Police bicycle-theft records for central London in 2024. It gives 2,850 raw theft records, processed into 2,640 grid-month rows. This is not the final product dataset. It is a useful proxy to prove the workflow before the app has real reservation labels.

### 7. Model comparison

I compared logistic regression, random forest, and gradient boosting. Logistic regression is the selected model because it performs best or competitively on the ranking metrics that matter for targeted verification. It reaches 0.813 ROC-AUC and 0.629 precision in the top-risk 20 percent.

### 8. Model signals

The strongest signals are contextual: prior theft counts, short-term theft counts, distance to sample center, and grid position. The excluded features are identity-based. This matters because the model will influence product friction, so it needs to be explainable and defensible.

### 9. Product behavior

The risk score should change the return flow. Low risk keeps the normal return flow. Medium risk adds a return photo and a reminder. High risk asks for a safer return spot and lock/photo verification. The point is not to block users automatically, but to add the right amount of protection.

### 10. Economics

The economics show a feasibility boundary. In the conservative case, the net effect is negative. In the base case, targeted checks produce around +367 CHF per month. In the optimistic case, the value is much higher. This means the model becomes valuable when there is enough rental volume and enough loss exposure to justify the checks.

### 11. Limitations

The biggest limitation is that the current model uses proxy theft data, not real ResponsibleBikeSharing reservations. The production label should be unsafe_return_event from real reservations. The app should collect bike value, return-zone distance, lock status, photo status, and platform history.

### 12. Closing recommendation

My final recommendation is to build the app, but not as only a booking app. It should be a trust system for private bike owners. The next step is to collect real outcomes, keep the first production model interpretable, and use risk scoring to target verification instead of adding friction to everyone.

## Questions to be ready for

- Why use UK Police data if the app is for Switzerland?
  - Because real reservation outcomes do not exist yet. The dataset is a proxy to demonstrate the ML workflow, not the final production model.
- Why not use user demographics?
  - Because demographics can create unfair decisions and may train the model in the wrong direction. The app should use rental context, bike features, return behavior, and platform events.
- Why choose logistic regression instead of a more complex model?
  - It performs best or competitively on the ranking metrics and is easier to explain when model outputs affect deposits, checks, or return verification.
- What is the final product use of the model?
  - It should decide how much verification is needed in the rental or return flow, not automatically accuse or reject users.
- What is the next data collection step?
  - Add an unsafe_return_event label to app reservations and collect non-demographic features from trips, bikes, locks, return zones, photos, and platform history.

