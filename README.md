# Industrial Machine Learning Project

Project: ResponsibleBikeSharing loss and theft risk scoring

This folder is separate from the BikeApp codebase. It is for course research, datasets, notebooks, experiments, and final presentation material.

## Structure

- `ml-risk-scoring-project-brief.md` - July 13 project framing.
- `docs/` - research notes, dataset decisions, presentation planning.
- `scripts/` - data collection and preparation scripts.
- `data/raw/` - downloaded original data.
- `data/processed/` - cleaned modeling tables.
- `demo_app/` - deployable frontend/backend demo for the 10-minute presentation.
- `app/` - Sites/Next deployment version using saved MLflow outputs.
- `outputs/final_presentation/` - final pitch deck, speaker script, checklist, and QA contact sheet.

## Key Documents

- `docs/revised-project-direction.md` - updated feasibility-first framing.
- `docs/feature-and-fairness-plan.md` - model features to use and avoid.
- `docs/market-research-similar-services.md` - similar services and implications for the app.
- `docs/feasibility-research-story.md` - pitch-ready research story.
- `docs/july-14-domain-research.md` - first domain research notes.
- `docs/dataset-decision.md` - selected first proxy dataset.
- `docs/processed-modeling-table-dictionary.md` - processed grid-month table definitions.
- `docs/model-feature-set-v1.md` - first baseline feature set and split.
- `docs/first-baseline-model-results.md` - first model metrics and interpretation.
- `docs/mlflow-model-comparison-results.md` - MLflow-tracked model comparison.
- `docs/economic-effect-plan.md` - economic-effect variables and formula.
- `docs/economic-effect-results.md` - CHF scenario results.
- `docs/risk-scoring-demo-plan.md` - app-facing risk-tier demo plan.
- `docs/risk-scoring-product-demo-results.md` - sample low/medium/high return actions.
- `notebooks/first_baseline_model.ipynb` - presentation-friendly notebook.

## Current Plan

- July 13: project brief, business goal, math problem statement, usage scenario, economic effect.
- July 14: domain research and first dataset choice.
- July 15: dataset preparation and first baseline model.
- July 16: experiment tracking, better model, and demo output.
- July 17: pitch deck and final polish.

## Current Data Assets

- Raw theft events: `data/raw/uk_police_bicycle_theft_2024-01_to_2024-12.csv`
- Processed modeling table: `data/processed/grid_month_bicycle_theft_risk_2024.csv`
- Proxy target: `is_high_risk`
- Leakage column: `bicycle_theft_count`
- First model outputs: `outputs/first_baseline_model/`
- First saved model: `models/logistic_regression_risk_baseline.pkl`
- MLflow comparison outputs: `outputs/mlflow_model_comparison/`
- MLflow tracking database: `mlflow/mlflow.db`
- Economic-effect outputs: `outputs/economic_effect/`
- Risk-scoring demo outputs: `outputs/risk_scoring_demo/`
- Final presentation deck: `outputs/final_presentation/ResponsibleBikeSharing_IML_Final_Pitch.pptx`

## Reproduce First Baseline

```bash
python scripts/train_first_baselines.py
```

Then open:

```text
notebooks/first_baseline_model.ipynb
```

## Reproduce MLflow Model Comparison

```bash
python scripts/train_mlflow_model_comparison.py
```

To open the MLflow UI:

```bash
python -m mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db --host 127.0.0.1 --port 5000
```

## Reproduce Economic-Effect Scenarios

```bash
python scripts/economic_effect_scenarios.py
```

## Reproduce Risk-Scoring Product Demo

```bash
python scripts/score_return_risk_demo.py
```

## Run the Live Demo App

```bash
python -m pip install -r demo_app/requirements.txt
python demo_app/server.py
```

Open:

```text
http://127.0.0.1:8000
```

## Deployment Demo

The root-level Next app is used for the hosted demo. It keeps the same dashboard, metrics, economic scenarios, and low/medium/high return actions, but uses saved MLflow prediction outputs instead of loading the Python pickle model at runtime.
