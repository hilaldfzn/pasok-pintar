from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import func, select, text

from app.core.deps import DbSession
from app.models import JobRun, PriceDaily

router = APIRouter(tags=["health"])

SCRAPE_JOBS = ("scrape_pihps_daily", "backfill_pihps")


@router.get("/health")
def health(db: DbSession) -> dict:
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:  # pragma: no cover — only trips when DB is down
        db_status = "error"

    last_scrape: datetime | None = db.scalar(
        select(JobRun.finished_at)
        .where(JobRun.job_name.in_(SCRAPE_JOBS), JobRun.status == "success")
        .order_by(JobRun.finished_at.desc())
        .limit(1)
    )
    # Freshness straight from the data itself, not just job bookkeeping.
    last_price_date = db.scalar(select(func.max(PriceDaily.date)))
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "db": db_status,
        "last_successful_scrape_at": last_scrape.isoformat() if last_scrape else None,
        "last_price_date": last_price_date.isoformat() if last_price_date else None,
    }
