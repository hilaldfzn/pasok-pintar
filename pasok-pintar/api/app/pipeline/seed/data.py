"""Reference seed data.

Commodity slugs/names/categories mirror the live PIHPS reference
(GetRefCommodityAndCategory, recon 2026-07-11 — see ../PIHPS_NOTES.md).
Region slugs follow '<province_id>|<grid row name>'.
"""

# (pihps_slug, name, category)
COMMODITIES: list[tuple[str, str, str]] = [
    ("com_1", "Beras Kualitas Bawah I", "Beras"),
    ("com_2", "Beras Kualitas Bawah II", "Beras"),
    ("com_3", "Beras Kualitas Medium I", "Beras"),
    ("com_4", "Beras Kualitas Medium II", "Beras"),
    ("com_5", "Beras Kualitas Super I", "Beras"),
    ("com_6", "Beras Kualitas Super II", "Beras"),
    ("com_7", "Daging Ayam Ras Segar", "Daging Ayam"),
    ("com_8", "Daging Sapi Kualitas 1", "Daging Sapi"),
    ("com_9", "Daging Sapi Kualitas 2", "Daging Sapi"),
    ("com_10", "Telur Ayam Ras Segar", "Telur Ayam"),
    ("com_11", "Bawang Merah Ukuran Sedang", "Bawang Merah"),
    ("com_12", "Bawang Putih Ukuran Sedang", "Bawang Putih"),
    ("com_13", "Cabai Merah Besar", "Cabai Merah"),
    ("com_14", "Cabai Merah Keriting", "Cabai Merah"),
    ("com_15", "Cabai Rawit Hijau", "Cabai Rawit"),
    ("com_16", "Cabai Rawit Merah", "Cabai Rawit"),
    ("com_17", "Minyak Goreng Curah", "Minyak Goreng"),
    ("com_18", "Minyak Goreng Kemasan Bermerk 1", "Minyak Goreng"),
    ("com_19", "Minyak Goreng Kemasan Bermerk 2", "Minyak Goreng"),
    ("com_20", "Gula Pasir Kualitas Premium", "Gula Pasir"),
    ("com_21", "Gula Pasir Lokal", "Gula Pasir"),
]

# (pihps_slug, city, province, lat, lng) — 10 beachhead regions (Jawa–Sumatera)
REGIONS: list[tuple[str, str, str, float, float]] = [
    ("13|DKI Jakarta", "Jakarta", "DKI Jakarta", -6.2088, 106.8456),
    ("12|Kota Bandung", "Bandung", "Jawa Barat", -6.9175, 107.6191),
    ("12|Kota Bogor", "Bogor", "Jawa Barat", -6.5971, 106.8060),
    ("12|Kota Bekasi", "Bekasi", "Jawa Barat", -6.2383, 106.9756),
    ("11|Kota Tangerang", "Tangerang", "Banten", -6.1783, 106.6319),
    ("14|Kota Semarang", "Semarang", "Jawa Tengah", -6.9667, 110.4167),
    ("15|Kota Yogyakarta", "Yogyakarta", "DI Yogyakarta", -7.7956, 110.3695),
    ("16|Kota Surabaya", "Surabaya", "Jawa Timur", -7.2575, 112.7521),
    ("2|Kota Medan", "Medan", "Sumatera Utara", 3.5952, 98.6722),
    ("8|Kota Palembang", "Palembang", "Sumatera Selatan", -2.9761, 104.7754),
]

# Reference prices (IDR/kg, ~mid-2026 levels) for generating supplier offers.
BASE_PRICES: dict[str, float] = {
    "com_1": 12500, "com_2": 12000, "com_3": 14500, "com_4": 14000,
    "com_5": 16500, "com_6": 16000, "com_7": 36000, "com_8": 140000,
    "com_9": 130000, "com_10": 28000, "com_11": 38000, "com_12": 40000,
    "com_13": 48000, "com_14": 45000, "com_15": 45000, "com_16": 55000,
    "com_17": 17500, "com_18": 21000, "com_19": 20000, "com_20": 18500,
    "com_21": 17500,
}
