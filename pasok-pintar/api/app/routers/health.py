from datetime import datetime

from fastapi import APIRouter
from sqlalchemy import select, text

from app.core.deps import DbSession
from app.models import JobRun

router = APIRouter(tags=["health"])


@router.get("/health")
def health(db: DbSession) -> dict:
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:  # pragma: no cover — only trips when DB is down
        db_status = "error"

    last_scrape: datetime | None = db.scalar(
        select(JobRun.finished_at)
        .where(JobRun.job_name == "scrape_pihps_daily", JobRun.status == "success")
        .order_by(JobRun.finished_at.desc())
        .limit(1)
    )
    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "db": db_status,
        "last_successful_scrape_at": last_scrape.isoformat() if last_scrape else None,
    }
