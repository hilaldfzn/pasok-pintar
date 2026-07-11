"""Curated supplier seed (~50 entries, is_seed=true).

HONESTY NOTE: these are realistic *curated/fictional* suppliers used to
bootstrap PasokMitra's matching demo. They are labeled `is_seed=true` in the
DB and "database kurasi awal" in the UI, and will be replaced by verified,
user-contributed suppliers (docs/plan/02-DATA_PIPELINE.md §5.1).
"""

import random

from app.pipeline.seed.data import BASE_PRICES, REGIONS

# Name patterns per commodity group — plausible Indonesian wholesale naming.
GROUPS: dict[str, dict] = {
    "beras": {
        "commodities": ["com_1", "com_2", "com_3", "com_4", "com_5", "com_6"],
        "names": ["PB {city} Makmur", "UD Beras Jaya {city}", "Toko Beras Sumber Rejeki"],
        "min_order": 25, "stock": (500, 5000),
    },
    "sayur_bumbu": {
        "commodities": ["com_11", "com_12", "com_13", "com_14", "com_15", "com_16"],
        "names": ["CV Tani Segar {city}", "Pemasok Sayur Pasar Induk", "UD Bumbu Nusantara"],
        "min_order": 5, "stock": (50, 800),
    },
    "protein": {
        "commodities": ["com_7", "com_8", "com_9", "com_10"],
        "names": ["PD Protein Prima {city}", "UD Ayam & Telur Barokah", "CV Daging Segar"],
        "min_order": 10, "stock": (100, 1500),
    },
    "sembako": {
        "commodities": ["com_17", "com_18", "com_19", "com_20", "com_21"],
        "names": ["Distributor Sembako {city}", "PT Niaga Pangan {city}", "Grosir Minyak & Gula"],
        "min_order": 20, "stock": (300, 4000),
    },
}


def build_suppliers(seed: int = 42) -> list[dict]:
    """~50 deterministic suppliers: 10 cities × 4 groups + extras in big cities."""
    rng = random.Random(seed)
    suppliers: list[dict] = []
    big_cities = {"Jakarta", "Bandung", "Surabaya"}

    for _, city, province, lat, lng in REGIONS:
        for group_key, group in GROUPS.items():
            n = 2 if city in big_cities and group_key in ("beras", "sayur_bumbu") else 1
            for i in range(n):
                name = rng.choice(group["names"]).format(city=city)
                if i > 0:
                    name = f"{name} {i + 1}"
                commodities = rng.sample(
                    group["commodities"], k=min(len(group["commodities"]), rng.randint(2, 4))
                )
                suppliers.append(
                    {
                        "name": name,
                        "city": city,
                        "province": province,
                        # jitter ±~2km so markers don't stack on the city centroid
                        "lat": lat + rng.uniform(-0.02, 0.02),
                        "lng": lng + rng.uniform(-0.02, 0.02),
                        "rating": round(rng.uniform(3.6, 4.9), 1),
                        "verified": rng.random() < 0.4,
                        "offers": [
                            {
                                "commodity_slug": slug,
                                # wholesale ratio persisted -> weekly job re-anchors
                                # price to latest PIHPS market price * ratio
                                "market_ratio": round(rng.uniform(0.88, 1.05), 4),
                                # re-anchored to market on first weekly refresh
                                "price": round(BASE_PRICES[slug], -2),
                                "min_order": group["min_order"],
                                "stock_qty": rng.randint(*group["stock"]),
                                "lead_time_days": rng.randint(1, 5),
                            }
                            for slug in commodities
                        ],
                    }
                )
    return suppliers
