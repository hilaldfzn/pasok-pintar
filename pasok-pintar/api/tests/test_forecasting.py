"""ML unit tests — synthetic series (fast, deterministic); real data is exercised
by the backtest CLI against the backfilled DB."""

import numpy as np
import pandas as pd

from app.ml.forecasting import (
    build_recommendation,
    fit_predict,
    horizon_for,
    series_status,
)


def _synthetic_series(days: int, base: float = 45000.0, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    ds = pd.date_range(end="2026-07-10", periods=days, freq="D")
    trend = np.linspace(0, 0.1 * base, days)
    weekly = 0.02 * base * np.sin(np.arange(days) * 2 * np.pi / 7)
    noise = rng.normal(0, 0.01 * base, days)
    return pd.DataFrame({"ds": ds, "y": base + trend + weekly + noise})


def test_series_status_ladder():
    assert series_status(pd.DataFrame(columns=["ds", "y"])) == "insufficient"
    assert series_status(_synthetic_series(100)) == "insufficient"
    assert series_status(_synthetic_series(400)) == "limited"
    assert series_status(_synthetic_series(800)) == "ok"
    assert horizon_for("ok") == 30
    assert horizon_for("limited") == 7


def test_fit_predict_shape_and_ci_ordering():
    df = _synthetic_series(400)
    out = fit_predict(df, horizon=7)
    assert len(out) == 7
    assert (out["lo"] <= out["yhat"]).all()
    assert (out["yhat"] <= out["hi"]).all()
    assert (out["yhat"] > 0).all()  # log-transform keeps prices positive
    # predictions should stay in a sane band around the series level
    assert out["yhat"].between(30000, 80000).all()


def test_recommendation_rules():
    forecast_rising = [
        {"date": f"2026-07-{11 + i}", "yhat": 50000 * (1 + 0.012 * i)} for i in range(14)
    ]
    forecast_falling = [
        {"date": f"2026-07-{11 + i}", "yhat": 50000 * (1 - 0.006 * i)} for i in range(14)
    ]
    forecast_flat = [{"date": f"2026-07-{11 + i}", "yhat": 50000 + i * 10} for i in range(14)]

    buy = build_recommendation(50000, forecast_rising, low_confidence=False)
    assert buy["action"] == "BELI_SEKARANG"
    assert buy["expected_change_pct"] > 10

    wait = build_recommendation(50000, forecast_falling, low_confidence=False)
    assert wait["action"] == "TUNDA"

    stable = build_recommendation(50000, forecast_flat, low_confidence=False)
    assert stable["action"] == "STABIL"

    # suppression paths
    assert build_recommendation(50000, forecast_rising, low_confidence=True) is None
    assert build_recommendation(50000, [], low_confidence=False) is None
    assert build_recommendation(0, forecast_rising, low_confidence=False) is None


def test_backtest_series_synthetic():
    from app.ml.backtest import backtest_series

    df = _synthetic_series(420)
    result = backtest_series(df, horizons=(7,), n_cutoffs=2)
    assert result is not None and 7 in result
    # synthetic series is well-behaved; Prophet should be well under 20% MAPE
    assert 0 < result[7] < 0.20
