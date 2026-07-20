"""Alerts (Supply Risk Alert System) tests — detectors, taxonomy, read flow (plan 08)."""

import uuid
from datetime import date, timedelta

from sqlalchemy import select

from app.models import Commodity, PriceDaily, Recipe, Region, SalesRecord, UmkmProfile, WeatherDaily
from app.services.alerts import (
    action_for,
    category_of,
    classify_price_move,
    classify_rainfall,
    run_alert_scan,
    source_of,
)
from tests.conftest import TestingSession

TODAY = date.today()


def _register(client, email="alerts@test.id"):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "business_name": "Alerts Test UMKM",
            "full_name": "Test User",
            "phone": "081234567890",
            "city": "Bandung",
            "province": "Jawa Barat",
            "category": "Makanan",
        },
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["user"]


def _seed_risk_context(user, *, price_prev=50_000, price_now=57_500, rain_mm=120.0):
    """Market series with a +15% 7-day move, rain forecast, recipe for the user."""
    db = TestingSession()
    commodity = Commodity(name="Telur Ayam Ras", unit="kg", pihps_slug="com_10")
    region = Region(city="Bandung", province="Jawa Barat", pihps_slug="12|Kota Bandung")
    db.add_all([commodity, region])
    db.flush()
    for i in range(8, 15):  # days 8..14 ago at the old price
        db.add(
            PriceDaily(
                commodity_id=commodity.id,
                region_id=region.id,
                date=TODAY - timedelta(days=i),
                price=price_prev,
                source="pihps",
            )
        )
    for i in range(0, 7):  # last 7 days at the new price
        db.add(
            PriceDaily(
                commodity_id=commodity.id,
                region_id=region.id,
                date=TODAY - timedelta(days=i),
                price=price_now,
                source="pihps",
            )
        )
    db.add(
        WeatherDaily(
            region_id=region.id,
            date=TODAY + timedelta(days=2),
            rainfall_mm=rain_mm,
            source="open-meteo-fc",
        )
    )
    db.add(
        WeatherDaily(
            region_id=region.id,
            date=TODAY + timedelta(days=4),
            rainfall_mm=10.0,
            source="open-meteo-fc",
        )
    )
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == uuid.UUID(user["id"])))
    db.add(
        Recipe(
            umkm_id=profile.id,
            product_name="Kue Telur",
            commodity_id=commodity.id,
            qty_per_unit=0.2,
        )
    )
    db.commit()
    db.close()


def test_classifiers_follow_documented_thresholds():
    assert classify_price_move(0.15) == "high"
    assert classify_price_move(0.12) == "high"
    assert classify_price_move(0.08) == "medium"
    assert classify_price_move(0.05) is None
    assert classify_price_move(-0.05) is None
    assert classify_price_move(-0.08) == "low"

    assert classify_rainfall(120.0) == "high"  # BMKG: sangat lebat
    assert classify_rainfall(100.0) == "high"
    assert classify_rainfall(50.0) == "medium"  # BMKG: lebat
    assert classify_rainfall(49.9) is None


def test_taxonomy_and_deep_links():
    assert category_of("price_move") == "harga"
    assert category_of("forecast_spike") == "prediksi"
    assert category_of("weather_risk") == "cuaca"
    assert category_of("holiday_ahead") == "kalender"
    assert source_of("price_move") == "PIHPS Bank Indonesia"
    assert source_of("weather_risk") == "Open-Meteo"
    assert source_of("holiday_ahead") == "Kalender nasional"

    spike = action_for("price_move", "high", "com_10")
    assert spike == {"label": "Cari Supplier Alternatif", "href": "/mitra?commodity=com_10"}
    drop = action_for("price_move", "low", "com_10")
    assert drop["href"] == "/radar/com_10"
    assert action_for("holiday_ahead", "low", None)["href"] == "/target"
    assert action_for("weather_risk", "medium", None)["href"] == "/radar"


def test_detectors_fire_and_dedupe(client):
    headers, user = _register(client)
    _seed_risk_context(user)

    db = TestingSession()
    created = run_alert_scan(db)
    assert created >= 2  # price_move + weather_risk (holiday depends on calendar)
    assert run_alert_scan(db) == 0  # windowed dedupe: nothing new same day
    db.close()

    feed = client.get("/api/v1/alerts", headers=headers).json()
    by_type = {a["type"]: a for a in feed}

    price = by_type["price_move"]
    assert price["severity"] == "high"  # +15% >= 12%
    assert price["category"] == "harga"
    assert price["source"] == "PIHPS Bank Indonesia"
    assert price["commodity_slug"] == "com_10"
    assert price["action"]["href"] == "/mitra?commodity=com_10"
    assert "15%" in price["body"]

    weather = by_type["weather_risk"]
    assert weather["severity"] == "high"  # 120 mm >= 100 mm
    assert weather["category"] == "cuaca"
    assert weather["source"] == "Open-Meteo"
    assert "120 mm" in weather["body"]
    assert "BMKG" in weather["body"]


def test_price_drop_creates_buy_opportunity_info(client):
    headers, user = _register(client)
    _seed_risk_context(user, price_prev=50_000, price_now=45_000, rain_mm=5.0)

    db = TestingSession()
    run_alert_scan(db)
    db.close()

    feed = client.get("/api/v1/alerts", headers=headers).json()
    price = next(a for a in feed if a["type"] == "price_move")
    assert price["severity"] == "low"  # -10% <= -8%
    assert "Waktu beli potensial" in price["body"]
    assert price["action"]["href"] == "/radar/com_10"
    assert all(a["type"] != "weather_risk" for a in feed)  # 5 mm under threshold


def test_holiday_reminder_is_deterministic_near_christmas(client):
    headers, user = _register(client)
    db = TestingSession()
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == uuid.UUID(user["id"])))
    db.add(
        SalesRecord(
            umkm_id=profile.id,
            product_name="Kue Kering",
            sale_date=TODAY - timedelta(days=10),
            quantity=10,
            revenue=500_000,
            source="csv",
        )
    )
    db.commit()

    # Natal is fixed on 25/12 — scanning from 1 Dec must produce the reminder
    created = run_alert_scan(db, today=date(2026, 12, 1))
    assert created == 1
    assert run_alert_scan(db, today=date(2026, 12, 2)) == 0  # one per holiday window
    db.close()

    feed = client.get("/api/v1/alerts", headers=headers).json()
    holiday = next(a for a in feed if a["type"] == "holiday_ahead")
    assert holiday["severity"] == "low"
    assert holiday["category"] == "kalender"
    assert "25/12/2026" in holiday["body"]
    assert holiday["action"]["href"] == "/target"


def test_read_workflow_and_filters(client):
    headers, user = _register(client)
    _seed_risk_context(user)

    db = TestingSession()
    run_alert_scan(db)
    db.close()

    feed = client.get("/api/v1/alerts", headers=headers).json()
    assert len(feed) >= 2
    assert all(a["read"] is False for a in feed)

    summary = client.get("/api/v1/alerts/summary", headers=headers).json()
    assert summary["critical"] >= 2  # price_move high + weather_risk high
    assert summary["read"] == 0
    assert summary["unread"] == len(feed)

    # severity/category filters
    cuaca = client.get("/api/v1/alerts?category=cuaca", headers=headers).json()
    assert cuaca and all(a["type"] == "weather_risk" for a in cuaca)
    high = client.get("/api/v1/alerts?severity=high", headers=headers).json()
    assert high and all(a["severity"] == "high" for a in high)
    assert client.get("/api/v1/alerts?severity=bogus", headers=headers).status_code == 422
    assert client.get("/api/v1/alerts?category=bogus", headers=headers).status_code == 422

    # mark one read
    r = client.post(f"/api/v1/alerts/{feed[0]['id']}/read", headers=headers)
    assert r.status_code == 200
    summary = client.get("/api/v1/alerts/summary", headers=headers).json()
    assert summary["read"] == 1

    # unknown id -> 404
    assert (
        client.post(f"/api/v1/alerts/{uuid.uuid4()}/read", headers=headers).status_code == 404
    )

    # mark all read
    r = client.post("/api/v1/alerts/read-all", headers=headers)
    assert r.json()["updated"] == len(feed) - 1
    summary = client.get("/api/v1/alerts/summary", headers=headers).json()
    assert summary["unread"] == 0
    assert summary["read"] == len(feed)
