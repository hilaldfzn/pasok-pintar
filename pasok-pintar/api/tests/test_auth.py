REGISTER_BODY = {
    "email": "siti@example.com",
    "password": "rahasia-kuat-123",
    "business_name": "Keripik Singkong Bu Siti",
    "full_name": "Siti Nurhaliza",
    "phone": "081234567890",
    "city": "Bandung",
    "province": "Jawa Barat",
}


def test_register_login_me_flow(client):
    # register
    r = client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["user"]["email"] == "siti@example.com"
    assert data["user"]["business_name"] == "Keripik Singkong Bu Siti"
    assert data["user"]["role"] == "umkm"

    # duplicate email rejected
    r = client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 400

    # login
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "siti@example.com", "password": "rahasia-kuat-123"},
    )
    assert r.status_code == 200
    tokens = r.json()

    # wrong password
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "siti@example.com", "password": "salah-total"},
    )
    assert r.status_code == 401

    # me with access token
    r = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert r.status_code == 200
    assert r.json()["city"] == "Bandung"

    # me without token
    assert client.get("/api/v1/auth/me").status_code == 401

    # refresh issues a working new access token
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert r.status_code == 200
    new_access = r.json()["access_token"]
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"})
    assert r.status_code == 200

    # access token must not work as refresh token
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": tokens["access_token"]})
    assert r.status_code == 401


def test_register_validation(client):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": "not-an-email",
            "password": "short",
            "business_name": "X",
            "full_name": "Test User",
            "phone": "081234567890",
        },
    )
    assert r.status_code == 422


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["db"] == "ok"
    assert body["last_successful_scrape_at"] is None  # no pipeline runs yet — honest
