"""Idempotent seeder: `uv run python -m app.pipeline.seed` (or `make seed`).

Safe to re-run: existing rows are matched by natural keys and left in place.
"""

import logging

from sqlalchemy import select

from app.core.security import hash_password
from app.db import SessionLocal
from app.models import (
    Commodity,
    Recipe,
    Region,
    SalesRecord,
    Supplier,
    SupplierCommodity,
    UmkmProfile,
    User,
)
from app.pipeline.seed.data import COMMODITIES, REGIONS
from app.pipeline.seed.demo import DEMO_EMAIL, RECIPES, build_sample_sales, demo_password
from app.pipeline.seed.suppliers import build_suppliers

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("seed")


def seed_reference(db) -> dict[str, "Commodity"]:
    """Commodities + regions; returns slug->Commodity map."""
    by_slug: dict[str, Commodity] = {
        c.pihps_slug: c for c in db.scalars(select(Commodity)) if c.pihps_slug
    }
    for slug, name, category in COMMODITIES:
        if slug not in by_slug:
            commodity = Commodity(name=name, category=category, unit="kg", pihps_slug=slug)
            db.add(commodity)
            by_slug[slug] = commodity

    existing_regions = {r.pihps_slug for r in db.scalars(select(Region)) if r.pihps_slug}
    for slug, city, province, lat, lng in REGIONS:
        if slug not in existing_regions:
            db.add(
                Region(
                    city=city,
                    province=province,
                    pihps_slug=slug,
                    lat=lat,
                    lng=lng,
                    kind="city",
                    forecast_enabled=True,  # beachhead cities always forecast
                )
            )
    db.commit()
    logger.info("reference: %d commodities, %d regions", len(COMMODITIES), len(REGIONS))
    return by_slug


def seed_suppliers(db, commodities: dict[str, Commodity]) -> None:
    existing = {s.name for s in db.scalars(select(Supplier))}
    created = 0
    for spec in build_suppliers():
        if spec["name"] in existing:
            continue
        supplier = Supplier(
            name=spec["name"],
            city=spec["city"],
            province=spec["province"],
            lat=spec["lat"],
            lng=spec["lng"],
            rating=spec["rating"],
            verified=spec["verified"],
            is_seed=True,
        )
        db.add(supplier)
        db.flush()
        for offer in spec["offers"]:
            db.add(
                SupplierCommodity(
                    supplier_id=supplier.id,
                    commodity_id=commodities[offer["commodity_slug"]].id,
                    price=offer["price"],
                    market_ratio=offer.get("market_ratio"),
                    min_order=offer["min_order"],
                    stock_qty=offer["stock_qty"],
                    lead_time_days=offer["lead_time_days"],
                )
            )
        created += 1
    db.commit()
    logger.info("suppliers: +%d (is_seed=true)", created)


def seed_demo_account(db, commodities: dict[str, Commodity]) -> None:
    user = db.scalar(select(User).where(User.email == DEMO_EMAIL))
    if user is None:
        user = User(
            email=DEMO_EMAIL, password_hash=hash_password(demo_password()), role="umkm"
        )
        db.add(user)
        db.flush()
        db.add(
            UmkmProfile(
                user_id=user.id,
                business_name="Keripik Singkong Bu Siti",
                category="Makanan Olahan",
                city="Bandung",
                province="Jawa Barat",
                lat=-6.9175,
                lng=107.6191,
            )
        )
        db.commit()
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))

    if db.scalar(select(SalesRecord).where(SalesRecord.umkm_id == profile.id)) is None:
        for row in build_sample_sales():
            db.add(SalesRecord(umkm_id=profile.id, **row))
        db.commit()
        logger.info("demo sales: 78 weeks x 3 products (source='sample')")

    if db.scalar(select(Recipe).where(Recipe.umkm_id == profile.id)) is None:
        for product, ingredients in RECIPES.items():
            for slug, qty_per_unit in ingredients:
                db.add(
                    Recipe(
                        umkm_id=profile.id,
                        product_name=product,
                        commodity_id=commodities[slug].id,
                        qty_per_unit=qty_per_unit,
                    )
                )
        db.commit()
        logger.info("demo recipes seeded")


def main() -> None:
    db = SessionLocal()
    try:
        commodities = seed_reference(db)
        seed_suppliers(db, commodities)
        seed_demo_account(db, commodities)
        logger.info("seed complete (idempotent — safe to re-run)")
    finally:
        db.close()


if __name__ == "__main__":
    main()
