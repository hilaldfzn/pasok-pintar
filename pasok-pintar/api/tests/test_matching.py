"""PasokMitra tests — scoring math on fixtures, API flow, market anchoring."""

import math
from datetime import date, timedelta

from app.models import Commodity, PriceDaily, Region, Supplier, SupplierCommodity
from app.services.matching import (
    availability_score,
    distance_score,
    haversine_km,
    match_suppliers,
    price_score,
    refresh_seed_offers,
    reliability_score,
)
from tests.conftest import TestingSession

BANDUNG = (-6.9175, 107.6191)
JAKARTA = (-6.2088, 106.8456)


def test_scoring_primitives():
    # Bandung–Jakarta ≈ 116 km (known geography)
    km = haversine_km(*BANDUNG, *JAKARTA)
    assert 110 < km < 125
    assert distance_score(0) == 100.0
    assert math.isclose(distance_score(100), 36.8, abs_tol=0.1)

    assert price_score(40000, 40000, 50000) == 100.0
    assert price_score(50000, 40000, 50000) == 0.0
    assert price_score(45000, 40000, 50000) == 50.0
    assert price_score(42000, 42000, 42000) == 100.0  # all equal

    assert availability_score(150, 100) == 100.0
    assert availability_score(100, 100) == 70.0
    assert availability_score(50, 100) == 30.0
    assert availability_score(10, 100) == 0.0
    assert availability_score(None, 100) == 0.0

    assert reliability_score(True, 1) == 100.0
    assert reliability_score(False, 3) == 35.0
    assert reliability_score(True, 6) == 50.0


def _seed_match_world(db):
    commodity = Commodity(name="Cabai Merah Keriting", unit="kg", pihps_slug="com_14")
    region = Region(
        city="Bandung",
        province="Jawa Barat",
        pihps_slug="12|Kota Bandung",
        kind="city",
        forecast_enabled=True,
        lat=BANDUNG[0],
        lng=BANDUNG[1],
    )
    db.add_all([commodity, region])
    db.flush()
    # market price: Rp 50.000
    db.add(
        PriceDaily(
            commodity_id=commodity.id,
            region_id=region.id,
            date=date.today() - timedelta(days=1),
            price=50000,
            source="pihps",
        )
    )
    suppliers = [
        # near, cheap, good stock -> should win
        Supplier(name="CV Dekat Murah", city="Bandung", province="Jawa Barat",
                 lat=BANDUNG[0] + 0.01, lng=BANDUNG[1], rating=4.5, verified=True),
        # far (Jakarta), cheapest
        Supplier(name="PB Jauh Termurah", city="Jakarta", province="DKI Jakarta",
                 lat=JAKARTA[0], lng=JAKARTA[1], rating=4.8, verified=True),
        # near but expensive, low stock
        Supplier(name="UD Mahal Menipis", city="Bandung", province="Jawa Barat",
                 lat=BANDUNG[0], lng=BANDUNG[1] + 0.01, rating=3.8, verified=False),
    ]
    db.add_all(suppliers)
    db.flush()
    offers = [
        SupplierCommodity(supplier_id=suppliers[0].id, commodity_id=commodity.id,
                          price=46000, market_ratio=0.92, stock_qty=500, lead_time_days=1),
        SupplierCommodity(supplier_id=suppliers[1].id, commodity_id=commodity.id,
                          price=44000, market_ratio=0.88, stock_qty=800, lead_time_days=4),
        SupplierCommodity(supplier_id=suppliers[2].id, commodity_id=commodity.id,
                          price=52000, market_ratio=1.04, stock_qty=40, lead_time_days=3),
    ]
    db.add_all(offers)
    db.commit()
    return commodity, region


def test_match_ranking_and_badges():
    db = TestingSession()
    commodity, _ = _seed_match_world(db)

    results = match_suppliers(
        db, commodity, quantity=100, buyer_lat=BANDUNG[0], buyer_lng=BANDUNG[1],
        market_price=50000,
    )
    assert len(results) == 3
    # near+cheap+stocked beats far-cheapest and near-expensive
    assert results[0]["supplier"]["name"] == "CV Dekat Murah"
    assert "terdekat" not in results[1]["badges"] or results[1] is results[0]
    # badges assigned
    all_badges = [b for r in results for b in r["badges"]]
    assert "harga_terbaik" in all_badges and "terdekat" in all_badges
    # breakdown + weights transparency
    assert set(results[0]["score_breakdown"]) == {
        "distance", "price", "rating", "availability", "reliability",
    }
    # savings vs market: 46000 vs 50000 -> 8%
    assert results[0]["savings_vs_market_pct"] == 8.0
    # far supplier: distance ~116km -> low distance score
    far = next(r for r in results if r["supplier"]["name"] == "PB Jauh Termurah")
    assert far["distance_km"] > 100
    assert far["score_breakdown"]["distance"] < 40
    db.close()


def test_match_budget_filter_and_empty():
    db = TestingSession()
    commodity, _ = _seed_match_world(db)
    # budget allows only the cheapest offer (44000 * 10 = 440.000)
    results = match_suppliers(
        db, commodity, quantity=10, buyer_lat=BANDUNG[0], buyer_lng=BANDUNG[1],
        max_budget=450_000,
    )
    assert len(results) == 1
    assert results[0]["supplier"]["name"] == "PB Jauh Termurah"
    # impossible budget -> empty
    assert (
        match_suppliers(db, commodity, 10, *BANDUNG, max_budget=1000) == []
    )
    db.close()


def test_refresh_seed_offers_anchors_to_market():
    db = TestingSession()
    commodity, region = _seed_match_world(db)
    # market moved: new latest price Rp 60.000
    db.add(
        PriceDaily(
            commodity_id=commodity.id, region_id=region.id,
            date=date.today(), price=60000, source="pihps",
        )
    )
    db.commit()
    updated = refresh_seed_offers(db)
    assert updated >= 2  # both Bandung suppliers re-anchored (Jakarta city has no region row)
    offer = db.execute(
        SupplierCommodity.__table__.select().where(SupplierCommodity.market_ratio == 0.92)
    ).first()
    assert float(offer.price) == 55200.0  # 60000 * 0.92, rounded to hundreds
    db.close()


def test_match_api_flow(client):
    db = TestingSession()
    _seed_match_world(db)
    db.close()

    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": "m@x.id",
            "password": "password123",
            "business_name": "Keripik M",
            "full_name": "Test User",
            "phone": "081234567890",
            "city": "Bandung",
        },
    )
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    r = client.post(
        "/api/v1/match",
        headers=headers,
        json={"commodity_slug": "com_14", "quantity": 100},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["market"]["price"] == 50000.0
    assert body["market"]["source"] == "PIHPS Bank Indonesia"
    assert len(body["results"]) == 3
    assert body["weights"]["distance"] == 0.30
    assert "kurasi awal" in body["data_notice"]

    # history logged
    history = client.get("/api/v1/match/history", headers=headers).json()
    assert len(history) == 1 and history[0]["quantity"] == 100.0

    # supplier detail
    sid = body["results"][0]["supplier"]["id"]
    detail = client.get(f"/api/v1/match/suppliers/{sid}", headers=headers).json()
    assert detail["is_seed"] is True and len(detail["offers"]) == 1

    # unknown commodity -> 404; unsupported city -> 404
    assert (
        client.post(
            "/api/v1/match", headers=headers,
            json={"commodity_slug": "com_99", "quantity": 10},
        ).status_code == 404
    )
    assert (
        client.post(
            "/api/v1/match", headers=headers,
            json={"commodity_slug": "com_14", "quantity": 10, "region_city": "Atlantis"},
        ).status_code == 404
    )
