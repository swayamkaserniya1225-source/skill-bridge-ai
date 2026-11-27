from __future__ import annotations

from difflib import SequenceMatcher


def _sim(a: str, b: str) -> float:
    a, b = a.lower(), b.lower()
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.86
    return SequenceMatcher(None, a, b).ratio()


def compute_gap(user_skills: list[str], required: list[dict]) -> dict:
    """required: [{skill, share_pct}]. Returns have / partial / missing."""
    have, partial, missing = [], [], []
    ulist = [u for u in user_skills if u]
    for req in required:
        target = req["skill"]
        best = max([_sim(u, target) for u in ulist], default=0.0)
        match = next((u for u in ulist if _sim(u, target) == best), None)
        entry = {**req, "match": match, "similarity": round(best, 2)}
        if best >= 0.95:
            have.append(entry)
        elif best >= 0.72:
            partial.append(entry)
        else:
            missing.append(entry)
    extras = [u for u in ulist if all(_sim(u, r["skill"]) < 0.72 for r in required)]
    return {"have": have, "partial": partial, "missing": missing, "extras": extras}
