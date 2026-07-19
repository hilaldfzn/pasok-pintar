"""APScheduler job registry (docs/plan/02-DATA_PIPELINE.md §4).

Schedule (WIB): scrape_pihps_daily 06:30 · forecast_batch 07:15 (M2) ·
price_alert_scan 07:45 (M2). Every job wraps itself in `record_job_run` so
/health and /api/v1/admin/jobs report pipeline freshness.
"""

import logging
from collections.abc import Callable
from contextlib import contextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.db import SessionLocal
from app.models import JobRun, utcnow

logger = logging.getLogger(__name__)

WIB = "Asia/Jakarta"
FAILURE_ALERT_THRESHOLD = 2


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
        _alert_on_consecutive_failures(db, job_name)
        db.close()


def _alert_on_consecutive_failures(db, job_name: str) -> None:
    """N consecutive failures -> loud log line. TODO(M8): email/Telegram channel."""
    recent = list(
        db.scalars(
            select(JobRun.status)
            .where(JobRun.job_name == job_name, JobRun.status != "running")
            .order_by(JobRun.started_at.desc())
            .limit(FAILURE_ALERT_THRESHOLD)
        )
    )
    if len(recent) == FAILURE_ALERT_THRESHOLD and all(s == "failed" for s in recent):
        logger.error(
            "ALERT: job %s failed %d consecutive times — investigate now "
            "(fallback: admin CSV import, see PIHPS_NOTES.md)",
            job_name,
            FAILURE_ALERT_THRESHOLD,
        )


def scrape_pihps_daily() -> None:
    """Re-fetch the trailing week of PIHPS prices (corrections included)."""
    from app.pipeline.pihps import scrape_daily

    with record_job_run("scrape_pihps_daily") as run:
        db = SessionLocal()
        try:
            run.rows_affected = scrape_daily(db)
        finally:
            db.close()


def forecast_batch() -> None:
    """Refit Prophet & persist forecasts for every series (after the scrape)."""
    from app.ml.forecasting import run_forecast_batch

    with record_job_run("forecast_batch") as run:
        db = SessionLocal()
        try:
            run.rows_affected = run_forecast_batch(db)
        finally:
            db.close()


def price_alert_scan() -> None:
    """Evaluate user rules + system risk detectors against fresh data (M6)."""
    from app.services.alerts import run_alert_scan

    with record_job_run("price_alert_scan") as run:
        db = SessionLocal()
        try:
            run.rows_affected = run_alert_scan(db)
        finally:
            db.close()


def weather_refresh() -> None:
    """Open-Meteo actuals (last 14d) + 16-day forecast for city regions."""
    from app.pipeline.weather import refresh_weather

    with record_job_run("weather_refresh") as run:
        db = SessionLocal()
        try:
            run.rows_affected = refresh_weather(db)
        finally:
            db.close()


def refresh_supplier_offers() -> None:
    """Weekly: re-anchor curated supplier offers to latest PIHPS market prices."""
    from app.services.matching import refresh_seed_offers

    with record_job_run("refresh_supplier_offers") as run:
        db = SessionLocal()
        try:
            run.rows_affected = refresh_seed_offers(db)
        finally:
            db.close()


def start_scheduler() -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=WIB)
    jobs: list[tuple[Callable[[], None], CronTrigger, str]] = [
        (
            scrape_pihps_daily,
            CronTrigger(hour=6, minute=30, timezone=WIB),
            "scrape_pihps_daily",
        ),
        (weather_refresh, CronTrigger(hour=6, minute=0, timezone=WIB), "weather_refresh"),
        (forecast_batch, CronTrigger(hour=7, minute=15, timezone=WIB), "forecast_batch"),
        (
            refresh_supplier_offers,
            CronTrigger(day_of_week="mon", hour=5, minute=30, timezone=WIB),
            "refresh_supplier_offers",
        ),
        (
            price_alert_scan,
            CronTrigger(hour=7, minute=45, timezone=WIB),
            "price_alert_scan",
        ),
    ]
    for func, trigger, job_id in jobs:
        scheduler.add_job(func, trigger, id=job_id, max_instances=1, coalesce=True)
    scheduler.start()
    logger.info("scheduler started with %d job(s)", len(jobs))
    return scheduler
