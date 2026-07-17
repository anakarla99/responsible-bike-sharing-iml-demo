# ResponsibleBikeSharing IML Final Presentation Speaker Script

## Core message

ResponsibleBikeSharing is feasible as a Swiss P2P bike-sharing app only if owner protection is designed as a first-class product feature. The first machine learning model should be interpretable and should guide targeted verification, not punish users automatically.

## Slide-by-slide talk track

### 1. Project question

Today I am presenting a feasibility study for ResponsibleBikeSharing, a P2P bike-sharing app for Switzerland. The question is not only whether people can rent bikes through an app. The real question is whether private bike owners can trust the system enough to list their own bikes.

### 2. Recommendation

My recommendation is to build the app, but to make owner protection central from the beginning. Existing services show that users already understand app-based bike rental. The missing piece for P2P is trust. A risk score can help by adding extra verification only when the rental context looks risky.

### 3. Class workflow

This slide shows the complete Industrial ML workflow we completed: domain research, problem statement, data pipeline, model training, evaluation, and demo. The important point is that this is not only an app idea. It is a product question connected to data, model results, business value, and limitations.

### 4. Market research

The market research compares PubliBike, Donkey Republic, Spinlister, and Santander Cycles. PubliBike and Donkey Republic show that app rental and guided returns are normal. Spinlister shows that P2P bike rental is understandable as a marketplace. Santander Cycles shows that late return and damage rules are normal risk controls. For our app, the lesson is that the idea is understandable, but owner protection must be stronger.

### 5. Business problem

The target problem is unsafe return risk. This includes theft, but also returning late, returning outside the allowed zone, damage, or a responsibility window being exceeded. The business goal is to reduce unsafe returns per 1,000 reservations while still allowing normal users to rent easily.

### 6. Dataset

The first dataset uses UK Police bicycle-theft records for central London in 2024. It gives 2,850 raw theft records, processed into 2,640 grid-month rows. This is not the final product dataset. It is a useful proxy to prove the workflow before the app has real reservation labels.

### 7. Features and fairness

The model uses context and platform-behavior signals: prior theft count, recent theft count, month, grid position, and distance to the sample center. I excluded demographics such as nationality, gender, name, language, and home address because those can create unfair or misleading decisions.

### 8. MLflow training setup

The training was structured like an MLflow experiment. I used a chronological split: January to September 2024 for training, and October to December 2024 for testing. I trained logistic regression, random forest, and gradient boosting, then compared their metrics on the same future test months.

### 9. Model training results

This is the main results slide. Logistic regression is selected because it has the best balance for this product: F1 of 0.575, ROC-AUC of 0.813, average precision of 0.571, and precision at the top-risk 20 percent of 0.629. Random forest has higher recall, but it creates more false positives, which can mean more unnecessary friction for users.

### 10. Why logistic regression

The selected model performs well where the product needs ranking: identifying the riskiest contexts for extra checks. Logistic regression is also easier to explain, which matters because the score can affect reminders, verification, and possibly deposit behavior.

### 11. Live demo behavior

In the live demo, the user selects return location and date/time. The user does not choose low, medium, or high risk; the model outputs that. Residential park is low risk and keeps the normal return flow. Campus or office is medium risk and asks for a photo reminder. Central station or nightlife is high risk and asks for safer return guidance plus lock and photo verification.

### 12. Economics

The economics show a feasibility boundary. In the conservative case, the net effect is negative. In the base case, targeted checks produce around +367 CHF per month. In the optimistic case, the value is much higher. This means the model becomes valuable when there is enough rental volume and enough loss exposure to justify the checks.

### 13. Limitations

The biggest limitation is that the current model uses proxy theft data, not real ResponsibleBikeSharing reservations. The production label should be unsafe_return_event from real reservations. The app should collect bike value, return-zone distance, lock status, photo status, and platform history.

### 14. Closing recommendation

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
