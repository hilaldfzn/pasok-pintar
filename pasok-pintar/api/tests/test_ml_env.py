"""M0 task 9 — sanity check that the ML stack works in this environment/CI."""

import numpy as np
import pandas as pd


def test_prophet_fits_toy_series():
    from prophet import Prophet

    rng = np.random.default_rng(42)
    dates = pd.date_range("2024-01-01", periods=120, freq="D")
    y = 15000 + 50 * np.arange(120) + 500 * np.sin(np.arange(120) / 7) + rng.normal(0, 100, 120)
    df = pd.DataFrame({"ds": dates, "y": y})

    m = Prophet(weekly_seasonality=True, yearly_seasonality=False, daily_seasonality=False)
    m.fit(df)
    forecast = m.predict(m.make_future_dataframe(periods=7))

    assert len(forecast) == 127
    assert {"ds", "yhat", "yhat_lower", "yhat_upper"} <= set(forecast.columns)
    # forecast should stay in a sane range for the toy series
    tail = forecast.tail(7)["yhat"]
    assert tail.between(10000, 30000).all()


def test_xgboost_imports_and_trains():
    import xgboost as xgb

    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 5))
    y = (X[:, 0] + X[:, 1] > 0).astype(int)
    model = xgb.XGBClassifier(n_estimators=10, max_depth=3)
    model.fit(X, y)
    assert model.predict(X[:5]).shape == (5,)
