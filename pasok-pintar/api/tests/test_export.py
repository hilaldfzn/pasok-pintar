"""Export Readiness Assessment tests — rubric, signals, gaps/timeline, API flow."""

import uuid
from datetime import date, timedelta

from sqlalchemy import select

from app.models import CreditScore, SalesRecord, UmkmProfile
from app.services.export_readiness import (
    build_timeline,
    compute_scores,
    market_reference,
    sales_consistency_signal,
    score_band,
    validate_answers,
)
from tests.conftest import TestingSession


def _register(client, email="ekspor@test.id", category="Makanan Ringan"):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "business_name": "Ekspor Test UMKM",
            "full_name": "Test User",
            "phone": "081234567890",
            "city": "Bandung",
            "province": "Jawa Barat",
            "category": category,
        },
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, r.json()["user"]


def _answers_best() -> dict:
    return {
        "q1": ["qc_tertulis", "uji_lab", "haccp_iso"],
        "q2": "ekspor",
        "q3": "teruji_lab",
        "q4": "ya",
        "q5": "mampu",
        "q6": "besar",
        "q7": "stabil",
        "q8": ["nib", "npwp", "izin_edar", "halal", "sni"],
        "q9": "terdaftar",
        "q10": "sudah",
        "q11": "selalu",
        "q12": "paham_pakai",
        "q13": "siap_sendiri",
        "q14": "sudah",
        "q15": "langsung",
        "q16": "cukup",
        "q17": "paham",
        "q18": "digital",
    }


def _answers_worst() -> dict:
    return {
        "q1": [],
        "q2": "belum",
        "q3": "belum",
        "q4": "belum",
        "q5": "tidak",
        "q6": "tidak_tahu",
        "q7": "sering",
        "q8": [],
        "q9": "belum",
        "q10": "belum",
        "q11": "belum",
        "q12": "belum",
        "q13": "belum",
        "q14": "belum",
        "q15": "belum",
        "q16": "belum",
        "q17": "belum",
        "q18": "belum",
    }


def _answers_mid() -> dict:
    """Hand-computed fixture: kualitas 40 · kapasitas 55.6 · legal 30 ·
    pengetahuan 33.3 · finansial 55.6 → weighted total 42 (Perlu Persiapan)."""
    return {
        "q1": ["qc_tertulis"],
        "q2": "lengkap_id",
        "q3": "perkiraan",
        "q4": "sebagian",
        "q5": "sebagian",
        "q6": "sedang",
        "q7": "kadang",
        "q8": ["nib", "npwp"],
        "q9": "belum",
        "q10": "belum",
        "q11": "kadang",
        "q12": "konsep",
        "q13": "tahu",
        "q14": "belum",
        "q15": "belum",
        "q16": "sebagian",
        "q17": "dasar",
        "q18": "manual",
    }


def test_rubric_extremes_and_bands():
    best = compute_scores(_answers_best())
    assert best["total"] == 100
    assert all(v == 100.0 for v in best["dim_scores"].values())
    assert best["band_label"] == "Siap Ekspor"

    worst = compute_scores(_answers_worst())
    assert worst["total"] == 0
    assert worst["band_label"] == "Belum Siap"

    assert score_band(80) == ("Siap Ekspor", "emerald")
    assert score_band(60) == ("Cukup Siap", "teal")
    assert score_band(40) == ("Perlu Persiapan", "amber")
    assert score_band(39) == ("Belum Siap", "red")


def test_weighted_total_hand_computed():
    result = compute_scores(_answers_mid())
    assert result["dim_scores"]["kualitas"] == 40.0
    assert result["dim_scores"]["kapasitas"] == 55.6
    assert result["dim_scores"]["legal"] == 30.0
    assert result["dim_scores"]["pengetahuan"] == 33.3
    assert result["dim_scores"]["finansial"] == 55.6
    assert result["total"] == 42
    assert result["band_label"] == "Perlu Persiapan"


def test_platform_signals_blend():
    assert sales_consistency_signal(6) == 100.0
    assert sales_consistency_signal(3) == 60.0
    assert sales_consistency_signal(1) == 30.0
    assert sales_consistency_signal(0) is None

    boosted = compute_scores(_answers_mid(), sales_months=6, credit_score=80)
    # kapasitas: 55.56*0.85 + 100*0.15 = 62.2 · finansial: 55.56*0.85 + 80*0.15 = 59.2
    assert boosted["dim_scores"]["kapasitas"] == 62.2
    assert boosted["dim_scores"]["finansial"] == 59.2
    assert boosted["total"] == 44
    assert boosted["signals"] == {"sales_months": 6, "credit_score": 80}


def test_validation_messages():
    incomplete = _answers_mid()
    del incomplete["q18"]
    errors = validate_answers(incomplete)
    assert any(e["question"] == "q18" for e in errors)

    invalid = _answers_mid()
    invalid["q2"] = "tidak_ada_opsi_ini"
    assert any(e["question"] == "q2" for e in validate_answers(invalid))

    duplicate = _answers_mid()
    duplicate["q8"] = ["nib", "nib"]
    assert any(e["question"] == "q8" for e in validate_answers(duplicate))

    unknown = {**_answers_mid(), "q99": "x"}
    assert any(e["question"] == "q99" for e in validate_answers(unknown))

    assert validate_answers(_answers_best()) == []


def test_timeline_from_missing_items():
    worst = build_timeline(_answers_worst())
    names = {i["item"] for i in worst["items"]}
    assert "Sertifikasi halal (BPJPH)" in names
    assert "NIB via OSS" in names
    assert "Pelatihan ekspor (PPEI/dinas)" in names
    assert len(worst["items"]) == 5
    assert worst["months"] == 4  # longest item (3 bln halal) + buffer for ≥3 items

    assert build_timeline(_answers_best()) == {
        "months": 0,
        "items": [],
        "note": build_timeline(_answers_best())["note"],
    }


def test_market_reference_by_category():
    assert market_reference("Makanan Ringan")["category_label"] == "Makanan & Minuman Olahan"
    assert market_reference("Kerajinan rotan")["category_label"] == "Kerajinan & Home Decor"
    assert market_reference("Jasa lainnya")["category_label"] == "Umum"
    assert market_reference(None)["category_label"] == "Umum"
    assert "bukan analisis pasar real-time" in market_reference(None)["note"]


def test_api_flow(client):
    headers, user = _register(client)

    # no assessment yet → 404 drives the intro state
    assert client.get("/api/v1/export/score", headers=headers).status_code == 404

    q = client.get("/api/v1/export/questionnaire", headers=headers).json()
    assert q["version"] == "v1"
    assert len(q["sections"]) == 5
    assert sum(len(s["questions"]) for s in q["sections"]) == 18
    # rubric points are not exposed to the client
    assert "points" not in q["sections"][0]["questions"][0]["options"][0]

    # incomplete answers → 422 with per-question errors
    incomplete = _answers_mid()
    del incomplete["q1"]
    r = client.post("/api/v1/export/assess", headers=headers, json={"answers": incomplete})
    assert r.status_code == 422
    assert any(e["question"] == "q1" for e in r.json()["detail"]["errors"])

    r = client.post("/api/v1/export/assess", headers=headers, json={"answers": _answers_mid()})
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["total"] == 42
    assert body["band"] == {"label": "Perlu Persiapan", "color": "amber"}
    assert body["is_self_assessment"] is True
    assert len(body["dimensions"]) == 5
    # gaps sorted ascending — legal (30, under 40) is the top priority
    assert body["gaps"][0]["key"] == "legal"
    assert body["gaps"][0]["priority"] == "Prioritas Tinggi"
    assert all(g["links"] for g in body["gaps"])
    assert body["strengths"] == []
    assert any(i["item"] == "Sertifikasi halal (BPJPH)" for i in body["timeline"]["items"])
    assert body["markets"]["category_label"] == "Makanan & Minuman Olahan"
    assert len(body["data_used"]) == 3
    assert body["answers"] == _answers_mid()  # echoed for re-assessment prefill

    latest = client.get("/api/v1/export/score", headers=headers).json()
    assert latest["total"] == 42

    # re-assessment: latest wins, history keeps both in order
    r = client.post("/api/v1/export/assess", headers=headers, json={"answers": _answers_best()})
    assert r.json()["total"] == 100
    assert r.json()["strengths"] and r.json()["gaps"] == []

    history = client.get("/api/v1/export/history", headers=headers).json()
    assert history["count"] == 2
    assert [h["total"] for h in history["history"]] == [42, 100]


def test_api_uses_platform_signals(client):
    headers, user = _register(client, email="ekspor2@test.id")
    db = TestingSession()
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == uuid.UUID(user["id"])))
    today = date.today()
    for month in range(6):  # 6 distinct months of sales → capacity signal = 100
        db.add(
            SalesRecord(
                umkm_id=profile.id,
                product_name="Keripik",
                sale_date=today - timedelta(days=30 * month + 1),
                quantity=10,
                revenue=1_000_000,
                source="csv",
            )
        )
    db.add(CreditScore(umkm_id=profile.id, score=80, band="Sangat Baik"))
    db.commit()
    db.close()

    r = client.post("/api/v1/export/assess", headers=headers, json={"answers": _answers_mid()})
    body = r.json()
    dims = {d["key"]: d["score"] for d in body["dimensions"]}
    assert dims["kapasitas"] == 62.2
    assert dims["finansial"] == 59.2
    assert body["total"] == 44
    assert all(entry["status"] == "used" for entry in body["data_used"])
