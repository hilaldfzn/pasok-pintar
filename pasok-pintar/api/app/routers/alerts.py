"""Alert rules + supply-risk alert feed (docs/plan/08-FEATURE_PASOKSIAGA.md).

HTTP layer only — scan logic and the alert taxonomy live in
app/services/alerts.py so the daily job and tests share one engine.
"""

import uuid

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, update

from app.core.deps import CurrentUser, DbSession
from app.models import Alert, AlertRule, Commodity, Region, utcnow
from app.services.alerts import action_for, category_of, source_of, types_for_category

router = APIRouter(prefix="/alerts", tags=["alerts"])

SEVERITIES = ("high", "medium", "low")
CATEGORIES = ("harga", "prediksi", "cuaca", "kalender")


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
def list_alerts(
    user: CurrentUser,
    db: DbSession,
    severity: str | None = None,
    category: str | None = None,
    limit: int = 50,
) -> list[dict]:
    stmt = (
        select(Alert, Commodity.pihps_slug)
        .join(Commodity, Alert.commodity_id == Commodity.id, isouter=True)
        .where(Alert.user_id == user.id)
    )
    if severity is not None:
        if severity not in SEVERITIES:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Severity tidak dikenal")
        stmt = stmt.where(Alert.severity == severity)
    if category is not None:
        if category not in CATEGORIES:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Kategori tidak dikenal")
        stmt = stmt.where(Alert.type.in_(types_for_category(category)))

    rows = db.execute(stmt.order_by(Alert.created_at.desc()).limit(min(limit, 100))).all()
    return [
        {
            "id": str(alert.id),
            "type": alert.type,
            "category": category_of(alert.type),
            "severity": alert.severity,
            "title": alert.title,
            "body": alert.body,
            "source": source_of(alert.type),
            "action": action_for(alert.type, alert.severity, slug),
            "commodity_slug": slug,
            "created_at": alert.created_at.isoformat(),
            "read": alert.read_at is not None,
        }
        for alert, slug in rows
    ]


@router.get("/summary")
def alert_summary(user: CurrentUser, db: DbSession) -> dict:
    """Unread counts by severity + read total — summary cards and sidebar badge."""
    rows = db.execute(select(Alert.severity, Alert.read_at).where(Alert.user_id == user.id)).all()
    summary = {"critical": 0, "warning": 0, "info": 0, "read": 0}
    by_severity = {"high": "critical", "medium": "warning", "low": "info"}
    for severity, read_at in rows:
        if read_at is not None:
            summary["read"] += 1
        else:
            summary[by_severity.get(severity, "info")] += 1
    summary["unread"] = summary["critical"] + summary["warning"] + summary["info"]
    return summary


@router.post("/read-all")
def mark_all_read(user: CurrentUser, db: DbSession) -> dict:
    result = db.execute(
        update(Alert)
        .where(Alert.user_id == user.id, Alert.read_at.is_(None))
        .values(read_at=utcnow())
    )
    db.commit()
    return {"updated": result.rowcount}


@router.post("/{alert_id}/read")
def mark_read(alert_id: uuid.UUID, user: CurrentUser, db: DbSession) -> dict:
    alert = db.get(Alert, alert_id)
    if alert is None or alert.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Notifikasi tidak ditemukan")
    if alert.read_at is None:
        alert.read_at = utcnow()
        db.commit()
    return {"status": "ok"}
