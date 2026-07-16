# ResponsibleBikeSharing Demo App

This is the 10-minute presentation demo for the Industrial Machine Learning project.

It includes:

- a frontend risk console;
- a backend API;
- trained-model scoring when scikit-learn is available;
- a fallback to saved MLflow prediction outputs;
- model comparison metrics from the MLflow experiment;
- economic-effect scenarios.

## Local Run

From the project root:

```bash
python -m pip install -r demo_app/requirements.txt
python demo_app/server.py
```

Then open:

```text
http://127.0.0.1:8000
```

Before presenting, you can check the demo with:

```bash
python demo_app/smoke_test.py
```

If your terminal uses the Windows launcher:

```bash
py -3 -m pip install -r demo_app/requirements.txt
py -3 demo_app/server.py
```

## Optional MLflow UI

In another terminal:

```bash
python -m mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --host 127.0.0.1 --port 5000
```

Then open:

```text
http://127.0.0.1:5000
```

## Deploy

For Render or a similar Python web service:

- Build command: `pip install -r demo_app/requirements.txt`
- Start command: `python demo_app/server.py --host 0.0.0.0 --port $PORT`

The frontend is served by the same backend, so no separate frontend deployment is required.

## Demo Flow

1. Start with the problem: P2P bike sharing depends on private-owner trust.
2. Pick a realistic return location from the list. The selected location is the input, not the risk tier.
3. Pick or keep a return date/time to show how the production app would collect live timing context.
4. Click `Score return` and show that the model outputs low, medium, or high risk.
5. Change from central station to campus/office and residential park to show targeted friction.
6. Point to MLflow metrics and explain why logistic regression was selected.
7. Show the economics and the limitation: the current model uses 2024 historical proxy data, while production needs real ResponsibleBikeSharing reservation outcomes.

## How to Explain the 2024 Data

Use this line in the demo:

> The model is trained on complete 2024 historical proxy data because the app does not yet have real reservations. The demo date/time represents how the production app would collect newer live events and retrain later.
