"""Seed sample price data for development."""

import logging
from datetime import date, timedelta
from random import Random

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Commodity, PriceDaily, Region

logger = logging.getLogger(__name__)


def seed_sample_prices():
    """Add sample price data for all commodities in major regions."""
    db = SessionLocal()

    # Get major regions
    regions = db.scalars(
        select(Region).where(Region.city.in_(["Bandung", "Jakarta", "Surabaya"]))
    ).all()
    if not regions:
        logger.warning("No regions found, skipping price seeding")
        return

    # Get all commodities
    commodities = db.scalars(select(Commodity)).all()
    if not commodities:
        logger.warning("No commodities found, skipping price seeding")
        return

    # Base prices for common commodities (Rp/kg)
    base_prices = {
        "bawang-merah": 45000,
        "bawang-putih": 35000,
        "cabai-merah": 52000,
        "cabai-rawit": 65000,
        "daging-ayam": 38000,
        "daging-sapi": 135000,
        "gula-pasir": 14500,
        "minyak-goreng": 16000,
        "telur-ayam": 28000,
        "beras": 13000,
        "tepung-terigu": 11000,
    }

    rng = Random(42)  # Deterministic seed
    today = date.today()
    inserted = 0

    for region in regions:
        for commodity in commodities:
            # Skip if prices already exist
            existing = db.scalar(
                select(PriceDaily)
                .where(
                    PriceDaily.commodity_id == commodity.id,
                    PriceDaily.region_id == region.id,
                )
                .limit(1)
            )
            if existing:
                continue

            # Get base price or use default
            base = base_prices.get(commodity.pihps_slug or commodity.name.lower(), 25000)

            # Add region multiplier
            region_mult = {
                "Jakarta": 1.15,
                "Bandung": 1.0,
                "Surabaya": 1.05,
            }.get(region.city, 1.0)

            # Generate 90 days of historical prices
            for days_ago in range(90, -1, -1):
                price_date = today - timedelta(days=days_ago)

                # Add some realistic variation (±10%)
                variation = rng.uniform(0.9, 1.1)
                # Add slight upward trend over time
                trend = 1 + (90 - days_ago) * 0.0005

                price = int(base * region_mult * variation * trend)

                db.add(
                    PriceDaily(
                        commodity_id=commodity.id,
                        region_id=region.id,
                        date=price_date,
                        price=price,
                        source="seed",
                    )
                )
                inserted += 1

    db.commit()
    logger.info(f"seed prices: +{inserted} price records")
    db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed_sample_prices()
