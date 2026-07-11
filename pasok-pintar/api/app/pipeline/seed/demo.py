"""Demo UMKM account — the proposal's persona (Bu Siti, keripik singkong, Bandung).

Sample sales are generated (source='sample'), deterministic (seed=42), and the UI
must badge them "contoh data". Lebaran spikes are injected so PasokTarget's
seasonality is demonstrable.
"""

import os
import random
from datetime import date, timedelta

# (product, unit_price IDR, weekly base qty)
PRODUCTS: list[tuple[str, int, int]] = [
    ("Keripik Singkong Original", 15000, 120),
    ("Keripik Singkong Balado", 17000, 90),
    ("Keripik Pisang Coklat", 12000, 60),
]

# Idul Fitri dates covering the sample window and next year (for forecasts).
LEBARAN_DATES = [date(2025, 3, 31), date(2026, 3, 20), date(2027, 3, 10)]

# product -> [(commodity_slug, kg per unit)] — frying-oil-dominated recipes.
RECIPES: dict[str, list[tuple[str, float]]] = {
    "Keripik Singkong Original": [("com_17", 0.08), ("com_21", 0.005)],
    "Keripik Singkong Balado": [("com_17", 0.08), ("com_14", 0.012), ("com_21", 0.008)],
    "Keripik Pisang Coklat": [("com_17", 0.07), ("com_20", 0.010)],
}

DEMO_EMAIL = "demo@pasokpintar.id"


def demo_password() -> str:
    return os.environ.get("DEMO_PASSWORD", "DemoPasok2026!")


def _lebaran_multiplier(day: date) -> float:
    """Demand roughly doubles in the 3 weeks before Idul Fitri, dips right after."""
    for lebaran in LEBARAN_DATES:
        delta = (lebaran - day).days
        if 0 <= delta <= 21:
            return 2.2 - (delta / 21) * 0.8  # ramps 1.4 -> 2.2 approaching the day
        if -7 <= delta < 0:
            return 0.5  # post-holiday lull
    return 1.0


def build_sample_sales(weeks: int = 78, seed: int = 42) -> list[dict]:
    """Weekly sales rows (Monday-dated) for ~18 months ending last Monday."""
    rng = random.Random(seed)
    today = date.today()
    last_monday = today - timedelta(days=today.weekday())
    rows: list[dict] = []
    for week in range(weeks, 0, -1):
        monday = last_monday - timedelta(weeks=week)
        for product, unit_price, base in PRODUCTS:
            qty = base
            qty *= 1.0 + 0.15 * rng.uniform(-1, 1)  # noise
            qty *= _lebaran_multiplier(monday)
            qty = max(5, int(round(qty)))
            rows.append(
                {
                    "product_name": product,
                    "sale_date": monday,
                    "quantity": qty,
                    "revenue": qty * unit_price,
                    "source": "sample",
                }
            )
    return rows
