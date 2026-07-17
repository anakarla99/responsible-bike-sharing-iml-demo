export const thresholds = {
  medium_threshold: 0.36387695231036155,
  high_threshold: 0.8133546777976758,
  source: "test-set logistic_regression_score quantiles",
  medium_rule: "score >= median test score",
  high_rule: "score >= 80th percentile test score",
};

export const locations = [
  {
    id: "residential-park",
    name: "Residential park return zone",
    description: "Quiet return point with low recent incident history.",
    lat: 51.4825,
    lon: -0.1625,
    proxy_month: "2024-12",
    grid_cell_id: "00_01",
    risk_score: 0.016685590433835783,
    risk_tier: "low",
    prior_month_theft_count: 0,
    prior_3_month_theft_count: 0,
    cumulative_prior_theft_count: 0,
    distance_to_sample_center_km: 3.9351,
  },
  {
    id: "campus-office",
    name: "Campus / office return zone",
    description: "Moderate activity area where light verification is useful.",
    lat: 51.4925,
    lon: -0.0825,
    proxy_month: "2024-11",
    grid_cell_id: "02_17",
    risk_score: 0.3656084205735451,
    risk_tier: "medium",
    prior_month_theft_count: 1,
    prior_3_month_theft_count: 3,
    cumulative_prior_theft_count: 9,
    distance_to_sample_center_km: 2.9986,
  },
  {
    id: "central-station",
    name: "Central station / nightlife return zone",
    description: "Busy return point with high historical bike-theft signal.",
    lat: 51.5125,
    lon: -0.1275,
    proxy_month: "2024-10",
    grid_cell_id: "06_08",
    risk_score: 0.9999269776784417,
    risk_tier: "high",
    prior_month_theft_count: 9,
    prior_3_month_theft_count: 28,
    cumulative_prior_theft_count: 49,
    distance_to_sample_center_km: 0.8898,
  },
];

export const metrics = [
  {
    model: "logistic_regression",
    display_model: "Logistic Regression",
    rows: 660,
    positive_rows: 168,
    accuracy: 0.7242424242424242,
    precision: 0.47307692307692306,
    recall: 0.7321428571428571,
    f1: 0.5747663551401869,
    roc_auc: 0.8128024583817267,
    average_precision: 0.5705971112438598,
    precision_at_top20: 0.6287878787878788,
    recall_at_top20: 0.49404761904761907,
  },
  {
    model: "random_forest",
    display_model: "Random Forest",
    rows: 660,
    positive_rows: 168,
    accuracy: 0.6484848484848484,
    precision: 0.407514450867052,
    recall: 0.8392857142857143,
    f1: 0.5486381322957199,
    roc_auc: 0.7939593012001549,
    average_precision: 0.5415838053307641,
    precision_at_top20: 0.5757575757575758,
    recall_at_top20: 0.4523809523809524,
  },
  {
    model: "gradient_boosting",
    display_model: "Gradient Boosting",
    rows: 660,
    positive_rows: 168,
    accuracy: 0.7439393939393939,
    precision: 0.49732620320855614,
    recall: 0.5535714285714286,
    f1: 0.523943661971831,
    roc_auc: 0.786125629113434,
    average_precision: 0.5379029559783471,
    precision_at_top20: 0.5833333333333334,
    recall_at_top20: 0.4583333333333333,
  },
];

export const economics = [
  {
    name: "conservative",
    monthly_reservations: 500,
    unsafe_return_rate_without_model: 0.008,
    avoided_loss_chf: 148.21428571428567,
    total_cost_chf: 400,
    net_effect_chf: -251.78571428571433,
    roi: -0.6294642857142858,
  },
  {
    name: "base",
    monthly_reservations: 1000,
    unsafe_return_rate_without_model: 0.015,
    avoided_loss_chf: 1167.1875,
    total_cost_chf: 800,
    net_effect_chf: 367.1875,
    roi: 0.458984375,
  },
  {
    name: "optimistic",
    monthly_reservations: 2000,
    unsafe_return_rate_without_model: 0.02,
    avoided_loss_chf: 5335.714285714284,
    total_cost_chf: 1550,
    net_effect_chf: 3785.7142857142844,
    roi: 2.4423963133640543,
  },
];

export function productAction(tier) {
  if (tier === "high") {
    return "Suggest safer return spot, require return photo, verify lock closure, and keep caution until owner/admin confirmation if needed.";
  }
  if (tier === "medium") {
    return "Accept return with return photo and a clear responsibility reminder.";
  }
  return "Accept normal return flow.";
}

export function timeContext(returnDatetime) {
  if (!returnDatetime) {
    return {
      display: "Presentation demo time",
      bucket: "not provided",
      is_weekend: false,
      note: "Timing is captured as a production feature. The deployed demo uses saved model scores.",
    };
  }

  const parsed = new Date(returnDatetime);
  if (Number.isNaN(parsed.getTime())) {
    return {
      display: returnDatetime,
      bucket: "custom",
      is_weekend: false,
      note: "Could not parse the date/time, so it is shown but not used for model features.",
    };
  }

  const hour = parsed.getHours();
  let bucket = "night";
  if (hour >= 5 && hour < 12) bucket = "morning";
  else if (hour >= 12 && hour < 17) bucket = "afternoon";
  else if (hour >= 17 && hour < 22) bucket = "evening";

  return {
    display: parsed.toLocaleString("en-GB", {
      weekday: "short",
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }),
    bucket,
    hour,
    is_weekend: parsed.getDay() === 0 || parsed.getDay() === 6,
    note: "Shown as an app feature for production. The current proxy model is trained on 2024 historical location/month risk.",
  };
}

export function scoreReturn(payload = {}) {
  const locationId = payload.location_id || payload.locationId || "central-station";
  const selected = locations.find((item) => item.id === locationId) || locations[2];
  const score = selected.risk_score;
  const tier = selected.risk_tier;

  return {
    risk_score: score,
    risk_score_percent: Number((score * 100).toFixed(1)),
    risk_tier: tier,
    recommended_action: productAction(tier),
    model_source: "saved MLflow prediction table",
    model_load_error: null,
    model_proxy_month: selected.proxy_month,
    historical_data_note: "The deployed demo uses 2024 proxy scores. The chosen return date/time represents how the production app would collect newer live events.",
    return_datetime: payload.return_datetime || payload.returnDatetime || null,
    time_context: timeContext(payload.return_datetime || payload.returnDatetime),
    selected_location: selected,
    grid_cell_id: selected.grid_cell_id,
    return_lat: selected.lat,
    return_lon: selected.lon,
    features: {
      prior_month_theft_count: selected.prior_month_theft_count,
      prior_3_month_theft_count: selected.prior_3_month_theft_count,
      cumulative_prior_theft_count: selected.cumulative_prior_theft_count,
      distance_to_sample_center_km: selected.distance_to_sample_center_km,
      season: selected.proxy_month.endsWith("-12") ? "winter" : "autumn",
    },
    thresholds,
  };
}

export function demoCases() {
  return locations.map((location) => ({
    label: location.name,
    month: location.proxy_month,
    lat: location.lat,
    lon: location.lon,
    score: location.risk_score,
    tier: location.risk_tier,
    action: productAction(location.risk_tier),
  }));
}
