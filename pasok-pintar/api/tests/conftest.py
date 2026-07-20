import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.routers.auth import limiter

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture(autouse=True)
def _db_schema():
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


def make_register_body(
    email: str,
    password: str,
    business_name: str,
    full_name: str = "Test User",
    phone: str = "081234567890",
    role: str = "umkm",
    **kwargs,
) -> dict:
    """Helper to create registration body with all required fields."""
    return {
        "email": email,
        "password": password,
        "business_name": business_name,
        "full_name": full_name,
        "phone": phone,
        "role": role,
        **kwargs,
    }


@pytest.fixture
def client():
    limiter.enabled = False  # rate limits are for staging, not tests

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
