"""PasokTarget demand forecasting (docs/plan/05 §4).

Daily sales are aggregated to WEEKLY buckets (Monday-dated) — more robust for
small-merchant data and matching the weekly production decision cadence.

Honest degradation ladder (weeks of history -> behavior):
  >= 52  "full"    12-week Prophet horizon (yearly seasonality captured)
  26-51  "partial"  8-week horizon + "belum menangkap pola tahunan" disclaimer
  12-25  "short"    4-week horizon + wide-CI warning
  <  12  "naive"    NO AI forecast — 4-week moving average, labeled as such
"""

import logging
import uuid
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import DemandForecast, SalesRecord

logger = logging.getLogger(__name__)

DEMAND_MODEL_VERSION = "prophet-demand-v1"

LADDER = [  # (min_weeks, mode, horizon_weeks, disclaimer)
    (52, "full", 12, None),
    (26, "partial", 8, "Data <1 tahun — pola musiman tahunan belum tertangkap penuh"),
    (12, "short", 4, "Data terbatas — rentang keyakinan lebar, gunakan dengan hati-hati"),
    (
        0,
        "naive",
        4,
        "Rata-rata bergerak 4 minggu — BUKAN prediksi AI (butuh ≥12 minggu data)",
    ),
]


def ladder_for(weeks_of_history: int) -> tuple[str, int, str | None]:
    for min_weeks, mode, horizon, disclaimer in LADDER:
        if weeks_of_history >= min_weeks:
            return mode, horizon, disclaimer
    return "naive", 4, LADDER[-1][3]


def weekly_series(rows: list[tuple[date, int]]) -> pd.DataFrame:
    """(sale_date, quantity)[] -> weekly frame (ds=Monday, y=total qty)."""
    if not rows:
        return pd.DataFrame(columns=["ds", "y"])
    df = pd.DataFrame(rows, columns=["ds", "y"])
    df["ds"] = pd.to_datetime(df["ds"])
    weekly = (
        df.set_index("ds")
        .resample("W-MON", label="left", closed="left")["y"]
        .sum()
        .reset_index()
    )
    return weekly


def forecast_product(weekly: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Weekly history -> (forecast rows [ds,yhat,lo,hi], meta). Mode per ladder."""
    weeks = len(weekly)
    mode, horizon, disclaimer = ladder_for(weeks)
    meta = {
        "mode": mode,
        "horizon_weeks": horizon,
        "weeks_of_history": weeks,
        "disclaimer": disclaimer,
        "model_version": DEMAND_MODEL_VERSION if mode != "naive" else "ma4-naive",
    }
    if weekly.empty:
        return pd.DataFrame(columns=["ds", "yhat", "lo", "hi"]), meta

    last_monday = weekly["ds"].max()
    future_weeks = [last_monday + timedelta(weeks=i) for i in range(1, horizon + 1)]

    if mode == "naive":
        ma = float(weekly["y"].tail(4).mean())
        out = pd.DataFrame(
            {
                "ds": future_weeks,
                "yhat": [ma] * horizon,
                "lo": [max(0.0, ma * 0.6)] * horizon,
                "hi": [ma * 1.4] * horizon,
            }
        )
        return out, meta

    from prophet import Prophet

    model = Prophet(
        weekly_seasonality=False,  # already weekly-aggregated
        yearly_seasonality=weeks >= 52,
        daily_seasonality=False,
        changepoint_prior_scale=0.05,
        interval_width=0.80,
    )
    try:
        model.add_country_holidays(country_name="ID")
    except Exception:
        logger.warning("ID holidays unavailable for demand model")
    model.fit(weekly)

    future = pd.DataFrame({"ds": future_weeks})
    forecast = model.predict(future)
    out = pd.DataFrame(
        {
            "ds": forecast["ds"],
            "yhat": forecast["yhat"].clip(lower=0),
            "lo": forecast["yhat_lower"].clip(lower=0),
            "hi": forecast["yhat_upper"].clip(lower=0),
        }
    )
    return out, meta


def load_product_sales(db: Session, umkm_id: uuid.UUID) -> dict[str, list[tuple[date, int]]]:
    rows = db.execute(
        select(SalesRecord.product_name, SalesRecord.sale_date, SalesRecord.quantity)
        .where(SalesRecord.umkm_id == umkm_id)
        .order_by(SalesRecord.sale_date)
    ).all()
    by_product: dict[str, list[tuple[date, int]]] = {}
    for product, day, qty in rows:
        by_product.setdefault(product, []).append((day, qty))
    return by_product


def run_demand_forecast(db: Session, umkm_id: uuid.UUID) -> dict[str, dict]:
    """Recompute + persist forecasts for every product of one UMKM.

    Called synchronously after CSV upload / sample load (seconds for ≤10
    products). Returns per-product meta for the API response.
    """
    run_date = datetime.now().date()
    metas: dict[str, dict] = {}
    for product, rows in load_product_sales(db, umkm_id).items():
        weekly = weekly_series(rows)
        try:
            forecast, meta = forecast_product(weekly)
        except Exception:
            logger.exception("demand forecast failed for %s", product)
            continue
        db.execute(
            delete(DemandForecast).where(
                DemandForecast.umkm_id == umkm_id,
                DemandForecast.product_name == product,
            )
        )
        for row in forecast.itertuples():
            db.add(
                DemandForecast(
                    umkm_id=umkm_id,
                    product_name=product,
                    period_start=row.ds.date() if hasattr(row.ds, "date") else row.ds,
                    yhat=round(float(row.yhat), 1),
                    yhat_lower=round(float(row.lo), 1),
                    yhat_upper=round(float(row.hi), 1),
                    run_date=run_date,
                )
            )
        db.commit()
        metas[product] = meta
    return metas


def naive_note(meta: dict) -> str | None:
    return meta.get("disclaimer")


def production_recommendation(forecast_rows: list[dict]) -> dict | None:
    """Simple, transparent summary: avg weekly qty + peak week over the horizon."""
    if not forecast_rows:
        return None
    yhats = [r["yhat"] for r in forecast_rows]
    peak_idx = int(np.argmax(yhats))
    next4 = forecast_rows[:4]
    return {
        "avg_weekly": round(float(np.mean(yhats)), 0),
        "next_4_weeks_total": round(float(sum(r["yhat"] for r in next4)), 0),
        "peak_week": forecast_rows[peak_idx]["week"],
        "peak_qty": round(float(yhats[peak_idx]), 0),
    }
