"""PasokModal credit scoring (docs/plan/06 §2).

v0: Rule-based weighted scoring — fully transparent, no training data needed.
Each feature computes 0–100, then weighted sum -> final score 0–100 -> band.

Feature sources: sales_records (velocity, consistency, growth), match_requests
(reliability proxy), umkm_profiles (digital presence). All from on-platform data.
"""

import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CreditScore, MatchRequest, SalesRecord, UmkmProfile

SCORE_MODEL_VERSION = "rule-v0"

# Weights per §2.2
WEIGHTS = {
    "velocity": 0.30,
    "consistency": 0.25,
    "growth": 0.20,
    "reliability": 0.15,
    "digital": 0.10,
}

# Band thresholds per §2.2
BANDS = [
    (80, "Sangat Baik", "emerald"),
    (60, "Baik", "teal"),
    (40, "Cukup", "amber"),
    (0, "Perlu Peningkatan", "red"),
]

# Improvement tip templates (§2.4) — only reference actions possible in the product today
TIPS = {
    "velocity": {
        "title": "Tingkatkan aktivitas transaksi",
        "body": (
            "Catat penjualan rutin setiap minggu di PasokTarget untuk "
            "meningkatkan skor kecepatan transaksi."
        ),
        "est_points": "8–12 poin",
    },
    "consistency": {
        "title": "Jaga konsistensi pendapatan",
        "body": (
            "Catat penjualan rutin tiap minggu — pendapatan yang stabil "
            "meningkatkan skor konsistensi."
        ),
        "est_points": "10–15 poin",
    },
    "growth": {
        "title": "Tunjukkan pertumbuhan revenue",
        "body": (
            "Unggah data penjualan 6+ bulan yang menunjukkan tren naik "
            "untuk skor pertumbuhan lebih tinggi."
        ),
        "est_points": "12–18 poin",
    },
    "reliability": {
        "title": "Aktif gunakan fitur platform",
        "body": (
            "Cari supplier di PasokMitra, perbarui resep produk, dan "
            "aktifkan PasokRadar untuk meningkatkan skor reliabilitas."
        ),
        "est_points": "6–10 poin",
    },
    "digital": {
        "title": "Lengkapi profil bisnis",
        "body": (
            "Lengkapi profil UMKM (lokasi, kategori) dan unggah data penjualan "
            "untuk meningkatkan skor kehadiran digital."
        ),
        "est_points": "10 poin",
    },
}


@dataclass
class FeatureSet:
    """Raw feature values before normalization."""

    velocity_raw: float  # avg transactions/month last 6mo
    consistency_cv: float  # CV of monthly revenue
    growth_slope: float  # OLS slope normalized by mean
    reliability_score: float  # 0–100 platform activity
    digital_score: float  # 0–100 profile completeness


def _monthly_revenue(db: Session, umkm_id: uuid.UUID, months: int = 6) -> list[float]:
    """Monthly revenue buckets for the last N months (database-agnostic)."""
    cutoff = datetime.now() - timedelta(days=30 * months)
    rows = db.execute(
        select(SalesRecord.sale_date, SalesRecord.revenue)
        .where(SalesRecord.umkm_id == umkm_id, SalesRecord.sale_date >= cutoff.date())
        .order_by(SalesRecord.sale_date)
    ).all()

    # Group by year-month in Python (database-agnostic)
    from itertools import groupby
    monthly: dict[tuple[int, int], float] = {}
    for sale_date, revenue in rows:
        month_key = (sale_date.year, sale_date.month)
        monthly[month_key] = monthly.get(month_key, 0.0) + float(revenue)

    return list(monthly.values()) if monthly else []


def extract_features(db: Session, umkm_id: uuid.UUID) -> FeatureSet | None:
    """Extract raw feature values from platform data. None = insufficient data."""
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.id == umkm_id))
    if profile is None:
        return None

    # Transaction velocity: avg sales-record count per month (last 6 months)
    cutoff = datetime.now() - timedelta(days=180)
    tx_count = db.scalar(
        select(func.count())
        .select_from(SalesRecord)
        .where(SalesRecord.umkm_id == umkm_id, SalesRecord.sale_date >= cutoff.date())
    ) or 0
    velocity_raw = tx_count / 6.0

    # Consistency: 1 - CV(monthly revenue)
    monthly_rev = _monthly_revenue(db, umkm_id, months=6)
    if len(monthly_rev) < 3:
        return None  # insufficient data (need ≥3 months)
    cv = float(np.std(monthly_rev) / np.mean(monthly_rev)) if np.mean(monthly_rev) > 0 else 1.0
    consistency_cv = cv

    # Growth: OLS slope of monthly revenue normalized by mean
    if len(monthly_rev) >= 3:
        x = np.arange(len(monthly_rev))
        slope, _ = np.polyfit(x, monthly_rev, 1)
        mean_rev = np.mean(monthly_rev)
        growth_slope = (slope / mean_rev) if mean_rev > 0 else 0.0
    else:
        growth_slope = 0.0

    # Reliability: platform activity proxy (match requests, sales data recency)
    match_count = db.scalar(
        select(func.count())
        .select_from(MatchRequest)
        .where(MatchRequest.umkm_id == umkm_id, MatchRequest.created_at >= cutoff)
    ) or 0
    last_sale = db.scalar(
        select(func.max(SalesRecord.sale_date)).where(SalesRecord.umkm_id == umkm_id)
    )
    recency_days = (date.today() - last_sale).days if last_sale else 999
    # Simple ladder: match requests + data recency
    reliability_score = min(100.0, match_count * 10 + max(0, 50 - recency_days / 2))

    # Digital presence: profile completeness
    digital_score = 0.0
    if profile.city:
        digital_score += 20
    if profile.province:
        digital_score += 20
    if profile.lat and profile.lng:
        digital_score += 20
    if profile.category:
        digital_score += 20
    if tx_count > 0:
        digital_score += 20

    return FeatureSet(
        velocity_raw=velocity_raw,
        consistency_cv=consistency_cv,
        growth_slope=growth_slope,
        reliability_score=reliability_score,
        digital_score=digital_score,
    )


def normalize_features(fs: FeatureSet) -> dict[str, float]:
    """Normalize raw features to 0–100 per §2.1."""
    # Velocity: 0 @ 0/mo → 100 @ ≥30/mo (piecewise)
    velocity = min(100.0, (fs.velocity_raw / 30.0) * 100.0)

    # Consistency: 1 - CV, clipped to [0,100]
    consistency = max(0.0, min(100.0, (1.0 - fs.consistency_cv) * 100.0))

    # Growth: -5%/mo → 0 · 0% → 50 · +5%/mo → 100
    growth_pct = fs.growth_slope * 100  # as percentage
    if growth_pct <= -5:
        growth = 0.0
    elif growth_pct >= 5:
        growth = 100.0
    else:
        growth = 50.0 + (growth_pct / 5.0) * 50.0

    # Reliability & digital are already 0–100
    return {
        "velocity": velocity,
        "consistency": consistency,
        "growth": growth,
        "reliability": fs.reliability_score,
        "digital": fs.digital_score,
    }


def compute_score(breakdown: dict[str, float]) -> int:
    """Weighted sum per §2.2 weights."""
    score = sum(breakdown[k] * WEIGHTS[k] for k in WEIGHTS)
    return int(round(score))


def score_band(score: int) -> tuple[str, str]:
    """Band label + color per §2.2 thresholds."""
    for threshold, label, color in BANDS:
        if score >= threshold:
            return label, color
    return BANDS[-1][1], BANDS[-1][2]


def improvement_tips(breakdown: dict[str, float], limit: int = 3) -> list[dict]:
    """Lowest-N factors → tip templates (§2.4)."""
    sorted_factors = sorted(breakdown.items(), key=lambda x: x[1])
    tips = []
    for factor, value in sorted_factors[:limit]:
        template = TIPS[factor]
        tips.append(
            {
                "factor": factor,
                "current_score": round(value, 1),
                "title": template["title"],
                "body": template["body"],
                "est_points": template["est_points"],
            }
        )
    return tips


def compute_and_store(
    db: Session, umkm_id: uuid.UUID, consent_at: datetime
) -> CreditScore | None:
    """Extract features, compute score, persist. None = insufficient data."""
    fs = extract_features(db, umkm_id)
    if fs is None:
        return None

    breakdown = normalize_features(fs)
    score = compute_score(breakdown)
    band, color = score_band(score)

    record = CreditScore(
        umkm_id=umkm_id,
        score=score,
        band=band,
        breakdown={
            "factors": breakdown,
            "color": color,
        },
        model_version=SCORE_MODEL_VERSION,
        is_simulated=True,  # hardcoded per §1.3
        consent_at=consent_at,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
