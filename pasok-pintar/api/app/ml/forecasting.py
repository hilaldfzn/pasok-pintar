"""PasokRadar forecasting — one Prophet model per (commodity, region) series.

Design: docs/plan/03-FEATURE_PASOKRADAR.md §3. Log-transformed prices,
Indonesian holidays, winsorized outliers, honest degradation ladder:

  span >= 730d  -> "ok"           (30-day horizon)
  span >= 180d  -> "limited"      (7-day horizon + disclaimer)
  span <  180d  -> "insufficient" (no AI forecast)
"""

import logging
import uuid
from datetime import date, datetime

import numpy as np
import pandas as pd
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import Commodity, PriceDaily, PriceForecast, Region

logger = logging.getLogger(__name__)

MODEL_VERSION = "prophet-v1"
HORIZON_FULL = 30
HORIZON_LIMITED = 7
SPAN_FULL_DAYS = 730
SPAN_MIN_DAYS = 180

# Recommendation rule (transparent, docs/plan/03 §3.4)
RECO_WINDOW_DAYS = 14
RECO_BUY_THRESHOLD = 0.10  # predicted rise >= +10% -> BELI SEKARANG
RECO_WAIT_THRESHOLD = -0.05  # predicted drop <= -5% -> TUNDA
LOW_CONFIDENCE_MAPE = 0.20  # backtested 7d MAPE above this suppresses recommendations


def load_series(db: Session, commodity_id: uuid.UUID, region_id: uuid.UUID) -> pd.DataFrame:
    """Series as Prophet frame (ds, y). Flagged outliers winsorized to rolling median."""
    rows = db.execute(
        select(PriceDaily.date, PriceDaily.price, PriceDaily.flags)
        .where(
            PriceDaily.commodity_id == commodity_id,
            PriceDaily.region_id == region_id,
        )
        .order_by(PriceDaily.date)
    ).all()
    if not rows:
        return pd.DataFrame(columns=["ds", "y"])
    df = pd.DataFrame(rows, columns=["ds", "y", "flags"])
    df["ds"] = pd.to_datetime(df["ds"])
    df["y"] = df["y"].astype(float)
    outliers = df["flags"].notna()
    if outliers.any():
        rolling_median = df["y"].rolling(window=7, center=True, min_periods=1).median()
        df.loc[outliers, "y"] = rolling_median[outliers]
    return df[["ds", "y"]]


def load_weather_series(db: Session, region_id: uuid.UUID) -> pd.DataFrame:
    """Weather as regressor frame (ds, rainfall_mm) — includes stored forecasts."""
    from app.models import WeatherDaily

    rows = db.execute(
        select(WeatherDaily.date, WeatherDaily.rainfall_mm)
        .where(WeatherDaily.region_id == region_id, WeatherDaily.rainfall_mm.is_not(None))
        .order_by(WeatherDaily.date)
    ).all()
    if not rows:
        return pd.DataFrame(columns=["ds", "rainfall_mm"])
    df = pd.DataFrame(rows, columns=["ds", "rainfall_mm"])
    df["ds"] = pd.to_datetime(df["ds"])
    return df


def series_status(df: pd.DataFrame) -> str:
    if df.empty:
        return "insufficient"
    span = (df["ds"].max() - df["ds"].min()).days
    if span >= SPAN_FULL_DAYS:
        return "ok"
    if span >= SPAN_MIN_DAYS:
        return "limited"
    return "insufficient"


def horizon_for(status: str) -> int:
    return HORIZON_FULL if status == "ok" else HORIZON_LIMITED


def fit_predict(
    df: pd.DataFrame, horizon: int, weather: pd.DataFrame | None = None
) -> pd.DataFrame:
    """Fit Prophet on log-price, predict `horizon` days. Returns ds/yhat/lo/hi.

    `weather` (ds, rainfall_mm) is an EXPERIMENTAL regressor — production keeps
    it off until the A/B backtest proves a MAPE gain (docs/plan/03 §3.1).
    Future rainfall uses stored Open-Meteo forecasts where available, else
    day-of-year climatology from the training window.
    """
    from prophet import Prophet

    train = df.copy()
    train["y"] = np.log(train["y"])

    use_weather = weather is not None and not weather.empty
    if use_weather:
        train = train.merge(weather, on="ds", how="left")
        train["rainfall_mm"] = train["rainfall_mm"].fillna(0.0)

    model = Prophet(
        weekly_seasonality=True,
        yearly_seasonality=(df["ds"].max() - df["ds"].min()).days >= 365,
        daily_seasonality=False,
        changepoint_prior_scale=0.05,
        interval_width=0.80,
    )
    try:
        model.add_country_holidays(country_name="ID")
    except Exception:  # holidays pkg coverage can vary — degrade gracefully
        logger.warning("Indonesian holidays unavailable; fitting without holiday effects")
    if use_weather:
        model.add_regressor("rainfall_mm")
    model.fit(train)

    future = model.make_future_dataframe(periods=horizon, include_history=False)
    if use_weather:
        future = future.merge(weather, on="ds", how="left")
        # climatology fallback: mean rainfall by day-of-year from training data
        doy_mean = weather.assign(doy=weather["ds"].dt.dayofyear).groupby("doy")[
            "rainfall_mm"
        ].mean()
        missing = future["rainfall_mm"].isna()
        future.loc[missing, "rainfall_mm"] = (
            future.loc[missing, "ds"].dt.dayofyear.map(doy_mean).fillna(0.0)
        )
    forecast = model.predict(future)
    out = pd.DataFrame(
        {
            "ds": forecast["ds"],
            "yhat": np.exp(forecast["yhat"]),
            "lo": np.exp(forecast["yhat_lower"]),
            "hi": np.exp(forecast["yhat_upper"]),
        }
    )
    return out


def run_forecast_batch(db: Session, run_date: date | None = None) -> int:
    """Nightly batch: refresh price_forecasts for every seeded series."""
    run_date = run_date or datetime.now().date()
    commodities = list(db.scalars(select(Commodity).where(Commodity.pihps_slug.is_not(None))))
    regions = list(db.scalars(select(Region).where(Region.forecast_enabled.is_(True))))

    written = 0
    for commodity in commodities:
        for region in regions:
            series = load_series(db, commodity.id, region.id)
            status = series_status(series)
            if status == "insufficient":
                continue
            try:
                forecast = fit_predict(series, horizon_for(status))
            except Exception:
                logger.exception(
                    "forecast failed for %s @ %s", commodity.pihps_slug, region.city
                )
                continue
            db.execute(
                delete(PriceForecast).where(
                    PriceForecast.commodity_id == commodity.id,
                    PriceForecast.region_id == region.id,
                )
            )
            for row in forecast.itertuples():
                db.add(
                    PriceForecast(
                        commodity_id=commodity.id,
                        region_id=region.id,
                        target_date=row.ds.date(),
                        yhat=round(float(row.yhat), 2),
                        yhat_lower=round(float(row.lo), 2),
                        yhat_upper=round(float(row.hi), 2),
                        model_version=MODEL_VERSION,
                        run_date=run_date,
                    )
                )
                written += 1
            db.commit()
    logger.info("forecast_batch wrote %d rows (run_date=%s)", written, run_date)
    return written


def build_recommendation(
    current_price: float,
    forecast: list[dict],
    low_confidence: bool,
) -> dict | None:
    """Transparent buy/wait/stable rule over the next RECO_WINDOW_DAYS days.

    `forecast` items need `date` and `yhat`. Returns None when suppressed.
    """
    if low_confidence or not forecast or current_price <= 0:
        return None
    window = forecast[:RECO_WINDOW_DAYS]
    yhats = [f["yhat"] for f in window]
    max_change = (max(yhats) - current_price) / current_price
    min_change = (min(yhats) - current_price) / current_price

    if max_change >= RECO_BUY_THRESHOLD:
        peak_idx = yhats.index(max(yhats))
        return {
            "action": "BELI_SEKARANG",
            "expected_change_pct": round(max_change * 100, 1),
            "reason": (
                f"Harga diprediksi naik {max_change * 100:.0f}% "
                f"dalam {peak_idx + 1} hari ke depan"
            ),
        }
    if min_change <= RECO_WAIT_THRESHOLD:
        trough_idx = yhats.index(min(yhats))
        return {
            "action": "TUNDA",
            "expected_change_pct": round(min_change * 100, 1),
            "reason": (
                f"Harga diprediksi turun {abs(min_change) * 100:.0f}% "
                f"dalam {trough_idx + 1} hari ke depan"
            ),
        }
    return {
        "action": "STABIL",
        "expected_change_pct": round(max_change * 100, 1),
        "reason": "Harga diprediksi stabil — beli sesuai kebutuhan",
    }
