"""Material calculator (docs/plan/05 §5).

material_need[c] = Σ_products forecast_qty(product, horizon) × qty_per_unit(product, c)

Costs are anchored to the LATEST real PIHPS price of the buyer's region, and
each row carries the Radar price trend (from persisted Prophet forecasts) so
"beli lebih awal" hints are traceable — the visible Target→Radar→Mitra loop.
"""

import uuid
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Commodity, DemandForecast, PriceForecast, Recipe, Region
from app.services.matching import latest_market_price

TREND_UP_THRESHOLD = 0.10  # Radar rule: predicted rise >= +10% within 14d
TREND_DOWN_THRESHOLD = -0.05


def _price_trend(
    db: Session, commodity_id: uuid.UUID, region_id: uuid.UUID, current_price: float
) -> str | None:
    """naik|turun|stabil from persisted price forecasts (14-day window)."""
    if current_price <= 0:
        return None
    yhats = db.scalars(
        select(PriceForecast.yhat)
        .where(
            PriceForecast.commodity_id == commodity_id,
            PriceForecast.region_id == region_id,
            PriceForecast.target_date > date.today(),
            PriceForecast.target_date <= date.today() + timedelta(days=14),
        )
        .order_by(PriceForecast.target_date)
    ).all()
    if not yhats:
        return None
    max_change = (max(float(y) for y in yhats) - current_price) / current_price
    min_change = (min(float(y) for y in yhats) - current_price) / current_price
    if max_change >= TREND_UP_THRESHOLD:
        return "naik"
    if min_change <= TREND_DOWN_THRESHOLD:
        return "turun"
    return "stabil"


def material_needs(
    db: Session, umkm_id: uuid.UUID, region: Region | None, weeks: int = 4
) -> list[dict]:
    recipes = db.execute(
        select(Recipe, Commodity)
        .join(Commodity, Recipe.commodity_id == Commodity.id)
        .where(Recipe.umkm_id == umkm_id)
    ).all()
    if not recipes:
        return []

    # forecast qty per product over the horizon
    horizon_end = date.today() + timedelta(weeks=weeks)
    forecast_rows = db.execute(
        select(DemandForecast.product_name, DemandForecast.yhat)
        .where(
            DemandForecast.umkm_id == umkm_id,
            DemandForecast.period_start >= date.today() - timedelta(days=7),
            DemandForecast.period_start <= horizon_end,
        )
    ).all()
    qty_by_product: dict[str, float] = {}
    for product, yhat in forecast_rows:
        qty_by_product[product] = qty_by_product.get(product, 0.0) + float(yhat)

    needs: dict[uuid.UUID, dict] = {}
    for recipe, commodity in recipes:
        product_qty = qty_by_product.get(recipe.product_name)
        if product_qty is None:
            continue
        entry = needs.setdefault(
            commodity.id,
            {
                "commodity": commodity.name,
                "commodity_slug": commodity.pihps_slug,
                "unit": commodity.unit,
                "qty": 0.0,
                "products": [],
            },
        )
        entry["qty"] += product_qty * float(recipe.qty_per_unit)
        entry["products"].append(recipe.product_name)

    out = []
    for commodity_id, entry in needs.items():
        market = (
            latest_market_price(db, commodity_id, region.id) if region is not None else None
        )
        market_price = market[0] if market else None
        qty_rounded = round(entry["qty"], 1)
        entry.update(
            {
                "qty": qty_rounded,
                "market_price": market_price,
                "market_date": market[1].isoformat() if market else None,
                # from the ROUNDED qty so displayed qty × price == displayed cost
                "est_cost": round(qty_rounded * market_price, 0) if market_price else None,
                "price_trend": (
                    _price_trend(db, commodity_id, region.id, market_price)
                    if market_price and region is not None
                    else None
                ),
            }
        )
        out.append(entry)
    out.sort(key=lambda e: -(e["est_cost"] or 0))
    return out
