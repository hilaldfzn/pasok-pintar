# PasokPintar - Implementation Plan & Roadmap

---

## 1. Project Timeline (Hackathon Sprint)

### Asumsi: 2-3 minggu development sebelum demo day

```
MINGGU 1: Foundation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Hari 1-2: Setup & Scaffolding
  ├── Inisiasi monorepo (Next.js + FastAPI)
  ├── Setup database (Supabase PostgreSQL)
  ├── Setup auth (NextAuth.js)
  ├── Implement design system (Tailwind config + shadcn/ui)
  ├── Setup CI/CD (GitHub Actions + Vercel)
  └── Seed database (komoditas, supplier dummy)

Hari 3-4: Landing Page & Auth
  ├── Landing page responsive
  ├── Login/Register flow
  ├── Onboarding wizard (3 steps)
  └── Dashboard layout (sidebar + responsive)

Hari 5-7: Data Pipeline
  ├── Scraper harga komoditas (PIHPS, pasar online)
  ├── Weather API integration
  ├── News API integration
  ├── Data normalization pipeline
  └── Scheduled data refresh (cron)

MINGGU 2: Core Features
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Hari 8-9: Price Intelligence [HERO]
  ├── Price dashboard UI (charts, cards)
  ├── Historical price chart (Recharts)
  ├── Price forecast model (Prophet)
  ├── AI insight generation (LLM)
  └── Price alert system

Hari 10-11: Bahan Baku Matching [HERO]
  ├── Search & filter UI
  ├── Supplier matching algorithm
  ├── Supplier cards + comparison view
  ├── Map view (Google Maps API)
  └── Recommendation engine

Hari 12-14: Demand Forecasting [HERO]
  ├── Sales data input form
  ├── Forecast chart UI
  ├── Demand prediction model (Prophet + XGBoost)
  ├── Material calculator
  └── Event calendar integration

MINGGU 3: Polish & Present
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Hari 15-16: Credit Score [HERO]
  ├── Credit score UI (gauge, radar chart)
  ├── Scoring model (XGBoost, simplified)
  ├── Improvement tips
  └── Financing matching (mock data)

Hari 17-18: Supporting Features
  ├── Supply risk alerts UI
  ├── Export readiness assessment (simplified)
  ├── Dashboard overview page
  └── Notification system

Hari 19-20: Polish & Bug Fix
  ├── Responsive testing (mobile, tablet, desktop)
  ├── Performance optimization
  ├── Error handling & edge cases
  ├── Loading states & empty states
  └── Final data seeding

Hari 21: Demo Prep
  ├── Demo script preparation
  ├── Presentation slides
  ├── Backup plan (offline demo)
  └── Final deployment check
```

---

## 2. Team Role Assignment (4 Orang)

```
MEMBER 1: Frontend Lead
  ├── Next.js setup & architecture
  ├── Landing page
  ├── Dashboard layout & navigation
  ├── All chart components (Recharts)
  ├── Responsive design
  └── Design system implementation

MEMBER 2: Backend Lead
  ├── API design & implementation
  ├── Database schema & Prisma setup
  ├── Auth flow (NextAuth.js)
  ├── Supplier matching algorithm
  ├── Alert system
  └── Deployment & DevOps

MEMBER 3: AI/ML Engineer
  ├── Price forecasting model (Prophet)
  ├── Demand prediction model
  ├── Credit scoring model (XGBoost)
  ├── News sentiment analysis
  ├── FastAPI ML service
  └── LLM integration (insight generation)

MEMBER 4: Data & Product
  ├── Data pipeline (scraping, cleaning)
  ├── Data seeding (supplier, komoditas)
  ├── UI/UX wireframe & review
  ├── Proposal writing
  ├── Presentation preparation
  └── User testing & QA
```

---

## 3. Data Preparation Plan

### Data yang Harus Disiapkan Sebelum Development

```
1. Daftar Komoditas (seed data)
   ├── 50-100 bahan baku populer UMKM
   ├── Kategori, unit, HS code
   └── Source: BPS klasifikasi komoditas

2. Harga Historis (training data)
   ├── Minimal 6-12 bulan data harga harian
   ├── 10-20 komoditas utama
   ├── Per wilayah (minimal 5 provinsi)
   └── Source: PIHPS Bank Indonesia, Kemendag

3. Supplier Database (seed data)
   ├── 50-100 supplier fiktif tapi realistis
   ├── Tersebar di berbagai provinsi
   ├── Dengan rating, harga, stok
   └── Generated atau manual entry

4. Sample UMKM Profiles (demo data)
   ├── 5-10 profil UMKM sample
   ├── Dengan histori penjualan 3-6 bulan
   ├── Berbagai sektor & lokasi
   └── Untuk demo credit scoring & forecasting

5. Knowledge Base (RAG data)
   ├── Regulasi ekspor Kemendag
   ├── Panduan sertifikasi produk
   ├── Prosedur pengajuan KUR
   └── FAQ supply chain umum
```

---

## 4. Proposal Structure (Sesuai Template)

```
Halaman 0: Cover + Problem Statements

Halaman 1: TEAM IDENTITY
  ├── Nama Tim
  ├── Anggota & Peran
  ├── Ringkasan Tim (600 karakter)
  └── Executive Summary (600 karakter)

Halaman 3: PROBLEM STATEMENT
  ├── Problem Statement yang Dipilih:
  │   "Peningkatan Produktivitas, Ketahanan Pangan,
  │    dan Penciptaan Lapangan Kerja"
  ├── Sub-Problem Statement:
  │   "Inklusi Ekonomi (UMKM) - Pemanfaatan Data Alternatif,
  │    B2B Matchmaking Bahan Baku, Scoring Kesiapan Ekspor"
  └── Tujuan Utama (800 karakter)

Halaman 4-5: PROBLEM DEFINITION
  ├── Masalah Utama (1000 karakter)
  ├── Siapa yang Terdampak (700 karakter)
  └── Bukti Masalah (800 karakter) -- data & statistik

Halaman 6-7: PROPOSED SOLUTION
  ├── Solusi Inti (900 karakter)
  ├── Gambar/Ilustrasi/Skema
  └── Bagaimana Solusi Bekerja: input → proses → output (900 karakter)

+ Lampiran opsional: screenshot prototype, link demo, diagram arsitektur
```

---

## 5. Demo Script (5-7 Menit)

```
INTRO (1 menit)
  "65.5 juta UMKM di Indonesia, tapi 67% kesulitan mendapat bahan baku
   dengan harga stabil. 45% merugi karena salah prediksi permintaan.
   62% tidak bisa akses pembiayaan. Kami membangun PasokPintar..."

DEMO LIVE (4-5 menit)
  1. Dashboard Overview (30 detik)
     - Tampilkan dashboard, jelaskan ringkasan

  2. Price Intelligence (1 menit) -- SHOW STOPPER
     - Pilih komoditas "Rotan Mentah"
     - Tunjukkan chart harga historis + prediksi
     - Highlight: "AI memprediksi harga naik 8%"
     - Tunjukkan rekomendasi "Beli Sekarang"
     - Set price alert

  3. Bahan Baku Matching (1 menit)
     - Input: "Rotan mentah, 500 kg, Cirebon"
     - Tampilkan hasil ranking supplier
     - Tunjukkan map view
     - Bandingkan 2 supplier

  4. Demand Forecasting (1 menit)
     - Tunjukkan chart prediksi permintaan
     - Highlight pengaruh Ramadhan
     - Tunjukkan material calculator
     - "Produksi 2.000 unit, butuh 100 kg tepung"

  5. Credit Score (30 detik)
     - Tunjukkan gauge score 742
     - Radar chart breakdown
     - Tips peningkatan skor
     - Opsi pembiayaan yang match

CLOSING (1 menit)
  - Recap impact numbers
  - Diferensiasi dari solusi existing
  - Scalability vision
  - "PasokPintar: Dari Bahan Baku Sampai Ekspor,
     Semua Terpantau & Terprediksi"
```

---

## 6. Risk Mitigation for Hackathon

```
Risiko: ML model tidak akurat
Mitigasi: Prepare seeded prediction data, fallback ke simple moving average

Risiko: API external down saat demo
Mitigasi: Cache semua data 24 jam sebelumnya, mock API fallback

Risiko: Deployment gagal
Mitigasi: Siapkan local demo (Docker), screen recording sebagai backup

Risiko: Internet mati saat demo
Mitigasi: Offline-capable PWA, pre-recorded video demo

Risiko: Scope terlalu besar
Mitigasi: P0 features harus selesai hari ke-14, sisanya nice to have
```
