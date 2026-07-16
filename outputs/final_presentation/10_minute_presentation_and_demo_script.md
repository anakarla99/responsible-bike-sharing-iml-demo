# 10-Minute Presentation + Demo Script

## Before class

1. Start the demo backend:

```bash
python demo_app/server.py
```

2. Open the demo:

```text
http://127.0.0.1:8000
```

3. Optional check:

```bash
python demo_app/smoke_test.py
```

## 0:00-1:00 - Domain

ResponsibleBikeSharing is a P2P bike-sharing app for Switzerland. Users rent bikes from private owners, so the hardest problem is not only availability; it is owner trust.

## 1:00-2:00 - Problem

The business problem is unsafe return risk: late returns, wrong return zones, damage, not returned bikes, and theft. The goal is to reduce unsafe returns per 1,000 reservations without blocking normal users.

## 2:00-3:00 - Solution

The solution is an interpretable risk score that changes the return flow. Low risk stays smooth, medium risk asks for light evidence, and high risk asks for stronger verification.

## 3:00-6:30 - Live Demo

Open the demo app.

1. Start with Central station / nightlife return zone.
   - Say: "The input is the return location and date/time. The user is not choosing high risk; the model outputs it."
   - Show the high score and the action: safer return spot, return photo, lock verification, and caution hold if needed.

2. Change the return location to Campus / office return zone.
   - Say: "Now the context is different, so the model output changes."
   - Show the medium-risk action: return photo and responsibility reminder.

3. Change the return location to Residential park return zone.
   - Say: "For low-risk returns, the user keeps the normal smooth flow."
   - Show the low-risk action: accept normal return flow.

4. Point to the date/time field.
   - Say: "The current demo uses 2024 historical proxy data for training, but this is exactly the kind of timing feature the production app would collect from new real reservations."

5. Point to MLflow metrics.
   - Say: "The backend exposes the MLflow-tracked model comparison."

## 6:30-8:00 - Model Evaluation

The selected model is logistic regression. It is not the most complex model, but it is the best first choice because it balances ranking performance and interpretability.

Key metrics:

- F1: 0.575
- ROC-AUC: 0.813
- Average precision: 0.571
- Precision@Top20%: 0.629

## 8:00-9:00 - Business Value

The base economic scenario is +367 CHF per month. The conservative scenario is negative, which is important because it shows the feasibility boundary. The model is useful when the platform has enough rental volume and loss exposure.

## 9:00-10:00 - Honest Limitation and Close

The current model uses London bicycle-theft data as a proxy because ResponsibleBikeSharing does not yet have real reservation outcomes. The production model must be retrained on real unsafe_return_event labels.

Final sentence:

ResponsibleBikeSharing is feasible, but it should be built as a trust system for private bike owners, not only as a booking app.

