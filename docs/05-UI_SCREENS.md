# PasokPintar - UI Screens & Layout Guide

---

## 1. Information Architecture (Sitemap)

```
PasokPintar
│
├── Landing Page (public)
│   ├── Hero Section
│   ├── Problem Statement
│   ├── Feature Highlights (4 hero features)
│   ├── How It Works (3 steps)
│   ├── Impact Numbers
│   ├── Testimonials (sample)
│   └── CTA: Daftar Sekarang
│
├── Auth
│   ├── Login
│   ├── Register (UMKM / Supplier)
│   └── Onboarding Wizard (3 steps)
│
├── Dashboard (authenticated)
│   ├── Overview
│   │   ├── Ringkasan bisnis
│   │   ├── Price alerts aktif
│   │   ├── Demand forecast snapshot
│   │   └── Credit score ringkas
│   │
│   ├── Bahan Baku [HERO]
│   │   ├── Search & Match
│   │   ├── Hasil Rekomendasi
│   │   ├── Detail Supplier
│   │   ├── Perbandingan
│   │   └── Map View
│   │
│   ├── Harga [HERO]
│   │   ├── Overview Komoditas
│   │   ├── Detail Harga + Prediksi
│   │   ├── Price Alerts
│   │   └── Harga Watchlist
│   │
│   ├── Prediksi Permintaan [HERO]
│   │   ├── Forecast Dashboard
│   │   ├── Input Data Penjualan
│   │   ├── Material Calculator
│   │   └── Scenario Planner
│   │
│   ├── Skor Kredit [HERO]
│   │   ├── Score Dashboard
│   │   ├── Score Breakdown
│   │   ├── Tips Peningkatan
│   │   └── Opsi Pembiayaan
│   │
│   ├── Alerts
│   │   ├── Alert Feed
│   │   └── Alert Settings
│   │
│   └── Profil
│       ├── Profil Bisnis
│       ├── Pengaturan
│       └── Bantuan
│
└── Supplier Portal
    ├── Dashboard Supplier
    ├── Kelola Produk & Harga
    └── Pesanan Masuk
```

---

## 2. Key Screen Layouts

### 2.1 Landing Page

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo PasokPintar]              [Fitur] [Tentang] [Masuk] │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                    HERO SECTION                        │  │
│  │                                                       │  │
│  │  "Dari Bahan Baku Sampai Ekspor,                     │  │
│  │   Semua Terpantau & Terprediksi"                     │  │
│  │                                                       │  │
│  │  Platform AI yang membantu UMKM Indonesia             │  │
│  │  mengoptimalkan supply chain dengan data              │  │
│  │  alternatif dan predictive analytics.                 │  │
│  │                                                       │  │
│  │  [Mulai Gratis]  [Lihat Demo]                        │  │
│  │                                                       │  │
│  │  ┌─────────────────────────────────────────┐         │  │
│  │  │  Dashboard Preview (screenshot/mockup)  │         │  │
│  │  └─────────────────────────────────────────┘         │  │
│  └───────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────── MASALAH UMKM ─────────────────────────┐  │
│  │                                                       │  │
│  │  67%                   45%                  62%       │  │
│  │  UMKM kesulitan        Rugi akibat          UMKM     │  │
│  │  bahan baku stabil     salah prediksi       unbankable│  │
│  │                                                       │  │
│  └───────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────── 4 FITUR UTAMA ─────────────────────────┐  │
│  │                                                        │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐    │  │
│  │  │ Package │ │LineChart│ │BarChart3│ │BadgeChk │    │  │
│  │  │         │ │         │ │         │ │         │    │  │
│  │  │ Smart   │ │ Price   │ │ Demand  │ │ Credit  │    │  │
│  │  │ Bahan   │ │ Intel-  │ │ Fore-   │ │ Score   │    │  │
│  │  │ Baku    │ │ ligence │ │ casting │ │ Alter-  │    │  │
│  │  │ Match   │ │         │ │         │ │ natif   │    │  │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘    │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────── CARA KERJA (3 LANGKAH) ────────────────┐  │
│  │                                                        │  │
│  │  1. Daftarkan        2. AI Analisis       3. Ambil    │  │
│  │     Bisnis Anda         Data Anda           Keputusan │  │
│  │     ───────────         ──────────           Cerdas   │  │
│  │  Isi profil bisnis   Platform otomatis   Dapat reko-  │  │
│  │  & kebutuhan Anda    menganalisis data   mendasi yang │  │
│  │                      supply chain Anda   actionable   │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────────── IMPACT NUMBERS ────────────────────────┐  │
│  │    20-30%          40%              15-20%             │  │
│  │    Hemat biaya     UMKM unbankable  Kurangi            │  │
│  │    bahan baku      bisa akses kredit food waste        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌─────────── CTA FINAL ─────────────────────────────────┐  │
│  │  "Siap Optimalkan Supply Chain Anda?"                 │  │
│  │  [Daftar Sekarang - Gratis]                           │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  Footer: Logo | Links | Social | (c) 2026                   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Main Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  ┌────────┐                                                  │
│  │ SIDEBAR│  Dashboard                    [Bell] [Avatar]   │
│  │        │                                                  │
│  │  Home  │  Selamat pagi, Pak Budi!                        │
│  │  Bahan │  UMKM Kerajinan Rotan | Cirebon                │
│  │  Baku  │                                                  │
│  │  Harga │  ┌──────────────┐ ┌──────────────┐              │
│  │  Demand│  │ CREDIT SCORE │ │ ALERT AKTIF  │              │
│  │  Credit│  │              │ │              │              │
│  │  Alert │  │    742       │ │    3         │              │
│  │  ──────│  │   "Good"     │ │  ⚠ 1 High   │              │
│  │  Profil│  │              │ │              │              │
│  │  Help  │  └──────────────┘ └──────────────┘              │
│  │        │                                                  │
│  │        │  ┌──────────────────────────────────────────┐   │
│  │        │  │  HARGA BAHAN BAKU ANDA      [Lihat Semua]│   │
│  │        │  │                                          │   │
│  │        │  │  Rotan Mentah    Rp 12.500/kg    ↑ 3.2%  │   │
│  │        │  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  │        │  │  Cat Pernis      Rp 45.000/L     ↓ 1.1%  │   │
│  │        │  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  │        │  │  Lem Kayu        Rp 28.000/kg    → 0.0%  │   │
│  │        │  │                                          │   │
│  │        │  │  AI Insight: "Harga rotan diprediksi     │   │
│  │        │  │  naik 8% dalam 2 minggu. Pertimbangkan   │   │
│  │        │  │  untuk membeli stok sekarang."           │   │
│  │        │  └──────────────────────────────────────────┘   │
│  │        │                                                  │
│  │        │  ┌─────────────────┐ ┌─────────────────┐        │
│  │        │  │ DEMAND FORECAST │ │ SUPPLY ALERTS   │        │
│  │        │  │                 │ │                 │        │
│  │        │  │ Kursi Rotan     │ │ ⚠ Banjir di     │        │
│  │        │  │ Minggu depan:   │ │   Kalimantan    │        │
│  │        │  │ ~45 unit        │ │   Delay rotan   │        │
│  │        │  │ (conf: 78%)     │ │   2-3 hari      │        │
│  │        │  │                 │ │                 │        │
│  │        │  │ [▓▓▓▓▓▓▓░░░]   │ │ ℹ Harga cat     │        │
│  │        │  │                 │ │   turun 5%      │        │
│  │        │  │ [Lihat Detail]  │ │   bulan depan   │        │
│  │        │  └─────────────────┘ └─────────────────┘        │
│  └────────┘                                                  │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 Price Intelligence Detail

```
┌─────────────────────────────────────────────────────────────┐
│  [← Kembali]  Harga Rotan Mentah                           │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                                                       │  │
│  │   Rp 12.500 /kg        ↑ Rp 400 (+3.2%) hari ini    │  │
│  │                                                       │  │
│  │   ┌── Prediksi 14 Hari ──────────────────────────┐   │  │
│  │   │                                               │   │  │
│  │   │   Rp 13.500                    ╱· · ·         │   │  │
│  │   │                           ╱···╱  (prediksi)   │   │  │
│  │   │   Rp 12.500         ─────╱                    │   │  │
│  │   │                ╱───╱     ░░░░░ confidence      │   │  │
│  │   │   Rp 11.500 ──╱         ░░░░░ band            │   │  │
│  │   │                                               │   │  │
│  │   │   Mar 1    Mar 8    Mar 15   Mar 22   Mar 29  │   │  │
│  │   │                                               │   │  │
│  │   │   [7 Hari] [30 Hari] [90 Hari]  Akurasi: 87% │   │  │
│  │   └───────────────────────────────────────────────┘   │  │
│  │                                                       │  │
│  └───────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── REKOMENDASI AI ─────────────────────────────────┐  │
│  │                                                        │  │
│  │  ⚡ BELI SEKARANG                                      │  │
│  │  Harga diprediksi naik 8% dalam 2 minggu.             │  │
│  │  Hemat hingga Rp 1.000/kg jika beli hari ini.         │  │
│  │                                                        │  │
│  │  [Cari Supplier Rotan]   [Set Price Alert]            │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── FAKTOR PENGGERAK ───────────────────────────────┐  │
│  │                                                        │  │
│  │  🌧 Cuaca       Musim hujan memperlambat panen        │  │
│  │  📰 Kebijakan   Tidak ada perubahan regulasi          │  │
│  │  📈 Demand      Demand global naik (furniture expo)   │  │
│  │  📦 Supply      Stok di Kalimantan menipis            │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── PERBANDINGAN ANTAR WILAYAH ─────────────────────┐  │
│  │                                                        │  │
│  │  Kalimantan Barat   Rp 11.200/kg   ████████░░  Lowest │  │
│  │  Cirebon            Rp 12.500/kg   █████████░         │  │
│  │  Surabaya           Rp 13.800/kg   ██████████  Highest│  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 2.4 Credit Score Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│  [← Kembali]  Skor Kredit UMKM Anda                        │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                                                       │  │
│  │              ┌──────────┐                             │  │
│  │              │   742    │                             │  │
│  │              │          │  GOOD                       │  │
│  │              │  ╭━━━━╮  │  Skor Anda di atas          │  │
│  │              │  ┃    ┃  │  68% UMKM lainnya           │  │
│  │              │  ╰━━━━╯  │                             │  │
│  │              │  (gauge) │  Update terakhir:           │  │
│  │              └──────────┘  15 Mar 2026                │  │
│  │                                                       │  │
│  └───────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── BREAKDOWN SKOR ──── (Radar Chart) ──────────────┐  │
│  │                                                        │  │
│  │  Stabilitas Pendapatan    ████████░░  85/100           │  │
│  │  Pertumbuhan Bisnis       ███████░░░  72/100           │  │
│  │  Reliabilitas Supply      █████████░  90/100           │  │
│  │  Keaktifan Digital        ██████░░░░  65/100           │  │
│  │  Social Proof             ███████░░░  78/100           │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── TIPS PENINGKATAN SKOR ──────────────────────────┐  │
│  │                                                        │  │
│  │  1. 📱 Aktifkan Instagram Bisnis        +20 poin      │  │
│  │     Buat posting rutin 3x/minggu                       │  │
│  │                                                        │  │
│  │  2. 💳 Diversifikasi channel penjualan  +30 poin      │  │
│  │     Daftar di 2 marketplace tambahan                   │  │
│  │                                                        │  │
│  │  3. 📊 Konsistensi transaksi            +50 poin      │  │
│  │     Jaga penjualan stabil 3 bulan                      │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────── OPSI PEMBIAYAAN YANG COCOK ─────────────────────┐  │
│  │                                                        │  │
│  │  ┌───────────┐  ┌───────────┐  ┌───────────┐         │  │
│  │  │ Bank BRI  │  │ Amartha   │  │ KoinWorks │         │  │
│  │  │ KUR Mikro │  │ P2P Lend  │  │ Invoice   │         │  │
│  │  │ s.d 50jt  │  │ s.d 20jt  │  │ Financing │         │  │
│  │  │ 6%/thn    │  │ 15%/thn   │  │ 12%/thn   │         │  │
│  │  │ [Ajukan]  │  │ [Ajukan]  │  │ [Ajukan]  │         │  │
│  │  └───────────┘  └───────────┘  └───────────┘         │  │
│  │                                                        │  │
│  └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Mobile Responsive Strategy

```
Desktop (>1024px):
  - Sidebar navigation (collapsible)
  - Multi-column layouts (2-3 columns)
  - Charts at full width

Tablet (768-1024px):
  - Sidebar collapsed to icon-only
  - 2-column layouts
  - Charts slightly smaller

Mobile (<768px):
  - Bottom tab navigation (5 tabs: Home, Bahan Baku, Harga, Demand, Profil)
  - Single column layouts
  - Cards stack vertically
  - Charts full-width, scrollable horizontally
  - Bottom sheet modals instead of side panels
  - Sticky action buttons at bottom
```

### Bottom Navigation (Mobile)

```
┌─────────────────────────────────────────────┐
│                                             │
│  [🏠 Home] [📦 Bahan] [📈 Harga] [📊 Demand] [👤 Profil] │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 4. Onboarding Flow (3 Steps)

```
Step 1: Profil Bisnis
  ├── Nama usaha
  ├── Kategori (dropdown: Makanan, Kerajinan, Tekstil, dll.)
  ├── Lokasi (auto-detect + manual)
  └── [Lanjut →]

Step 2: Bahan Baku Utama
  ├── Pilih 3-5 bahan baku yang sering dibeli
  ├── Estimasi pembelian bulanan
  └── [Lanjut →]

Step 3: Tujuan Anda
  ├── Checkbox: apa yang ingin dicapai
  │   ☑ Hemat biaya bahan baku
  │   ☑ Prediksi permintaan
  │   ☐ Akses pembiayaan
  │   ☐ Persiapan ekspor
  └── [Mulai Sekarang! →]
```

---

## 5. Empty States & Loading

### Empty State Design
- Ilustrasi flat sederhana (warna brand)
- Teks pendek yang menjelaskan apa yang akan muncul
- CTA yang jelas untuk memulai

```
Contoh - Belum ada data penjualan:

  ┌─────────────────────────────────────┐
  │                                     │
  │        [📊 ilustrasi chart]         │
  │                                     │
  │   Belum ada data penjualan          │
  │   Input data penjualan Anda untuk   │
  │   mendapatkan prediksi permintaan   │
  │                                     │
  │   [+ Tambah Data Penjualan]         │
  │                                     │
  └─────────────────────────────────────┘
```

### Loading States
- Skeleton shimmer untuk cards dan charts
- Spinner hanya untuk action buttons
- Progressive loading: tampilkan data yang sudah ready, loading sisanya
