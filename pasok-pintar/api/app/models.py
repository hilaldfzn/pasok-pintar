"""All tables per docs/plan/01-PROJECT_SETUP.md §5.

Conventions:
- Portable types only (Uuid, JSON, Numeric) so tests run on SQLite, prod on Postgres.
- Enums stored as short strings, validated at the Pydantic layer.
- Honesty flags in the schema itself: suppliers.is_seed, credit_scores.is_simulated.
"""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


# FK targets (single source for table-qualified column names)
FK_USERS = "users.id"
FK_UMKM_PROFILES = "umkm_profiles.id"
FK_COMMODITIES = "commodities.id"
FK_REGIONS = "regions.id"
FK_SUPPLIERS = "suppliers.id"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(16), default="umkm")  # umkm|supplier|admin|fi
    full_name: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    umkm_profile: Mapped["UmkmProfile | None"] = relationship(back_populates="user", uselist=False)


class UmkmProfile(Base):
    __tablename__ = "umkm_profiles"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_USERS), unique=True)
    business_name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str | None] = mapped_column(String(100))
    city: Mapped[str | None] = mapped_column(String(100))
    province: Mapped[str | None] = mapped_column(String(100))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)

    user: Mapped[User] = relationship(back_populates="umkm_profile")


class Commodity(Base):
    __tablename__ = "commodities"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    category: Mapped[str | None] = mapped_column(String(100))
    unit: Mapped[str] = mapped_column(String(20), default="kg")
    pihps_slug: Mapped[str | None] = mapped_column(String(120), unique=True)


class Region(Base):
    __tablename__ = "regions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    city: Mapped[str] = mapped_column(String(100), unique=True)  # display name
    province: Mapped[str] = mapped_column(String(100))
    pihps_slug: Mapped[str | None] = mapped_column(String(120), unique=True)
    kind: Mapped[str] = mapped_column(String(10), default="city")  # city|province
    # Nightly Prophet batch only covers enabled regions (keeps batch bounded);
    # ALL scraped regions still store real prices and can be enabled later.
    forecast_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)


class PriceDaily(Base):
    __tablename__ = "price_daily"
    __table_args__ = (
        UniqueConstraint("commodity_id", "region_id", "date", "source", name="uq_price_daily"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES), index=True)
    region_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_REGIONS), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    price: Mapped[float] = mapped_column(Numeric(14, 2))
    source: Mapped[str] = mapped_column(String(20), default="pihps")  # pihps|csv_fallback
    flags: Mapped[str | None] = mapped_column(String(50))  # e.g. "outlier_z3"


class PriceForecast(Base):
    __tablename__ = "price_forecasts"
    __table_args__ = (
        UniqueConstraint("commodity_id", "region_id", "target_date", name="uq_price_forecast"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES), index=True)
    region_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_REGIONS), index=True)
    target_date: Mapped[date] = mapped_column(Date)
    yhat: Mapped[float] = mapped_column(Numeric(14, 2))
    yhat_lower: Mapped[float] = mapped_column(Numeric(14, 2))
    yhat_upper: Mapped[float] = mapped_column(Numeric(14, 2))
    model_version: Mapped[str] = mapped_column(String(50))
    run_date: Mapped[date] = mapped_column(Date)


class WeatherDaily(Base):
    """Daily weather per city region (Open-Meteo, keyless) — Prophet regressor input."""

    __tablename__ = "weather_daily"
    __table_args__ = (UniqueConstraint("region_id", "date", name="uq_weather_daily"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    region_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_REGIONS), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    rainfall_mm: Mapped[float | None] = mapped_column(Float)
    temp_mean_c: Mapped[float | None] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(20), default="open-meteo")


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100))
    province: Mapped[str] = mapped_column(String(100))
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    rating: Mapped[float] = mapped_column(Float, default=4.0)  # 0–5
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_seed: Mapped[bool] = mapped_column(Boolean, default=True)  # honesty flag

    commodities: Mapped[list["SupplierCommodity"]] = relationship(back_populates="supplier")


class SupplierCommodity(Base):
    __tablename__ = "supplier_commodities"
    __table_args__ = (
        UniqueConstraint("supplier_id", "commodity_id", name="uq_supplier_commodity"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_SUPPLIERS), index=True)
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES), index=True)
    price: Mapped[float] = mapped_column(Numeric(14, 2))
    # wholesale ratio vs regional PIHPS market price; weekly job re-anchors
    # price = market_price * market_ratio so curated offers track real data
    market_ratio: Mapped[float | None] = mapped_column(Float)
    min_order: Mapped[float | None] = mapped_column(Numeric(14, 2))
    stock_qty: Mapped[float | None] = mapped_column(Numeric(14, 2))
    lead_time_days: Mapped[int] = mapped_column(Integer, default=3)

    supplier: Mapped[Supplier] = relationship(back_populates="commodities")


class MatchRequest(Base):
    __tablename__ = "match_requests"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    umkm_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_UMKM_PROFILES), index=True)
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES))
    quantity: Mapped[float] = mapped_column(Numeric(14, 2))
    max_budget: Mapped[float | None] = mapped_column(Numeric(14, 2))
    needed_by: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SalesRecord(Base):
    __tablename__ = "sales_records"
    __table_args__ = (
        UniqueConstraint("umkm_id", "product_name", "sale_date", name="uq_sales_record"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    umkm_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_UMKM_PROFILES), index=True)
    product_name: Mapped[str] = mapped_column(String(255))
    sale_date: Mapped[date] = mapped_column(Date)
    quantity: Mapped[int] = mapped_column(Integer)
    revenue: Mapped[float] = mapped_column(Numeric(14, 2))
    source: Mapped[str] = mapped_column(String(10), default="csv")  # csv|sample


class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        UniqueConstraint("umkm_id", "product_name", "commodity_id", name="uq_recipe"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    umkm_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_UMKM_PROFILES), index=True)
    product_name: Mapped[str] = mapped_column(String(255))
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES))
    qty_per_unit: Mapped[float] = mapped_column(Numeric(14, 4))


class DemandForecast(Base):
    __tablename__ = "demand_forecasts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    umkm_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_UMKM_PROFILES), index=True)
    product_name: Mapped[str] = mapped_column(String(255))
    period_start: Mapped[date] = mapped_column(Date)
    yhat: Mapped[float] = mapped_column(Numeric(14, 2))
    yhat_lower: Mapped[float] = mapped_column(Numeric(14, 2))
    yhat_upper: Mapped[float] = mapped_column(Numeric(14, 2))
    run_date: Mapped[date] = mapped_column(Date)


class CreditScore(Base):
    __tablename__ = "credit_scores"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    umkm_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_UMKM_PROFILES), index=True)
    score: Mapped[int] = mapped_column(Integer)  # 0–100
    band: Mapped[str] = mapped_column(String(30))
    breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    model_version: Mapped[str] = mapped_column(String(50), default="rule-v0")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True)  # honesty flag
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ExportAssessment(Base):
    """Export-readiness self-assessment (docs/plan/09) — rubric-scored questionnaire."""

    __tablename__ = "export_assessments"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_USERS), index=True)
    version: Mapped[str] = mapped_column(String(20), default="v1")
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    dim_scores: Mapped[dict] = mapped_column(JSON, default=dict)
    total_score: Mapped[int] = mapped_column(Integer)  # 0–100
    band: Mapped[str] = mapped_column(String(30))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_USERS), index=True)
    commodity_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_COMMODITIES))
    region_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_REGIONS))
    condition: Mapped[str] = mapped_column(String(20))  # above|below|forecast_spike
    threshold: Mapped[float | None] = mapped_column(Numeric(14, 2))  # null for forecast_spike
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(FK_USERS), index=True)
    type: Mapped[str] = mapped_column(String(30))  # price_spike|forecast_spike|system
    severity: Mapped[str] = mapped_column(String(10), default="medium")  # high|medium|low
    title: Mapped[str] = mapped_column(String(255))
    body: Mapped[str | None] = mapped_column(Text)
    commodity_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey(FK_COMMODITIES))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class JobRun(Base):
    __tablename__ = "job_runs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_name: Mapped[str] = mapped_column(String(100), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="running")  # running|success|failed
    rows_affected: Mapped[int | None] = mapped_column(Integer)
    error: Mapped[str | None] = mapped_column(Text)
