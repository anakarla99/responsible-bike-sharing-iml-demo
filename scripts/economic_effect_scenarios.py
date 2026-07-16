"""Estimate economic effect scenarios for the risk-scoring feature."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


DEFAULT_METRICS = "../outputs/mlflow_model_comparison/model_comparison_metrics.csv"
DEFAULT_OUTPUT_DIR = "../outputs/economic_effect"


@dataclass(frozen=True)
class Scenario:
    name: str
    monthly_reservations: int
    unsafe_return_rate_without_model: float
    average_loss_chf: float
    intervention_success_rate: float
    intervention_cost_per_flagged_return_chf: float
    model_operating_cost_chf: float
    monthly_user_friction_cost_chf: float


SCENARIOS = [
    Scenario(
        name="conservative",
        monthly_reservations=500,
        unsafe_return_rate_without_model=0.008,
        average_loss_chf=250.0,
        intervention_success_rate=0.30,
        intervention_cost_per_flagged_return_chf=1.00,
        model_operating_cost_chf=150.0,
        monthly_user_friction_cost_chf=150.0,
    ),
    Scenario(
        name="base",
        monthly_reservations=1000,
        unsafe_return_rate_without_model=0.015,
        average_loss_chf=350.0,
        intervention_success_rate=0.45,
        intervention_cost_per_flagged_return_chf=1.50,
        model_operating_cost_chf=250.0,
        monthly_user_friction_cost_chf=250.0,
    ),
    Scenario(
        name="optimistic",
        monthly_reservations=2000,
        unsafe_return_rate_without_model=0.020,
        average_loss_chf=450.0,
        intervention_success_rate=0.60,
        intervention_cost_per_flagged_return_chf=2.00,
        model_operating_cost_chf=350.0,
        monthly_user_friction_cost_chf=400.0,
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metrics", default=DEFAULT_METRICS)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--model", default="logistic_regression")
    return parser.parse_args()


def calculate_scenario(scenario: Scenario, model_metrics: pd.Series) -> dict:
    precision_at_top = float(model_metrics["precision_at_top20"])
    recall_at_top = float(model_metrics["recall_at_top20"])
    flagged_share = 0.20

    expected_unsafe_events = scenario.monthly_reservations * scenario.unsafe_return_rate_without_model
    flagged_returns = scenario.monthly_reservations * flagged_share

    # Use recall@top20 to estimate how many unsafe events the top-risk group captures.
    unsafe_events_identified = expected_unsafe_events * recall_at_top
    prevented_events = unsafe_events_identified * scenario.intervention_success_rate
    remaining_unsafe_events = expected_unsafe_events - prevented_events
    unsafe_return_rate_with_model = remaining_unsafe_events / scenario.monthly_reservations

    gross_loss_without_model = expected_unsafe_events * scenario.average_loss_chf
    gross_loss_with_model = remaining_unsafe_events * scenario.average_loss_chf
    avoided_loss_chf = gross_loss_without_model - gross_loss_with_model

    intervention_cost_chf = flagged_returns * scenario.intervention_cost_per_flagged_return_chf
    total_cost_chf = (
        intervention_cost_chf
        + scenario.model_operating_cost_chf
        + scenario.monthly_user_friction_cost_chf
    )
    net_effect_chf = avoided_loss_chf - total_cost_chf
    roi = net_effect_chf / total_cost_chf if total_cost_chf else None

    break_even_average_loss_chf = (
        total_cost_chf / prevented_events if prevented_events > 0 else None
    )
    break_even_intervention_success_rate = (
        total_cost_chf / (unsafe_events_identified * scenario.average_loss_chf)
        if unsafe_events_identified > 0 and scenario.average_loss_chf > 0
        else None
    )

    return {
        **asdict(scenario),
        "model": str(model_metrics["model"]),
        "precision_at_top20": precision_at_top,
        "recall_at_top20": recall_at_top,
        "flagged_share": flagged_share,
        "flagged_returns": flagged_returns,
        "expected_unsafe_events_without_model": expected_unsafe_events,
        "unsafe_events_identified": unsafe_events_identified,
        "prevented_events": prevented_events,
        "remaining_unsafe_events": remaining_unsafe_events,
        "unsafe_return_rate_with_model": unsafe_return_rate_with_model,
        "gross_loss_without_model_chf": gross_loss_without_model,
        "gross_loss_with_model_chf": gross_loss_with_model,
        "avoided_loss_chf": avoided_loss_chf,
        "intervention_cost_chf": intervention_cost_chf,
        "total_cost_chf": total_cost_chf,
        "net_effect_chf": net_effect_chf,
        "roi": roi,
        "break_even_average_loss_chf": break_even_average_loss_chf,
        "break_even_intervention_success_rate": break_even_intervention_success_rate,
    }


def main() -> None:
    args = parse_args()
    metrics_path = Path(args.metrics).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    metrics = pd.read_csv(metrics_path)
    selected = metrics.loc[metrics["model"] == args.model]
    if selected.empty:
        raise ValueError(f"Model not found in metrics: {args.model}")
    model_metrics = selected.iloc[0]

    rows = [calculate_scenario(scenario, model_metrics) for scenario in SCENARIOS]
    scenarios_df = pd.DataFrame(rows)

    output_csv = output_dir / "economic_effect_scenarios.csv"
    output_json = output_dir / "economic_effect_scenarios.json"
    scenarios_df.to_csv(output_csv, index=False)
    output_json.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    summary = {
        "metrics_file": str(metrics_path),
        "model_used": args.model,
        "economic_formula": (
            "net_effect = avoided_loss - intervention_cost - model_operating_cost - user_friction_cost"
        ),
        "scenario_count": len(rows),
        "outputs": {
            "csv": str(output_csv),
            "json": str(output_json),
        },
    }
    summary_path = output_dir / "economic_effect_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    display_cols = [
        "name",
        "monthly_reservations",
        "expected_unsafe_events_without_model",
        "prevented_events",
        "avoided_loss_chf",
        "total_cost_chf",
        "net_effect_chf",
        "roi",
        "break_even_average_loss_chf",
    ]
    print(scenarios_df[display_cols].round(2).to_string(index=False))
    print(f"Saved scenarios: {output_csv}")
    print(f"Saved summary: {summary_path}")


if __name__ == "__main__":
    main()

