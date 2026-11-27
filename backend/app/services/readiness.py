from __future__ import annotations


def readiness_score(gap: dict) -> dict:
    """Transparent weighted-coverage score, labelled rule-based (AGENTS.md 5.3)."""
    have_w = sum(s.get("share_pct", 0) for s in gap["have"])
    partial_w = sum(s.get("share_pct", 0) * 0.5 for s in gap["partial"])
    total_w = have_w + partial_w + sum(s.get("share_pct", 0) for s in gap["missing"])
    score = round(100 * (have_w + partial_w) / total_w, 1) if total_w else 0.0
    # per-skill contribution for explainability
    contributions = [
        {"skill": s["skill"], "contribution": round(100 * s.get("share_pct", 0) / total_w, 1)}
        for s in gap["missing"]
    ]
    contributions.sort(key=lambda d: d["contribution"], reverse=True)
    return {"score": score, "model": "rule-based", "top_gaps": contributions[:5]}
