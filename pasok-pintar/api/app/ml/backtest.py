"""Rolling-origin backtest -> app/ml/artifacts/metrics.json.

The metrics file is the honest accuracy evidence quoted in the Stage 3
proposal AND consumed by the forecast API (low-confidence gating). Run:

    uv run python -m app.ml.backtest              # all series
    uv run python -m app.ml.backtest --cutoffs 3 --sample 40
"""

import argparse
import json
import logging
import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sqlalchemy import select

from app.db import SessionLocal
from app.ml.forecasting import (
    MODEL_VERSION,
    SPAN_MIN_DAYS,
    fit_predict,
    load_series,
    load_weather_series,
)
from app.models import Commodity, Region

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("backtest")

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"

HORIZONS = (7, 14, 30)
DEFAULT_CUTOFFS = 3
CUTOFF_STEP_DAYS = 45


def mape(actual: pd.Series, predicted: pd.Series) -> float:
    mask = actual > 0
    return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])))


def backtest_series(
    df: pd.DataFrame,
    horizons: tuple[int, ...] = HORIZONS,
    n_cutoffs: int = DEFAULT_CUTOFFS,
    weather: pd.DataFrame | None = None,
) -> dict[int, float] | None:
    """Rolling-origin MAPE per horizon, averaged over cutoffs. None if series too short."""
    if df.empty:
        return None
    last = df["ds"].max()
    results: dict[int, list[float]] = {h: [] for h in horizons}
    max_h = max(horizons)

    for i in range(1, n_cutoffs + 1):
        cutoff = last - timedelta(days=max_h + (i - 1) * CUTOFF_STEP_DAYS)
        train = df[df["ds"] <= cutoff]
        if (
            train.empty
            or (train["ds"].max() - train["ds"].min()).days < SPAN_MIN_DAYS
        ):
            continue
        try:
            forecast = fit_predict(train, max_h, weather=weather)
        except Exception:
            logger.exception("backtest fit failed at cutoff %s", cutoff)
            continue
        merged = forecast.merge(df, on="ds", how="inner")  # only dates with actuals
        for h in horizons:
            window = merged[merged["ds"] <= cutoff + timedelta(days=h)]
            if len(window) >= 3:
                results[h].append(mape(window["y"], window["yhat"]))

    out = {h: float(np.mean(v)) for h, v in results.items() if v}
    return out or None


def run_backtest(
    n_cutoffs: int, sample: int | None, seed: int = 42, with_weather: bool = False
) -> dict:
    db = SessionLocal()
    try:
        commodities = list(
            db.scalars(select(Commodity).where(Commodity.pihps_slug.is_not(None)))
        )
        regions = list(db.scalars(select(Region).where(Region.forecast_enabled.is_(True))))
        pairs = [(c, r) for c in commodities for r in regions]
        if sample and sample < len(pairs):
            pairs = random.Random(seed).sample(pairs, sample)

        series_metrics: dict[str, dict] = {}
        for i, (commodity, region) in enumerate(pairs, 1):
            df = load_series(db, commodity.id, region.id)
            weather = load_weather_series(db, region.id) if with_weather else None
            result = backtest_series(df, n_cutoffs=n_cutoffs, weather=weather)
            key = f"{commodity.pihps_slug}|{region.city}"
            if result:
                series_metrics[key] = {f"mape_{h}d": round(v, 4) for h, v in result.items()}
            logger.info("[%d/%d] %s -> %s", i, len(pairs), key, result)

        aggregate = {}
        for h in HORIZONS:
            values = [m[f"mape_{h}d"] for m in series_metrics.values() if f"mape_{h}d" in m]
            if values:
                aggregate[f"mape_{h}d_median"] = round(float(np.median(values)), 4)
                aggregate[f"mape_{h}d_mean"] = round(float(np.mean(values)), 4)

        return {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "model_version": MODEL_VERSION + ("+weather" if with_weather else ""),
            "n_cutoffs": n_cutoffs,
            "n_series_evaluated": len(series_metrics),
            "aggregate": aggregate,
            "series": dict(sorted(series_metrics.items())),
        }
    finally:
        db.close()


def load_metrics() -> dict | None:
    """Read the committed metrics artifact (used by the forecast API)."""
    if METRICS_PATH.exists():
        return json.loads(METRICS_PATH.read_text())
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Rolling-origin backtest")
    parser.add_argument("--cutoffs", type=int, default=DEFAULT_CUTOFFS)
    parser.add_argument("--sample", type=int, default=None, help="evaluate N random series")
    parser.add_argument(
        "--weather",
        action="store_true",
        help="A/B experiment: rainfall regressor (writes metrics_weather.json)",
    )
    args = parser.parse_args()

    metrics = run_backtest(args.cutoffs, args.sample, with_weather=args.weather)
    ARTIFACTS_DIR.mkdir(exist_ok=True)
    out_path = ARTIFACTS_DIR / "metrics_weather.json" if args.weather else METRICS_PATH
    out_path.write_text(json.dumps(metrics, indent=2) + "\n")
    logger.info("aggregate: %s", metrics["aggregate"])
    logger.info("written -> %s", out_path)


if __name__ == "__main__":
    main()
