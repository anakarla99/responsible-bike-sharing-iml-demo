const state = {
  locations: [],
};

const el = (id) => document.getElementById(id);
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

function setStatus(text) {
  el("status").textContent = text;
}

function setGauge(score, tier) {
  const width = Math.max(2, Math.min(100, score * 100));
  const fill = el("gauge-fill");
  fill.style.width = `${width}%`;
  fill.style.background = tier === "high" ? "var(--red)" : tier === "medium" ? "var(--amber)" : "var(--green)";
}

function selectedLocation() {
  return state.locations.find((item) => item.id === el("location").value) || state.locations[0];
}

function updateLocationNote() {
  const location = selectedLocation();
  if (!location) return;
  el("location-note").textContent = `${location.description} Historical proxy month: ${location.proxy_month}.`;
}

function renderScore(result) {
  const tier = result.risk_tier;
  const location = result.selected_location || {};
  el("tier-title").textContent = `${tier.charAt(0).toUpperCase()}${tier.slice(1)} risk`;
  el("tier-title").className = tierClass(tier);
  el("risk-number").textContent = `${fmt(result.risk_score_percent, 1)}%`;
  el("risk-number").className = `risk-number ${tierClass(tier)}`;
  el("action-copy").textContent = result.recommended_action;
  el("location-name").textContent = location.name || "Selected return place";
  el("timing-context").textContent = result.time_context ? result.time_context.bucket : "--";
  el("grid-cell").textContent = `${result.grid_cell_id} (${result.model_proxy_month})`;
  el("prior-month").textContent = result.features.prior_month_theft_count;
  el("prior-three").textContent = result.features.prior_3_month_theft_count;
  el("model-source").textContent = result.model_source.includes("live") ? "Live model" : "MLflow scores";
  setGauge(result.risk_score, tier);
}

function renderLocations(locations) {
  state.locations = locations;
  el("location").innerHTML = locations
    .map((location) => `<option value="${location.id}">${location.name}</option>`)
    .join("");
  el("location").value = "central-station";
  updateLocationNote();
}

async function scoreCurrent() {
  const payload = {
    location_id: el("location").value,
    return_datetime: el("return-datetime").value,
  };
  const result = await api("/api/score", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  renderScore(result);
}

function renderMetrics(payload) {
  const selected = payload.rows.find((row) => row.model === "logistic_regression") || payload.rows[0];
  const cards = [
    ["F1", selected.f1],
    ["ROC-AUC", selected.roc_auc],
    ["Avg precision", selected.average_precision],
    ["Precision@Top20%", selected.precision_at_top20],
  ];
  el("metric-cards").innerHTML = cards
    .map(
      ([label, value]) => `
        <div class="metric-card">
          <strong>${pct(value)}</strong>
          <span>${label}</span>
        </div>
      `,
    )
    .join("");

  el("metrics-table").innerHTML = payload.rows
    .map(
      (row) => `
        <tr>
          <td>${row.display_model}</td>
          <td>${pct(row.f1)}</td>
          <td>${pct(row.roc_auc)}</td>
          <td>${pct(row.average_precision)}</td>
          <td>${pct(row.precision_at_top20)}</td>
        </tr>
      `,
    )
    .join("");
}

function renderEconomics(payload) {
  const rows = payload.rows;
  const maxAbs = Math.max(...rows.map((row) => Math.abs(row.net_effect_chf)));
  el("economic-bars").innerHTML = rows
    .map((row) => {
      const value = Number(row.net_effect_chf);
      const width = Math.max(2, (Math.abs(value) / maxAbs) * 48);
      const cls = value < 0 ? "bar-fill negative" : "bar-fill";
      const amount = `${value >= 0 ? "+" : ""}${Math.round(value).toLocaleString()} CHF`;
      return `
        <div class="economic-row">
          <strong>${row.name.charAt(0).toUpperCase()}${row.name.slice(1)}</strong>
          <div class="bar-track"><div class="${cls}" style="width: ${width}%"></div></div>
          <span>${amount}</span>
        </div>
      `;
    })
    .join("");
}

async function init() {
  try {
    const [health, summary, locations, metrics, economics] = await Promise.all([
      api("/api/health"),
      api("/api/summary"),
      api("/api/locations"),
      api("/api/metrics"),
      api("/api/economics"),
    ]);
    setStatus(health.model_source === "live_pickle_model" ? "Backend ready: live model" : "Backend ready: MLflow scores");
    el("summary-copy").textContent = summary.solution;
    renderLocations(locations.locations);
    el("return-datetime").value = "2026-07-17T20:30";
    renderMetrics(metrics);
    renderEconomics(economics);
    await scoreCurrent();
  } catch (error) {
    setStatus("Backend unavailable");
    el("action-copy").textContent = error.message;
  }
}

el("score-button").addEventListener("click", scoreCurrent);
el("location").addEventListener("change", () => {
  updateLocationNote();
  scoreCurrent();
});
el("return-datetime").addEventListener("change", scoreCurrent);

init();
