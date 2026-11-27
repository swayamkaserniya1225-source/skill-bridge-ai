from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Company, Profile, ProfileSkill, Skill, User
from ..schemas import AnalyzeIn, ChatIn, RecommendIn, ReportIn, WhatIfIn
from ..services.company_profile import get_company_profile
from ..services.gap_analysis import compute_gap
from ..services.mentor import LLMClient, build_context
from ..services.readiness import readiness_score
from ..services.learning_paths import build_path
from ..services.recommender import rank_skills, weekly_plan
from ..services.report_builder import build_pdf
from ..models import ChatMessage, ChatSession, Report

router = APIRouter(prefix="/api/v1", tags=["analysis"])


def _resolve_company(db: Session, company_id: int | None, company: str | None) -> str:
    if company_id:
        c = db.get(Company, company_id)
        if c:
            return c.name
    return (company or "General").strip() or "General"


def _user_skills(db: Session, profile_id: str, user_id: str) -> list[str]:
    prof = db.query(Profile).filter(Profile.id == profile_id, Profile.user_id == user_id).first()
    if not prof:
        raise HTTPException(404, "Profile not found")
    rows = db.query(Skill.name).join(ProfileSkill, ProfileSkill.skill_id == Skill.id).filter(ProfileSkill.profile_id == profile_id).all()
    return [r[0] for r in rows]


def _analysis(db: Session, profile_id: str, user_id: str, company_name: str, role: str) -> dict:
    skills = _user_skills(db, profile_id, user_id)
    prof = get_company_profile(company_name, role)
    gap = compute_gap(skills, prof["skills"])
    readiness = readiness_score(gap)
    return {"user_skills": skills, **prof, "gap": gap, "readiness": readiness}


@router.post("/analyze")
def analyze(body: AnalyzeIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    uid = (x_user_id or "").strip()
    if not uid:
        raise HTTPException(400, "Missing X-User-Id header")
    company_name = _resolve_company(db, body.company_id, body.company)
    return {"profile_id": body.profile_id, "company": company_name, "role": body.role,
            **_analysis(db, body.profile_id, uid, company_name, body.role)}


@router.post("/recommend")
def recommend(body: RecommendIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    uid = (x_user_id or "").strip()
    if not uid:
        raise HTTPException(400, "Missing X-User-Id header")
    company_name = _resolve_company(db, body.company_id, body.company)
    a = _analysis(db, body.profile_id, uid, company_name, body.role)
    ranked = rank_skills(a["user_skills"], a["gap"], a["readiness"]["score"], a["skills"])
    path = build_path(a["user_skills"], ranked, body.role)
    return {**a, "recommendations": ranked, "plan": weekly_plan(ranked), "learning_path": path}


@router.post("/whatif")
def whatif(body: WhatIfIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    uid = (x_user_id or "").strip()
    if not uid:
        raise HTTPException(400, "Missing X-User-Id header")
    company_name = _resolve_company(db, body.company_id, body.company)
    a = _analysis(db, body.profile_id, uid, company_name, body.role)
    new_skills = list(dict.fromkeys([*a["user_skills"], *body.add_skills]))
    gap2 = compute_gap(new_skills, a["skills"])
    r2 = readiness_score(gap2)
    return {"old_score": a["readiness"]["score"], "new_score": r2["score"],
            "delta": round(r2["score"] - a["readiness"]["score"], 1), "gap": gap2}


@router.post("/chat")
def chat(body: ChatIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    uid = (x_user_id or "").strip() or str(uuid.uuid4())
    db_user = db.get(User, uid)
    if not db_user:
        db.add(User(id=uid))
        db.commit()
    sid = body.session_id or str(uuid.uuid4())
    if not db.get(ChatSession, sid):
        db.add(ChatSession(id=sid, user_id=uid, profile_id=body.profile_id))
        db.commit()
    history = db.query(ChatMessage).filter(ChatMessage.session_id == sid).order_by(ChatMessage.id.desc()).limit(10).all()
    hist = [{"role": m.role, "content": m.content} for m in reversed(history)]

    ctx = ""
    if body.profile_id and body.role:
        company_name = _resolve_company(db, body.company_id, body.company)
        try:
            a = _analysis(db, body.profile_id, uid, company_name, body.role)
            ranked = rank_skills(a["user_skills"], a["gap"], a["readiness"]["score"], a["skills"])
            ctx = build_context(a["user_skills"], company_name, body.role, a["gap"], ranked, a["salary"])
        except HTTPException:
            ctx = "CONTEXT: no profile data (profile not found for this user)."
    messages = [{
        "role": "system",
        "content": (
            "You are Skill Bridge AI mentor - a warm senior who guides careers. "
            "Talk like a helpful human, not a template: short paragraphs, simple "
            "everyday words, natural flow. Use a small table or a few bullets only "
            "when comparing things or listing steps - never force every answer into "
            "one shape. You can discuss ANY career/tech/company topic in depth. "
            "Rules: (1) when the user asks about THEIR readiness, salary, gaps or "
            "recommendations, use ONLY the tool data below, never invent numbers; "
            "label salary approximate with source/date; (2) for general topics "
            "(e.g. 'what is Kubernetes', 'ML vs web dev', future job trends, "
            "interview prep), answer freely from your full knowledge; "
            "(3) end with at most one natural follow-up question. "
            "Tool data: " + ctx
        ),
    }]
    messages += hist + [{"role": "user", "content": body.message}]
    answer = LLMClient().complete(messages)
    db.add(ChatMessage(session_id=sid, role="user", content=body.message))
    db.add(ChatMessage(session_id=sid, role="assistant", content=answer, tool_calls_json='["compute_gap","recommend_skills"]'))
    db.commit()
    return {"session_id": sid, "answer": answer, "how": "tools: get_profile, get_company_profile, compute_gap, recommend_skills"}


@router.post("/reports")
def create_report(body: ReportIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    uid = (x_user_id or "").strip()
    if not uid:
        raise HTTPException(400, "Missing X-User-Id header")
    company_name = _resolve_company(db, body.company_id, body.company)
    role = body.role or "Software Engineer"
    a = _analysis(db, body.profile_id, uid, company_name, role)
    ranked = rank_skills(a["user_skills"], a["gap"], a["readiness"]["score"], a["skills"])
    path = build_pdf(body.type, {"profile_id": body.profile_id, "role": role, "company": company_name,
                                 "score": a["readiness"]["score"], "model": a["readiness"]["model"],
                                 "gap": a["gap"], "recommendations": ranked,
                                 "source": a["source"], "updated_on": a["updated_on"]})
    rid = str(uuid.uuid4())
    db.add(Report(id=rid, profile_id=body.profile_id, type=body.type, file_path=path))
    db.commit()
    return {"report_id": rid}


@router.get("/reports/{report_id}/download")
def download_report(report_id: str, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse

    r = db.get(Report, report_id)
    if not r:
        raise HTTPException(404, "Report not found")
    return FileResponse(r.file_path, media_type="application/pdf", filename=f"{r.type}.pdf")


@router.get("/health")
def health():
    return {"ok": True, "multi_user": True}
