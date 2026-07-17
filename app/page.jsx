"use client";

import { useEffect, useMemo, useState } from "react";

const fmt = (value, digits = 3) => Number(value).toFixed(digits);
const pct = (value) => Number(value).toFixed(3);

function tierClass(tier) {
  return tier === "high" ? "tier-high" : tier === "medium" ? "tier-medium" : "tier-low";
}

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

export default function Home() {
  const [status, setStatus] = useState("Connecting...");
  const [summary, setSummary] = useState("The demo estimates unsafe return risk and turns the score into a return-flow action.");
  const [locations, setLocations] = useState([]);
  const [locationId, setLocationId] = useState("central-station");
  const [returnDatetime, setReturnDatetime] = useState("2026-07-17T20:30");
  const [score, setScore] = useState(null);
  const [metrics, setMetrics] = useState([]);
  const [economics, setEconomics] = useState([]);

  const selectedLocation = useMemo(
    () => locations.find((item) => item.id === locationId) || locations[0],
    [locations, locationId],
  );

  async function scoreCurrent(nextLocationId = locationId, nextDatetime = returnDatetime) {
    const result = await api("/api/score", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        location_id: nextLocationId,
        return_datetime: nextDatetime,
      }),
    });
    setScore(result);
  }

  useEffect(() => {
    async function init() {
      try {
        const [health, summaryPayload, locationPayload, metricPayload, economicPayload] = await Promise.all([
          api("/api/health"),
          api("/api/summary"),
          api("/api/locations"),
          api("/api/metrics"),
          api("/api/economics"),
        ]);
        setStatus(health.model_source === "saved_mlflow_prediction_table" ? "Backend ready: MLflow scores" : "Backend ready");
        setSummary(summaryPayload.solution);
        setLocations(locationPayload.locations);
        setMetrics(metricPayload.rows);
        setEconomics(economicPayload.rows);
        await scoreCurrent("central-station", "2026-07-17T20:30");
      } catch (error) {
        setStatus("Backend unavailable");
        setScore((current) => current || { recommended_action: error.message, risk_tier: "medium", risk_score: 0, risk_score_percent: 0 });
      }
    }

    init();
  }, []);

  const selectedMetric = metrics.find((row) => row.model === "logistic_regression") || metrics[0];
  const metricCards = selectedMetric
    ? [
        ["F1", selectedMetric.f1],
        ["ROC-AUC", selectedMetric.roc_auc],
        ["Avg precision", selectedMetric.average_precision],
        ["Precision@Top20%", selectedMetric.precision_at_top20],
      ]
    : [];
  const maxAbs = Math.max(1, ...economics.map((row) => Math.abs(Number(row.net_effect_chf))));
  const riskTier = score?.risk_tier || "medium";
  const gaugeWidth = Math.max(2, Math.min(100, (score?.risk_score || 0) * 100));

  return (
    <main className="shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Industrial Machine Learning Demo</p>
          <h1>ResponsibleBikeSharing Risk Console</h1>
        </div>
        <div className="status">{status}</div>
      </header>

      <section className="hero-grid">
        <article className="problem-panel">
          <p className="section-label">Problem</p>
          <h2>Can a P2P bike-sharing app protect private bike owners?</h2>
          <p>{summary}</p>
          <p className="data-note">
            Historical model data: complete 2024 bicycle-theft proxy dataset. Demo input: current app-style return location and date/time.
          </p>
        </article>

        <article className="score-panel">
          <div className="panel-header">
            <div>
              <p className="section-label">Model Output</p>
              <h2 className={tierClass(riskTier)}>{`${riskTier.charAt(0).toUpperCase()}${riskTier.slice(1)} risk`}</h2>
            </div>
            <div className={`risk-number ${tierClass(riskTier)}`}>{score ? `${fmt(score.risk_score_percent, 1)}%` : "--%"}</div>
          </div>

          <div className="gauge" aria-label="risk score">
            <div className={`gauge-fill ${riskTier}`} style={{ width: `${gaugeWidth}%` }} />
          </div>

          <p className="action-copy">{score?.recommended_action || "Loading recommendation..."}</p>
          <dl className="context-grid">
            <div>
              <dt>Return place</dt>
              <dd>{score?.selected_location?.name || "--"}</dd>
            </div>
            <div>
              <dt>Return timing</dt>
              <dd>{score?.time_context?.bucket || "--"}</dd>
            </div>
            <div>
              <dt>Proxy cell</dt>
              <dd>{score ? `${score.grid_cell_id} (${score.model_proxy_month})` : "--"}</dd>
            </div>
            <div>
              <dt>Prior month thefts</dt>
              <dd>{score?.features?.prior_month_theft_count ?? "--"}</dd>
            </div>
            <div>
              <dt>Prior 3 months</dt>
              <dd>{score?.features?.prior_3_month_theft_count ?? "--"}</dd>
            </div>
            <div>
              <dt>Model source</dt>
              <dd>{score?.model_source ? "MLflow scores" : "--"}</dd>
            </div>
          </dl>
        </article>
      </section>

      <section className="workspace">
        <article className="controls-panel">
          <div className="panel-header compact">
            <div>
              <p className="section-label">Return Context</p>
              <h2>Choose location and timing</h2>
            </div>
          </div>

          <label className="field">
            <span>Return location</span>
            <select
              value={locationId}
              onChange={(event) => {
                const value = event.target.value;
                setLocationId(value);
                scoreCurrent(value, returnDatetime);
              }}
            >
              {locations.map((location) => (
                <option key={location.id} value={location.id}>
                  {location.name}
                </option>
              ))}
            </select>
          </label>

          <p className="location-note">
            {selectedLocation
              ? `${selectedLocation.description} Historical proxy month: ${selectedLocation.proxy_month}.`
              : "Pick a return place to score."}
          </p>

          <label className="field">
            <span>Return date and time</span>
            <input
              value={returnDatetime}
              type="datetime-local"
              onChange={(event) => {
                const value = event.target.value;
                setReturnDatetime(value);
                scoreCurrent(locationId, value);
              }}
            />
          </label>

          <button className="primary-button" onClick={() => scoreCurrent()}>
            Score return
          </button>
        </article>

        <article className="mlflow-panel">
          <div className="panel-header compact">
            <div>
              <p className="section-label">MLflow Model Comparison</p>
              <h2>Logistic regression is the selected model</h2>
            </div>
          </div>
          <div className="metric-cards">
            {metricCards.map(([label, value]) => (
              <div className="metric-card" key={label}>
                <strong>{pct(value)}</strong>
                <span>{label}</span>
              </div>
            ))}
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>F1</th>
                  <th>ROC-AUC</th>
                  <th>Avg precision</th>
                  <th>Precision@Top20%</th>
                </tr>
              </thead>
              <tbody>
                {metrics.map((row) => (
                  <tr key={row.model}>
                    <td>{row.display_model}</td>
                    <td>{pct(row.f1)}</td>
                    <td>{pct(row.roc_auc)}</td>
                    <td>{pct(row.average_precision)}</td>
                    <td>{pct(row.precision_at_top20)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      </section>

      <section className="bottom-grid">
        <article className="economics-panel">
          <div className="panel-header compact">
            <div>
              <p className="section-label">Business Value</p>
              <h2>Risk scoring needs enough volume to pay off</h2>
            </div>
          </div>
          <div className="economic-bars">
            {economics.map((row) => {
              const value = Number(row.net_effect_chf);
              const width = Math.max(2, (Math.abs(value) / maxAbs) * 48);
              const amount = `${value >= 0 ? "+" : ""}${Math.round(value).toLocaleString()} CHF`;
              return (
                <div className="economic-row" key={row.name}>
                  <strong>{`${row.name.charAt(0).toUpperCase()}${row.name.slice(1)}`}</strong>
                  <div className="bar-track">
                    <div className={`bar-fill ${value < 0 ? "negative" : ""}`} style={{ width: `${width}%` }} />
                  </div>
                  <span>{amount}</span>
                </div>
              );
            })}
          </div>
        </article>

        <article className="decision-panel">
          <p className="section-label">Final Recommendation</p>
          <h2>Build the app as a pilot, but make owner protection first-class.</h2>
          <p>
            The deployed demo uses saved MLflow outputs. Production should collect real Swiss app outcomes, retrain the model, and validate
            that the score reduces losses without adding too much friction.
          </p>
          <div className="pill-row">
            <span>No demographics</span>
            <span>Chronological split</span>
            <span>MLflow tracked</span>
            <span>Product action</span>
          </div>
        </article>
      </section>
    </main>
  );
}
