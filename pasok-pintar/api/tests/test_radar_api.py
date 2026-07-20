"""Radar API tests — real query paths over seeded synthetic rows (no Prophet)."""

from datetime import date, timedelta

from app.models import Commodity, PriceDaily, PriceForecast, Region
from tests.conftest import TestingSession

TODAY = date.today()


def _seed_series(rising_forecast: bool = True):
    db = TestingSession()
    commodity = Commodity(name="Cabai Merah Keriting", unit="kg", pihps_slug="com_14")
    region = Region(city="Bandung", province="Jawa Barat", pihps_slug="12|Kota Bandung")
    db.add_all([commodity, region])
    db.flush()
    # 60 days of history around Rp 50.000
    for i in range(60, 0, -1):
        db.add(
            PriceDaily(
                commodity_id=commodity.id,
                region_id=region.id,
                date=TODAY - timedelta(days=i),
                price=50000 + (i % 7) * 150,
                source="pihps",
            )
        )
    # 30 days of persisted forecast (as the nightly batch would write)
    for i in range(1, 31):
        factor = (1 + 0.008 * i) if rising_forecast else 1.0
        yhat = 50000 * factor
        db.add(
            PriceForecast(
                commodity_id=commodity.id,
                region_id=region.id,
                target_date=TODAY - timedelta(days=1) + timedelta(days=i),
                yhat=yhat,
                yhat_lower=yhat * 0.95,
                yhat_upper=yhat * 1.05,
                model_version="prophet-v1",
                run_date=TODAY,
            )
        )
    db.commit()
    db.close()


def _auth_headers(client) -> dict:
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": "u@x.id",
            "password": "password123",
            "business_name": "Warung U",
            "full_name": "Test User",
            "phone": "081234567890",
        },
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_regions_and_grid(client):
    _seed_series()
    headers = _auth_headers(client)

    r = client.get("/api/v1/regions")
    assert r.status_code == 200
    assert r.json()[0]["city"] == "Bandung"

    # grid is now public (for landing page price ticker)
    assert client.get("/api/v1/commodities?region=Bandung").status_code == 200

    r = client.get("/api/v1/commodities?region=Bandung", headers=headers)
    assert r.status_code == 200
    grid = r.json()
    assert len(grid) == 1
    card = grid[0]
    assert card["slug"] == "com_14"
    assert card["latest_price"] > 0
    assert len(card["sparkline"]) > 10
    assert card["delta_7d_pct"] is not None

    # unknown region -> 404
    assert (
        client.get("/api/v1/commodities?region=Atlantis", headers=headers).status_code == 404
    )


def test_forecast_endpoint_with_recommendation(client):
    _seed_series(rising_forecast=True)
    headers = _auth_headers(client)

    r = client.get("/api/v1/forecast/com_14?region=Bandung&horizon=30", headers=headers)
    assert r.status_code == 200, r.text
    body = r.json()

    assert body["forecast_available"] is True
    assert len(body["forecast"]) == 30
    assert body["source"].startswith("PIHPS")
    assert body["model_version"] == "prophet-v1"
    # 60 days span -> insufficient ladder message, but persisted forecast still shown
    assert "belum cukup" in (body["status_reason"] or "")
    # rising ~0.8%/day -> +10% within 14 days -> BELI_SEKARANG
    assert body["recommendation"]["action"] == "BELI_SEKARANG"
    assert body["current"]["price"] > 0

    # horizon slicing works
    r = client.get("/api/v1/forecast/com_14?region=Bandung&horizon=7", headers=headers)
    assert len(r.json()["forecast"]) == 7


def test_alert_rules_and_scan(client):
    _seed_series(rising_forecast=True)
    headers = _auth_headers(client)

    # validation: above needs threshold
    r = client.post(
        "/api/v1/alerts/rules",
        headers=headers,
        json={"commodity_slug": "com_14", "region_city": "Bandung", "condition": "above"},
    )
    assert r.status_code == 422

    # create: below-threshold rule that should fire (latest ~50k >= ... below 60k fires)
    r = client.post(
        "/api/v1/alerts/rules",
        headers=headers,
        json={
            "commodity_slug": "com_14",
            "region_city": "Bandung",
            "condition": "below",
            "threshold": 60000,
        },
    )
    assert r.status_code == 201

    # forecast_spike rule (rising forecast -> fires)
    r = client.post(
        "/api/v1/alerts/rules",
        headers=headers,
        json={
            "commodity_slug": "com_14",
            "region_city": "Bandung",
            "condition": "forecast_spike",
        },
    )
    assert r.status_code == 201

    rules = client.get("/api/v1/alerts/rules", headers=headers).json()
    assert len(rules) == 2

    # run the scan job body directly
    from app.services.alerts import run_alert_scan

    db = TestingSession()
    created = run_alert_scan(db)
    assert created == 2
    # dedupe: second scan same day creates nothing
    assert run_alert_scan(db) == 0
    db.close()

    feed = client.get("/api/v1/alerts", headers=headers).json()
    assert len(feed) == 2
    assert any(a["type"] == "forecast_spike" for a in feed)

    # delete a rule
    rule_id = rules[0]["id"]
    assert (
        client.delete(f"/api/v1/alerts/rules/{rule_id}", headers=headers).status_code == 204
    )
    assert len(client.get("/api/v1/alerts/rules", headers=headers).json()) == 1


def test_forecast_unknown_series_404(client):
    _seed_series()
    headers = _auth_headers(client)
    assert (
        client.get("/api/v1/forecast/com_99?region=Bandung", headers=headers).status_code
        == 404
    )


def test_run_forecast_batch_skips_insufficient():
    """Batch on a 60-day series writes nothing (honest ladder) without erroring."""
    from sqlalchemy import delete

    from app.ml.forecasting import run_forecast_batch

    _seed_series()
    db = TestingSession()
    db.execute(delete(PriceForecast))
    db.commit()
    written = run_forecast_batch(db)
    assert written == 0  # 60d span < 180d -> skipped, no fake forecasts
    db.close()
