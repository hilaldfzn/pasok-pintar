# PasokPintar dev workflow — run from pasok-pintar/
.PHONY: dev-api dev-web migrate seed backfill test lint

dev-api:
	cd api && uv run uvicorn app.main:app --reload

dev-web:
	cd web && npm run dev

migrate:
	cd api && uv run alembic upgrade head

seed: migrate
	cd api && uv run python -m app.pipeline.seed

# Full historical backfill (~1h, run locally) + snapshot CSV to api/data/
backfill:
	cd api && uv run python -m app.pipeline.backfill --start 2020-01-01

test:
	cd api && uv run pytest -q

lint:
	cd api && uv run ruff check .
	cd web && npm run lint
