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

### 0:00-0:40 - Domain

ResponsibleBikeSharing is a P2P bike-sharing app for Switzerland. The question is whether private owners can trust the system enough to list their bikes.

### 0:40-1:30 - Problem + math

Unsafe return risk is the target. The model estimates `P(unsafe_return_event = 1 | x)`, where `x` includes return location, time context, local risk history, and bike/trip context.

### 1:30-2:15 - Dataset

The first dataset is a proxy: 2024 UK Police bicycle-theft records. It has 2,850 raw records and 2,640 processed grid-month rows.

### 2:15-3:05 - Features

The features used now are time context, location grid, distance to the sample center, and recent local theft history. I did not use demographic identity features, because that could push the model in the wrong direction.

### 3:05-3:50 - Flow

Show the project flow guide: raw data, processing, MLflow training, evaluation, and demo API.

### 3:50-4:45 - Models

I trained logistic regression, random forest, and gradient boosting. Logistic regression is selected because it is explainable and has the best balance for ranking risky cases.

### 4:45-5:25 - Solution

The risk score changes the return flow: normal return, photo reminder, or stronger lock/photo verification.

### 5:25-8:20 - Live demo

Show three examples:

1. Central station / nightlife return zone -> high risk.
2. Campus / office return zone -> medium risk.
3. Residential park return zone -> low risk.

Say clearly: the user chooses location and time; the model outputs the risk.

### 8:20-9:20 - Is it worth making?

The honest answer is yes for a controlled pilot, but not yet for a full launch. The economics can be positive, but only if the model reduces real losses without adding too much friction.

### 9:20-10:00 - Close

The demo is feasible. Production should collect real Swiss app labels and retrain on real `unsafe_return_event` outcomes.
