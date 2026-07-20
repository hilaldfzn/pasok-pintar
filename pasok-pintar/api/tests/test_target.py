"""PasokTarget tests — CSV validation, ladder, weekly aggregation, API flow."""

import io
from datetime import date, timedelta

from app.ml.demand import ladder_for, weekly_series
from app.models import Commodity, PriceDaily, Region
from tests.conftest import TestingSession

CSV_TEMPLATE_HEADER = "tanggal,produk,jumlah_terjual,pendapatan\n"


def _make_clean_csv(weeks: int = 30) -> str:
    """Weekly Monday rows for one product."""
    today = date.today()
    last_monday = today - timedelta(days=today.weekday() or 7)
    lines = [CSV_TEMPLATE_HEADER]
    for w in range(weeks, 0, -1):
        monday = last_monday - timedelta(weeks=w)
        qty = 100 + (w % 4) * 10
        lines.append(f"{monday},Keripik Uji,{qty},{qty * 15000}\n")
    return "".join(lines)


MESSY_CSV = (
    CSV_TEMPLATE_HEADER
    + "2026-13-45,Keripik Uji,100,1500000\n"  # bad date
    + "2026-01-05,,100,1500000\n"  # empty product
    + "2026-01-05,Keripik Uji,-5,1500000\n"  # negative qty
    + "2026-01-05,Keripik Uji,100,abc\n"  # bad revenue
    + "2099-01-05,Keripik Uji,100,1500000\n"  # future date
    + "05/01/2026,Keripik Uji,120,Rp 1.800.000\n"  # tolerant formats OK
    + "05/01/2026,Keripik Uji,130,1950000\n"  # duplicate -> warn, last wins
)


def test_ladder():
    assert ladder_for(60) == ("full", 12, None)
    mode, horizon, disc = ladder_for(30)
    assert (mode, horizon) == ("partial", 8) and "musiman" in disc
    mode, horizon, disc = ladder_for(15)
    assert (mode, horizon) == ("short", 4)
    mode, horizon, disc = ladder_for(5)
    assert mode == "naive" and "BUKAN prediksi AI" in disc


def test_weekly_aggregation():
    # two sales in the same week + one the next week
    rows = [
        (date(2026, 1, 5), 10),  # Monday
        (date(2026, 1, 7), 5),  # Wednesday same week
        (date(2026, 1, 12), 8),  # next Monday
    ]
    weekly = weekly_series(rows)
    assert len(weekly) == 2
    assert weekly.iloc[0]["y"] == 15
    assert weekly.iloc[1]["y"] == 8


def _register(client, email="t@x.id", city="Bandung"):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "password123",
            "business_name": "Uji Target",
            "full_name": "Test User",
            "phone": "081234567890",
            "city": city,
        },
    )
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _upload(client, headers, content: str):
    return client.post(
        "/api/v1/sales/upload",
        headers=headers,
        files={"file": ("sales.csv", io.BytesIO(content.encode()), "text/csv")},
    )


def test_csv_validation_report(client):
    headers = _register(client)
    r = _upload(client, headers, MESSY_CSV)
    assert r.status_code == 201, r.text
    body = r.json()
    # rows 6+7 are the valid ones (duplicate key -> 1 accepted), 5 rejected
    assert body["accepted"] == 1
    assert body["rejected"] == 5
    assert len(body["warnings"]) == 1  # duplicate warning
    fields = {e["field"] for e in body["errors"]}
    assert fields == {"tanggal", "produk", "jumlah_terjual", "pendapatan"}
    # messages are Indonesian and actionable
    assert any("tidak valid" in e["message"] for e in body["errors"])
    # duplicate: last row won
    summary = client.get("/api/v1/sales/summary", headers=headers).json()
    assert summary["total_rows"] == 1


def test_csv_missing_columns_422(client):
    headers = _register(client)
    r = _upload(client, headers, "foo,bar\n1,2\n")
    assert r.status_code == 422
    assert "Kolom wajib" in r.json()["detail"]


def test_upload_then_forecast_flow(client):
    headers = _register(client)
    r = _upload(client, headers, _make_clean_csv(weeks=30))
    assert r.status_code == 201, r.text
    assert r.json()["accepted"] == 30
    assert r.json()["forecast_updated_products"] == ["Keripik Uji"]

    r = client.get("/api/v1/demand-forecast", headers=headers)
    body = r.json()
    assert body["product"] == "Keripik Uji"
    assert body["ladder"]["mode"] == "partial"  # 30 weeks -> 8-week horizon
    assert body["ladder"]["horizon_weeks"] == 8
    assert len(body["forecast"]) == 8
    assert body["recommendation"]["avg_weekly"] > 0
    assert body["sample_mode"] is False
    # CI ordering
    for f in body["forecast"]:
        assert f["lo"] <= f["yhat"] <= f["hi"]

    # idempotent re-upload
    r = _upload(client, headers, _make_clean_csv(weeks=30))
    assert r.json()["accepted"] == 30
    summary = client.get("/api/v1/sales/summary", headers=headers).json()
    assert summary["total_rows"] == 30  # no duplicates


def test_naive_mode_for_thin_data(client):
    headers = _register(client)
    r = _upload(client, headers, _make_clean_csv(weeks=6))
    assert r.status_code == 201
    body = client.get("/api/v1/demand-forecast", headers=headers).json()
    assert body["ladder"]["mode"] == "naive"
    assert "BUKAN prediksi AI" in body["ladder"]["disclaimer"]
    assert len(body["forecast"]) == 4


def test_sample_mode_and_materials(client):
    db = TestingSession()
    # commodities referenced by demo recipes + market price for cost calc
    region = Region(
        city="Bandung", province="Jawa Barat", pihps_slug="12|Kota Bandung",
        kind="city", forecast_enabled=True, lat=-6.9175, lng=107.6191,
    )
    db.add(region)
    slugs = {
        "com_14": "Cabai Merah Keriting",
        "com_17": "Minyak Goreng Curah",
        "com_20": "Gula Pasir Kualitas Premium",
        "com_21": "Gula Pasir Lokal",
    }
    commodities = {}
    for slug, name in slugs.items():
        c = Commodity(name=name, unit="kg", pihps_slug=slug)
        db.add(c)
        commodities[slug] = c
    db.flush()
    db.add(
        PriceDaily(
            commodity_id=commodities["com_17"].id, region_id=region.id,
            date=date.today(), price=17500, source="pihps",
        )
    )
    db.commit()
    db.close()

    headers = _register(client, email="sample@x.id")
    r = client.post("/api/v1/sales/load-sample", headers=headers)
    assert r.status_code == 201, r.text
    assert r.json()["sample"] is True

    body = client.get("/api/v1/demand-forecast", headers=headers).json()
    assert body["sample_mode"] is True
    assert body["ladder"]["mode"] == "full"  # 78 weeks of sample data
    assert len(body["forecast"]) == 12

    needs = client.get("/api/v1/materials/needs?weeks=4", headers=headers).json()
    assert needs["region"] == "Bandung"
    assert len(needs["needs"]) >= 1
    oil = next(n for n in needs["needs"] if n["commodity_slug"] == "com_17")
    assert oil["qty"] > 0
    assert oil["market_price"] == 17500.0
    assert oil["est_cost"] == round(oil["qty"] * 17500, 0)

    # sample mode blocked once real data exists
    client.delete("/api/v1/sales/sample", headers=headers)
    _upload(client, headers, _make_clean_csv(weeks=15))
    r = client.post("/api/v1/sales/load-sample", headers=headers)
    assert r.status_code == 409


def test_recipes_crud(client):
    db = TestingSession()
    db.add(Commodity(name="Minyak Goreng Curah", unit="kg", pihps_slug="com_17"))
    db.commit()
    db.close()

    headers = _register(client, email="recipe@x.id")
    r = client.put(
        "/api/v1/recipes/Keripik Uji",
        headers=headers,
        json={"items": [{"commodity_slug": "com_17", "qty_per_unit": 0.08}]},
    )
    assert r.status_code == 200
    recipes = client.get("/api/v1/recipes", headers=headers).json()
    assert recipes == [
        {
            "product": "Keripik Uji",
            "items": [
                {
                    "commodity": "Minyak Goreng Curah",
                    "commodity_slug": "com_17",
                    "qty_per_unit": 0.08,
                    "unit": "kg",
                }
            ],
        }
    ]
    # unknown commodity -> 404
    r = client.put(
        "/api/v1/recipes/X",
        headers=headers,
        json={"items": [{"commodity_slug": "com_99", "qty_per_unit": 1}]},
    )
    assert r.status_code == 404
