"""Export Readiness Assessment endpoints (docs/plan/09).

HTTP layer only — rubric, knowledge base and scoring live in
app/services/export_readiness.py + export_content.py.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession
from app.models import ExportAssessment, UmkmProfile
from app.services.export_readiness import (
    questionnaire_payload,
    run_assessment,
    serialize_assessment,
    validate_answers,
)

router = APIRouter(prefix="/export", tags=["export-readiness"])


class AssessmentIn(BaseModel):
    answers: dict[str, str | list[str]]


def _category(db, user_id) -> str | None:
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user_id))
    return profile.category if profile else None


@router.get("/questionnaire")
def get_questionnaire(user: CurrentUser) -> dict:
    return questionnaire_payload()


@router.post("/assess", status_code=status.HTTP_201_CREATED)
def assess(body: AssessmentIn, user: CurrentUser, db: DbSession) -> dict:
    errors = validate_answers(body.answers)
    if errors:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            {"error": "invalid_answers", "errors": errors},
        )
    assessment = run_assessment(db, user, body.answers)
    return serialize_assessment(assessment, _category(db, user.id))


@router.get("/score")
def latest_score(user: CurrentUser, db: DbSession) -> dict:
    assessment = db.scalar(
        select(ExportAssessment)
        .where(ExportAssessment.user_id == user.id)
        .order_by(ExportAssessment.created_at.desc())
        .limit(1)
    )
    if assessment is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Belum ada assessment — mulai dari kuesioner kesiapan ekspor",
        )
    return serialize_assessment(assessment, _category(db, user.id))


@router.get("/history")
def history(user: CurrentUser, db: DbSession) -> dict:
    rows = db.scalars(
        select(ExportAssessment)
        .where(ExportAssessment.user_id == user.id)
        .order_by(ExportAssessment.created_at.asc())
    ).all()
    return {
        "history": [
            {
                "total": a.total_score,
                "band": a.band,
                "created_at": a.created_at.isoformat(),
            }
            for a in rows
        ],
        "count": len(rows),
    }
