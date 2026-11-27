# Skill Bridge AI

**An intelligent career-guidance platform that measures your real skill gap and builds a personalised, basics-first roadmap to a target job.**

Built as a college project by **Swayam Kaserniya**, **Sumit Pawar** and **Swaraj**.

<p align="left">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-WAL-003B57?logo=sqlite&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

## The problem

Students are told to "learn AI", "do DSA" and "build projects" — with no link to a real job, no measure of how far they are, and no honest estimate of the effort involved. The result is months spent learning the wrong thing in the wrong order.

## The solution

Skill Bridge AI turns a vague ambition into a measurable plan in four steps:

1. **Profile** — type your skills or upload a resume (PDF / DOCX).
2. **Target** — pick a company and role (97 seeded companies).
3. **Analyse** — get a readiness score, a ranked skill gap and a learning plan.
4. **Mentor** — ask follow-up questions to an AI mentor that knows your numbers.

| Measure | Plan | Mentor |
|---|---|---|
| Deterministic readiness score with per-skill explanation | Basics-first roadmap with effort hours and week-by-week schedule | ChatGPT-style chat grounded in the student's own gap data |

---

## Features

- **Readiness score** — transparent rule-based weighted coverage; partial skills count half.
- **Gap analysis** — have / partial / missing skills ranked by market demand.
- **Recommendation engine** — `0.40·demand + 0.20·fit + 0.30·gap_impact − 0.10·effort`.
- **Basics-first learning paths** — prerequisite-aware phases: Basics → Core → Job-ready.
- **Effort estimates** — hours per skill converted into weeks at your available study time.
- **What-if simulator** — test a skill before spending 80 hours on it.
- **AI mentor chat** — streaming answers, markdown tables, code blocks, copy button.
- **Resume parsing** — PDF via `pdfplumber`, DOCX via `python-docx`, with editable review.
- **PDF reports** — skill-gap, roadmap and company reports via ReportLab + Matplotlib.
- **Multi-user** — one server, isolated workspace per browser (`X-User-Id`).
- **Graceful degradation** — core analysis works offline; chat falls back to rules if the LLM is unreachable.

---

## Architecture

```
React 18 + Vite  ──HTTP/JSON──▶  FastAPI (Python 3.10)
   (browser)        X-User-Id            │
                                         ├── services/  extraction · gap · readiness
                                         │              recommendation · paths · mentor
                                         ├── SQLite (WAL)   profiles, skills, companies,
                                         │                  requirements, reports, chat
                                         └── LLM provider   OpenRouter / Groq / Gemini
                                                            / OpenAI / HF (one key)
```

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 5, hand-written CSS design system |
| Backend | FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0 |
| Database | SQLite (WAL mode) |
| AI | Provider-agnostic client with free-model fallbacks |
| Reports | ReportLab + Matplotlib |
| Tests | pytest, httpx |

---

## Quick start

### 1. Backend

```powershell
cd backend
pip install -r requirements.txt
copy ..\.env.example .env      # then paste your LLM key (optional)
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

On Windows you can also double-click `start_backend.bat` and `start_frontend.bat`.

### 3. AI key (optional)

Paste a single key into `backend/.env` — the provider is detected from the prefix:

```env
LLM_API_KEY=sk-or-v1-...
LLM_PROVIDER=        # optional, auto-detected
LLM_MODEL=           # optional, sensible default
```

Without a key the platform still performs all analysis and planning; the mentor answers from a deterministic rule engine.

---

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/profile/manual` | Create a profile from text + skills |
| POST | `/api/v1/profile/resume` | Create a profile from PDF/DOCX |
| GET | `/api/v1/companies?q=` | Company autocomplete |
| POST | `/api/v1/analyze` | Gap analysis + readiness score |
| POST | `/api/v1/recommend` | Ranked skills, resources, weekly plan |
| POST | `/api/v1/whatif` | Simulate adding a skill |
| POST | `/api/v1/chat` | Grounded AI mentor reply |
| POST | `/api/v1/reports` | Generate a PDF report |
| GET | `/api/v1/health` | Health check |

Interactive docs: `http://localhost:8001/docs`

---

## Project structure

```
backend/
  app/
    routes/          profile · companies · analyze
    services/        skill_extractor, gap_analysis, readiness, recommender,
                     learning_paths, mentor, resume_parser, report_builder
    models.py        SQLAlchemy schema
    seed.py          skills, aliases, companies
  tests/             end-to-end + multi-user isolation
frontend/
  src/               App.jsx, md.jsx, api.js, styles
presentations/       four college decks + README
make_decks.py        regenerates the decks
```

## Testing

```powershell
cd backend
pytest tests -q
```

```powershell
cd frontend
npm run build
```

---

## Limitations

- Requirement weights come from a seeded baseline, not live job postings.
- Salary figures are approximate baseline bands, never offers.
- Skill detection is dictionary-based; unusual phrasing can be missed.
- Identity is a browser-scoped id, suitable for demos — not production auth.

## Roadmap

- Live job-posting ingestion to refresh demand weights.
- Accounts, cross-device sync and progress tracking.
- Mock interviews generated from the target role's skill set.
- PostgreSQL + caching for larger deployments.
- Regional-language support for Tier-2 / Tier-3 students.

---

## Team

| Name | Contribution |
|---|---|
| **Swayam Kaserniya** | Project lead · backend architecture · recommendation engine |
| **Sumit Pawar** | AI integration · prompt design · testing & validation |
| **Swaraj** | Frontend experience · chat interface · reporting & documentation |

## License

MIT — see [LICENSE](LICENSE).
