import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.db import SessionLocal, engine, init_db
from app.db import Base
from app.main import app
from app.seed import seed


def setup_module():
    Base.metadata.drop_all(bind=engine)
    init_db()
    seed()


def _headers(uid="test-user-1"):
    return {"X-User-Id": uid}


def test_multi_user_isolation():
    c = TestClient(app)
    assert c.get("/api/v1/health").json()["ok"] is True
    p1 = c.post("/api/v1/profile/manual", json={"text": "I know Python and SQL", "skills": ["Python"]}, headers=_headers("u1")).json()
    p2 = c.post("/api/v1/profile/manual", json={"text": "I know Java", "skills": ["Java"]}, headers=_headers("u2")).json()
    assert p1["user_id"] == "u1" and p2["user_id"] == "u2"
    a1 = c.post("/api/v1/analyze", json={"profile_id": p1["profile_id"], "company": "Infosys", "role": "Data Scientist"}, headers=_headers("u1")).json()
    assert "readiness" in a1 and a1["readiness"]["model"] == "rule-based"
    assert a1["low_confidence"] is True  # baseline honesty flag
    # u2 cannot see u1 profile
    r = c.get(f"/api/v1/profile/{p1['profile_id']}", headers=_headers("u2"))
    assert r.status_code == 404
    rec = c.post("/api/v1/recommend", json={"profile_id": p1["profile_id"], "company": "Infosys", "role": "Data Scientist"}, headers=_headers("u1")).json()
    assert len(rec["recommendations"]) > 0 and len(rec["plan"]) > 0
    chat = c.post("/api/v1/chat", json={"profile_id": p1["profile_id"], "company": "Infosys", "role": "Data Scientist", "message": "why Docker first?"}, headers=_headers("u1")).json()
    assert "answer" in chat
