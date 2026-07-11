# PasokPintar

**AI-Powered Supply Chain Intelligence untuk UMKM Indonesia** — *"Dari Bahan Baku Sampai Ekspor, Semua Terpantau & Terprediksi"*

Dibangun untuk **PIDI – DIGDAYA X Hackathon 2026** (Bank Indonesia × OJK) oleh Tim PasokPintar (S0197), Universitas Indonesia.

## Status jujur per modul

| Modul | Status | Keterangan |
|---|---|---|
| Auth, dashboard shell | 🟢 Fungsional (M0) | JWT auth teruji end-to-end; deploy staging menyusul |
| Data pipeline (PIHPS BI) | 🟢 Fungsional (M1) | Scraper JSON endpoint resmi BI (21 komoditas × 10 kota), upsert idempoten, outlier flagging, seeder, admin CSV fallback — lihat `api/app/pipeline/PIHPS_NOTES.md` |
| **PasokRadar** — prediksi harga | 🟡 In development (M2) | Target: **fungsional, data riil** |
| PasokMitra — supplier matching | ⚪ Planned (M3) | Fungsional atas ±46 supplier kurasi (`is_seed=true`) |
| PasokTarget — demand forecast | ⚪ Planned (M4) | Mekanisme fungsional + mode "contoh data" |
| PasokModal — skor kredit | ⚪ Planned (M5) | **Simulasi** self-assessment (`is_simulated=true`) |

> Prinsip: status di README, di UI, dan di proposal tidak boleh saling bertentangan.

## Architecture

```
web/  Next.js (App Router, TS, Tailwind)  → Vercel
api/  FastAPI (Python 3.12) + APScheduler → Railway
      SQLAlchemy + Alembic → PostgreSQL (Supabase)
```

Rencana implementasi rinci (milestone M0–M6) disimpan sebagai dokumen internal tim.

## Quickstart

Dari folder `pasok-pintar/`:

```bash
# API — http://localhost:8000/docs
cd api && uv sync && uv run uvicorn app.main:app --reload

# Web — http://localhost:3000
cd web && npm install && npm run dev
```

Copy `.env.example` → `api/.env` dan isi variabelnya. Tanpa `DATABASE_URL` Postgres, API memakai SQLite lokal (`api/dev.db`) — cukup untuk development awal.

```bash
cd api
uv run pytest          # tests
uv run ruff check .    # lint
uv run alembic upgrade head   # migrasi (butuh DATABASE_URL Postgres)
```
