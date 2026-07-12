"""Supply-risk alert engine — PasokSiaga (docs/plan/08-FEATURE_PASOKSIAGA.md).

User-rule evaluation (M2) plus system detectors (M6): PIHPS 7-day price
anomalies, Open-Meteo rainfall forecasts, national holiday demand reminders.
Alert copy states measurable signals + named sources only; causal narratives
require news integration (v2). Rainfall severity follows the BMKG daily
classification: lebat 50-100 mm, sangat lebat >100 mm.
"""

import logging
import uuid
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Alert,
    AlertRule,
    Commodity,
    PriceDaily,
    PriceForecast,
    Recipe,
    Region,
    SalesRecord,
    UmkmProfile,
    WeatherDaily,
)

logger = logging.getLogger(__name__)

PRICE_SPIKE_HIGH = 0.12
PRICE_SPIKE_MEDIUM = 0.08
PRICE_DROP_INFO = -0.08
RAIN_HEAVY_MM = 50.0
RAIN_EXTREME_MM = 100.0
HOLIDAY_WINDOW_DAYS = 30
DEMAND_HOLIDAY_KEYWORDS = (
    "idul fitri",
    "idulfitri",
    "eid al-fitr",
    "natal",
    "christmas",
    "imlek",
    "lunar new year",
)

CATEGORY_BY_TYPE = {
    "above": "harga",
    "below": "harga",
    "price_move": "harga",
    "forecast_spike": "prediksi",
    "weather_risk": "cuaca",
    "holiday_ahead": "kalender",
}
SOURCE_BY_CATEGORY = {
    "harga": "PIHPS Bank Indonesia",
    "prediksi": "PIHPS Bank Indonesia · Prophet",
    "cuaca": "Open-Meteo",
    "kalender": "Kalender nasional",
}


def category_of(alert_type: str) -> str:
    return CATEGORY_BY_TYPE.get(alert_type, "harga")


def source_of(alert_type: str) -> str:
    return SOURCE_BY_CATEGORY[category_of(alert_type)]


def types_for_category(category: str) -> list[str]:
    return [t for t, c in CATEGORY_BY_TYPE.items() if c == category]


def action_for(alert_type: str, severity: str, commodity_slug: str | None) -> dict[str, str] | None:
    """Deep-link into the feature where the user can act on the alert."""
    radar_href = f"/radar/{commodity_slug}" if commodity_slug else "/radar"
    if alert_type == "price_move":
        if severity == "low":
            return {"label": "Lihat Tren Harga", "href": radar_href}
        mitra_href = f"/mitra?commodity={commodity_slug}" if commodity_slug else "/mitra"
        return {"label": "Cari Supplier Alternatif", "href": mitra_href}
    if alert_type in ("above", "below"):
        return {"label": "Lihat Tren Harga", "href": radar_href}
    if alert_type == "forecast_spike":
        return {"label": "Lihat Prediksi Harga", "href": radar_href}
    if alert_type == "weather_risk":
        return {"label": "Pantau Harga Komoditas", "href": "/radar"}
    if alert_type == "holiday_ahead":
        return {"label": "Lihat Prediksi Permintaan", "href": "/target"}
    return None


def classify_price_move(pct: float) -> str | None:
    """Severity for a 7-day price change; None below alert thresholds."""
    if pct >= PRICE_SPIKE_HIGH:
        return "high"
    if pct >= PRICE_SPIKE_MEDIUM:
        return "medium"
    if pct <= PRICE_DROP_INFO:
        return "low"  # falling price = buy-opportunity info, not a risk
    return None


def classify_rainfall(mm: float) -> str | None:
    """Severity per BMKG daily-rainfall classes; None under 50 mm."""
    if mm >= RAIN_EXTREME_MM:
        return "high"
    if mm >= RAIN_HEAVY_MM:
        return "medium"
    return None


def _recent_alert_exists(db: Session, user_id: uuid.UUID, title: str, within_days: int) -> bool:
    # created_at is stored as UTC — compare against the UTC date, not the local
    # one, or dedupe silently breaks for the first 7 hours of every WIB day.
    cutoff = datetime.now(UTC).date() - timedelta(days=within_days - 1)
    existing = db.scalars(select(Alert).where(Alert.user_id == user_id, Alert.title == title))
    return any(a.created_at.date() >= cutoff for a in existing)


def _evaluate_rule(db: Session, rule: AlertRule, commodity: Commodity, region: Region):
    """(title, body, severity) if the rule fires against latest data, else None."""
    latest = db.execute(
        select(PriceDaily.date, PriceDaily.price)
        .where(
            PriceDaily.commodity_id == rule.commodity_id,
            PriceDaily.region_id == rule.region_id,
        )
        .order_by(PriceDaily.date.desc())
        .limit(1)
    ).first()
    if latest is None:
        return None
    latest_date, latest_price = latest[0], float(latest[1])

    if rule.condition == "above" and latest_price >= float(rule.threshold):
        return (
            f"Harga {commodity.name} di {region.city} menembus ambang atas",
            f"Harga {latest_date:%d/%m/%Y}: Rp {latest_price:,.0f}/kg "
            f"(ambang Rp {float(rule.threshold):,.0f}).",
            "high",
        )
    if rule.condition == "below" and latest_price <= float(rule.threshold):
        return (
            f"Harga {commodity.name} di {region.city} turun di bawah ambang",
            f"Harga {latest_date:%d/%m/%Y}: Rp {latest_price:,.0f}/kg "
            f"(ambang Rp {float(rule.threshold):,.0f}). Waktu beli potensial.",
            "medium",
        )
    if rule.condition == "forecast_spike" and latest_price > 0:
        yhats = db.scalars(
            select(PriceForecast.yhat)
            .where(
                PriceForecast.commodity_id == rule.commodity_id,
                PriceForecast.region_id == rule.region_id,
                PriceForecast.target_date > latest_date,
            )
            .order_by(PriceForecast.target_date)
            .limit(14)
        ).all()
        if yhats:
            max_change = (max(float(y) for y in yhats) - latest_price) / latest_price
            if max_change >= 0.10:
                return (
                    f"Prediksi lonjakan harga {commodity.name} di {region.city}",
                    f"Model memprediksi kenaikan hingga {max_change * 100:.0f}% "
                    f"dalam 14 hari. Pertimbangkan beli lebih awal.",
                    "high",
                )
    return None


def _scan_user_rules(db: Session) -> int:
    created = 0
    rules = db.execute(
        select(AlertRule, Commodity, Region)
        .join(Commodity, AlertRule.commodity_id == Commodity.id)
        .join(Region, AlertRule.region_id == Region.id)
        .where(AlertRule.active.is_(True))
    ).all()

    for rule, commodity, region in rules:
        fired = _evaluate_rule(db, rule, commodity, region)
        if fired is None:
            continue
        title, body, severity = fired
        if not _recent_alert_exists(db, rule.user_id, title, within_days=1):
            db.add(
                Alert(
                    user_id=rule.user_id,
                    type=rule.condition,
                    severity=severity,
                    title=title,
                    body=body,
                    commodity_id=rule.commodity_id,
                )
            )
            created += 1
    return created


def _detect_price_moves(
    db: Session,
    user_id: uuid.UUID,
    region: Region,
    commodity_ids: set[uuid.UUID],
) -> int:
    created = 0
    for commodity_id in commodity_ids:
        latest = db.execute(
            select(PriceDaily.date, PriceDaily.price)
            .where(
                PriceDaily.commodity_id == commodity_id,
                PriceDaily.region_id == region.id,
            )
            .order_by(PriceDaily.date.desc())
            .limit(1)
        ).first()
        if latest is None:
            continue
        latest_date, latest_price = latest[0], float(latest[1])
        prev = db.execute(
            select(PriceDaily.date, PriceDaily.price)
            .where(
                PriceDaily.commodity_id == commodity_id,
                PriceDaily.region_id == region.id,
                PriceDaily.date <= latest_date - timedelta(days=7),
            )
            .order_by(PriceDaily.date.desc())
            .limit(1)
        ).first()
        if prev is None or float(prev[1]) <= 0:
            continue
        prev_date, prev_price = prev[0], float(prev[1])
        pct = (latest_price - prev_price) / prev_price
        severity = classify_price_move(pct)
        if severity is None:
            continue

        commodity = db.get(Commodity, commodity_id)
        if commodity is None:
            continue
        if severity == "low":
            title = f"Harga {commodity.name} di {region.city} turun signifikan (7 hari)"
            body = (
                f"Turun {abs(pct) * 100:.0f}%: Rp {prev_price:,.0f} ({prev_date:%d/%m}) "
                f"→ Rp {latest_price:,.0f} ({latest_date:%d/%m}). Waktu beli potensial."
            )
        else:
            title = f"Harga {commodity.name} di {region.city} naik tajam (7 hari)"
            body = (
                f"Naik {pct * 100:.0f}%: Rp {prev_price:,.0f} ({prev_date:%d/%m}) "
                f"→ Rp {latest_price:,.0f} ({latest_date:%d/%m}). "
                "Pertimbangkan supplier alternatif atau beli bertahap."
            )
        if _recent_alert_exists(db, user_id, title, within_days=3):
            continue
        db.add(
            Alert(
                user_id=user_id,
                type="price_move",
                severity=severity,
                title=title,
                body=body,
                commodity_id=commodity_id,
            )
        )
        created += 1
    return created


def _detect_weather_risk(db: Session, user_id: uuid.UUID, region: Region, today: date) -> int:
    peak = db.execute(
        select(WeatherDaily.date, WeatherDaily.rainfall_mm)
        .where(
            WeatherDaily.region_id == region.id,
            WeatherDaily.date > today,
            WeatherDaily.date <= today + timedelta(days=7),
            WeatherDaily.source == "open-meteo-fc",
            WeatherDaily.rainfall_mm.is_not(None),
        )
        .order_by(WeatherDaily.rainfall_mm.desc())
        .limit(1)
    ).first()
    if peak is None:
        return 0
    peak_date, peak_mm = peak[0], float(peak[1])
    severity = classify_rainfall(peak_mm)
    if severity is None:
        return 0

    label = "sangat lebat" if peak_mm >= RAIN_EXTREME_MM else "lebat"
    title = f"Curah hujan tinggi diprediksi di {region.city}"
    body = (
        f"Puncak {peak_mm:.0f} mm pada {peak_date:%d/%m} — klasifikasi BMKG: "
        f"hujan {label}. Berpotensi mengganggu panen dan distribusi bahan baku "
        "dalam 7 hari ke depan."
    )
    if _recent_alert_exists(db, user_id, title, within_days=3):
        return 0
    db.add(Alert(user_id=user_id, type="weather_risk", severity=severity, title=title, body=body))
    return 1


def _next_demand_holiday(today: date) -> tuple[date, str] | None:
    try:
        import holidays

        calendar = holidays.Indonesia(years=[today.year, today.year + 1])
    except Exception:  # holidays pkg coverage can vary — degrade gracefully
        logger.warning("Indonesian holiday calendar unavailable; skipping holiday alerts")
        return None
    upcoming = sorted(
        (day, name)
        for day, name in calendar.items()
        if today < day <= today + timedelta(days=HOLIDAY_WINDOW_DAYS)
    )
    for day, name in upcoming:
        if any(keyword in name.lower() for keyword in DEMAND_HOLIDAY_KEYWORDS):
            return day, name.replace("(estimated)", "").strip()
    return None


def _detect_holiday_ahead(db: Session, user_id: uuid.UUID, today: date) -> int:
    holiday = _next_demand_holiday(today)
    if holiday is None:
        return 0
    holiday_date, holiday_name = holiday
    days_left = (holiday_date - today).days
    title = f"Menjelang {holiday_name}: siapkan stok bahan baku"
    body = (
        f"{holiday_name} jatuh pada {holiday_date:%d/%m/%Y} ({days_left} hari lagi). "
        "Permintaan produk olahan umumnya meningkat menjelang hari raya — "
        "cek prediksi permintaan dan kebutuhan bahan baku Anda."
    )
    # one reminder per holiday window, not one per scan
    if _recent_alert_exists(db, user_id, title, within_days=HOLIDAY_WINDOW_DAYS + 5):
        return 0
    db.add(Alert(user_id=user_id, type="holiday_ahead", severity="low", title=title, body=body))
    return 1


def run_alert_scan(db: Session, today: date | None = None) -> int:
    """Job body (07:45 WIB): user rules + system risk detectors on fresh data.

    Deduped per signal (rules daily, price/weather 3 days, holiday once per
    window) so the feed warns without spamming.
    """
    today = today or date.today()
    created = _scan_user_rules(db)

    profiles = db.scalars(select(UmkmProfile)).all()
    for profile in profiles:
        region = (
            db.scalar(select(Region).where(Region.city == profile.city))
            if profile.city
            else None
        )
        rule_commodities = set(
            db.scalars(
                select(AlertRule.commodity_id).where(
                    AlertRule.user_id == profile.user_id, AlertRule.active.is_(True)
                )
            )
        )
        recipe_commodities = set(
            db.scalars(select(Recipe.commodity_id).where(Recipe.umkm_id == profile.id))
        )
        relevant = rule_commodities | recipe_commodities

        if region is not None and relevant:
            created += _detect_price_moves(db, profile.user_id, region, relevant)
        if region is not None:
            created += _detect_weather_risk(db, profile.user_id, region, today)

        has_activity = bool(recipe_commodities) or (
            db.scalar(select(SalesRecord.id).where(SalesRecord.umkm_id == profile.id).limit(1))
            is not None
        )
        if has_activity:
            created += _detect_holiday_ahead(db, profile.user_id, today)

    db.commit()
    return created
