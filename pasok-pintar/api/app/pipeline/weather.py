"""Open-Meteo weather ingestion (keyless) — plan amendment 2026-07-11.

Replaces OpenWeather from the original plan because Prophet regressor training
needs *historical* daily data, which OpenWeather's free tier does not provide.
Open-Meteo: archive API (1940→now, ~5-day lag) + forecast API (16 days ahead).

Rows: one per (city region, date). Future dates come from the forecast API
(source='open-meteo-fc') and are overwritten by archive actuals as they land.
The weather regressor itself stays OFF in production until the A/B backtest
proves a MAPE improvement (docs/plan/03 §3.1).
"""

import logging
import time
import uuid
from datetime import date, timedelta

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Region, WeatherDaily

logger = logging.getLogger(__name__)

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE = "Asia/Jakarta"
REQUEST_DELAY_S = 0.5  # generous public service; stay polite anyway


def _upsert_weather(db: Session, rows: list[dict]) -> int:
    if not rows:
        return 0
    dialect = db.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    else:
        from sqlalchemy.dialects.sqlite import insert
    stmt = insert(WeatherDaily).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["region_id", "date"],
        set_={
            "rainfall_mm": stmt.excluded.rainfall_mm,
            "temp_mean_c": stmt.excluded.temp_mean_c,
            "source": stmt.excluded.source,
        },
    )
    db.execute(stmt)
    db.commit()
    return len(rows)


def _parse_daily(payload: dict, region_id: uuid.UUID, source: str) -> list[dict]:
    daily = payload.get("daily", {})
    rains = daily.get("precipitation_sum") or []
    temps = daily.get("temperature_2m_mean") or []
    out = []
    for i, day in enumerate(daily.get("time", [])):
        rain = rains[i] if i < len(rains) else None
        temp = temps[i] if i < len(temps) else None
        if rain is None and temp is None:
            continue
        out.append(
            {
                "id": uuid.uuid4(),
                "region_id": region_id,
                "date": date.fromisoformat(day),
                "rainfall_mm": rain,
                "temp_mean_c": temp,
                "source": source,
            }
        )
    return out


def _weather_regions(db: Session) -> list[Region]:
    """City regions with coordinates (weather is point-based; provinces have none)."""
    return list(
        db.scalars(
            select(Region).where(
                Region.kind == "city",
                Region.lat.is_not(None),
                Region.forecast_enabled.is_(True),
            )
        )
    )


def fetch_archive(
    client: httpx.Client, lat: float, lng: float, start: date, end: date
) -> dict:
    resp = client.get(
        ARCHIVE_URL,
        params={
            "latitude": lat,
            "longitude": lng,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "daily": "precipitation_sum,temperature_2m_mean",
            "timezone": TIMEZONE,
        },
    )
    resp.raise_for_status()
    return resp.json()


def fetch_forecast(client: httpx.Client, lat: float, lng: float) -> dict:
    resp = client.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lng,
            "daily": "precipitation_sum,temperature_2m_mean",
            "forecast_days": 16,
            "timezone": TIMEZONE,
        },
    )
    resp.raise_for_status()
    return resp.json()


def backfill_weather(db: Session, start: date | None = None) -> int:
    """One archive request per region covers the whole span — cheap and fast."""
    start = start or date(2022, 7, 1)
    end = date.today() - timedelta(days=2)  # archive lags a few days
    total = 0
    with httpx.Client(timeout=60) as client:
        for region in _weather_regions(db):
            payload = fetch_archive(client, region.lat, region.lng, start, end)
            total += _upsert_weather(db, _parse_daily(payload, region.id, "open-meteo"))
            time.sleep(REQUEST_DELAY_S)
    logger.info("weather backfill %s..%s: %d rows", start, end, total)
    return total


def refresh_weather(db: Session) -> int:
    """Daily job body: recent actuals (last 14d) + 16-day forecast per region."""
    today = date.today()
    total = 0
    with httpx.Client(timeout=60) as client:
        for region in _weather_regions(db):
            archive = fetch_archive(
                client, region.lat, region.lng, today - timedelta(days=14), today
            )
            total += _upsert_weather(db, _parse_daily(archive, region.id, "open-meteo"))
            forecast = fetch_forecast(client, region.lat, region.lng)
            total += _upsert_weather(
                db, _parse_daily(forecast, region.id, "open-meteo-fc")
            )
            time.sleep(REQUEST_DELAY_S)
    logger.info("weather refresh: %d rows", total)
    return total
