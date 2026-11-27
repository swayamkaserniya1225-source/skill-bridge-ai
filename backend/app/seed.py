from __future__ import annotations

import csv
from pathlib import Path

from .db import SessionLocal
from .models import Company, LearningResource, Skill, SkillAlias
from .services.recommender import RESOURCES
from .services.skill_extractor import ALIASES, CATEGORIES, SKILLS


def seed():
    db = SessionLocal()
    try:
        if db.query(Skill).count() == 0:
            for name in SKILLS:
                s = Skill(name=name, category=CATEGORIES.get(name, "general"))
                db.add(s)
            db.flush()
            by_name = {s.name: s.id for s in db.query(Skill).all()}
            for canon, aliases in ALIASES.items():
                for a in aliases:
                    db.add(SkillAlias(skill_id=by_name[canon], alias=a))
            # learning resources
            for skill, items in RESOURCES.items():
                sid = by_name.get(skill)
                if sid:
                    for it in items:
                        db.add(LearningResource(skill_id=sid, **it))
        if db.query(Company).count() == 0:
            csv_path = Path(__file__).resolve().parents[2].joinpath("skill-bridge-ai-base/tools/brochures/companies.csv")
            names: list[str] = []
            if csv_path.exists():
                with open(csv_path, encoding="utf-8") as f:
                    for row in csv.reader(f):
                        if row and row[0].strip() and row[0].strip().lower() != "company":
                            names.append(row[0].strip())
            for n in dict.fromkeys(names):
                db.add(Company(name=n))
        db.commit()
    finally:
        db.close()
