"""AI mentor: LLMClient (OpenAI-compatible + Gemini) + conversational offline fallback."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

from .recommender import EFFORT_HOURS

# Presets so users can write LLM_PROVIDER=gemini / groq / openrouter / openai
PROVIDER_URLS = {
    "openai": "https://api.openai.com/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "groq": "https://api.groq.com/openai/v1",
    "together": "https://api.together.xyz/v1",
    "huggingface": "https://router.huggingface.co/v1",
    "deepseek": "https://api.deepseek.com/v1",
}


def _base_url(provider: str) -> str:
    p = (provider or "").strip().lower()
    if p in PROVIDER_URLS:
        return PROVIDER_URLS[p]
    if p in ("gemini", "google"):
        return "gemini"
    # allow full URL too
    return (provider or "").rstrip("/")


def _load_key() -> tuple[str, str, str]:
    """Read LLM settings: explicit env first, else backend/.env file directly
    (robust against stale process environments)."""
    provider = os.getenv("LLM_PROVIDER", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()
    key = os.getenv("LLM_API_KEY", "").strip()
    if not key:
        try:
            from pathlib import Path
            env_path = Path(__file__).resolve().parents[2] / ".env"
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip('"').strip("'")
                if k == "LLM_API_KEY" and v and not key:
                    key = v
                elif k == "LLM_PROVIDER" and v and not provider:
                    provider = v
                elif k == "LLM_MODEL" and v and not model:
                    model = v
        except Exception:
            pass
    return provider, model, key


# Free models to try in order (OpenRouter rotates availability).
OPENROUTER_FALLBACKS = [
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "liquid/lfm-2.5-2.6b:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
]
def _detect_provider(key: str) -> str:
    k = (key or "").strip()
    if k.startswith("gsk_"):
        return "groq"
    if k.startswith("AIza"):
        return "gemini"
    if k.startswith("sk-or-"):
        return "openrouter"
    if k.startswith("hf_"):
        return "huggingface"
    if k.startswith("sk-"):
        return "openai"
    return ""


DEFAULT_MODELS = {
    "groq": "llama-3.3-70b-versatile",
    "gemini": "gemini-3.8-flash",
    "openrouter": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "huggingface": "meta-llama/Llama-3.3-70B-Instruct",
    "openai": "gpt-4o-mini",
}


class LLMClient:
    """Talks to vast LLM knowledge (career google) when keys exist, else offline chat."""

    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> str:
        provider, model, key = _load_key()
        if key and not provider:
            provider = _detect_provider(key)  # ONE-KEY mode: just paste the key
        if key and not model:
            model = DEFAULT_MODELS.get(provider, "")
        if provider and model and key:
            try:
                if _base_url(provider) == "gemini":
                    return self._gemini(messages, model, key)
                if provider == "openrouter":
                    return self._openrouter(messages, key, model)
                return self._openai_compat(messages, _base_url(provider), model, key)
            except Exception as e:
                return f"(LLM unavailable: {e})\n\n" + rule_answer(messages)
        # No key configured: try free keyless endpoint, else offline chat.
        try:
            return self._pollinations(messages)
        except Exception:
            return rule_answer(messages)

    def _openai_post(self, base: str, key: str, model: str, messages: list[dict]) -> str:
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800,
        }).encode()
        req = urllib.request.Request(
            base + "/chat/completions",
            data=payload,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")[:300]
            raise RuntimeError(f"HTTP {e.code}: {body}")
        content = data["choices"][0]["message"]["content"]
        if not content or not content.strip():
            raise RuntimeError("empty response")
        return content

    def _openrouter(self, messages: list[dict], key: str, model: str) -> str:
        tried = []
        for m in [model] + [f for f in OPENROUTER_FALLBACKS if f != model]:
            try:
                return self._openai_post("https://openrouter.ai/api/v1", key, m, messages)
            except Exception as e:
                tried.append(f"{m}: {e}")
        raise RuntimeError("all free models failed: " + " | ".join(tried))

    def _pollinations(self, messages: list[dict]) -> str:
        # /openai rejects `system` role (HTTP 500): fold it into the flow.
        fixed = []
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            if role == "system":
                fixed.append({"role": "user", "content": "SYSTEM INSTRUCTIONS: " + content})
            else:
                fixed.append({"role": role if role in ("user", "assistant") else "user", "content": content})
        payload = json.dumps({"model": "openai", "messages": fixed}).encode()
        req = urllib.request.Request(
            "https://text.pollinations.ai/openai",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read().decode())
        content = data["choices"][0]["message"]["content"]
        if not content or not content.strip():
            raise RuntimeError("empty response")
        return content

    def _openai_compat(self, messages: list[dict], base: str, model: str, key: str) -> str:
        payload = json.dumps({
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800,
        }).encode()
        req = urllib.request.Request(
            base + "/chat/completions",
            data=payload,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read().decode())
        return data["choices"][0]["message"]["content"]

    def _gemini(self, messages: list[dict], model: str, key: str) -> str:
        # Convert OpenAI-style messages to Gemini contents
        system = "\n".join(m["content"] for m in messages if m.get("role") == "system")
        turns = []
        for m in messages:
            if m.get("role") == "system":
                continue
            role = "user" if m.get("role") == "user" else "model"
            turns.append({"role": role, "parts": [{"text": m.get("content", "")}]})
        if system:
            turns = [{"role": "user", "parts": [{"text": "SYSTEM: " + system}]}] + turns
        payload = json.dumps({"contents": turns, "generationConfig": {"temperature": 0.7, "maxOutputTokens": 800}}).encode()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")[:500]
            raise RuntimeError(f"Gemini HTTP {e.code}: {body}")
        return data["candidates"][0]["content"]["parts"][0]["text"]


def _parse_ctx(ctx: str) -> dict:
    def grab(name: str) -> list[str]:
        m = re.search(name + r"=\[([^\]]*)\]", ctx)
        if not m:
            return []
        return [x.strip().strip("'\" ") for x in m.group(1).split(",") if x.strip().strip("'\" ")]
    out = {
        "user_skills": grab("user skills"),
        "have": grab("have"),
        "missing": grab("missing"),
        "top3": grab("top3"),
        "target": "",
        "readiness": "",
        "salary": "",
    }
    m = re.search(r"target=(.*?);", ctx)
    if m:
        out["target"] = m.group(1).strip()
    m = re.search(r"readiness=([\d.]+)", ctx)
    if m:
        out["readiness"] = m.group(1)
    m = re.search(r"salary avg=(\S+)", ctx)
    if m:
        out["salary"] = m.group(1)
    return out


def _history(messages: list[dict]) -> list[str]:
    turns = [m["content"] for m in messages if m.get("role") == "user"]
    return turns[:-1]  # exclude current


def rule_answer(messages: list[dict]) -> str:
    q = (messages[-1]["content"] if messages else "").strip()
    ql = q.lower()
    ctx = next((m["content"] for m in messages if m.get("role") == "system" and "CONTEXT:" in m.get("content", "")), "")
    d = _parse_ctx(ctx)
    prior = _history(messages)
    turn = len(prior) + 1
    repeated = any(p.lower().strip() == ql for p in prior)

    have_s = ", ".join(d["have"][:5]) or "none yet"
    miss = d["missing"][:5]
    miss_s = ", ".join(miss) or "none"
    top = (d["top3"] + [None])[0] or (miss[0] if miss else "your top roadmap skill")
    hours = lambda s: EFFORT_HOURS.get(s, 30)

    opener = ""
    if repeated:
        opener = "Good follow-up - let me go deeper than last time.\n\n"
    elif turn > 1:
        opener = ""

    # 1. greetings / small talk
    if re.search(r"^(hi+|hello|hey|namaste|good (morning|evening|afternoon))\b", ql):
        return (f"{opener}Hey! I can see your data: {d['readiness'] or '?'}% ready for {d['target'] or 'your role'}. "
                f"You have [{have_s}], missing [{miss_s}]. What do you want to tackle - "
                f"study order, hours, or which simple job to target first?")

    if any(w in ql for w in ["thank", "shukriya", "dhanyavad"]):
        return "Anytime! Tell me your daily study hours and I'll map your next 4 weeks. What's your target - job in months, or just next skill?"

    if any(w in ql for w in ["bye", "see you", "alvida"]):
        return f"See you! Quick recap: do {top} next (~{hours(top)}h). Come back and tell me when you finish step 1."

    # 2. why this skill?
    m = re.search(r"why\s+(\S+)?", ql)
    if "why" in ql and ("first" in ql or "recommend" in ql or m):
        skill = (m.group(1) or "").strip(" ?") if m else ""
        s = skill.capitalize() if skill and skill not in ("this", "that", "it") else top
        return (f"{opener}Why **{s}** first? Three reasons from YOUR data:\n"
                f"1. Demand - it's in the top missing for {d['target'] or 'your role'}.\n"
                f"2. Gap impact - adding it moves your {d['readiness'] or '?'}% score the most.\n"
                f"3. Fit - it builds on what you have [{have_s}].\n"
                f"Effort is ~{hours(s)}h. Want the day-by-day breakdown for {s}, or a what-if score if you add it?")

    # 3. what-if
    if "what if" in ql or ("add" in ql and "score" in ql):
        return (f"{opener}Let's simulate it: go to Roadmap -> What-if simulator -> pick the skill (try **{top}**) -> Simulate. "
                f"Right now you're at {d['readiness'] or '?'}% with missing [{miss_s}]. "
                f"Tell me the skill name and I'll estimate the jump: e.g. try 'what if I add {top}?'")

    # 4. order / path
    if any(w in ql for w in ["order", "sequence", "path", "roadmap", "combine", "first", "then", "step"]):
        steps = " -> ".join((d["top3"][:3] or miss[:3]) or [top])
        return (f"{opener}Your basics-first path for {d['target'] or 'your role'}:\n"
                f"**{steps}**\nRule: never jump ahead - e.g. Docker before Kubernetes, Python before ML. "
                f"You already have [{have_s}], so start with **{top}** (~{hours(top)}h). "
                f"Want me to split {top} into a 2-week daily plan? Tell me your hours/day.")

    # 5. hours / study plan
    if any(w in ql for w in ["hour", "long", "study", "daily", "week", "month", "time", "plan", "schedule"]):
        m2 = re.search(r"(\d+)\s*hours?\s*(per|a|/) segi\s*day", ql)
        hrs = None
        m3 = re.search(r"(\d+)\s*hour", ql)
        if m3:
            hrs = int(m3.group(1))
        total = sum(hours(s) for s in miss[:4]) or hours(top)
        if hrs:
            days = max(1, round(hours(top) / hrs))
            return (f"{opener}At {hrs}h/day, **{top}** (~{hours(top)}h) takes ~{days} days. "
                    f"Your next 4 skills (~{total}h) ~ {round(total / (hrs * 7), 1)} weeks. "
                    f"Plan: 70% building, 20% revision, 10% mock questions. Shall I make week 1 day-by-day?")
        return (f"{opener}Guide: {top} ~ {hours(top)}h; next 4 missing ~ {total}h total. "
                f"At 1h/day that's ~{total} days; at 2h/day, ~{round(total/2)} days. "
                f"How many hours can YOU study daily? Give me a number and I'll build your calendar.")

    # 6. job guidance
    if any(w in ql for w in ["job", "intern", "fresher", "salary", "package", "lpa", "career", "simple", "easy job", "role"]):
        return (f"{opener}For {d['target'] or 'your role'} at {d['readiness'] or '?'}% readiness:\n"
                f"- Quickest win: **{top}** - learn it + build 1 project, then apply for intern/junior roles.\n"
                f"- Missing that matters: [{miss_s}].\n"
                f"- Salary shown in Analyze tab is approximate baseline (~{d['salary'] or 'see tab'}), not a promise.\n"
                f"Do you want: (a) simplest first job track, (b) highest-salary track, or (c) fastest track with your current skills?")

    # 7. resources
    if any(w in ql for w in ["resource", "course", "learn", "tutorial", "book", "video", "link", "material"]):
        return (f"{opener}For **{top}**: start with the free official docs (linked on your Roadmap card), "
                f"1 guided tutorial, then 1 project. Roadmap cards have curated links per skill. "
                f"Which skill's resources - {top}, or another from [{miss_s}]?")

    # 8. motivation
    if any(w in ql for w in ["stuck", "boring", "demotivat", "confus", "lost", "scared", "fail", "tired", "hard"]):
        return (f"{opener}Totally normal at {d['readiness'] or '?'}%. Shrink it: just 1 hour on **{top}** today, "
                f"one tiny project this week. Your data says {top} gives the biggest jump - "
                f"run the what-if simulator and watch the number move. Want a tiny 3-day restart plan?")

    # 9. fallback: conversational, data-grounded, asks back (never the same dump)
    followups = [
        f"Want the study order for [{miss_s}]?",
        f"Tell me your daily hours and I'll plan {top} day-by-day.",
        f"Ask me 'why {top} first?' and I'll justify it from your data.",
    ]
    fu = followups[(turn - 1) % len(followups)]
    return (f"{opener}Here's where you stand: **{d['readiness'] or '?'}%** ready for {d['target'] or 'your role'} - "
            f"have [{have_s}], next up [{miss_s}]. My pick for you: **{top}** (~{hours(top)}h). {fu}")


def build_context(profile_skills: list[str], company: str, role: str, gap: dict, recs: list[dict], salary: dict) -> str:
    have = [s["skill"] for s in gap.get("have", [])]
    missing = [s["skill"] for s in gap.get("missing", [])]
    top3 = [r["skill"] for r in (recs or [])[:3]]
    readiness = ""
    try:
        from .readiness import readiness_score
        readiness = str(readiness_score(gap).get("score", ""))
    except Exception:
        pass
    return (
        f"CONTEXT: user skills={profile_skills}; target={company} / {role}; "
        f"readiness={readiness}; have={have}; missing={missing}; top3={top3}; "
        f"salary avg={salary.get('avg')} source={salary.get('source')} updated={salary.get('updated_on')}"
    )
