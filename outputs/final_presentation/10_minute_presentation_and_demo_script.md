# Short Presentation + Demo Script

## Before class

Start the demo backend:

```bash
python demo_app/server.py
```

Open:

```text
http://127.0.0.1:8000
```

Optional check:

```bash
python demo_app/smoke_test.py
```

## Timing

### 0:00-0:45 - Domain

ResponsibleBikeSharing is a P2P bike-sharing app for Switzerland. The question is whether private owners can trust the system enough to list their bikes.

### 0:45-1:30 - Problem

Unsafe returns are the risk: late return, wrong return zone, damage, or theft. This matters because owner trust decides whether the marketplace can exist.

### 1:30-2:15 - Solution

The model outputs a risk tier from the return context. Low risk keeps the normal flow, medium risk asks for a photo and reminder, and high risk asks for safer return guidance plus verification.

### 2:15-3:15 - Model result

The selected model is logistic regression. Key results: F1 0.575, ROC-AUC 0.813, average precision 0.571, Precision@Top20% 0.629. It is a good first model because it is explainable.

### 3:15-7:30 - Live demo

Show three examples:

1. Central station / nightlife return zone -> high risk.
2. Campus / office return zone -> medium risk.
3. Residential park return zone -> low risk.

Say clearly: the user chooses location and time; the model outputs the risk.

### 7:30-8:30 - Close

The demo is feasible. Production should collect real Swiss app labels and retrain on real unsafe_return_event outcomes. Source code is in the public GitHub repo.
