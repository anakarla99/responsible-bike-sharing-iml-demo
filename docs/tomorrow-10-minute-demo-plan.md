# Tomorrow's 10-Minute Presentation + Demo Plan

## Timing

1. 0:00-1:00 - Domain and why it matters.
   - ResponsibleBikeSharing is a P2P bike-sharing app.
   - The hard problem is private-owner trust.

2. 1:00-2:00 - Problem statement.
   - The target is unsafe return risk, not only theft.
   - Unsafe return means late, outside zone, damaged, not returned, or stolen.

3. 2:00-3:30 - Solution overview.
   - Use an interpretable risk score.
   - Add verification only for risky returns.
   - Avoid demographic features.

4. 3:30-6:30 - Live demo.
   - Open the web demo.
   - Choose a return location and date/time.
   - Show that the model outputs the risk tier; the user does not choose high/medium/low.
   - Start with Central station / nightlife return zone: stronger verification.
   - Switch to Campus / office return zone: photo and reminder.
   - Switch to Residential park return zone: normal flow.
   - Explain that 2024 is the historical proxy training data, while the date/time field represents production app data collection.

5. 6:30-8:00 - Model evaluation.
   - Show MLflow metrics in the demo.
   - Logistic regression selected because it balances ranking quality and interpretability.
   - Key metrics: F1 0.575, ROC-AUC 0.813, average precision 0.571, Precision@Top20% 0.629.

6. 8:00-9:00 - Business value.
   - Show economic scenarios.
   - Base case is +367 CHF/month.
   - Conservative case is negative, so the model needs enough volume and risk exposure.

7. 9:00-10:00 - Limitation and next step.
   - Current data is a proxy from London bicycle-theft data.
   - Production model needs real ResponsibleBikeSharing reservation labels.
   - Recommendation: build the app with owner protection first-class.

## Backup if the live demo fails

- Use the final presentation deck.
- Open `outputs/final_presentation/ResponsibleBikeSharing_IML_Final_Pitch_contact_sheet.png`.
- Explain the three risk examples from `outputs/risk_scoring_demo/sample_return_risk_payload.json`.

