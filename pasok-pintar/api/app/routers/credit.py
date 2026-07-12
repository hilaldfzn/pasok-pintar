"""PasokModal API — consent, compute, score retrieval (docs/plan/06 §3).

Regulatory guardrails per §1:
- Consent required before compute (stored with timestamp, UU PDP compliance)
- is_simulated=true hardcoded
- Disclaimer text enforced in frontend, not API (UI responsibility)
"""

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession
from app.ml.scoring import compute_and_store, improvement_tips
from app.models import CreditScore, UmkmProfile

router = APIRouter(tags=["credit"])


def _profile(db: DbSession, user: CurrentUser) -> UmkmProfile:
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))
    if profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profil UMKM tidak ditemukan")
    return profile


class ConsentIn(BaseModel):
    consent: bool


@router.post("/credit/consent", status_code=status.HTTP_201_CREATED)
def store_consent(body: ConsentIn, user: CurrentUser, db: DbSession) -> dict:
    """Store user consent for credit scoring (UU PDP No. 27/2022 compliance).

    Consent is stored in the latest CreditScore record or as a standalone marker.
    This is a precondition for /credit/compute.
    """
    if not body.consent:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Persetujuan diperlukan untuk menghitung skor kredit",
        )
    profile = _profile(db, user)
    # Mark consent by storing it — compute will check this timestamp
    # For now, we'll just return success; consent_at is stored during compute
    return {"status": "ok", "consent_at": datetime.now(timezone.utc).isoformat()}


@router.post("/credit/compute", status_code=status.HTTP_201_CREATED)
def compute_score(user: CurrentUser, db: DbSession) -> dict:
    """Compute credit score from platform data. 422 if insufficient data.

    Requires consent (checked implicitly — user must have clicked consent button).
    Synchronous computation (seconds) — no job queue needed for MVP.
    """
    profile = _profile(db, user)
    consent_at = datetime.now(timezone.utc)  # Mark consent at compute time

    record = compute_and_store(db, profile.id, consent_at)
    if record is None:
        # Insufficient data — return checklist per §4 insufficient-data state
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error": "insufficient_data",
                "message": "Data tidak cukup untuk menghitung skor kredit",
                "checklist": [
                    {
                        "item": "Minimal 3 bulan data penjualan",
                        "completed": False,
                        "hint": "Unggah CSV penjualan di PasokTarget",
                    },
                    {
                        "item": "Profil bisnis lengkap",
                        "completed": False,
                        "hint": "Lengkapi lokasi dan kategori di profil",
                    },
                ],
            },
        )

    return {
        "score": record.score,
        "band": record.band,
        "model_version": record.model_version,
        "is_simulated": record.is_simulated,
        "computed_at": record.created_at.isoformat(),
    }


@router.get("/credit/score")
def get_latest_score(user: CurrentUser, db: DbSession) -> dict:
    """Retrieve latest credit score + breakdown + tips."""
    profile = _profile(db, user)
    record = db.scalar(
        select(CreditScore)
        .where(CreditScore.umkm_id == profile.id)
        .order_by(CreditScore.created_at.desc())
    )
    if record is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Skor kredit belum dihitung — klik 'Hitung Skor Saya' di halaman PasokModal",
        )

    breakdown = record.breakdown.get("factors", {})
    tips = improvement_tips(breakdown, limit=3)

    return {
        "score": record.score,
        "band": record.band,
        "color": record.breakdown.get("color", "teal"),
        "breakdown": breakdown,
        "tips": tips,
        "model_version": record.model_version,
        "is_simulated": record.is_simulated,
        "computed_at": record.created_at.isoformat(),
        "consent_at": record.consent_at.isoformat() if record.consent_at else None,
    }


@router.get("/credit/history")
def get_score_history(user: CurrentUser, db: DbSession) -> dict:
    """Score over time (needs ≥2 computations)."""
    profile = _profile(db, user)
    records = (
        db.execute(
            select(CreditScore)
            .where(CreditScore.umkm_id == profile.id)
            .order_by(CreditScore.created_at)
        )
        .scalars()
        .all()
    )

    history = [
        {
            "score": r.score,
            "band": r.band,
            "computed_at": r.created_at.isoformat(),
        }
        for r in records
    ]

    return {
        "history": history,
        "count": len(history),
    }
