"""PIHPS BI scraper — fetch → validate → upsert.

Endpoint details and recon evidence: see PIHPS_NOTES.md in this package.
Design: docs/plan/02-DATA_PIPELINE.md §3 (idempotent upserts, polite rate,
outlier flagging before use).
"""

import logging
import time
import uuid
from datetime import date, datetime, timedelta

import httpx
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Commodity, PriceDaily, Region

logger = logging.getLogger(__name__)

BASE_URL = "https://www.bi.go.id/hargapangan/WebSite/TabelHarga"
PRICE_TYPE_TRADITIONAL = 1
TIPE_LAPORAN_HARIAN = 1
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) PasokPintar/0.1 research"
REQUEST_DELAY_S = 1.5
RETRIES = 3

# Sanity bounds (IDR/kg) — rejects parser glitches, not real spikes.
PRICE_MIN = 500
PRICE_MAX = 500_000

OUTLIER_Z = 3.0
OUTLIER_WINDOW_DAYS = 120


def fetch_grid(
    commodity_slug: str,
    province_id: int,
    start: date,
    end: date,
    client: httpx.Client | None = None,
) -> dict:
    """One GetGridDataKomoditas call. ISO dates in, DD/MM/YYYY keys out."""
    params = {
        "price_type_id": PRICE_TYPE_TRADITIONAL,
        "comcat_id": commodity_slug,
        "province_id": province_id,
        "regency_id": "",
        "showKota": "true",
        "showPasar": "false",
        "tipe_laporan": TIPE_LAPORAN_HARIAN,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
    }
    own_client = client is None
    c = client or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30)
    try:
        for attempt in range(1, RETRIES + 1):
            try:
                resp = c.get(f"{BASE_URL}/GetGridDataKomoditas", params=params)
                resp.raise_for_status()
                return resp.json()
            except (httpx.HTTPError, ValueError):
                if attempt == RETRIES:
                    raise
                time.sleep(2**attempt)  # 2s, 4s backoff
        raise RuntimeError("unreachable")
    finally:
        if own_client:
            c.close()


def fetch_provinces(client: httpx.Client | None = None) -> dict[int, str]:
    """Live province reference {id: name} — all 34 provinces."""
    own_client = client is None
    c = client or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30)
    try:
        resp = c.get(f"{BASE_URL}/GetRefProvince")
        resp.raise_for_status()
        return {int(p["id"]): p["name"] for p in resp.json()["data"]}
    finally:
        if own_client:
            c.close()


def register_regions(
    db: Session, payload: dict, province_id: int, province_name: str
) -> dict[str, uuid.UUID]:
    """Auto-register every level-1/level-2 row we haven't seen (kind per level).

    New regions default forecast_enabled=False: prices are stored for ALL of
    Indonesia, while the nightly Prophet batch stays bounded to enabled regions.
    Returns the slug->region_id map for this province.
    """
    slug_map: dict[str, uuid.UUID] = {
        r.pihps_slug: r.id
        for r in db.scalars(
            select(Region).where(Region.pihps_slug.like(f"{province_id}|%"))
        )
    }
    existing_names = {r for (r,) in db.execute(select(Region.city))}
    created = 0
    for entry in payload.get("data", []):
        level = entry.get("level")
        name = (entry.get("name") or "").strip()
        if level not in (1, 2) or not name:
            continue
        slug = f"{province_id}|{name}"
        if slug in slug_map:
            continue
        display = name if name not in existing_names else f"{name} ({province_name})"
        region = Region(
            city=display,
            province=province_name,
            pihps_slug=slug,
            kind="province" if level == 1 else "city",
            forecast_enabled=(level == 1),  # province aggregates get forecasts
        )
        db.add(region)
        db.flush()
        slug_map[slug] = region.id
        existing_names.add(display)
        created += 1
    if created:
        db.commit()
        logger.info("registered %d new regions for %s", created, province_name)
    return slug_map


def parse_price(raw: str | None) -> float | None:
    """'50,150' -> 50150.0; '-' / '' / None -> None."""
    if raw is None:
        return None
    cleaned = str(raw).strip().replace(",", "")
    if cleaned in ("", "-"):
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_grid(
    payload: dict,
    province_id: int,
    commodity_id: uuid.UUID,
    slug_to_region_id: dict[str, uuid.UUID],
) -> tuple[list[dict], int]:
    """Extract rows for regions we track. Returns (rows, rejected_count).

    Row names are matched via pihps_slug '<province_id>|<name>' (PIHPS_NOTES.md).
    """
    rows: list[dict] = []
    rejected = 0
    for entry in payload.get("data", []):
        slug = f"{province_id}|{entry.get('name', '')}"
        region_id = slug_to_region_id.get(slug)
        if region_id is None:
            continue
        for key, raw in entry.items():
            if key.count("/") != 2:
                continue  # not a DD/MM/YYYY date column
            price = parse_price(raw)
            if price is None:
                continue
            if not (PRICE_MIN <= price <= PRICE_MAX):
                rejected += 1
                continue
            day, month, year = key.split("/")
            rows.append(
                {
                    "id": uuid.uuid4(),
                    "commodity_id": commodity_id,
                    "region_id": region_id,
                    "date": date(int(year), int(month), int(day)),
                    "price": price,
                    "source": "pihps",
                }
            )
    return rows, rejected


def upsert_prices(db: Session, rows: list[dict]) -> int:
    """Idempotent insert-or-update on (commodity, region, date, source)."""
    if not rows:
        return 0
    dialect = db.get_bind().dialect.name
    if dialect == "postgresql":
        from sqlalchemy.dialects.postgresql import insert
    else:
        from sqlalchemy.dialects.sqlite import insert

    stmt = insert(PriceDaily).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["commodity_id", "region_id", "date", "source"],
        set_={"price": stmt.excluded.price},
    )
    db.execute(stmt)
    db.commit()
    return len(rows)


def flag_outliers(db: Session, commodity_id: uuid.UUID, region_id: uuid.UUID) -> int:
    """Mark |z| > 3 points in the recent window so forecasting can winsorize them."""
    since = date.today() - timedelta(days=OUTLIER_WINDOW_DAYS)
    records = list(
        db.scalars(
            select(PriceDaily).where(
                PriceDaily.commodity_id == commodity_id,
                PriceDaily.region_id == region_id,
                PriceDaily.date >= since,
            )
        )
    )
    if len(records) < 10:
        return 0
    prices = pd.Series([float(r.price) for r in records])
    std = prices.std()
    if not std or pd.isna(std):
        return 0
    z = (prices - prices.mean()) / std
    flagged = 0
    for record, zscore in zip(records, z, strict=True):
        new_flag = f"outlier_z{OUTLIER_Z:.0f}" if abs(zscore) > OUTLIER_Z else None
        if record.flags != new_flag:
            record.flags = new_flag
            flagged += new_flag is not None
    db.commit()
    return flagged


def scrape_range(
    db: Session,
    start: date,
    end: date,
    delay_s: float = REQUEST_DELAY_S,
    province_ids: list[int] | None = None,
) -> int:
    """Fetch all commodities × provinces (default: ALL 34) for [start, end].

    Every level-1/level-2 row PIHPS returns is auto-registered and stored —
    national coverage at zero extra request cost per province.
    """
    commodities = list(db.scalars(select(Commodity).where(Commodity.pihps_slug.is_not(None))))
    if not commodities:
        raise RuntimeError("commodities not seeded — run `make seed` first")

    total = 0
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30) as client:
        provinces = fetch_provinces(client)
        targets = sorted(province_ids or provinces.keys())
        for commodity in commodities:
            for province_id in targets:
                province_name = provinces.get(province_id, str(province_id))
                payload = fetch_grid(commodity.pihps_slug, province_id, start, end, client)
                slug_map = register_regions(db, payload, province_id, province_name)
                rows, rejected = parse_grid(payload, province_id, commodity.id, slug_map)
                if rejected:
                    logger.warning(
                        "rejected %d out-of-bounds prices (%s, prov %s)",
                        rejected,
                        commodity.pihps_slug,
                        province_id,
                    )
                total += upsert_prices(db, rows)
                time.sleep(delay_s)

    # Outlier pass only where forecasting runs (bounded); others flagged when enabled.
    enabled_regions = list(db.scalars(select(Region).where(Region.forecast_enabled.is_(True))))
    for commodity in commodities:
        for region in enabled_regions:
            flag_outliers(db, commodity.id, region.id)
    logger.info("scrape_range %s..%s upserted %d rows", start, end, total)
    return total


def scrape_daily(db: Session) -> int:
    """Daily job body: re-fetch the trailing week (PIHPS backfills corrections)."""
    today = datetime.now().date()
    return scrape_range(db, start=today - timedelta(days=7), end=today)
