"""Historical backfill + snapshot export.

    uv run python -m app.pipeline.backfill --start 2020-01-01
    uv run python -m app.pipeline.backfill --start 2026-05-01 --end 2026-07-11

Run locally (hours for the full range — see PIHPS_NOTES.md volume estimate).
Always exports a snapshot CSV afterwards: our disaster-recovery copy of the
crown-jewel data (docs/plan/02-DATA_PIPELINE.md §3.3).
"""

import argparse
import gzip
import logging
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Commodity, PriceDaily, Region
from app.pipeline.pihps import scrape_range

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("backfill")

CHUNK_DAYS = 180


def export_snapshot(db, out_path: Path) -> int:
    """Dump price_daily to CSV.gz (canonical columns, admin-import compatible)."""
    commodity_slug = {c.id: c.pihps_slug for c in db.scalars(select(Commodity))}
    region_slug = {r.id: r.pihps_slug for r in db.scalars(select(Region))}
    n = 0
    with gzip.open(out_path, "wt") as f:
        f.write("commodity_slug,region_slug,date,price\n")
        for row in db.scalars(select(PriceDaily).order_by(PriceDaily.date)):
            f.write(
                f"{commodity_slug.get(row.commodity_id)},"
                f'"{region_slug.get(row.region_id)}",{row.date},{float(row.price):.0f}\n'
            )
            n += 1
    logger.info("snapshot: %d rows -> %s", n, out_path)
    return n


def main() -> None:
    parser = argparse.ArgumentParser(description="PIHPS historical backfill")
    parser.add_argument("--start", type=date.fromisoformat, default=date(2020, 1, 1))
    parser.add_argument("--end", type=date.fromisoformat, default=date.today())
    parser.add_argument("--delay", type=float, default=1.5, help="seconds between requests")
    parser.add_argument(
        "--snapshot-dir", type=Path, default=Path("data"), help="snapshot output directory"
    )
    args = parser.parse_args()

    from app.pipeline.jobs import record_job_run

    db = SessionLocal()
    try:
        with record_job_run("backfill_pihps") as run:
            total = 0
            chunk_start = args.start
            while chunk_start <= args.end:
                chunk_end = min(chunk_start + timedelta(days=CHUNK_DAYS - 1), args.end)
                logger.info("chunk %s .. %s", chunk_start, chunk_end)
                total += scrape_range(db, chunk_start, chunk_end, delay_s=args.delay)
                chunk_start = chunk_end + timedelta(days=1)
            run.rows_affected = total
        logger.info("backfill done: %d rows upserted", total)

        args.snapshot_dir.mkdir(parents=True, exist_ok=True)
        out = args.snapshot_dir / f"backfill_pihps_{date.today():%Y%m%d}.csv.gz"
        export_snapshot(db, out)
    finally:
        db.close()


if __name__ == "__main__":
    main()
