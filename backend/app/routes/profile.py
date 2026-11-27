from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Header, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Profile, ProfileSkill, Skill, User
from ..schemas import ProfileManualIn, SkillsUpdateIn
from ..services.resume_parser import extract_text
from ..services.skill_extractor import canonicalize, extract_skills

router = APIRouter(prefix="/api/v1/profile", tags=["profile"])


def current_user(x_user_id: str | None, db: Session) -> User:
    uid = (x_user_id or "").strip() or str(uuid.uuid4())
    user = db.get(User, uid)
    if not user:
        user = User(id=uid)
        db.add(user)
        db.commit()
    return user


def _save_profile(db: Session, user_id: str, source: str, raw_text: str, names: list[str]) -> dict:
    pid = str(uuid.uuid4())
    db.add(Profile(id=pid, user_id=user_id, source=source, raw_text=raw_text[:20000]))
    by_name = {s.name.lower(): s for s in db.query(Skill).all()}
    # auto-create unknown skills so manual input is never blocked
    for raw in dict.fromkeys([canonicalize(n) for n in names if n.strip()]):
        if raw.lower() not in by_name:
            s = Skill(name=raw, category="general")
            db.add(s)
            db.flush()
            by_name[raw.lower()] = s
    for raw in dict.fromkeys([canonicalize(n) for n in names if n.strip()]):
        s = by_name[raw.lower()]
        db.add(ProfileSkill(profile_id=pid, skill_id=s.id, evidence=raw_text[:160]))
    db.commit()
    return {"profile_id": pid, "skills": sorted({canonicalize(n) for n in names if n.strip()})}


@router.post("/manual")
def create_manual(body: ProfileManualIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    user = current_user(x_user_id, db)
    auto = [d["name"] for d in extract_skills(body.text)]
    names = list(dict.fromkeys([*body.skills, *auto]))
    out = _save_profile(db, user.id, "manual", body.text, names)
    return {**out, "user_id": user.id}


@router.post("/resume")
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    user = current_user(x_user_id, db)
    data = await file.read()
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File too large (max {settings.MAX_UPLOAD_MB} MB)")
    try:
        text = extract_text(file.filename or "", data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not text.strip():
        raise HTTPException(400, "Could not extract text from file")
    names = [d["name"] for d in extract_skills(text)]
    out = _save_profile(db, user.id, "resume", text, names)
    evidence = {d["name"]: d["evidence"] for d in extract_skills(text)}
    return {**out, "user_id": user.id, "evidence": evidence}


@router.put("/{profile_id}/skills")
def update_skills(profile_id: str, body: SkillsUpdateIn, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    user = current_user(x_user_id, db)
    prof = db.query(Profile).filter(Profile.id == profile_id, Profile.user_id == user.id).first()
    if not prof:
        raise HTTPException(404, "Profile not found")
    db.query(ProfileSkill).filter(ProfileSkill.profile_id == profile_id).delete()
    by_name = {s.name.lower(): s for s in db.query(Skill).all()}
    for raw in dict.fromkeys([canonicalize(n) for n in body.skills if n.strip()]):
        if raw.lower() not in by_name:
            s = Skill(name=raw, category="general")
            db.add(s)
            db.flush()
            by_name[raw.lower()] = s
        db.add(ProfileSkill(profile_id=profile_id, skill_id=by_name[raw.lower()].id))
    db.commit()
    return {"profile_id": profile_id, "skills": body.skills}


@router.get("/{profile_id}")
def get_profile(profile_id: str, db: Session = Depends(get_db), x_user_id: str | None = Header(default=None)):
    user = current_user(x_user_id, db)
    prof = db.query(Profile).filter(Profile.id == profile_id, Profile.user_id == user.id).first()
    if not prof:
        raise HTTPException(404, "Profile not found")
    rows = db.query(Skill.name).join(ProfileSkill, ProfileSkill.skill_id == Skill.id).filter(ProfileSkill.profile_id == profile_id).all()
    return {"profile_id": prof.id, "source": prof.source, "skills": [r[0] for r in rows]}
