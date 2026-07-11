"""Pipeline tests: parser (real captured shape), upsert idempotency, outliers, seeds."""

import uuid
from datetime import date, timedelta

from app.models import Commodity, PriceDaily, Region
from app.pipeline.pihps import flag_outliers, parse_grid, parse_price, upsert_prices
from tests.conftest import TestingSession

# Shape captured live from GetGridDataKomoditas on 2026-07-11 (see PIHPS_NOTES.md).
FIXTURE_PAYLOAD = {
    "data": [
        {"no": "I", "name": "Semua Provinsi", "level": 0, "06/07/2026": "50,900"},
        {"no": "II", "name": "Jawa Barat", "level": 1, "06/07/2026": "40,650"},
        {
            "name": "Kota Bandung",
            "level": 2,
            "06/07/2026": "50,150",
            "07/07/2026": "50,150",
            "08/07/2026": "-",  # missing value marker
        },
        {"name": "Kota Cirebon", "level": 2, "06/07/2026": "40,000"},  # untracked region
    ]
}


def test_parse_price():
    assert parse_price("50,150") == 50150.0
    assert parse_price("1,234,500") == 1234500.0
    assert parse_price("-") is None
    assert parse_price("") is None
    assert parse_price(None) is None


def _seed_minimal(db):
    commodity = Commodity(name="Cabai Merah Keriting", unit="kg", pihps_slug="com_14")
    region = Region(
        city="Bandung", province="Jawa Barat", pihps_slug="12|Kota Bandung"
    )
    db.add_all([commodity, region])
    db.commit()
    return commodity, region


def test_parse_grid_extracts_tracked_regions_only():
    db = TestingSession()
    commodity, region = _seed_minimal(db)

    rows, rejected = parse_grid(
        FIXTURE_PAYLOAD, 12, commodity.id, {"12|Kota Bandung": region.id}
    )
    assert rejected == 0
    assert len(rows) == 2  # two dated prices; "-" skipped; Cirebon/province rows ignored
    assert {r["date"] for r in rows} == {date(2026, 7, 6), date(2026, 7, 7)}
    assert all(r["price"] == 50150.0 for r in rows)
    db.close()


def test_parse_grid_rejects_out_of_bounds():
    db = TestingSession()
    commodity, region = _seed_minimal(db)
    payload = {"data": [{"name": "Kota Bandung", "level": 2, "06/07/2026": "5"}]}  # Rp 5/kg
    rows, rejected = parse_grid(payload, 12, commodity.id, {"12|Kota Bandung": region.id})
    assert rows == [] and rejected == 1
    db.close()


def test_upsert_is_idempotent():
    db = TestingSession()
    commodity, region = _seed_minimal(db)
    row = {
        "id": uuid.uuid4(),
        "commodity_id": commodity.id,
        "region_id": region.id,
        "date": date(2026, 7, 6),
        "price": 50150.0,
        "source": "pihps",
    }
    assert upsert_prices(db, [row]) == 1
    # same key, corrected price — must update, not duplicate
    row2 = {**row, "id": uuid.uuid4(), "price": 49000.0}
    upsert_prices(db, [row2])
    stored = db.query(PriceDaily).all()
    assert len(stored) == 1
    assert float(stored[0].price) == 49000.0
    db.close()


def test_flag_outliers_marks_spike():
    db = TestingSession()
    commodity, region = _seed_minimal(db)
    base = date.today() - timedelta(days=40)
    rows = [
        {
            "id": uuid.uuid4(),
            "commodity_id": commodity.id,
            "region_id": region.id,
            "date": base + timedelta(days=i),
            "price": 45000.0 + (i % 5) * 100,  # stable series...
            "source": "pihps",
        }
        for i in range(30)
    ]
    rows[15]["price"] = 450000.0  # ...with one 10x glitch
    upsert_prices(db, rows)
    flagged = flag_outliers(db, commodity.id, region.id)
    assert flagged == 1
    spike = (
        db.query(PriceDaily).filter(PriceDaily.price == 450000.0).one()
    )
    assert spike.flags == "outlier_z3"
    db.close()


def test_seed_is_idempotent():
    from app.pipeline.seed.__main__ import seed_demo_account, seed_reference, seed_suppliers

    db = TestingSession()
    commodities = seed_reference(db)
    seed_suppliers(db, commodities)
    seed_demo_account(db, commodities)
    counts1 = (
        db.query(Commodity).count(),
        db.query(Region).count(),
    )
    # second run must not duplicate anything
    commodities = seed_reference(db)
    seed_suppliers(db, commodities)
    seed_demo_account(db, commodities)
    counts2 = (
        db.query(Commodity).count(),
        db.query(Region).count(),
    )
    assert counts1 == counts2 == (21, 10)
    db.close()
