"""APScheduler job registry — M0 scaffold.

M1 fills in the real jobs (docs/plan/02-DATA_PIPELINE.md §4):
  scrape_pihps_daily 06:30 WIB · forecast_batch 07:15 · price_alert_scan 07:45

Every job must wrap itself in `record_job_run` so /health and /admin/jobs can
report pipeline freshness.
"""

import logging
from collections.abc import Callable
from contextlib import contextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.db import SessionLocal
from app.models import JobRun, utcnow

logger = logging.getLogger(__name__)

WIB = "Asia/Jakarta"


@contextmanager
def record_job_run(job_name: str):
    """Log a job execution to job_runs (observability + demo evidence)."""
    db = SessionLocal()
    run = JobRun(job_name=job_name, status="running")
    db.add(run)
    db.commit()
    try:
        yield run
        run.status = "success"
    except Exception as exc:
        run.status = "failed"
        run.error = str(exc)[:2000]
        logger.exception("job %s failed", job_name)
        raise
    finally:
        run.finished_at = utcnow()
        db.commit()
        db.close()


def heartbeat() -> None:
    """Placeholder job proving the scheduler loop works end-to-end."""
    with record_job_run("heartbeat") as run:
        run.rows_affected = 0


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=WIB)
    jobs: list[tuple[Callable[[], None], CronTrigger, str]] = [
        (heartbeat, CronTrigger(hour="*", minute=0, timezone=WIB), "heartbeat"),
        # M1: scrape_pihps_daily — CronTrigger(hour=6, minute=30, timezone=WIB)
        # M2: forecast_batch — CronTrigger(hour=7, minute=15, timezone=WIB)
    ]
    for func, trigger, job_id in jobs:
        scheduler.add_job(func, trigger, id=job_id, max_instances=1, coalesce=True)
    scheduler.start()
    logger.info("scheduler started with %d job(s)", len(jobs))
    return scheduler
