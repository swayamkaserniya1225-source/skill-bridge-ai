from __future__ import annotations

from difflib import SequenceMatcher

from ..config import settings

# rough learning effort in hours (drives w4*effort + week-by-week plan)
EFFORT_HOURS: dict[str, int] = {
    "Python": 40, "SQL": 30, "Java": 60, "JavaScript": 45, "TypeScript": 30,
    "React": 40, "Node.js": 40, "Docker": 25, "Kubernetes": 45, "AWS": 50,
    "Azure": 50, "GCP": 50, "Terraform": 35, "CI/CD": 25, "Git": 12, "Linux": 30,
    "Machine Learning": 80, "Deep Learning": 90, "NLP": 70, "LLM": 50,
    "Generative AI": 45, "MLOps": 60, "TensorFlow": 60, "PyTorch": 60,
    "Pandas": 25, "NumPy": 20, "Scikit-learn": 45, "Spark": 55, "Tableau": 25,
    "Power BI": 25, "Excel": 20, "REST API": 20, "Microservices": 35,
}

RESOURCES: dict[str, list[dict]] = {
    "Python": [{"title": "Python for Everybody (free)", "url": "https://www.py4e.com/", "level": "beginner", "is_free": True}],
    "SQL": [{"title": "SQLBolt (free)", "url": "https://sqlbolt.com/", "level": "beginner", "is_free": True}],
    "Docker": [{"title": "Docker Getting Started", "url": "https://docs.docker.com/get-started/", "level": "beginner", "is_free": True}],
    "Kubernetes": [{"title": "Kubernetes Basics", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "level": "intermediate", "is_free": True}],
    "AWS": [{"title": "AWS Skill Builder (free tier)", "url": "https://skillbuilder.aws/", "level": "beginner", "is_free": True}],
    "Machine Learning": [{"title": "ML Crash Course (Google, free)", "url": "https://developers.google.com/machine-learning/crash-course", "level": "intermediate", "is_free": True}],
    "React": [{"title": "React Docs Tutorial", "url": "https://react.dev/learn", "level": "beginner", "is_free": True}],
}


def _fit(skill: str, user_skills: list[str]) -> float:
    best = 0.0
    for u in user_skills:
        r = SequenceMatcher(None, u.lower(), skill.lower()).ratio()
        if u.lower() in skill.lower() or skill.lower() in u.lower():
            r = max(r, 0.7)
        best = max(best, r)
    return round(best * 100, 1)


def rank_skills(user_skills: list[str], gap: dict, current_score: float, required: list[dict]) -> list[dict]:
    total_w = sum(s.get("share_pct", 0) for s in required) or 1
    ranked = []
    for m in gap["missing"]:
        demand = m.get("share_pct", 0)
        fit = _fit(m["skill"], user_skills)
        gap_impact = round(100 * m.get("share_pct", 0) / total_w, 1)
        effort_h = EFFORT_HOURS.get(m["skill"], 40)
        effort = min(100, effort_h)  # normalize
        score = (
            settings.W_DEMAND * demand
            + settings.W_FIT * fit
            + settings.W_GAP_IMPACT * gap_impact
            - settings.W_EFFORT * effort
        )
        ranked.append({
            "skill": m["skill"], "share_pct": demand,
            "fit": fit, "gap_impact": gap_impact,
            "effort_hours": effort_h,
            "score": round(score, 1),
            "reason": f"Covers {gap_impact}% of the gap; seen in {demand}% of {m.get('n_postings', '') or 'target'} postings.",
            "resources": RESOURCES.get(m["skill"], [
                {"title": f"Learn {m['skill']} (docs + practice)", "url": "https://roadmap.sh/", "level": "beginner", "is_free": True}
            ]),
        })
    ranked.sort(key=lambda d: d["score"], reverse=True)
    return ranked


def weekly_plan(ranked: list[dict], hours_per_week: int = 6) -> list[dict]:
    plan, week = [], 1
    for r in ranked[:6]:
        weeks = max(1, round(r["effort_hours"] / max(1, hours_per_week)))
        plan.append({"weeks": f"Week {week}-{week + weeks - 1}", "skill": r["skill"], "hours": r["effort_hours"]})
        week += weeks
    return plan
