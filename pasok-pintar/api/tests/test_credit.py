"""PasokModal credit scoring tests — feature extraction, scoring, API flow."""

import uuid
from datetime import date, timedelta

from app.ml.scoring import (
    WEIGHTS,
    compute_score,
    extract_features,
    improvement_tips,
    normalize_features,
    score_band,
)
from app.models import SalesRecord, UmkmProfile


def _register(client, email="credit@test.id", city="Bandung"):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "business_name": "Credit Test UMKM",
            "full_name": "Test User",
            "phone": "081234567890",
            "city": city,
            "province": "Jawa Barat",
            "category": "Makanan",
        },
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["user"]


def _add_sales(db, umkm_id, months=6, avg_monthly_revenue=5_000_000):
    """Add sales data for N months with slight growth trend."""
    today = date.today()
    for month in range(months):
        month_start = today - timedelta(days=30 * (months - month))
        # Add ~4 transactions per month, growing revenue
        revenue = avg_monthly_revenue * (1 + month * 0.05)
        for week in range(4):
            day = month_start + timedelta(days=week * 7)
            db.add(
                SalesRecord(
                    umkm_id=umkm_id,
                    product_name="Test Product",
                    sale_date=day,
                    quantity=10 + week,
                    revenue=revenue / 4,
                    source="csv",
                )
            )
    db.commit()


def test_score_bands():
    assert score_band(85) == ("Sangat Baik", "emerald")
    assert score_band(70) == ("Baik", "teal")
    assert score_band(50) == ("Cukup", "amber")
    assert score_band(30) == ("Perlu Peningkatan", "red")


def test_normalize_features():
    from app.ml.scoring import FeatureSet

    fs = FeatureSet(
        velocity_raw=15.0,  # 15 tx/mo -> 50% of max 30
        consistency_cv=0.2,  # low CV -> high consistency
        growth_slope=0.03,  # +3%/mo growth
        reliability_score=60.0,
        digital_score=80.0,
    )
    norm = normalize_features(fs)

    assert 45 <= norm["velocity"] <= 55  # ~50
    assert norm["consistency"] > 70  # 1 - 0.2 = 0.8 -> 80
    assert 70 <= norm["growth"] <= 85  # +3% -> between 50 and 100
    assert norm["reliability"] == 60
    assert norm["digital"] == 80


def test_weighted_score():
    breakdown = {
        "velocity": 80.0,
        "consistency": 70.0,
        "growth": 60.0,
        "reliability": 50.0,
        "digital": 40.0,
    }
    score = compute_score(breakdown)
    expected = int(
        round(
            80 * WEIGHTS["velocity"]
            + 70 * WEIGHTS["consistency"]
            + 60 * WEIGHTS["growth"]
            + 50 * WEIGHTS["reliability"]
            + 40 * WEIGHTS["digital"]
        )
    )
    assert score == expected


def test_improvement_tips():
    breakdown = {
        "velocity": 80.0,
        "consistency": 75.0,
        "growth": 60.0,
        "reliability": 45.0,  # lowest
        "digital": 30.0,  # second lowest
    }
    tips = improvement_tips(breakdown, limit=2)
    assert len(tips) == 2
    assert tips[0]["factor"] == "digital"  # lowest first
    assert tips[1]["factor"] == "reliability"
    assert "title" in tips[0]
    assert "est_points" in tips[0]


def test_extract_features_insufficient_data(client):
    from tests.conftest import TestingSession

    db = TestingSession()
    headers, user = _register(client)

    user_uuid = uuid.UUID(user["id"])
    profile = db.query(UmkmProfile).filter_by(user_id=user_uuid).first()
    assert profile is not None

    # No sales data -> insufficient
    fs = extract_features(db, profile.id)
    assert fs is None

    db.close()


def test_extract_features_with_data(client):
    from tests.conftest import TestingSession

    db = TestingSession()
    headers, user = _register(client)

    user_uuid = uuid.UUID(user["id"])
    profile = db.query(UmkmProfile).filter_by(user_id=user_uuid).first()
    _add_sales(db, profile.id, months=6, avg_monthly_revenue=5_000_000)

    fs = extract_features(db, profile.id)
    assert fs is not None
    assert fs.velocity_raw > 0  # should have transactions
    assert 0 <= fs.consistency_cv <= 1
    assert fs.digital_score >= 60  # profile has city, province, category

    db.close()


def test_credit_api_flow_consent_and_compute(client):
    from tests.conftest import TestingSession

    db = TestingSession()
    headers, user = _register(client)

    user_uuid = uuid.UUID(user["id"])
    profile = db.query(UmkmProfile).filter_by(user_id=user_uuid).first()
    _add_sales(db, profile.id, months=6)

    # Store consent
    r = client.post("/api/v1/credit/consent", headers=headers, json={"consent": True})
    assert r.status_code == 201
    assert "consent_at" in r.json()

    # Compute score
    r = client.post("/api/v1/credit/compute", headers=headers)
    assert r.status_code == 201
    data = r.json()
    assert 0 <= data["score"] <= 100
    assert data["band"] in ["Sangat Baik", "Baik", "Cukup", "Perlu Peningkatan"]
    assert data["is_simulated"] is True
    assert data["model_version"] == "rule-v0"

    db.close()


def test_credit_api_insufficient_data(client):
    headers, user = _register(client)

    # No sales data -> 422 with checklist
    r = client.post("/api/v1/credit/compute", headers=headers)
    assert r.status_code == 422
    detail = r.json()["detail"]
    assert detail["error"] == "insufficient_data"
    assert "checklist" in detail
    assert len(detail["checklist"]) > 0


def test_credit_api_get_score(client):
    from tests.conftest import TestingSession

    db = TestingSession()
    headers, user = _register(client)

    user_uuid = uuid.UUID(user["id"])
    profile = db.query(UmkmProfile).filter_by(user_id=user_uuid).first()
    _add_sales(db, profile.id, months=6)

    # Compute first
    client.post("/api/v1/credit/compute", headers=headers)

    # Retrieve score
    r = client.get("/api/v1/credit/score", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert "score" in data
    assert "breakdown" in data
    assert "tips" in data
    assert len(data["tips"]) <= 3
    assert data["is_simulated"] is True

    # Check breakdown has all 5 factors
    assert set(data["breakdown"].keys()) == {
        "velocity",
        "consistency",
        "growth",
        "reliability",
        "digital",
    }

    db.close()


def test_credit_api_history(client):
    from tests.conftest import TestingSession

    db = TestingSession()
    headers, user = _register(client)

    user_uuid = uuid.UUID(user["id"])
    profile = db.query(UmkmProfile).filter_by(user_id=user_uuid).first()
    _add_sales(db, profile.id, months=6)

    # Compute twice
    client.post("/api/v1/credit/compute", headers=headers)
    client.post("/api/v1/credit/compute", headers=headers)

    # Get history
    r = client.get("/api/v1/credit/history", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["count"] >= 2
    assert len(data["history"]) >= 2
    assert "score" in data["history"][0]
    assert "band" in data["history"][0]

    db.close()


def test_credit_score_not_found(client):
    headers, _ = _register(client)
    # No score computed yet
    r = client.get("/api/v1/credit/score", headers=headers)
    assert r.status_code == 404
    assert "belum dihitung" in r.json()["detail"]


def test_profile_completeness_affects_digital_score(client):
    from tests.conftest import TestingSession

    db = TestingSession()

    # Minimal profile
    r1 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "minimal@test.id",
            "password": "password123",
            "business_name": "Minimal UMKM",
            "full_name": "Minimal User",
            "phone": "081234567890",
        },
    )
    user1_uuid = uuid.UUID(r1.json()["user"]["id"])
    profile1 = db.query(UmkmProfile).filter_by(user_id=user1_uuid).first()
    _add_sales(db, profile1.id, months=6)
    fs1 = extract_features(db, profile1.id)

    # Full profile
    r2 = client.post(
        "/api/v1/auth/register",
        json={
            "email": "full@test.id",
            "password": "password123",
            "business_name": "Full UMKM",
            "full_name": "Full User",
            "phone": "081234567890",
            "city": "Bandung",
            "province": "Jawa Barat",
            "category": "Makanan",
        },
    )
    user2_uuid = uuid.UUID(r2.json()["user"]["id"])
    profile2 = db.query(UmkmProfile).filter_by(user_id=user2_uuid).first()
    # Set lat/lng (normally done via geocoding)
    profile2.lat = -6.9
    profile2.lng = 107.6
    db.commit()
    _add_sales(db, profile2.id, months=6)
    fs2 = extract_features(db, profile2.id)

    assert fs2.digital_score > fs1.digital_score

    db.close()
