"""Export Readiness Assessment engine (docs/plan/09).

Transparent rubric scoring over the committed questionnaire (export_content),
blended with optional on-platform signals: sales-consistency months
(Kapasitas Produksi) and the PasokModal score (Kesiapan Finansial), each at
SIGNAL_WEIGHT. Stored dimension/total scores are authoritative; gap analysis,
timeline and market references are derived on read so knowledge-base updates
reach existing assessments. This is a SELF-assessment — never a certification.
"""

import math
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CreditScore, ExportAssessment, SalesRecord, UmkmProfile, User
from app.services.export_content import (
    BANDS,
    DEFAULT_MARKETS,
    DIMENSIONS,
    MARKET_NOTE,
    MARKET_REFERENCES,
    QUESTIONNAIRE_VERSION,
    QUESTIONS,
    RECOMMENDATIONS,
    SIGNAL_WEIGHT,
    TIMELINE_RULES,
)

AnswerValue = str | list[str]

_QUESTIONS_BY_ID = {q["id"]: q for q in QUESTIONS}


def questionnaire_payload() -> dict:
    """Question structure for the UI — rubric points intentionally not exposed."""
    sections = []
    for key, (label, weight) in DIMENSIONS.items():
        sections.append(
            {
                "key": key,
                "label": label,
                "weight": weight,
                "questions": [
                    {
                        "id": q["id"],
                        "type": q["type"],
                        "text": q["text"],
                        "options": [{"id": o["id"], "label": o["label"]} for o in q["options"]],
                    }
                    for q in QUESTIONS
                    if q["dimension"] == key
                ],
            }
        )
    return {"version": QUESTIONNAIRE_VERSION, "sections": sections}


def validate_answers(answers: dict[str, Any]) -> list[dict]:
    """Indonesian, per-question error messages (empty list = valid)."""
    errors: list[dict] = []
    for qid in answers:
        if qid not in _QUESTIONS_BY_ID:
            errors.append({"question": qid, "message": "Pertanyaan tidak dikenal"})
    for q in QUESTIONS:
        qid = q["id"]
        option_ids = {o["id"] for o in q["options"]}
        if qid not in answers:
            errors.append({"question": qid, "message": "Pertanyaan belum dijawab"})
            continue
        value = answers[qid]
        if q["type"] == "single":
            if not isinstance(value, str) or value not in option_ids:
                errors.append({"question": qid, "message": "Pilihan tidak valid"})
        else:  # multi
            if (
                not isinstance(value, list)
                or any(not isinstance(v, str) or v not in option_ids for v in value)
                or len(set(value)) != len(value)
            ):
                errors.append({"question": qid, "message": "Pilihan checklist tidak valid"})
    return errors


def _questionnaire_scores(answers: dict[str, AnswerValue]) -> dict[str, float]:
    """Per-dimension rubric score 0–100 (earned/max points)."""
    earned: dict[str, float] = {key: 0.0 for key in DIMENSIONS}
    max_points: dict[str, float] = {key: 0.0 for key in DIMENSIONS}
    for q in QUESTIONS:
        dim = q["dimension"]
        points_by_option = {o["id"]: o["points"] for o in q["options"]}
        if q["type"] == "single":
            max_points[dim] += max(points_by_option.values())
            earned[dim] += points_by_option[answers[q["id"]]]
        else:
            max_points[dim] += sum(points_by_option.values())
            earned[dim] += sum(points_by_option[v] for v in answers[q["id"]])
    return {key: 100.0 * earned[key] / max_points[key] for key in DIMENSIONS}


def sales_consistency_signal(months: int) -> float | None:
    """Track-record ladder from distinct sales months; None = no data, no blend."""
    if months >= 6:
        return 100.0
    if months >= 3:
        return 60.0
    if months >= 1:
        return 30.0
    return None


def _blend(questionnaire: float, signal: float | None) -> float:
    if signal is None:
        return questionnaire
    return questionnaire * (1 - SIGNAL_WEIGHT) + signal * SIGNAL_WEIGHT


def score_band(total: int) -> tuple[str, str]:
    for cutoff, label, color in BANDS:
        if total >= cutoff:
            return label, color
    return BANDS[-1][1], BANDS[-1][2]


def compute_scores(
    answers: dict[str, AnswerValue],
    *,
    sales_months: int = 0,
    credit_score: int | None = None,
) -> dict:
    """Pure scoring core: dimension scores (signal-blended), total, band."""
    q_scores = _questionnaire_scores(answers)
    dim_scores = dict(q_scores)
    dim_scores["kapasitas"] = _blend(q_scores["kapasitas"], sales_consistency_signal(sales_months))
    dim_scores["finansial"] = _blend(
        q_scores["finansial"], float(credit_score) if credit_score is not None else None
    )
    total = round(sum(dim_scores[key] * weight for key, (_, weight) in DIMENSIONS.items()))
    label, color = score_band(total)
    return {
        "dim_scores": {key: round(value, 1) for key, value in dim_scores.items()},
        "total": total,
        "band_label": label,
        "band_color": color,
        "signals": {"sales_months": sales_months, "credit_score": credit_score},
    }


def _dimension_status(score: float) -> tuple[str, str]:
    """(status key, Indonesian priority label) per docs/plan/09 gap ladder."""
    if score < 40:
        return "prioritas_tinggi", "Prioritas Tinggi"
    if score < 60:
        return "prioritas_sedang", "Prioritas Sedang"
    if score < 80:
        return "dalam_progres", "Dalam Progres"
    return "siap", "Siap"


def build_timeline(answers: dict[str, AnswerValue]) -> dict:
    """Outstanding-item estimate. months = longest item (+1 buffer if ≥3 items)."""
    items = []
    for rule in TIMELINE_RULES:
        answer = answers.get(rule["question"])
        if "missing_option" in rule:
            if isinstance(answer, list) and rule["missing_option"] not in answer:
                items.append({"item": rule["item"], "months": rule["months"]})
        elif answer == rule.get("single_answer"):
            items.append({"item": rule["item"], "months": rule["months"]})
    months = 0
    if items:
        months = math.ceil(max(i["months"] for i in items) + (1 if len(items) >= 3 else 0))
    return {
        "months": months,
        "items": items,
        "note": "Estimasi berdasarkan durasi layanan yang dipublikasikan; item diurus paralel.",
    }


def market_reference(category: str | None) -> dict:
    lowered = (category or "").lower()
    for ref in MARKET_REFERENCES:
        if any(keyword in lowered for keyword in ref["keywords"]):
            return {
                "category_label": ref["category_label"],
                "items": ref["items"],
                "note": MARKET_NOTE,
            }
    return {**DEFAULT_MARKETS, "note": MARKET_NOTE}


def _data_used(signals: dict) -> list[dict]:
    months = signals.get("sales_months") or 0
    credit = signals.get("credit_score")
    entries = [
        {
            "item": "Jawaban kuesioner (18 pertanyaan)",
            "status": "used",
            "detail": "Sumber utama skor — rubrik penilaian tersedia di repositori",
        }
    ]
    if months >= 1:
        entries.append(
            {
                "item": "Konsistensi penjualan (PasokTarget)",
                "status": "used",
                "detail": f"{months} bulan data penjualan — bonus dimensi kapasitas",
            }
        )
    else:
        entries.append(
            {
                "item": "Konsistensi penjualan (PasokTarget)",
                "status": "absent",
                "detail": "Belum ada data penjualan — bonus kapasitas tidak dipakai",
            }
        )
    if credit is not None:
        entries.append(
            {
                "item": "Skor kredit (PasokModal)",
                "status": "used",
                "detail": f"Skor {credit} dipakai sebagai sinyal dimensi finansial",
            }
        )
    else:
        entries.append(
            {
                "item": "Skor kredit (PasokModal)",
                "status": "absent",
                "detail": "Belum ada skor PasokModal — sinyal finansial tidak dipakai",
            }
        )
    return entries


def serialize_assessment(assessment: ExportAssessment, category: str | None) -> dict:
    stored = assessment.dim_scores
    scores: dict[str, float] = stored.get("scores", {})
    signals: dict = stored.get("signals", {})

    dimensions = []
    gaps = []
    strengths = []
    for key, (label, weight) in DIMENSIONS.items():
        score = float(scores.get(key, 0.0))
        status, priority_label = _dimension_status(score)
        dimensions.append(
            {
                "key": key,
                "label": label,
                "weight": weight,
                "score": score,
                "status": status,
            }
        )
        if score >= 80:
            strengths.append({"key": key, "label": label, "score": score})
        else:
            kb = RECOMMENDATIONS[key]
            gaps.append(
                {
                    "key": key,
                    "label": label,
                    "score": score,
                    "status": status,
                    "priority": priority_label,
                    "summary": kb["summary"],
                    "links": kb["links"],
                }
            )
    gaps.sort(key=lambda g: g["score"])

    label, color = score_band(assessment.total_score)
    return {
        "version": assessment.version,
        "is_self_assessment": True,
        "total": assessment.total_score,
        "band": {"label": label, "color": color},
        "created_at": assessment.created_at.isoformat(),
        "answers": assessment.answers,
        "dimensions": dimensions,
        "gaps": gaps,
        "strengths": strengths,
        "timeline": build_timeline(assessment.answers),
        "markets": market_reference(category),
        "data_used": _data_used(signals),
    }


def _sales_months(db: Session, umkm_id: uuid.UUID) -> int:
    dates = db.scalars(select(SalesRecord.sale_date).where(SalesRecord.umkm_id == umkm_id)).all()
    return len({(d.year, d.month) for d in dates})


def _latest_credit_score(db: Session, umkm_id: uuid.UUID) -> int | None:
    score = db.scalar(
        select(CreditScore.score)
        .where(CreditScore.umkm_id == umkm_id)
        .order_by(CreditScore.created_at.desc())
        .limit(1)
    )
    return int(score) if score is not None else None


def run_assessment(db: Session, user: User, answers: dict[str, AnswerValue]) -> ExportAssessment:
    """Fetch platform signals, score, persist. Answers must be pre-validated."""
    profile = db.scalar(select(UmkmProfile).where(UmkmProfile.user_id == user.id))
    sales_months = _sales_months(db, profile.id) if profile else 0
    credit_score = _latest_credit_score(db, profile.id) if profile else None

    result = compute_scores(answers, sales_months=sales_months, credit_score=credit_score)
    assessment = ExportAssessment(
        user_id=user.id,
        version=QUESTIONNAIRE_VERSION,
        answers=answers,
        dim_scores={"scores": result["dim_scores"], "signals": result["signals"]},
        total_score=result["total"],
        band=result["band_label"],
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment
