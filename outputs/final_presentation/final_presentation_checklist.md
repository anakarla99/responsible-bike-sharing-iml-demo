# Final Presentation Checklist

## Files to use

- Main deck: `ResponsibleBikeSharing_IML_Final_Pitch.pptx`
- Speaker script: `final_presentation_speaker_script.md`
- 10-minute demo script: `10_minute_presentation_and_demo_script.md`
- Visual QA contact sheet: `ResponsibleBikeSharing_IML_Final_Pitch_contact_sheet.png`
- Live demo app: `demo_app/`

## Live demo run commands

From the project root:

```bash
python demo_app/server.py
```

Open:

```text
http://127.0.0.1:8000
```

Optional pre-class check:

```bash
python demo_app/smoke_test.py
```

## What to say if the teacher asks for the project goal

The goal is to evaluate whether ResponsibleBikeSharing is feasible as a Swiss P2P bike-sharing app, and whether machine learning can support owner protection by estimating unsafe return risk.

## What to say if the teacher asks what was trained

I trained and compared simple risk models on a processed proxy dataset built from 2024 bicycle-theft records. The selected model is logistic regression because it performs well on ranking metrics and is interpretable.

## Key numbers to remember

- Raw records: 2,850 bicycle-theft events.
- Processed modeling rows: 2,640 grid-month rows.
- Features used: month/quarter/season, grid location, center latitude/longitude, distance to sample center, and prior local theft counts.
- Features not used: name, gender, nationality, language, home address, or demographic identity.
- Selected model: logistic regression.
- Accuracy: 0.724.
- Precision: 0.473.
- Recall: 0.732.
- F1: 0.575.
- ROC-AUC: 0.813.
- Average precision: 0.571.
- Precision at top-risk 20 percent: 0.629.
- Recall at top-risk 20 percent: 0.494.
- Base economic scenario: +367 CHF per month.
- Conservative economic scenario: -252 CHF per month.
- Optimistic economic scenario: +3,786 CHF per month.

## Full model comparison

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | Average Precision | Precision@Top20% | Recall@Top20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic regression | 0.724 | 0.473 | 0.732 | 0.575 | 0.813 | 0.571 | 0.629 | 0.494 |
| Random forest | 0.648 | 0.408 | 0.839 | 0.549 | 0.794 | 0.542 | 0.576 | 0.452 |
| Gradient boosting | 0.744 | 0.497 | 0.554 | 0.524 | 0.786 | 0.538 | 0.583 | 0.458 |

## Industrial ML course alignment

- Business objective: reduce unsafe returns per 1,000 reservations without blocking normal users.
- ML objective: rank rental/return contexts by probability of unsafe return risk.
- Target variable: proxy high-risk bicycle-theft grid-month, later replaced by real `unsafe_return_event`.
- Feature engineering: location grid, seasonality, urban concentration, and local historical risk signals.
- Baseline/modeling work: logistic regression, random forest, gradient boosting.
- Experiment tracking: MLflow comparison outputs and saved models.
- Technical metrics: accuracy, precision, recall, F1, ROC-AUC, average precision, precision@top20%, recall@top20%.
- Product metric: unsafe returns avoided while limiting unnecessary user friction.
- Economic metric: monthly net effect in CHF across conservative, base, and optimistic scenarios.
- Fairness/design constraint: no demographic identity features.
- Limitation: current model is a proxy and must be retrained on real app reservation outcomes.

## Strongest argument

Shared bike usage is already familiar to Swiss and European users. The risk is different because this is P2P, so the product must protect private owners through return zones, lock/photo verification, responsibility tracking, and targeted ML-based checks.

## Honest limitation

The current dataset is a proxy. It proves the research and modeling workflow, but the final production model needs real ResponsibleBikeSharing reservation outcomes.

## Risks of making the app

- Data risk: London theft records may not represent Swiss P2P bike returns.
- Model risk: false positives create unnecessary friction; false negatives miss risky returns.
- Fairness and privacy risk: location-based risk can still affect neighborhoods unevenly, even without demographic features.
- Business risk: verification costs and user friction may be higher than the avoided losses at low volume.
- Operations risk: disputes, damage claims, late returns, and owner support need clear processes.
- Hardware risk: GPS, smart locks, Bluetooth, and phone location can fail.
- Legal risk: deposits, insurance, liability, and Swiss/EU privacy rules need review.
- Marketplace risk: the app needs enough owners and renters at the same time to work.

## Sources used

- PubliBike: how-it-works service information.
- Donkey Republic: app rental and drop-off flow.
- Transport for London Santander Cycles: pricing, late return, and damage rules.
- Wired: Spinlister P2P bicycle rental marketplace coverage.
- UK Police API: street-level bicycle-theft data source.

## Final rehearsal order for the short deck

1. Slide 1: say the domain in one sentence.
2. Slide 2: explain the math target: `P(unsafe_return_event = 1 | x)`.
3. Slide 3: explain the dataset and proxy limitation.
4. Slide 4: explain the features used and features excluded.
5. Slide 5: use the flow guide as the project map.
6. Slide 6: name the three trained models and selected model.
7. Slide 7: explain how risk changes the return flow.
8. Slide 8: open the live demo and show high, medium, and low risk.
9. Slide 9: answer whether the app is worth making.
10. Slide 10: close with the recommendation and source-code link.

## Live demo talking points

- The input is return location plus date/time. The user does not choose high, medium, or low risk.
- Central station / nightlife return zone usually outputs high risk: safer return guidance, return photo, lock verification, and caution hold if needed.
- Campus / office return zone usually outputs medium risk: return photo and responsibility reminder.
- Residential park return zone usually outputs low risk: normal return flow.
- 2024 is historical proxy training data. The date/time field shows how the real app would collect newer live return data for future retraining.
- MLflow panel: shows model comparison and why logistic regression was selected.
- Economics panel: shows when the model creates positive value.
- If asked whether the app is worth making: say it is worth piloting, but full launch needs real Swiss labels and validation.
