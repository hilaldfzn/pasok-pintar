"""Price alert rules + in-app alert feed (docs/plan/03 task 9)."""

import uuid
from datetime import date

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession
from app.models import Alert, AlertRule, Commodity, Region

router = APIRouter(prefix="/alerts", tags=["alerts"])

CONDITIONS = ("above", "below", "forecast_spike")


class AlertRuleIn(BaseModel):
    commodity_slug: str
    region_city: str
    condition: str = Field(pattern="^(above|below|forecast_spike)$")
    threshold: float | None = Field(default=None, gt=0)


@router.post("/rules", status_code=status.HTTP_201_CREATED)
def create_rule(body: AlertRuleIn, user: CurrentUser, db: DbSession) -> dict:
    if body.condition in ("above", "below") and body.threshold is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "Kondisi above/below membutuhkan nilai ambang (threshold)",
        )
    commodity = db.scalar(select(Commodity).where(Commodity.pihps_slug == body.commodity_slug))
    region = db.scalar(select(Region).where(Region.city == body.region_city))
    if commodity is None or region is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Komoditas/wilayah tidak dikenal")

    rule = AlertRule(
        user_id=user.id,
        commodity_id=commodity.id,
        region_id=region.id,
        condition=body.condition,
        threshold=body.threshold,
    )
    db.add(rule)
    db.commit()
    return {"id": str(rule.id), "status": "created"}


@router.get("/rules")
def list_rules(user: CurrentUser, db: DbSession) -> list[dict]:
    rows = db.execute(
        select(AlertRule, Commodity, Region)
        .join(Commodity, AlertRule.commodity_id == Commodity.id)
        .join(Region, AlertRule.region_id == Region.id)
        .where(AlertRule.user_id == user.id, AlertRule.active.is_(True))
        .order_by(AlertRule.created_at.desc())
    ).all()
    return [
        {
            "id": str(rule.id),
            "commodity": commodity.name,
            "commodity_slug": commodity.pihps_slug,
            "region": region.city,
            "condition": rule.condition,
            "threshold": float(rule.threshold) if rule.threshold is not None else None,
        }
        for rule, commodity, region in rows
    ]


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rule(rule_id: uuid.UUID, user: CurrentUser, db: DbSession) -> None:
    rule = db.get(AlertRule, rule_id)
    if rule is None or rule.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Aturan tidak ditemukan")
    rule.active = False
    db.commit()


@router.get("")
def list_alerts(user: CurrentUser, db: DbSession, limit: int = 50) -> list[dict]:
    alerts = db.scalars(
        select(Alert)
        .where(Alert.user_id == user.id)
        .order_by(Alert.created_at.desc())
        .limit(min(limit, 100))
    )
    return [
        {
            "id": str(a.id),
            "type": a.type,
            "severity": a.severity,
            "title": a.title,
            "body": a.body,
            "created_at": a.created_at.isoformat(),
            "read": a.read_at is not None,
        }
        for a in alerts
    ]


def _already_alerted_today(db, user_id: uuid.UUID, title: str) -> bool:
    today = date.today()
    existing = db.scalars(
        select(Alert).where(Alert.user_id == user_id, Alert.title == title)
    )
    return any(a.created_at.date() == today for a in existing)


def run_alert_scan(db) -> int:
    """Job body (07:45 WIB): evaluate active rules against latest data & forecasts.

    Deduped per (user, title, day) so users get at most one alert per rule per day.
    """
    from app.models import PriceDaily, PriceForecast

    created = 0
    rules = db.execute(
        select(AlertRule, Commodity, Region)
        .join(Commodity, AlertRule.commodity_id == Commodity.id)
        .join(Region, AlertRule.region_id == Region.id)
        .where(AlertRule.active.is_(True))
    ).all()

    for rule, commodity, region in rules:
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
            continue
        latest_date, latest_price = latest[0], float(latest[1])

        title = None
        body = None
        severity = "medium"
        if rule.condition == "above" and latest_price >= float(rule.threshold):
            title = f"Harga {commodity.name} di {region.city} menembus ambang atas"
            body = (
                f"Harga {latest_date:%d/%m/%Y}: Rp {latest_price:,.0f}/kg "
                f"(ambang Rp {float(rule.threshold):,.0f})."
            )
            severity = "high"
        elif rule.condition == "below" and latest_price <= float(rule.threshold):
            title = f"Harga {commodity.name} di {region.city} turun di bawah ambang"
            body = (
                f"Harga {latest_date:%d/%m/%Y}: Rp {latest_price:,.0f}/kg "
                f"(ambang Rp {float(rule.threshold):,.0f}). Waktu beli potensial."
            )
        elif rule.condition == "forecast_spike":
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
            if yhats and latest_price > 0:
                max_change = (max(float(y) for y in yhats) - latest_price) / latest_price
                if max_change >= 0.10:
                    title = (
                        f"Prediksi lonjakan harga {commodity.name} di {region.city}"
                    )
                    body = (
                        f"Model memprediksi kenaikan hingga {max_change * 100:.0f}% "
                        f"dalam 14 hari. Pertimbangkan beli lebih awal."
                    )
                    severity = "high"

        if title and not _already_alerted_today(db, rule.user_id, title):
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
    db.commit()
    return created
