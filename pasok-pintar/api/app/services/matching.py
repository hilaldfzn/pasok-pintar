"""PasokMitra matching — transparent weighted multi-criteria scoring.

Weights exactly per proposal §E.1 / docs/plan/04 §3:
distance 30% · price 25% · rating 20% · availability 15% · reliability 10%.

Real-data anchors:
- price competitiveness & savings are computed against the LATEST real PIHPS
  price for the buyer's region;
- distances are haversine from real profile/region coordinates;
- curated (is_seed) offers are re-anchored weekly to market via market_ratio
  so the demo tracks reality instead of stale seed constants.
"""

import math
import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Commodity, PriceDaily, Region, Supplier, SupplierCommodity

WEIGHTS = {
    "distance": 0.30,
    "price": 0.25,
    "rating": 0.20,
    "availability": 0.15,
    "reliability": 0.10,
}
DISTANCE_DECAY_KM = 100.0  # score 100·exp(-km/100): ~61 @ 50km, ~37 @ 100km
TOP_N = 10

# Seed-offer wholesale ratio bounds (vs regional retail market price)
RATIO_MIN, RATIO_MAX = 0.85, 1.08


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def distance_score(km: float) -> float:
    return 100.0 * math.exp(-km / DISTANCE_DECAY_KM)


def price_score(price: float, p_min: float, p_max: float) -> float:
    if p_max <= p_min:
        return 100.0
    return max(0.0, min(100.0, 100.0 * (p_max - price) / (p_max - p_min)))


def availability_score(stock: float | None, quantity: float) -> float:
    if stock is None or quantity <= 0:
        return 0.0
    if stock >= 1.5 * quantity:
        return 100.0
    if stock >= quantity:
        return 70.0
    if stock >= 0.5 * quantity:
        return 30.0
    return 0.0


def reliability_score(verified: bool, lead_time_days: int) -> float:
    """Seed-data proxy (labeled 'estimasi awal' in UI) — becomes behavioral
    once real transactions exist (docs/plan/04 §3)."""
    score = 50.0 if verified else 0.0
    if lead_time_days <= 2:
        score += 50.0
    elif lead_time_days == 3:
        score += 35.0
    elif lead_time_days <= 5:
        score += 20.0
    return score


def latest_market_price(
    db: Session, commodity_id: uuid.UUID, region_id: uuid.UUID
) -> tuple[float, date] | None:
    row = db.execute(
        select(PriceDaily.price, PriceDaily.date)
        .where(
            PriceDaily.commodity_id == commodity_id,
            PriceDaily.region_id == region_id,
        )
        .order_by(PriceDaily.date.desc())
        .limit(1)
    ).first()
    return (float(row[0]), row[1]) if row else None


def match_suppliers(
    db: Session,
    commodity: Commodity,
    quantity: float,
    buyer_lat: float,
    buyer_lng: float,
    max_budget: float | None = None,
    market_price: float | None = None,
) -> list[dict]:
    """Rank suppliers offering the commodity. Returns TOP_N with full breakdown."""
    offers = db.execute(
        select(SupplierCommodity, Supplier)
        .join(Supplier, SupplierCommodity.supplier_id == Supplier.id)
        .where(SupplierCommodity.commodity_id == commodity.id)
    ).all()

    candidates = []
    for offer, supplier in offers:
        price = float(offer.price)
        if max_budget is not None and price * quantity > max_budget:
            continue
        if supplier.lat is None or supplier.lng is None:
            continue
        km = haversine_km(buyer_lat, buyer_lng, supplier.lat, supplier.lng)
        candidates.append((offer, supplier, price, km))

    if not candidates:
        return []

    prices = [c[2] for c in candidates]
    p_min, p_max = min(prices), max(prices)

    results = []
    for offer, supplier, price, km in candidates:
        breakdown = {
            "distance": round(distance_score(km), 1),
            "price": round(price_score(price, p_min, p_max), 1),
            "rating": round(supplier.rating / 5.0 * 100.0, 1),
            "availability": round(
                availability_score(
                    float(offer.stock_qty) if offer.stock_qty is not None else None,
                    quantity,
                ),
                1,
            ),
            "reliability": round(
                reliability_score(supplier.verified, offer.lead_time_days), 1
            ),
        }
        total = sum(breakdown[k] * w for k, w in WEIGHTS.items())
        savings = (
            round((market_price - price) / market_price * 100, 1)
            if market_price
            else None
        )
        results.append(
            {
                "supplier": {
                    "id": str(supplier.id),
                    "name": supplier.name,
                    "city": supplier.city,
                    "province": supplier.province,
                    "rating": supplier.rating,
                    "verified": supplier.verified,
                    "is_seed": supplier.is_seed,
                },
                "offer": {
                    "price": price,
                    "min_order": float(offer.min_order) if offer.min_order else None,
                    "stock_qty": float(offer.stock_qty) if offer.stock_qty else None,
                    "lead_time_days": offer.lead_time_days,
                    "est_total": round(price * quantity, 0),
                },
                "distance_km": round(km, 1),
                "score_total": round(total, 1),
                "score_breakdown": breakdown,
                "savings_vs_market_pct": savings,
                "badges": [],
            }
        )

    # deterministic ordering: score desc, then price, then distance
    results.sort(key=lambda r: (-r["score_total"], r["offer"]["price"], r["distance_km"]))
    top = results[:TOP_N]

    if top:
        min(top, key=lambda r: r["offer"]["price"])["badges"].append("harga_terbaik")
        min(top, key=lambda r: r["distance_km"])["badges"].append("terdekat")
        max(top, key=lambda r: r["supplier"]["rating"])["badges"].append("rating_tertinggi")
    return top


def refresh_seed_offers(db: Session) -> int:
    """Re-anchor curated offers to the latest real PIHPS price of the supplier's city.

    price = market_price × market_ratio. Missing ratios are initialized once from
    the current price/market relationship (clipped to wholesale bounds) so the
    original seeded variance survives.
    """
    region_by_city = {
        r.city: r.id for r in db.scalars(select(Region).where(Region.kind == "city"))
    }
    updated = 0
    rows = db.execute(
        select(SupplierCommodity, Supplier)
        .join(Supplier, SupplierCommodity.supplier_id == Supplier.id)
        .where(Supplier.is_seed.is_(True))
    ).all()
    for offer, supplier in rows:
        region_id = region_by_city.get(supplier.city)
        if region_id is None:
            continue
        market = latest_market_price(db, offer.commodity_id, region_id)
        if market is None:
            continue
        market_price, _ = market
        if offer.market_ratio is None:
            ratio = float(offer.price) / market_price if market_price > 0 else 1.0
            offer.market_ratio = round(min(max(ratio, RATIO_MIN), RATIO_MAX), 4)
        offer.price = round(market_price * offer.market_ratio, -2)
        updated += 1
    db.commit()
    return updated
