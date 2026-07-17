# ResponsibleBikeSharing Project Summary, Features, and Risks

## One-sentence summary

ResponsibleBikeSharing is a Swiss P2P bike-sharing concept where machine learning estimates unsafe return risk so the app can protect private bike owners without adding friction to every rental.

## What was built

- A research notebook/project folder around the Industrial Machine Learning workflow.
- A processed modeling table from 2024 bicycle-theft proxy data.
- Three trained models: logistic regression, random forest, and gradient boosting.
- MLflow experiment tracking outputs and saved model artifacts.
- A live demo with a Python backend and a browser frontend.
- A final PowerPoint deck and short speaker scripts for a 10-minute presentation plus demo.

## Dataset and target

- Dataset: 2024 UK Police bicycle-theft records used as a proxy because the Swiss app does not yet have real reservation outcomes.
- Raw records: 2,850 bicycle-theft events.
- Processed table: 2,640 grid-month rows.
- Proxy target: `is_high_risk = 1` when a grid-month has at least two bicycle-theft records.
- Production target later: real `unsafe_return_event` from the app, such as late return, outside-zone return, damage, not returned, or stolen.

## Features used in the trained proxy model

- Time context: `month_number`, `quarter`, `season`.
- Spatial grid: `grid_row`, `grid_col`, `center_lat`, `center_lon`.
- Urban concentration: `distance_to_sample_center_km`.
- Local risk history: `prior_month_theft_count`, `prior_3_month_theft_count`, `cumulative_prior_theft_count`.

## Features deliberately not used

The model does not use name, gender, nationality, language, home address, or demographic identity features. This keeps the first version focused on context and location risk instead of personal characteristics.

## Best model and metrics

The selected model is logistic regression because it is interpretable and has the best balance for this product risk score.

- Accuracy: 0.724.
- Precision: 0.473.
- Recall: 0.732.
- F1: 0.575.
- ROC-AUC: 0.813.
- Average precision: 0.571.
- Precision@Top20%: 0.629.
- Recall@Top20%: 0.494.

## Demo behavior

- Low risk: normal return flow.
- Medium risk: return photo plus responsibility reminder.
- High risk: safer return guidance plus lock/photo verification.

## Is it worth making?

It is worth making as a controlled pilot, not as an immediate full production launch. The prototype shows that the ML workflow, demo app, and product behavior are feasible. The business case becomes stronger if the model prevents enough losses to cover support, verification, insurance, and user-friction costs.

Economic scenarios from the project:

- Conservative: -252 CHF per month.
- Base: +367 CHF per month.
- Optimistic: +3,786 CHF per month.

## Technologies used

- Backend demo: Python standard-library web server with JSON API endpoints.
- Frontend demo: vanilla HTML, CSS, and JavaScript served by the backend.
- ML: pandas, scikit-learn, MLflow artifacts, saved model files, metrics CSVs, and thresholds JSON.
- Presentation: PowerPoint deck with speaker notes and rendered QA previews.

## Main risks of making the app

- Data risk: the current model uses London theft proxy data, not real Swiss P2P bike return data.
- Model risk: false positives can annoy good users, while false negatives can miss risky returns.
- Fairness and privacy risk: even without demographic features, location-based risk can affect areas unevenly.
- Business risk: verification steps can reduce adoption if the product feels too strict.
- Economic risk: the app only makes sense if avoided losses are larger than verification, support, and insurance costs.
- Operations risk: owner disputes, damage claims, late returns, and support rules must be clear.
- Hardware risk: GPS, smart locks, Bluetooth, and phone location can fail in real usage.
- Legal risk: deposits, insurance, liability, and privacy compliance need expert review.
- Marketplace risk: the app needs enough owners and renters in the same places at the same time.

## Final recommendation

The project is feasible as a strong Industrial Machine Learning demo and research prototype. For a real launch, the next step is to collect real ResponsibleBikeSharing outcomes in Switzerland, retrain the model, and validate that the risk score improves safety without hurting normal users.
