# Skill Bridge AI

Compare your skills with what companies hire for, see which skills to learn next, and chat with an AI mentor.

## Contents
- `AGENTS.md` - workspace manifest (read by OpenCode; full project spec and build order)
- `opencode.json` - OpenCode permissions and a read-only reviewer agent
- `.env.example` - copy to `.env` and fill in keys
- `docs/` - extra design notes
- `tools/brochures/` - script that builds the salaries, skills and trends PDFs from Adzuna data

## Start
1. Open this folder in OpenCode and run `opencode run "test"` to check the config loads.
2. Prompt: "Read AGENTS.md. Do build step 1 only. Show your plan and wait for approval."

## Brochure PDFs (optional, separate from the app)
```
pip install requests matplotlib reportlab
export ADZUNA_APP_ID=... ADZUNA_APP_KEY=...
cd tools/brochures
python generate_brochures.py --companies companies.csv --country in --max-calls 400
```
