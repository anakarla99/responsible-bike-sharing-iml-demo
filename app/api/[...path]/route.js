import { NextResponse } from "next/server";
import { demoCases, economics, locations, metrics, scoreReturn } from "../../data";

function json(payload, status = 200) {
  return NextResponse.json(payload, { status });
}

async function pathName(params) {
  const resolved = await params;
  return (resolved?.path || []).join("/");
}

export async function GET(request, { params }) {
  const route = await pathName(params);

  if (route === "health") {
    return json({
      status: "ok",
      project: "ResponsibleBikeSharing risk scoring demo",
      model_source: "saved_mlflow_prediction_table",
      deployment: "Sites production build",
    });
  }

  if (route === "summary") {
    return json({
      domain: "P2P bike sharing in Switzerland",
      problem: "Private bike owners need protection against unsafe returns, damage, late return, and theft.",
      solution: "Use an interpretable risk score to target return verification only where needed.",
      target: "unsafe_return_event, proxied for this course project with high-risk bicycle-theft grid-months.",
      limitation: "The demo uses London proxy data. Production needs ResponsibleBikeSharing reservation outcomes.",
    });
  }

  if (route === "demo-cases") {
    return json({ cases: demoCases() });
  }

  if (route === "locations") {
    return json({ locations });
  }

  if (route === "score") {
    const search = request.nextUrl.searchParams;
    return json(
      scoreReturn({
        location_id: search.get("location_id") || search.get("locationId"),
        return_datetime: search.get("return_datetime") || search.get("returnDatetime"),
      }),
    );
  }

  if (route === "metrics") {
    return json({
      best_model: "logistic_regression",
      selection_reason: "Best balance of ranking quality and interpretability for a risk score that changes user friction.",
      rows: metrics,
    });
  }

  if (route === "economics") {
    return json({ rows: economics });
  }

  if (route === "mlflow") {
    return json({
      tracking: "MLflow was used to compare logistic regression, random forest, and gradient boosting.",
      experiment_name: "ResponsibleBikeSharing risk scoring",
      tracking_db: "mlflow/mlflow.db",
      metrics_artifact: "outputs/mlflow_model_comparison/model_comparison_metrics.csv",
      models: ["models/logistic_regression.pkl", "models/random_forest.pkl", "models/gradient_boosting.pkl"],
      metrics,
    });
  }

  return json({ error: "Not found" }, 404);
}

export async function POST(request, { params }) {
  if ((await pathName(params)) !== "score") {
    return json({ error: "Not found" }, 404);
  }

  try {
    const payload = await request.json();
    return json(scoreReturn(payload));
  } catch (error) {
    return json({ error: error.message }, 400);
  }
}
