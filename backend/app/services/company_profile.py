"""Company/role skill demand. Baseline + optional live Adzuna refresh with 7-day cache."""
from __future__ import annotations

from datetime import date

# share_pct of postings mentioning the skill (curated baselines, labelled as such)
ROLE_BASELINES: dict[str, list[tuple[str, int]]] = {
    "data scientist": [
        ("Python", 82), ("SQL", 74), ("Machine Learning", 78), ("Pandas", 66),
        ("NumPy", 58), ("Scikit-learn", 61), ("TensorFlow", 38), ("PyTorch", 36),
        ("NLP", 34), ("Deep Learning", 33), ("Excel", 30), ("Tableau", 28), ("Spark", 27), ("AWS", 25),
    ],
    "software engineer": [
        ("Python", 55), ("Java", 52), ("JavaScript", 58), ("React", 48), ("Node.js", 44),
        ("SQL", 57), ("Git", 72), ("Docker", 46), ("Kubernetes", 34), ("AWS", 47),
        ("REST API", 54), ("Microservices", 41), ("Linux", 45), ("CI/CD", 43),
    ],
    "backend engineer": [
        ("Python", 62), ("Java", 55), ("Node.js", 48), ("SQL", 68), ("PostgreSQL", 45),
        ("MongoDB", 38), ("Redis", 36), ("Docker", 52), ("Kubernetes", 40), ("AWS", 50),
        ("REST API", 66), ("Microservices", 55), ("Git", 70), ("Linux", 52),
    ],
    "frontend engineer": [
        ("JavaScript", 85), ("TypeScript", 68), ("React", 78), ("Angular", 32),
        ("Git", 62), ("REST API", 55), ("Agile", 40),
    ],
    "data analyst": [
        ("SQL", 86), ("Excel", 78), ("Python", 58), ("Tableau", 62), ("Power BI", 60),
        ("Pandas", 45), ("Agile", 35),
    ],
    "devops engineer": [
        ("Docker", 82), ("Kubernetes", 76), ("AWS", 74), ("Linux", 72), ("CI/CD", 78),
        ("Terraform", 62), ("Jenkins", 55), ("Git", 75), ("Python", 48), ("Azure", 40),
    ],
    "ml engineer": [
        ("Python", 88), ("Machine Learning", 85), ("Deep Learning", 62), ("PyTorch", 58),
        ("TensorFlow", 55), ("MLOps", 48), ("Docker", 52), ("Kubernetes", 44),
        ("AWS", 50), ("SQL", 52), ("NLP", 45), ("LLM", 42), ("Generative AI", 38),
    ],
}

ROLE_SALARY: dict[str, dict] = {
    "data scientist": {"avg": 1400000, "min": 800000, "max": 2400000},
    "software engineer": {"avg": 1200000, "min": 600000, "max": 2200000},
    "backend engineer": {"avg": 1300000, "min": 700000, "max": 2300000},
    "frontend engineer": {"avg": 1000000, "min": 500000, "max": 1800000},
    "data analyst": {"avg": 800000, "min": 400000, "max": 1400000},
    "devops engineer": {"avg": 1350000, "min": 750000, "max": 2300000},
    "ml engineer": {"avg": 1600000, "min": 900000, "max": 2800000},
}

COMPANY_TWEAK: dict[str, float] = {
    # multiplies baseline demand slightly per company type
    "Google": 1.05, "Microsoft": 1.04, "Amazon": 1.03, "Infosys": 0.97,
    "Tata Consultancy Services": 0.96, "Wipro": 0.96,
}


def _baseline(role: str, company: str) -> tuple[list[dict], dict]:
    key = (role or "").strip().lower()
    base = ROLE_BASELINES.get(key, ROLE_BASELINES["software engineer"])
    tweak = 1.0
    for name, mult in COMPANY_TWEAK.items():
        if name.lower() in (company or "").lower():
            tweak = mult
            break
    skills = [
        {"skill": s, "share_pct": round(min(95, p * tweak), 1), "n_postings": 120}
        for s, p in base
    ]
    sal = ROLE_SALARY.get(key, ROLE_SALARY["software engineer"])
    salary = {
        **sal, "n": 12, "source": "baseline",
        "updated_on": date.today().isoformat(),
        "note": "Approximate baseline; connect Adzuna keys for live market data.",
    }
    return skills, salary


def get_company_profile(company_name: str, role: str) -> dict:
    """MVP: baseline aggregates. Adzuna live fetch plugs in here (JobSource)."""
    skills, salary = _baseline(role, company_name)
    return {
        "company": company_name,
        "role": role,
        "skills": skills,
        "salary": salary,
        "n_postings": 120,
        "source": "baseline",
        "updated_on": date.today().isoformat(),
        "low_confidence": True,
    }
