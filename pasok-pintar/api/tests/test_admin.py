"""Admin endpoints: role guard + CSV fallback import."""

import io

from app.core.security import hash_password
from app.models import Commodity, Region, User
from tests.conftest import TestingSession

CSV_OK = (
    "commodity_slug,region_slug,date,price\n"
    "com_14,12|Kota Bandung,2026-07-06,50150\n"
    "com_14,12|Kota Bandung,2026-07-07,49800\n"
)
CSV_BAD_ROWS = (
    "commodity_slug,region_slug,date,price\n"
    "com_14,12|Kota Bandung,2026-07-06,50150\n"
    "com_99,12|Kota Bandung,2026-07-06,50150\n"  # unknown commodity
    "com_14,12|Kota Bandung,not-a-date,50150\n"  # bad date
    "com_14,12|Kota Bandung,2026-07-08,5\n"  # out of bounds
)


def _make_users_and_refs():
    db = TestingSession()
    db.add(
        User(
            email="admin@pasok.id",
            password_hash=hash_password("admin-pass-123"),
            role="admin",
        )
    )
    db.add(Commodity(name="Cabai Merah Keriting", unit="kg", pihps_slug="com_14"))
    db.add(Region(city="Bandung", province="Jawa Barat", pihps_slug="12|Kota Bandung"))
    db.commit()
    db.close()


def _login(client, email, password):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_admin_routes_require_admin_role(client):
    _make_users_and_refs()
    # umkm user is forbidden
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "umkm@x.id",
            "password": "password123",
            "business_name": "Warung X",
            "full_name": "Test User",
            "phone": "081234567890",
        },
    )
    umkm_headers = _login(client, "umkm@x.id", "password123")
    assert client.get("/api/v1/admin/jobs", headers=umkm_headers).status_code == 403
    # anonymous is unauthorized
    assert client.get("/api/v1/admin/jobs").status_code == 401


def test_csv_import_happy_path_and_row_errors(client):
    _make_users_and_refs()
    headers = _login(client, "admin@pasok.id", "admin-pass-123")

    r = client.post(
        "/api/v1/admin/import/prices",
        headers=headers,
        files={"file": ("prices.csv", io.BytesIO(CSV_OK.encode()), "text/csv")},
    )
    assert r.status_code == 201, r.text
    assert r.json() == {"accepted": 2, "rejected": 0, "errors": []}

    r = client.post(
        "/api/v1/admin/import/prices",
        headers=headers,
        files={"file": ("prices.csv", io.BytesIO(CSV_BAD_ROWS.encode()), "text/csv")},
    )
    body = r.json()
    assert body["accepted"] == 1  # only the valid row (idempotent re-upsert)
    assert body["rejected"] == 3
    assert len(body["errors"]) == 3

    # missing required columns -> 422
    r = client.post(
        "/api/v1/admin/import/prices",
        headers=headers,
        files={"file": ("x.csv", io.BytesIO(b"foo,bar\n1,2\n"), "text/csv")},
    )
    assert r.status_code == 422
