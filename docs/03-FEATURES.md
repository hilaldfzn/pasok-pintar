# PasokPintar - Features Specification

---

## Feature Overview & Priority Matrix

```
Prioritas fitur untuk hackathon prototype:

P0 (MUST HAVE - Demo Day)     -> Fitur yang harus jalan di demo
P1 (SHOULD HAVE - Proposal)   -> Fitur yang didesain tapi belum full implemented
P2 (NICE TO HAVE - Roadmap)   -> Fitur masa depan untuk narasi scalability
```

| # | Fitur | Prioritas | Highlight? | Deskripsi Singkat |
|---|-------|-----------|------------|-------------------|
| 1 | Smart Bahan Baku Matching | P0 | HERO FEATURE | AI matching supplier-UMKM |
| 2 | Dynamic Price Intelligence | P0 | HERO FEATURE | Prediksi & monitoring harga real-time |
| 3 | Demand Forecasting Dashboard | P0 | HERO FEATURE | Prediksi permintaan produk |
| 4 | Supply Risk Alert System | P1 | Supporting | Early warning gangguan supply chain |
| 5 | UMKM Credit Score (Data Alternatif) | P1 | HERO FEATURE | Alternative credit scoring |
| 6 | Export Readiness Assessment | P1 | Supporting | Skor kesiapan ekspor |
| 7 | AI Supply Advisor (Chatbot) | P2 | Supporting | Asisten AI untuk konsultasi supply chain |
| 8 | Supplier Network & Review | P2 | Supporting | Jaringan & rating supplier |

---

## HERO FEATURE 1: Smart Bahan Baku Matching

### Deskripsi
AI engine yang mencocokkan kebutuhan bahan baku UMKM dengan supplier terbaik berdasarkan **lokasi, harga, kualitas, ketersediaan, dan histori transaksi**. Bukan sekadar marketplace, tapi **intelligent recommendation system** yang belajar dari pola pembelian.

### User Story
> Sebagai pelaku UMKM kerajinan rotan di Cirebon, saya ingin menemukan supplier rotan dengan harga terbaik dalam radius yang terjangkau, sehingga saya bisa menekan biaya produksi tanpa mengorbankan kualitas.

### Alur Penggunaan

```
1. UMKM Input Kebutuhan
   ├── Jenis bahan baku (dropdown + search, contoh: "Rotan mentah")
   ├── Jumlah & satuan (contoh: "500 kg")
   ├── Lokasi UMKM (auto-detect GPS atau input manual)
   ├── Budget maksimal (opsional)
   └── Waktu dibutuhkan (contoh: "2 minggu ke depan")

2. AI Processing
   ├── Query ke database supplier terverifikasi
   ├── Scoring multi-faktor:
   │   ├── Jarak & biaya logistik (30%)
   │   ├── Harga per unit (25%)
   │   ├── Rating & review (20%)
   │   ├── Ketersediaan stok (15%)
   │   └── Histori reliabilitas (10%)
   ├── Prediksi harga 7-14 hari ke depan
   └── Cek apakah ada alert supply disruption

3. Output: Rekomendasi Supplier
   ├── Top 5 supplier ranked by AI score
   ├── Untuk setiap supplier:
   │   ├── Nama, lokasi, jarak
   │   ├── Harga per unit + estimasi total
   │   ├── Estimasi biaya kirim
   │   ├── Rating (1-5 bintang)
   │   ├── Waktu pengiriman estimasi
   │   ├── Label: "Harga Terbaik" / "Terdekat" / "Most Reliable"
   │   └── Trend harga (naik/turun/stabil)
   ├── Perbandingan visual (tabel + chart)
   └── Tombol: "Hubungi Supplier" / "Bandingkan" / "Simpan"
```

### UI Components
- **Search bar** dengan autocomplete bahan baku (top of page)
- **Filter chips**: Jarak, Harga, Rating, Ketersediaan
- **Supplier cards**: Compact cards dengan info kunci + AI score badge
- **Comparison view**: Side-by-side 2-3 supplier
- **Map view**: Peta lokasi supplier dengan radius dari UMKM
- **Price trend mini-chart**: Sparkline di setiap supplier card

### Data Sources
- Database supplier (seeded + user-contributed)
- Harga pasar dari web scraping pasar komoditas
- Google Maps API untuk jarak & estimasi ongkir
- Rating dari user reviews

---

## HERO FEATURE 2: Dynamic Price Intelligence

### Deskripsi
Dashboard monitoring harga bahan baku **real-time** dengan **prediksi harga 7-30 hari ke depan** menggunakan time series forecasting. Memberikan UMKM kemampuan untuk **membeli di waktu yang tepat** dan menghindari lonjakan harga.

### User Story
> Sebagai pemilik UMKM makanan olahan di Surabaya, saya ingin mengetahui tren harga minyak goreng dan gula dalam 2 minggu ke depan, sehingga saya bisa membeli stok di waktu yang tepat dan menghemat biaya produksi.

### Alur Penggunaan

```
1. UMKM Pilih Komoditas
   ├── Search atau browse kategori bahan baku
   ├── Pilih komoditas spesifik (contoh: "Minyak Goreng Curah")
   └── Pilih wilayah (contoh: "Jawa Timur")

2. Dashboard Harga Real-time
   ├── Harga saat ini (besar, prominent)
   ├── Perubahan hari ini (hijau/merah + persentase)
   ├── Chart harga historis (7/30/90 hari)
   ├── Prediksi harga 7-30 hari ke depan
   │   ├── Garis prediksi (dashed line)
   │   ├── Confidence interval (shaded area)
   │   └── Confidence level badge (contoh: "Akurasi: 87%")
   ├── Faktor penggerak harga
   │   ├── "Musim panen berakhir - supply berkurang"
   │   ├── "Kebijakan DMO CPO diperpanjang"
   │   └── "Cuaca buruk di sentra produksi Kalimantan"
   └── Rekomendasi aksi
       ├── "BELI SEKARANG - Harga diprediksi naik 8% dalam 2 minggu"
       └── "TUNDA PEMBELIAN - Harga diprediksi turun 5% minggu depan"

3. Price Alert Setup
   ├── Set target harga (contoh: "Alert jika < Rp 15.000/kg")
   ├── Channel notifikasi (push notification / WhatsApp)
   └── Frekuensi (real-time / harian / mingguan)
```

### AI/ML Model

```
Model: Hybrid Time Series Forecasting
├── Prophet (Facebook) untuk trend & seasonality
├── LSTM untuk pattern recognition
├── External regressors:
│   ├── Cuaca (OpenWeather API)
│   ├── Harga komoditas global (commodity price feeds)
│   ├── Kebijakan pemerintah (news sentiment)
│   ├── Musim panen/tanam (kalender agrikultur)
│   └── Event nasional (Ramadhan, Natal, dll.)
└── Ensemble method untuk final prediction
```

### UI Components
- **Price hero card**: Harga saat ini + delta besar di top
- **Interactive line chart**: Zoomable, hover tooltip, toggle historis/prediksi
- **Confidence band**: Shaded area untuk uncertainty range
- **AI Insight cards**: Cards dengan icon + teks penjelasan faktor harga
- **Action recommendation banner**: Sticky banner di bottom "Beli Sekarang" / "Tunggu"
- **Alert setup modal**: Form simpel untuk set price alert
- **Commodity grid**: Grid card untuk switch antar komoditas

### Data Sources
- Panel Harga Bahan Pokok Nasional (PIHPS BI)
- Sistem Pemantauan Pasar Kebutuhan Pokok (SP2KP Kemendag)
- Data harga pasar induk (web scraping)
- Commodity futures (global exchanges)
- OpenWeather API (cuaca)
- News API / GDELT (news sentiment)

---

## HERO FEATURE 3: Demand Forecasting Dashboard

### Deskripsi
Prediksi permintaan produk UMKM berdasarkan **data historis penjualan, tren musiman, event calendar, dan external signals**. Membantu UMKM menentukan **berapa banyak yang harus diproduksi** untuk menghindari overstock maupun lost sales.

### User Story
> Sebagai pemilik UMKM kue kering di Bandung, saya ingin tahu berapa banyak kue nastar yang harus saya produksi menjelang Lebaran, sehingga saya tidak kehabisan stok atau membuang sisa produksi.

### Alur Penggunaan

```
1. Setup Profil Produk
   ├── Input produk yang dijual (nama, kategori, harga jual)
   ├── Input data penjualan historis
   │   ├── Manual entry (form sederhana)
   │   ├── Upload CSV/Excel
   │   └── (Fase 2) Integrasi marketplace (Tokopedia, Shopee)
   └── Set lokasi dan area penjualan

2. AI Demand Prediction
   ├── Analisis pola penjualan historis
   ├── Identifikasi seasonality (musiman)
   ├── Korelasi dengan external factors
   │   ├── Kalender event (Ramadhan, Natal, 17 Agustus, dll.)
   │   ├── Tren pencarian (Google Trends)
   │   ├── Cuaca (musim hujan/kemarau)
   │   └── Hari libur nasional & cuti bersama
   └── Generate forecast 7/14/30 hari ke depan

3. Output: Demand Dashboard
   ├── Predicted demand per produk (unit + revenue)
   ├── Confidence level per prediksi
   ├── Production recommendation
   │   ├── "Produksi 2.000 unit nastar (confidence: 82%)"
   │   ├── "Tingkatkan 45% dari bulan lalu"
   │   └── "Peak demand: 3 hari sebelum Lebaran"
   ├── Bahan baku yang dibutuhkan (auto-calculate)
   │   ├── "Tepung terigu: 100 kg"
   │   ├── "Mentega: 50 kg"
   │   └── Link ke fitur Bahan Baku Matching
   └── What-if scenario
       ├── "Jika harga naik 10%, demand turun menjadi ~1.700 unit"
       └── "Jika promosi 20%, demand naik menjadi ~2.500 unit"
```

### UI Components
- **Forecast chart**: Area chart dengan prediksi + confidence band
- **Production recommendation card**: Angka besar + rekomendasi teks
- **Event timeline**: Horizontal timeline showing upcoming events yang mempengaruhi demand
- **Material calculator**: Auto-kalkulasi kebutuhan bahan baku dari demand forecast
- **Scenario slider**: Slider untuk what-if analysis (harga, promosi, dll.)
- **Accuracy tracker**: Historical accuracy dari prediksi sebelumnya

---

## HERO FEATURE 4: UMKM Credit Score (Data Alternatif)

### Deskripsi
Sistem credit scoring yang memanfaatkan **data alternatif** untuk menilai kelayakan kredit UMKM yang tidak memiliki collateral tradisional atau rekam jejak perbankan. Score ini bisa digunakan UMKM untuk mengajukan pembiayaan ke lembaga keuangan partner.

### User Story
> Sebagai pemilik UMKM batik yang tidak punya aset untuk dijaminkan ke bank, saya ingin mendapatkan penilaian kredit berdasarkan track record bisnis digital saya, sehingga saya bisa mengakses pinjaman modal untuk scaling produksi.

### Alur Penggunaan

```
1. UMKM Onboarding & Data Connection
   ├── Profil bisnis dasar
   │   ├── Nama usaha, jenis, lokasi
   │   ├── Lama beroperasi
   │   └── Jumlah karyawan
   ├── Koneksi data digital (consent-based)
   │   ├── Marketplace (Tokopedia, Shopee, Bukalapak)
   │   ├── Payment gateway (GoPay, OVO, DANA)
   │   ├── E-banking / mutasi rekening (read-only)
   │   └── Media sosial bisnis (Instagram, Facebook)
   └── Data supply chain dari PasokPintar
       ├── Histori pembelian bahan baku
       ├── Konsistensi pasokan
       └── Reliability score dari supplier

2. AI Credit Scoring Engine
   ├── Data Processing & Feature Engineering
   │   ├── Transaction velocity (frekuensi transaksi)
   │   ├── Revenue consistency (stabilitas pendapatan)
   │   ├── Growth trajectory (tren pertumbuhan)
   │   ├── Customer diversity (konsentrasi pelanggan)
   │   ├── Supply chain reliability (keandalan rantai pasok)
   │   ├── Digital presence score (keaktifan digital)
   │   └── Social proof (review, rating, followers)
   ├── ML Model (Gradient Boosting / XGBoost)
   │   ├── Trained on historical default/non-default data
   │   ├── Feature importance transparency
   │   └── Bias detection & fairness metrics
   └── Score Calculation (0-1000)

3. Output: Credit Score Dashboard
   ├── Overall Score (0-1000) dengan gauge visual
   │   ├── 800-1000: "Excellent" (hijau)
   │   ├── 600-799: "Good" (biru)
   │   ├── 400-599: "Fair" (kuning)
   │   └── 0-399: "Needs Improvement" (oranye)
   ├── Score Breakdown (radar chart)
   │   ├── Stabilitas Pendapatan: 85/100
   │   ├── Pertumbuhan: 72/100
   │   ├── Reliabilitas Supply Chain: 90/100
   │   ├── Keaktifan Digital: 65/100
   │   └── Social Proof: 78/100
   ├── Improvement Tips
   │   ├── "Tingkatkan konsistensi penjualan (+50 poin potensial)"
   │   ├── "Diversifikasi channel penjualan (+30 poin potensial)"
   │   └── "Aktifkan media sosial bisnis (+20 poin potensial)"
   └── Financing Matching
       ├── Daftar produk pembiayaan yang sesuai
       ├── Estimasi plafon & bunga
       └── Tombol "Ajukan Pembiayaan"
```

### UI Components
- **Credit score gauge**: Animated radial gauge (0-1000) dengan segmen warna solid (emerald/teal/amber/red)
- **Radar chart**: Breakdown skor per dimensi
- **Improvement roadmap**: Step-by-step cards untuk meningkatkan skor
- **Financing card list**: Cards produk pembiayaan yang match
- **Data connection status**: Checklist data sources yang sudah terkoneksi
- **Score history chart**: Line chart tracking perubahan skor dari waktu ke waktu

---

## SUPPORTING FEATURES

### Feature 5: Supply Risk Alert System (P1)

```
Deskripsi:
  Early warning system yang mendeteksi potensi gangguan supply chain
  dan memberikan alert + rekomendasi mitigasi sebelum dampaknya terasa.

Alert Types:
  - Cuaca Ekstrem: "Banjir di Semarang, potensi delay pengiriman bahan baku"
  - Harga Anomali: "Harga bawang merah naik 25% dalam 3 hari terakhir"
  - Supply Shortage: "Stok rotan di Kalimantan menipis, segera order"
  - Policy Change: "Kebijakan baru ekspor CPO, potensi kenaikan harga minyak goreng"
  - Seasonal Warning: "Musim panen kopi berakhir dalam 2 minggu"

Data Sources:
  - BMKG (cuaca & bencana)
  - News API (berita kebijakan)
  - Price anomaly detection (dari fitur Price Intelligence)
  - Supplier self-report

UI:
  - Push notification dengan severity level (High/Medium/Low)
  - Alert feed di dashboard (chronological)
  - Map overlay showing affected areas
```

### Feature 6: Export Readiness Assessment (P1)

```
Deskripsi:
  Assessment tool yang menilai kesiapan UMKM untuk mulai ekspor
  berdasarkan profil bisnis, kualitas produk, dan compliance.

Assessment Dimensions:
  - Kualitas Produk (sertifikasi, standar)
  - Kapasitas Produksi (volume, konsistensi)
  - Legal & Compliance (NIB, NPWP, sertifikat halal, dll.)
  - Pengetahuan Ekspor (prosedur, dokumentasi)
  - Kesiapan Finansial (modal kerja, L/C understanding)

Output:
  - Readiness Score (0-100%)
  - Gap analysis (apa yang kurang)
  - To-do list personalized (langkah-langkah menuju siap ekspor)
  - Estimasi waktu untuk siap ekspor
  - Link ke sumber daya (pelatihan, sertifikasi)

Diferensiasi dari UMKM SIAP:
  - Terintegrasi dengan supply chain data (bukan standalone quiz)
  - Credit score dipertimbangkan dalam readiness
  - Actionable steps lebih granular
```

### Feature 7: AI Supply Advisor / Chatbot (P2)

```
Deskripsi:
  AI chatbot berbasis RAG yang menjawab pertanyaan UMKM seputar
  supply chain, bahan baku, regulasi, dan ekspor.

Capabilities:
  - Jawab pertanyaan umum supply chain
  - Rekomendasi supplier berdasarkan percakapan
  - Jelaskan data dashboard dalam bahasa sederhana
  - Panduan step-by-step untuk proses ekspor
  - Bahasa: Indonesia (utama), Jawa, Sunda (fase 2)

Tech:
  - LLM (Claude/GPT) + RAG
  - Knowledge base: regulasi Kemendag, prosedur ekspor, data komoditas
  - Context-aware (tahu profil UMKM user)
```

### Feature 8: Supplier Network & Review (P2)

```
Deskripsi:
  Platform review dan rating supplier oleh sesama UMKM,
  membentuk trust network untuk supply chain.

Features:
  - Profil supplier terverifikasi
  - Review & rating oleh pembeli
  - Badge: "Verified", "Top Rated", "Fast Delivery"
  - Chat/messaging antar UMKM dan supplier
  - Transaction history (untuk credit scoring data)
```

---

## Feature Integration Map

```
Bagaimana fitur-fitur saling terhubung:

                    ┌─────────────────────┐
                    │   UMKM Onboarding   │
                    │   (Profil Bisnis)    │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              v                v                v
   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
   │ Bahan Baku   │  │   Demand     │  │  Credit      │
   │ Matching     │──│ Forecasting  │──│  Score       │
   │ [HERO P0]    │  │ [HERO P0]    │  │ [HERO P1]    │
   └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
          │                 │                  │
          │    ┌────────────┘                  │
          │    │                               │
          v    v                               v
   ┌──────────────┐                    ┌──────────────┐
   │    Price     │                    │   Export     │
   │ Intelligence │                    │  Readiness   │
   │ [HERO P0]    │                    │ [P1]         │
   └──────┬───────┘                    └──────────────┘
          │
          v
   ┌──────────────┐
   │  Supply Risk │
   │   Alerts     │
   │ [P1]         │
   └──────────────┘

Data flow:
- Demand Forecast -> menghitung kebutuhan bahan baku -> trigger Bahan Baku Matching
- Price Intelligence -> feed ke Demand Forecast (price elasticity)
- Supply Risk Alert -> update Price Intelligence & Bahan Baku Matching
- Semua transaction data -> feed ke Credit Score
- Credit Score + Supply Chain data -> feed ke Export Readiness
```

---

## Prototype Scope (Hackathon Demo)

### Yang Harus Berfungsi Penuh (Demo-able)
1. **Landing page** dengan value proposition
2. **Bahan Baku Matching** - input kebutuhan, lihat hasil rekomendasi
3. **Price Intelligence Dashboard** - chart harga + prediksi untuk 3-5 komoditas
4. **Demand Forecast** - input data penjualan sederhana, lihat prediksi
5. **Credit Score** - lihat contoh skor + breakdown (bisa mock data)

### Yang Cukup Mockup/Static
- Supply Risk Alerts (tampilkan contoh alert)
- Export Readiness (tampilkan contoh hasil assessment)
- AI Chatbot (bisa demo 2-3 preset conversation)
- Supplier reviews (tampilkan UI dengan sample data)

### Data Strategy untuk Prototype
```
Real Data:
  - Harga komoditas dari PIHPS/BPS (scrape & seed)
  - Data cuaca dari OpenWeather API (live)
  - Berita dari News API (live)

Seeded/Simulated Data:
  - Database 50-100 supplier fiktif tapi realistis
  - Histori penjualan UMKM sample (3-6 bulan)
  - Profil UMKM sample untuk credit scoring demo
```
