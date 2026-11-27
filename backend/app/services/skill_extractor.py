"""Shared skill vocabulary (same list as tools/brochures generator)."""
from __future__ import annotations

import re

SKILLS: list[str] = [
    "Python", "SQL", "Java", "JavaScript", "TypeScript", "C++", "C#", "Golang",
    "Scala", "R", "React", "Angular", "Node.js", "Django", "Flask", "FastAPI",
    "Spring Boot", ".NET", "AWS", "Azure", "GCP", "Docker", "Kubernetes",
    "Terraform", "Git", "Linux", "CI/CD", "Jenkins", "Kafka", "Spark", "Hadoop",
    "Airflow", "Snowflake", "Tableau", "Power BI", "Excel", "Pandas", "NumPy",
    "Scikit-learn", "TensorFlow", "PyTorch", "Keras", "NLP", "Computer Vision",
    "Machine Learning", "Deep Learning", "LLM", "Generative AI", "MLOps",
    "Data Engineering", "MongoDB", "PostgreSQL", "MySQL", "Redis", "REST API",
    "GraphQL", "Microservices", "Agile", "Selenium", "Cybersecurity", "SAP",
    "Salesforce", "ServiceNow",
]

ALIASES: dict[str, list[str]] = {
    "Scikit-learn": ["sklearn", "scikit learn"],
    "Kubernetes": ["k8s"],
    "Generative AI": ["genai", "gen ai"],
    "Golang": ["go lang"],
    "Machine Learning": ["ml engineer"],
    "REST API": ["restful", "rest apis"],
    "Node.js": ["nodejs", "node js"],
}

CATEGORIES: dict[str, str] = {
    "Python": "language", "SQL": "data", "Java": "language", "JavaScript": "language",
    "Machine Learning": "ml", "Deep Learning": "ml", "NLP": "ml", "LLM": "ml",
    "Generative AI": "ml", "Docker": "devops", "Kubernetes": "devops", "AWS": "cloud",
    "Azure": "cloud", "GCP": "cloud",
}

CASE_SENSITIVE = {"R", "SAP", "NLP", "LLM", "AWS", "GCP"}
_LB, _LA = r"(?<![A-Za-z0-9+#.&])", r"(?![A-Za-z0-9+#&])"


def _build_patterns():
    pats = []
    for skill in SKILLS:
        forms = [skill] + ALIASES.get(skill, [])
        flags = 0 if skill in CASE_SENSITIVE else re.IGNORECASE
        rx = re.compile(_LB + "(?:" + "|".join(re.escape(f) for f in forms) + ")" + _LA, flags)
        pats.append((skill, rx))
    return pats


PATTERNS = _build_patterns()
_LOOKUP = {s.lower(): s for s in SKILLS}
for canon, aliases in ALIASES.items():
    for a in aliases:
        _LOOKUP[a.lower()] = canon


def canonicalize(name: str) -> str:
    key = name.strip().lower()
    if key in _LOOKUP:
        return _LOOKUP[key]
    # title-case fallback, keep original if it looks like an acronym
    return name.strip()[:64] or "Unknown"


def extract_skills(text: str) -> list[dict]:
    """text -> [{name, evidence}] with a short evidence snippet per skill."""
    found: list[dict] = []
    for skill, rx in PATTERNS:
        m = rx.search(text or "")
        if m:
            s = max(0, m.start() - 40)
            e = min(len(text), m.end() + 40)
            found.append({"name": skill, "evidence": text[s:e].strip()[:160]})
    # also pick up explicit comma-separated tokens that canonicalize to known skills
    return sorted(found, key=lambda d: d["name"].lower())
