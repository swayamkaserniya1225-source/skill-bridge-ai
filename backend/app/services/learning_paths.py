"""Basics-first combined learning paths: prerequisites + job tracks."""
from __future__ import annotations

# skill -> list of prerequisite skills (must learn these first)
PREREQS: dict[str, list[str]] = {
    "JavaScript": ["Git"],
    "TypeScript": ["JavaScript"],
    "React": ["JavaScript"],
    "Angular": ["JavaScript", "TypeScript"],
    "Node.js": ["JavaScript"],
    "Django": ["Python"],
    "Flask": ["Python"],
    "FastAPI": ["Python"],
    "Pandas": ["Python"],
    "NumPy": ["Python"],
    "Scikit-learn": ["Python", "Pandas"],
    "TensorFlow": ["Python", "Machine Learning"],
    "PyTorch": ["Python", "Machine Learning"],
    "Machine Learning": ["Python", "SQL"],
    "Deep Learning": ["Machine Learning"],
    "NLP": ["Python", "Machine Learning"],
    "LLM": ["Python", "NLP"],
    "Generative AI": ["Python", "LLM"],
    "MLOps": ["Machine Learning", "Docker"],
    "Kubernetes": ["Docker"],
    "Terraform": ["AWS", "Linux"],
    "CI/CD": ["Git", "Docker"],
    "Jenkins": ["Git", "CI/CD"],
    "Microservices": ["REST API", "Docker"],
    "GraphQL": ["REST API"],
    "Spark": ["Python", "SQL"],
    "Airflow": ["Python", "SQL"],
    "Tableau": ["Excel", "SQL"],
    "Power BI": ["Excel", "SQL"],
    "Snowflake": ["SQL"],
    "PostgreSQL": ["SQL"],
    "MySQL": ["SQL"],
    "MongoDB": ["SQL"],
    "Spring Boot": ["Java"],
    ".NET": ["C#"],
}

# role keyword -> ordered job track (simple-job focused: basics first)
JOB_TRACKS: dict[str, list[str]] = {
    "data analyst": ["Excel", "SQL", "Tableau", "Power BI", "Python", "Pandas"],
    "frontend": ["Git", "JavaScript", "TypeScript", "React", "REST API"],
    "backend": ["Git", "Linux", "Python", "SQL", "REST API", "Docker", "AWS"],
    "software": ["Git", "Python", "SQL", "REST API", "Docker", "AWS"],
    "devops": ["Linux", "Git", "Docker", "Kubernetes", "CI/CD", "AWS", "Terraform"],
    "data scientist": ["Python", "SQL", "Pandas", "NumPy", "Machine Learning", "Scikit-learn", "Tableau"],
    "ml engineer": ["Python", "SQL", "Machine Learning", "Scikit-learn", "Deep Learning", "Docker", "MLOps"],
    "default": ["Git", "Python", "SQL", "REST API", "Docker"],
}


def _track_for_role(role: str) -> list[str]:
    r = (role or "").lower()
    for key, track in JOB_TRACKS.items():
        if key != "default" and key in r:
            return track
    return JOB_TRACKS["default"]


def _depth(skill: str, seen: set[str] | None = None) -> int:
    seen = seen or set()
    if skill in seen:
        return 0
    seen.add(skill)
    pres = PREREQS.get(skill, [])
    if not pres:
        return 0
    return 1 + max([_depth(p, set(seen)) for p in pres], default=0)


def build_path(user_skills: list[str], ranked: list[dict], role: str) -> dict:
    """Combine missing skills into basics-first phases for one target job."""
    have = {s.lower() for s in user_skills}
    track = _track_for_role(role)
    # keep ranked order for scoring, but basics (low depth) first within phases
    missing = [r["skill"] for r in ranked]
    # add track basics the user lacks even if not top-ranked (so path is complete)
    for t in track:
        if t.lower() not in have and t not in missing:
            missing.append(t)
    ordered = sorted(missing, key=lambda s: (_depth(s), track.index(s) if s in track else 99))
    phases: dict[str, list[dict]] = {"Basics 🌱": [], "Core 🛠": [], "Job-ready 🚀": []}
    for s in ordered[:9]:
        rec = next((r for r in ranked if r["skill"] == s), None)
        info = {
            "skill": s,
            "hours": rec["effort_hours"] if rec else 30,
            "needs_first": [p for p in PREREQS.get(s, []) if p.lower() not in have],
            "reason": rec["reason"] if rec else f"Part of the {role} track.",
        }
        d = _depth(s)
        if d == 0:
            phases["Basics 🌱"].append(info)
        elif d == 1:
            phases["Core 🛠"].append(info)
        else:
            phases["Job-ready 🚀"].append(info)
    total_h = sum(i["hours"] for ph in phases.values() for i in ph)
    return {
        "role": role,
        "track": track,
        "phases": [{"phase": k, "steps": v} for k, v in phases.items() if v],
        "total_hours": total_h,
        "weeks_at_6h": round(total_h / 6, 1),
        "note": f"Learn top→bottom: basics first, then combined. ~{total_h}h total ≈ {round(total_h/6,1)} weeks at 6h/week.",
    }
