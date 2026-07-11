"""PasokMitra API — matching over curated suppliers, anchored to real market data."""

import uuid
from datetime import date

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession
from app.models import (
    Commodity,
    MatchRequest,
    Region,
    Supplier,
    SupplierCommodity,
    UmkmProfile,
)
from app.services.matching import WEIGHTS, latest_market_price, match_suppliers

router = APIRouter(prefix="/match", tags=["match"])


class MatchIn(BaseModel):
    commodity_slug: str
    quantity: float = Field(gt=0, le=1_000_000)
    max_budget: float | None = Field(default=None, gt=0)
    needed_by: date | None = None
    region_city: str | None = None  # defaults to the UMKM profile city


def _resolve_buyer_region(db, user, region_city: str | None) -> Region:
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))
    city = region_city or (profile.city if profile else None)
    if not city:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "Lengkapi kota usaha Anda di profil atau kirim region_city",
        )
    region = db.scalar(select(Region).where(Region.city == city, Region.kind == "city"))
    if region is None or region.lat is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Wilayah '{city}' belum didukung — pilih salah satu kota PasokPintar",
        )
    return region


@router.post("")
def create_match(body: MatchIn, user: CurrentUser, db: DbSession) -> dict:
    commodity = db.scalar(select(Commodity).where(Commodity.pihps_slug == body.commodity_slug))
    if commodity is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Komoditas tidak dikenal")
    region = _resolve_buyer_region(db, user, body.region_city)

    market = latest_market_price(db, commodity.id, region.id)
    market_price, market_date = market if market else (None, None)

    results = match_suppliers(
        db,
        commodity,
        body.quantity,
        buyer_lat=region.lat,
        buyer_lng=region.lng,
        max_budget=body.max_budget,
        market_price=market_price,
    )

    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))
    request = MatchRequest(
        umkm_id=profile.id,
        commodity_id=commodity.id,
        quantity=body.quantity,
        max_budget=body.max_budget,
        needed_by=body.needed_by,
    )
    db.add(request)
    db.commit()

    return {
        "request_id": str(request.id),
        "commodity": {
            "slug": commodity.pihps_slug,
            "name": commodity.name,
            "unit": commodity.unit,
        },
        "buyer_region": region.city,
        "market": (
            {
                "price": market_price,
                "date": market_date.isoformat(),
                "source": "PIHPS Bank Indonesia",
            }
            if market_price
            else None
        ),
        "weights": WEIGHTS,
        "results": results,
        "data_notice": "Database supplier: kurasi awal PasokPintar (is_seed) — "
        "penawaran ditambatkan ke harga pasar PIHPS terkini",
    }


@router.get("/history")
def match_history(user: CurrentUser, db: DbSession, limit: int = 20) -> list[dict]:
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))
    if profile is None:
        return []
    rows = db.execute(
        select(MatchRequest, Commodity)
        .join(Commodity, MatchRequest.commodity_id == Commodity.id)
        .where(MatchRequest.umkm_id == profile.id)
        .order_by(MatchRequest.created_at.desc())
        .limit(min(limit, 100))
    ).all()
    return [
        {
            "id": str(m.id),
            "commodity": c.name,
            "commodity_slug": c.pihps_slug,
            "quantity": float(m.quantity),
            "created_at": m.created_at.isoformat(),
        }
        for m, c in rows
    ]


@router.get("/suppliers/{supplier_id}")
def supplier_detail(supplier_id: uuid.UUID, user: CurrentUser, db: DbSession) -> dict:
    supplier = db.get(Supplier, supplier_id)
    if supplier is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Supplier tidak ditemukan")
    offers = db.execute(
        select(SupplierCommodity, Commodity)
        .join(Commodity, SupplierCommodity.commodity_id == Commodity.id)
        .where(SupplierCommodity.supplier_id == supplier.id)
    ).all()
    return {
        "id": str(supplier.id),
        "name": supplier.name,
        "city": supplier.city,
        "province": supplier.province,
        "rating": supplier.rating,
        "verified": supplier.verified,
        "is_seed": supplier.is_seed,
        "offers": [
            {
                "commodity": c.name,
                "commodity_slug": c.pihps_slug,
                "price": float(o.price),
                "unit": c.unit,
                "min_order": float(o.min_order) if o.min_order else None,
                "stock_qty": float(o.stock_qty) if o.stock_qty else None,
                "lead_time_days": o.lead_time_days,
            }
            for o, c in offers
        ],
    }
