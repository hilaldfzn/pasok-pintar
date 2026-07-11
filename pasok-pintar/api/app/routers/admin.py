"""Admin endpoints: pipeline observability + CSV fallback import.

The jobs list doubles as proposal/demo evidence of a living pipeline
(docs/plan/02-DATA_PIPELINE.md §4, §6).
"""

import csv
import io
import uuid
from datetime import date

from fastapi import APIRouter, HTTPException, UploadFile, status
from sqlalchemy import select

from app.core.deps import AdminUser, DbSession
from app.models import Commodity, JobRun, Region
from app.pipeline.pihps import PRICE_MAX, PRICE_MIN, flag_outliers, upsert_prices

router = APIRouter(prefix="/admin", tags=["admin"])

MAX_IMPORT_ROWS = 100_000


@router.get("/jobs")
def list_jobs(user: AdminUser, db: DbSession, limit: int = 20) -> list[dict]:
    runs = db.scalars(
        select(JobRun).order_by(JobRun.started_at.desc()).limit(min(limit, 100))
    )
    return [
        {
            "job_name": r.job_name,
            "status": r.status,
            "started_at": r.started_at.isoformat() if r.started_at else None,
            "finished_at": r.finished_at.isoformat() if r.finished_at else None,
            "rows_affected": r.rows_affected,
            "error": r.error,
        }
        for r in runs
    ]


@router.post("/import/prices", status_code=status.HTTP_201_CREATED)
async def import_prices(file: UploadFile, user: AdminUser, db: DbSession) -> dict:
    """CSV fallback when scraping is blocked. Columns:
    commodity_slug,region_slug,date,price — same validation path as the scraper."""
    raw = (await file.read()).decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw))
    required = {"commodity_slug", "region_slug", "date", "price"}
    if reader.fieldnames is None or not required <= set(reader.fieldnames):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"Kolom wajib: {', '.join(sorted(required))}",
        )

    commodity_by_slug = {
        c.pihps_slug: c.id for c in db.scalars(select(Commodity)) if c.pihps_slug
    }
    region_by_slug = {r.pihps_slug: r.id for r in db.scalars(select(Region)) if r.pihps_slug}

    rows: list[dict] = []
    errors: list[dict] = []
    touched: set[tuple[uuid.UUID, uuid.UUID]] = set()
    for line_no, record in enumerate(reader, start=2):
        if line_no - 2 >= MAX_IMPORT_ROWS:
            errors.append({"row": line_no, "error": "melebihi batas baris"})
            break
        commodity_id = commodity_by_slug.get(record.get("commodity_slug", "").strip())
        region_id = region_by_slug.get(record.get("region_slug", "").strip())
        try:
            day = date.fromisoformat(record.get("date", "").strip())
            price = float(record.get("price", ""))
        except ValueError:
            errors.append({"row": line_no, "error": "tanggal/harga tidak valid"})
            continue
        if commodity_id is None or region_id is None:
            errors.append({"row": line_no, "error": "commodity_slug/region_slug tidak dikenal"})
            continue
        if not (PRICE_MIN <= price <= PRICE_MAX):
            errors.append({"row": line_no, "error": f"harga di luar batas wajar ({price:.0f})"})
            continue
        rows.append(
            {
                "id": uuid.uuid4(),
                "commodity_id": commodity_id,
                "region_id": region_id,
                "date": day,
                "price": price,
                "source": "csv_fallback",
            }
        )
        touched.add((commodity_id, region_id))

    accepted = upsert_prices(db, rows)
    for commodity_id, region_id in touched:
        flag_outliers(db, commodity_id, region_id)
    return {"accepted": accepted, "rejected": len(errors), "errors": errors[:50]}
