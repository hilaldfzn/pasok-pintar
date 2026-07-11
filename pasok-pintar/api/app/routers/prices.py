"""PasokRadar read API: regions, commodity grid, history, forecast.

Every forecast response carries its provenance: data source, model version,
run date, backtested accuracy, and low-confidence gating — the transparency
the evaluation criteria ask for (docs/plan/03 §3.4, §4).
"""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession
from app.ml.backtest import load_metrics
from app.ml.forecasting import (
    LOW_CONFIDENCE_MAPE,
    SPAN_FULL_DAYS,
    SPAN_MIN_DAYS,
    build_recommendation,
)
from app.models import Commodity, PriceDaily, PriceForecast, Region

router = APIRouter(tags=["prices"])

DATA_SOURCE = "PIHPS Bank Indonesia (Pasar Tradisional)"


def _get_region(db, city: str) -> Region:
    region = db.scalar(select(Region).where(Region.city == city))
    if region is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Wilayah '{city}' tidak tersedia")
    return region


def _get_commodity(db, slug: str) -> Commodity:
    commodity = db.scalar(select(Commodity).where(Commodity.pihps_slug == slug))
    if commodity is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Komoditas '{slug}' tidak dikenal")
    return commodity


def _series_accuracy(commodity_slug: str, city: str) -> dict | None:
    metrics = load_metrics()
    if not metrics:
        return None
    return metrics.get("series", {}).get(f"{commodity_slug}|{city}")


@router.get("/regions")
def list_regions(db: DbSession) -> list[dict]:
    regions = db.scalars(select(Region).order_by(Region.city))
    return [
        {"city": r.city, "province": r.province, "lat": r.lat, "lng": r.lng} for r in regions
    ]


@router.get("/commodities")
def commodity_grid(
    db: DbSession,
    user: CurrentUser,
    region: Annotated[str, Query(description="Nama kota, mis. Bandung")],
) -> list[dict]:
    """Grid overview: latest price, 1d/7d deltas, 30-day sparkline per commodity."""
    region_row = _get_region(db, region)
    since = date.today() - timedelta(days=37)
    rows = db.execute(
        select(PriceDaily.commodity_id, PriceDaily.date, PriceDaily.price)
        .where(PriceDaily.region_id == region_row.id, PriceDaily.date >= since)
        .order_by(PriceDaily.date)
    ).all()

    by_commodity: dict = {}
    for commodity_id, day, price in rows:
        by_commodity.setdefault(commodity_id, []).append((day, float(price)))

    out = []
    for commodity in db.scalars(
        select(Commodity).where(Commodity.pihps_slug.is_not(None)).order_by(Commodity.name)
    ):
        series = by_commodity.get(commodity.id, [])
        if not series:
            continue
        latest_date, latest_price = series[-1]
        out.append(
            {
                "slug": commodity.pihps_slug,
                "name": commodity.name,
                "category": commodity.category,
                "unit": commodity.unit,
                "latest_price": latest_price,
                "latest_date": latest_date.isoformat(),
                "delta_1d_pct": _pct_change_since(series, 1),
                "delta_7d_pct": _pct_change_since(series, 7),
                "sparkline": [
                    {"date": d.isoformat(), "price": p} for d, p in series[-30:]
                ],
            }
        )
    return out


def _pct_change_since(series: list[tuple], days_back: int) -> float | None:
    """% change of the latest price vs the last price at/before `days_back` days ago."""
    latest_date, latest_price = series[-1]
    target = latest_date - timedelta(days=days_back)
    past = [p for d, p in series if d <= target]
    if not past or past[-1] == 0:
        return None
    return round((latest_price - past[-1]) / past[-1] * 100, 2)


@router.get("/prices/{slug}")
def price_history(
    slug: str,
    db: DbSession,
    user: CurrentUser,
    region: Annotated[str, Query()],
    days: Annotated[int, Query(ge=7, le=730)] = 90,
) -> dict:
    commodity = _get_commodity(db, slug)
    region_row = _get_region(db, region)
    since = date.today() - timedelta(days=days)
    rows = db.execute(
        select(PriceDaily.date, PriceDaily.price, PriceDaily.flags)
        .where(
            PriceDaily.commodity_id == commodity.id,
            PriceDaily.region_id == region_row.id,
            PriceDaily.date >= since,
        )
        .order_by(PriceDaily.date)
    ).all()
    return {
        "commodity": {"slug": slug, "name": commodity.name, "unit": commodity.unit},
        "region": region_row.city,
        "source": DATA_SOURCE,
        "history": [
            {"date": d.isoformat(), "price": float(p), "flag": f} for d, p, f in rows
        ],
    }


@router.get("/forecast/{slug}")
def forecast(
    slug: str,
    db: DbSession,
    user: CurrentUser,
    region: Annotated[str, Query()],
    horizon: Annotated[int, Query(ge=7, le=30)] = 30,
) -> dict:
    """History tail + persisted forecast + transparent recommendation."""
    commodity = _get_commodity(db, slug)
    region_row = _get_region(db, region)

    history_rows = db.execute(
        select(PriceDaily.date, PriceDaily.price)
        .where(
            PriceDaily.commodity_id == commodity.id,
            PriceDaily.region_id == region_row.id,
        )
        .order_by(PriceDaily.date)
    ).all()
    if not history_rows:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "Belum ada data harga untuk seri ini"
        )
    span_days = (history_rows[-1][0] - history_rows[0][0]).days
    current_date, current_price = history_rows[-1]

    forecast_rows = db.execute(
        select(PriceForecast)
        .where(
            PriceForecast.commodity_id == commodity.id,
            PriceForecast.region_id == region_row.id,
            PriceForecast.target_date > current_date,
        )
        .order_by(PriceForecast.target_date)
    ).scalars().all()

    forecast_out = [
        {
            "date": f.target_date.isoformat(),
            "yhat": float(f.yhat),
            "lo": float(f.yhat_lower),
            "hi": float(f.yhat_upper),
        }
        for f in forecast_rows[:horizon]
    ]

    accuracy = _series_accuracy(slug, region_row.city)
    low_confidence = bool(
        accuracy and accuracy.get("mape_7d", 0) > LOW_CONFIDENCE_MAPE
    )

    if span_days < SPAN_MIN_DAYS:
        status_reason = "Data historis belum cukup untuk prediksi AI (butuh ≥6 bulan)"
    elif span_days < SPAN_FULL_DAYS:
        status_reason = "Data historis <2 tahun — horizon prediksi dibatasi 7 hari"
    elif low_confidence:
        status_reason = "Akurasi model untuk seri ini di bawah ambang — gunakan dengan hati-hati"
    else:
        status_reason = None

    recommendation = build_recommendation(
        float(current_price), forecast_out, low_confidence
    )

    return {
        "commodity": {"slug": slug, "name": commodity.name, "unit": commodity.unit},
        "region": region_row.city,
        "source": DATA_SOURCE,
        "current": {"date": current_date.isoformat(), "price": float(current_price)},
        "history_tail": [
            {"date": d.isoformat(), "price": float(p)} for d, p in history_rows[-90:]
        ],
        "forecast": forecast_out,
        "forecast_available": len(forecast_out) > 0,
        "status_reason": status_reason,
        "model_version": forecast_rows[0].model_version if forecast_rows else None,
        "run_date": forecast_rows[0].run_date.isoformat() if forecast_rows else None,
        "accuracy": accuracy,
        "low_confidence": low_confidence,
        "recommendation": recommendation,
        "last_data_date": current_date.isoformat(),
    }
