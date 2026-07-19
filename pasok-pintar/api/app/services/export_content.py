"""Export Readiness Assessment content — questionnaire, rubric & knowledge base.

Versioned, committed content (docs/plan/09): the full scoring rubric lives here
so anyone can audit how a score is produced. Recommendation links point to real
Indonesian institutions only; timeline months are ESTIMATES from published
service levels (BPJPH reguler ~3 bln, OSS NIB days–weeks, izin edar PIRT/BPOM
~1–3 bln, pelatihan PPEI ~2–4 minggu) and are always labeled "estimasi".
Market suggestions are a static curated reference (Kemendag/ITC publications),
qualitative bands only — never presented as real-time market analysis.
"""

QUESTIONNAIRE_VERSION = "v1"

# dimension key -> (label, weight) — weights per docs/plan/09 §2.1
DIMENSIONS: dict[str, tuple[str, float]] = {
    "kualitas": ("Kualitas Produk", 0.25),
    "kapasitas": ("Kapasitas Produksi", 0.20),
    "legal": ("Legal & Compliance", 0.25),
    "pengetahuan": ("Pengetahuan Ekspor", 0.15),
    "finansial": ("Kesiapan Finansial", 0.15),
}

# On-platform signals blend into their dimension at this weight (rest = questionnaire)
SIGNAL_WEIGHT = 0.15

# type: "single" (one option id) | "multi" (list of option ids, empty allowed)
QUESTIONS: list[dict] = [
    # ── Kualitas Produk ──────────────────────────────────────────────
    {
        "id": "q1",
        "dimension": "kualitas",
        "type": "multi",
        "text": "Standar/prosedur mutu apa yang sudah berjalan di usaha Anda?",
        "options": [
            {"id": "qc_tertulis", "label": "Prosedur QC tertulis antar-batch", "points": 2},
            {"id": "uji_lab", "label": "Produk pernah diuji laboratorium", "points": 2},
            {"id": "haccp_iso", "label": "HACCP / ISO 22000 (atau setara)", "points": 3},
        ],
    },
    {
        "id": "q2",
        "dimension": "kualitas",
        "type": "single",
        "text": "Bagaimana kondisi kemasan produk Anda saat ini?",
        "options": [
            {"id": "ekspor", "label": "Standar ekspor + label multi-bahasa", "points": 3},
            {"id": "lengkap_id", "label": "Label lengkap berbahasa Indonesia", "points": 2},
            {"id": "sederhana", "label": "Kemasan sederhana", "points": 1},
            {"id": "belum", "label": "Belum ada kemasan khusus", "points": 0},
        ],
    },
    {
        "id": "q3",
        "dimension": "kualitas",
        "type": "single",
        "text": "Apakah umur simpan (shelf life) produk terdokumentasi?",
        "options": [
            {"id": "teruji_lab", "label": "Ya, teruji laboratorium", "points": 3},
            {"id": "perkiraan", "label": "Perkiraan sendiri", "points": 1},
            {"id": "belum", "label": "Belum ada", "points": 0},
        ],
    },
    {
        "id": "q4",
        "dimension": "kualitas",
        "type": "single",
        "text": "Apakah keunggulan produk (USP) terdokumentasi untuk calon buyer?",
        "options": [
            {"id": "ya", "label": "Ya, ada company/product profile", "points": 2},
            {"id": "sebagian", "label": "Sebagian (foto & deskripsi seadanya)", "points": 1},
            {"id": "belum", "label": "Belum ada", "points": 0},
        ],
    },
    # ── Kapasitas Produksi ───────────────────────────────────────────
    {
        "id": "q5",
        "dimension": "kapasitas",
        "type": "single",
        "text": "Jika ada pesanan 2× volume biasa, mampukah produksi memenuhinya dalam 1 bulan?",
        "options": [
            {"id": "mampu", "label": "Mampu tanpa kendala", "points": 3},
            {
                "id": "sebagian",
                "label": "Mampu sebagian (perlu lembur/tenaga tambahan)",
                "points": 2,
            },
            {"id": "tidak", "label": "Belum mampu", "points": 0},
        ],
    },
    {
        "id": "q6",
        "dimension": "kapasitas",
        "type": "single",
        "text": "Berapa kapasitas produksi menganggur (idle) rata-rata per bulan?",
        "options": [
            {"id": "besar", "label": "Lebih dari 30%", "points": 3},
            {"id": "sedang", "label": "10–30%", "points": 2},
            {"id": "kecil", "label": "Kurang dari 10%", "points": 1},
            {"id": "tidak_tahu", "label": "Tidak tahu", "points": 0},
        ],
    },
    {
        "id": "q7",
        "dimension": "kapasitas",
        "type": "single",
        "text": "Seberapa stabil pasokan bahan baku Anda?",
        "options": [
            {"id": "stabil", "label": "Stabil (punya ≥2 supplier utama)", "points": 3},
            {"id": "kadang", "label": "Kadang terkendala", "points": 1},
            {"id": "sering", "label": "Sering terkendala", "points": 0},
        ],
    },
    # ── Legal & Compliance ───────────────────────────────────────────
    {
        "id": "q8",
        "dimension": "legal",
        "type": "multi",
        "text": "Legalitas & sertifikasi apa yang sudah dimiliki usaha Anda?",
        "options": [
            {"id": "nib", "label": "NIB (Nomor Induk Berusaha)", "points": 3},
            {"id": "npwp", "label": "NPWP usaha", "points": 2},
            {"id": "izin_edar", "label": "Izin edar (PIRT / BPOM)", "points": 2},
            {"id": "halal", "label": "Sertifikat halal (BPJPH)", "points": 2},
            {"id": "sni", "label": "SNI produk", "points": 2},
        ],
    },
    {
        "id": "q9",
        "dimension": "legal",
        "type": "single",
        "text": "Apakah merek dagang Anda terdaftar di DJKI?",
        "options": [
            {"id": "terdaftar", "label": "Sudah terdaftar", "points": 3},
            {"id": "proses", "label": "Sedang proses pendaftaran", "points": 2},
            {"id": "belum", "label": "Belum", "points": 0},
        ],
    },
    {
        "id": "q10",
        "dimension": "legal",
        "type": "single",
        "text": "Pernahkah memeriksa regulasi produk di negara tujuan (mis. standar FDA/EU)?",
        "options": [
            {"id": "sudah", "label": "Sudah, untuk negara target", "points": 3},
            {"id": "sedang", "label": "Sedang mempelajari", "points": 1},
            {"id": "belum", "label": "Belum", "points": 0},
        ],
    },
    {
        "id": "q11",
        "dimension": "legal",
        "type": "single",
        "text": "Apakah kerja sama dengan supplier/buyer memakai kontrak tertulis?",
        "options": [
            {"id": "selalu", "label": "Selalu", "points": 3},
            {"id": "kadang", "label": "Kadang-kadang", "points": 1},
            {"id": "belum", "label": "Belum pernah", "points": 0},
        ],
    },
    # ── Pengetahuan Ekspor ───────────────────────────────────────────
    {
        "id": "q12",
        "dimension": "pengetahuan",
        "type": "single",
        "text": "Seberapa familiar Anda dengan Incoterms (FOB, CIF, dsb.)?",
        "options": [
            {"id": "paham_pakai", "label": "Paham dan pernah memakai", "points": 3},
            {"id": "konsep", "label": "Tahu konsepnya", "points": 2},
            {"id": "dengar", "label": "Pernah dengar saja", "points": 1},
            {"id": "belum", "label": "Belum tahu", "points": 0},
        ],
    },
    {
        "id": "q13",
        "dimension": "pengetahuan",
        "type": "single",
        "text": "Dokumen ekspor (PEB, COO/SKA, packing list, invoice) — "
        "sejauh mana Anda menguasainya?",
        "options": [
            {"id": "siap_sendiri", "label": "Bisa menyiapkan sendiri", "points": 3},
            {"id": "tahu", "label": "Tahu jenis-jenisnya", "points": 2},
            {"id": "belum", "label": "Belum tahu", "points": 0},
        ],
    },
    {
        "id": "q14",
        "dimension": "pengetahuan",
        "type": "single",
        "text": "Pernah mengikuti pelatihan/pendampingan ekspor (PPEI, Kemendag, dinas)?",
        "options": [
            {"id": "sudah", "label": "Sudah selesai", "points": 3},
            {"id": "berjalan", "label": "Sedang berjalan/terdaftar", "points": 2},
            {"id": "belum", "label": "Belum pernah", "points": 0},
        ],
    },
    {
        "id": "q15",
        "dimension": "pengetahuan",
        "type": "single",
        "text": "Bagaimana pengalaman ekspor Anda sejauh ini?",
        "options": [
            {"id": "langsung", "label": "Pernah ekspor langsung", "points": 3},
            {
                "id": "tidak_langsung",
                "label": "Ekspor tidak langsung (agregator/marketplace)",
                "points": 2,
            },
            {"id": "sampel", "label": "Pernah kirim sampel ke luar negeri", "points": 1},
            {"id": "belum", "label": "Belum pernah", "points": 0},
        ],
    },
    # ── Kesiapan Finansial ───────────────────────────────────────────
    {
        "id": "q16",
        "dimension": "finansial",
        "type": "single",
        "text": "Cukupkah modal kerja membiayai produksi pesanan besar "
        "sebelum pembayaran masuk (30–60 hari)?",
        "options": [
            {"id": "cukup", "label": "Cukup", "points": 3},
            {"id": "sebagian", "label": "Sebagian (perlu pembiayaan tambahan)", "points": 2},
            {"id": "belum", "label": "Belum cukup", "points": 0},
        ],
    },
    {
        "id": "q17",
        "dimension": "finansial",
        "type": "single",
        "text": "Seberapa familiar Anda dengan pembayaran internasional "
        "(L/C, telegraphic transfer)?",
        "options": [
            {"id": "paham", "label": "Paham skemanya", "points": 3},
            {"id": "dasar", "label": "Tahu dasarnya", "points": 1},
            {"id": "belum", "label": "Belum tahu", "points": 0},
        ],
    },
    {
        "id": "q18",
        "dimension": "finansial",
        "type": "single",
        "text": "Bagaimana pembukuan usaha Anda?",
        "options": [
            {"id": "digital", "label": "Rapi & digital", "points": 3},
            {"id": "manual", "label": "Manual tapi rutin", "points": 2},
            {"id": "kadang", "label": "Kadang-kadang dicatat", "points": 1},
            {"id": "belum", "label": "Belum ada", "points": 0},
        ],
    },
]

BANDS: list[tuple[int, str, str]] = [
    (80, "Siap Ekspor", "emerald"),
    (60, "Cukup Siap", "teal"),
    (40, "Perlu Persiapan", "amber"),
    (0, "Belum Siap", "red"),
]

# Recommendations per dimension — real institutions only. internal=True links
# stay inside the product (cross-feature), external links open the institution.
RECOMMENDATIONS: dict[str, dict] = {
    "kualitas": {
        "summary": "Tingkatkan standar mutu, kemasan & dokumentasi produk "
        "agar sesuai ekspektasi buyer luar negeri.",
        "links": [
            {
                "label": "Info standardisasi & pengujian (BSN)",
                "href": "https://www.bsn.go.id",
                "internal": False,
            },
            {
                "label": "Pendampingan UMKM (KemenKopUKM)",
                "href": "https://kemenkopukm.go.id",
                "internal": False,
            },
        ],
    },
    "kapasitas": {
        "summary": "Bangun rekam jejak produksi yang konsisten dan amankan "
        "pasokan bahan baku dari lebih dari satu supplier.",
        "links": [
            {"label": "Catat penjualan rutin di PasokTarget", "href": "/target", "internal": True},
            {"label": "Cari supplier cadangan di PasokMitra", "href": "/mitra", "internal": True},
        ],
    },
    "legal": {
        "summary": "Lengkapi legalitas dasar (NIB, izin edar) dan "
        "sertifikasi yang dibutuhkan produk Anda.",
        "links": [
            {"label": "Urus NIB via OSS", "href": "https://oss.go.id", "internal": False},
            {
                "label": "Sertifikasi halal (BPJPH)",
                "href": "https://bpjph.halal.go.id",
                "internal": False,
            },
            {
                "label": "Pendaftaran merek (DJKI)",
                "href": "https://www.dgip.go.id",
                "internal": False,
            },
        ],
    },
    "pengetahuan": {
        "summary": "Ikuti pelatihan ekspor dan pelajari dokumen serta "
        "prosedur dasar sebelum menerima pesanan luar negeri.",
        "links": [
            {
                "label": "Pelatihan ekspor PPEI (Kemendag)",
                "href": "https://ppei.kemendag.go.id",
                "internal": False,
            },
            {
                "label": "Pendampingan & info buyer (InaExport)",
                "href": "https://inaexport.id",
                "internal": False,
            },
        ],
    },
    "finansial": {
        "summary": "Rapikan pembukuan, pahami skema pembayaran internasional, "
        "dan siapkan akses pembiayaan ekspor.",
        "links": [
            {"label": "Cek skor kredit di PasokModal", "href": "/modal", "internal": True},
            {
                "label": "Pembiayaan ekspor LPEI / Indonesia Eximbank",
                "href": "https://www.indonesiaeximbank.go.id",
                "internal": False,
            },
        ],
    },
}

# Timeline items triggered by specific missing answers. Months are estimates
# ("estimasi" in UI) from published service levels — see module docstring.
TIMELINE_RULES: list[dict] = [
    {"question": "q8", "missing_option": "nib", "item": "NIB via OSS", "months": 0.5},
    {"question": "q8", "missing_option": "izin_edar", "item": "Izin edar (PIRT/BPOM)", "months": 2},
    {"question": "q8", "missing_option": "halal", "item": "Sertifikasi halal (BPJPH)", "months": 3},
    {
        "question": "q14",
        "single_answer": "belum",
        "item": "Pelatihan ekspor (PPEI/dinas)",
        "months": 1,
    },
    {
        "question": "q13",
        "single_answer": "belum",
        "item": "Pendampingan dokumen ekspor",
        "months": 1,
    },
]

# Static market reference by business-category keyword (profile.category).
# Source basis: Kemendag/ITC export-potential publications. Qualitative only.
MARKET_REFERENCES: list[dict] = [
    {
        "keywords": ("makanan", "minuman", "snack", "kuliner", "olahan"),
        "category_label": "Makanan & Minuman Olahan",
        "items": [
            {
                "market": "Jepang",
                "flag": "🇯🇵",
                "reason": "Permintaan tinggi untuk makanan olahan & snack Asia",
                "potential": "Tinggi",
            },
            {
                "market": "Arab Saudi",
                "flag": "🇸🇦",
                "reason": "Pasar produk halal terbesar di Timur Tengah",
                "potential": "Tinggi",
            },
            {
                "market": "Singapura",
                "flag": "🇸🇬",
                "reason": "Gerbang ASEAN, logistik dekat & mudah",
                "potential": "Sedang",
            },
        ],
    },
    {
        "keywords": ("kerajinan", "kriya", "rotan", "furnitur", "furniture", "dekorasi"),
        "category_label": "Kerajinan & Home Decor",
        "items": [
            {
                "market": "Jepang",
                "flag": "🇯🇵",
                "reason": "Apresiasi tinggi untuk kerajinan tangan & home decor",
                "potential": "Tinggi",
            },
            {
                "market": "Australia",
                "flag": "🇦🇺",
                "reason": "Tren furnitur & dekorasi ramah lingkungan",
                "potential": "Tinggi",
            },
            {
                "market": "Jerman",
                "flag": "🇩🇪",
                "reason": "Pasar premium Eropa, standar masuk ketat",
                "potential": "Sedang",
            },
        ],
    },
    {
        "keywords": ("fashion", "fesyen", "tekstil", "batik", "pakaian", "busana"),
        "category_label": "Fesyen & Tekstil",
        "items": [
            {
                "market": "Malaysia",
                "flag": "🇲🇾",
                "reason": "Pasar fesyen muslim dengan selera serupa",
                "potential": "Tinggi",
            },
            {
                "market": "Uni Emirat Arab",
                "flag": "🇦🇪",
                "reason": "Hub modest fashion Timur Tengah",
                "potential": "Tinggi",
            },
            {
                "market": "Jepang",
                "flag": "🇯🇵",
                "reason": "Apresiasi tekstil tradisional (batik, tenun)",
                "potential": "Sedang",
            },
        ],
    },
    {
        "keywords": ("kecantikan", "kosmetik", "herbal", "jamu", "skincare"),
        "category_label": "Kecantikan & Herbal",
        "items": [
            {
                "market": "Malaysia",
                "flag": "🇲🇾",
                "reason": "Permintaan kosmetik halal yang tumbuh cepat",
                "potential": "Tinggi",
            },
            {
                "market": "Filipina",
                "flag": "🇵🇭",
                "reason": "Pasar personal care ASEAN yang besar",
                "potential": "Sedang",
            },
            {
                "market": "Uni Emirat Arab",
                "flag": "🇦🇪",
                "reason": "Hub distribusi kosmetik halal",
                "potential": "Sedang",
            },
        ],
    },
]

DEFAULT_MARKETS: dict = {
    "category_label": "Umum",
    "items": [
        {
            "market": "Singapura",
            "flag": "🇸🇬",
            "reason": "Gerbang ASEAN, logistik dekat & mudah",
            "potential": "Sedang",
        },
        {
            "market": "Malaysia",
            "flag": "🇲🇾",
            "reason": "Kedekatan pasar, bahasa & preferensi",
            "potential": "Sedang",
        },
        {
            "market": "Jepang",
            "flag": "🇯🇵",
            "reason": "Pasar premium dengan minat produk Indonesia",
            "potential": "Sedang",
        },
    ],
}

MARKET_NOTE = (
    "Referensi awal dari publikasi Kemendag/ITC — bukan analisis pasar real-time. "
    "Validasi selalu dengan riset buyer aktual."
)
