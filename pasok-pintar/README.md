# PasokPintar

**AI-Powered Supply Chain Intelligence untuk UMKM Indonesia** — *"Dari Bahan Baku Sampai Ekspor, Semua Terpantau & Terprediksi"*

Dibangun untuk **PIDI – DIGDAYA X Hackathon 2026** (Bank Indonesia × OJK) oleh Tim PasokPintar (S0197), Universitas Indonesia.

## Status jujur per modul

| Modul | Status | Keterangan |
|---|---|---|
| Auth, dashboard shell | 🟢 Fungsional (M0) | JWT auth teruji end-to-end; deploy staging menyusul |
| Data pipeline (PIHPS BI) | 🟢 Fungsional (M1+) | Scraper JSON endpoint resmi BI dengan **cakupan nasional: 34 provinsi + semua kota/kabupaten** (region auto-registration), 217rb+ baris riil 2022–2026, upsert idempoten, outlier flagging, admin CSV fallback — `api/app/pipeline/PIHPS_NOTES.md` |
| Data cuaca (Open-Meteo) | 🟢 Fungsional (ingesti) | 14,7rb baris cuaca riil per kota (2022–2026) + job harian. **Regressor Prophet OFF**: A/B backtest jujur menunjukkan tidak ada perbaikan MAPE (`api/app/ml/artifacts/weather_ab.json`) |
| **PasokRadar** — prediksi harga | 🟢 **Fungsional, data riil (M2)** | Prophet per seri (209 seri), prediksi 7–30 hari + confidence interval, rekomendasi transparan, alert rules. **Backtest riil** (`api/app/ml/artifacts/metrics.json`): MAPE 7-hari median **1,6%**, 30-hari median **2,4%**; 14 seri volatil (cabai) diberi label *low-confidence* dan rekomendasinya ditahan |
| Notifikasi (alert harga) | 🟢 Fungsional (M2) | Aturan above/below/forecast-spike, scan harian 07:45 WIB, dedupe per hari |
| PasokMitra — supplier matching | 🟢 **Fungsional (M3)** | Skor transparan (jarak 30% · harga 25% · rating 20% · stok 15% · reliabilitas 10%) atas ±46 supplier kurasi (`is_seed=true`); **penawaran ditambatkan mingguan ke harga pasar PIHPS riil**; pembanding harga pasar + breakdown skor di UI |
| PasokTarget — demand forecast | 🟢 **Fungsional (M4)** | Unggah CSV dengan validasi per baris (pesan Bahasa Indonesia), prediksi mingguan Prophet dengan *ladder* kejujuran (≥52mg penuh · 26–51 parsial · 12–25 terbatas · <12 rata-rata berlabel "BUKAN prediksi AI"), kalkulator bahan baku dengan **harga & tren PIHPS riil**, mode "contoh data" berlabel |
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
