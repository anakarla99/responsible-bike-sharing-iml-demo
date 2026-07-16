"""Smoke test for the ResponsibleBikeSharing demo app.

Run this while the demo server is running:

    python demo_app/smoke_test.py
"""

from __future__ import annotations

import json
from urllib.parse import urlencode
from urllib.request import urlopen


BASE_URL = "http://127.0.0.1:8000"


def get_json(path: str) -> dict:
    with urlopen(f"{BASE_URL}{path}", timeout=5) as response:
        assert response.status == 200, f"{path} returned {response.status}"
        return json.loads(response.read().decode("utf-8"))


def score(location_id: str, return_datetime: str = "2026-07-17T20:30") -> dict:
    query = urlencode({"location_id": location_id, "return_datetime": return_datetime})
    return get_json(f"/api/score?{query}")


def main() -> None:
    health = get_json("/api/health")
    assert health["status"] == "ok"

    locations = get_json("/api/locations")
    assert len(locations["locations"]) == 3

    high = score("central-station")
    assert high["risk_tier"] == "high"
    assert high["risk_score"] > 0.8
    assert high["selected_location"]["name"] == "Central station / nightlife return zone"

    medium = score("campus-office")
    assert medium["risk_tier"] == "medium"

    low = score("residential-park")
    assert low["risk_tier"] == "low"

    metrics = get_json("/api/metrics")
    assert metrics["best_model"] == "logistic_regression"
    assert len(metrics["rows"]) == 3

    economics = get_json("/api/economics")
    assert len(economics["rows"]) == 3

    with urlopen(BASE_URL, timeout=5) as response:
        assert response.status == 200
        assert "text/html" in response.headers.get("content-type", "")

    print("Demo smoke test passed.")


if __name__ == "__main__":
    main()
