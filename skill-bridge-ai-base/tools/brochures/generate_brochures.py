#!/usr/bin/env python3
"""
Skill Bridge AI - brochure generator

Fetches job postings per company from the Adzuna API and builds THREE PDFs:
  1. salaries_brochure.pdf   - companies ranked by average stated salary
  2. skills_brochure.pdf     - skills each company hires for most
  3. trends_brochure.pdf     - skill demand trends and role salary history

Usage:
  export ADZUNA_APP_ID=...   ADZUNA_APP_KEY=...
  python generate_brochures.py --companies companies.csv --country in --max-calls 400

  # Re-run daily/weekly: results are cached in cache.json, so only missing or
  # stale (>7 days) companies are fetched, which keeps you inside the free quota.

  python generate_brochures.py --build-only      # rebuild PDFs from cache only
  python generate_brochures.py --demo            # layout test with FAKE data

Only real, fetched data is used in normal mode. Salaries are averaged only over
postings that state a salary (Adzuna-predicted salaries are excluded).
"""
import argparse
import csv
import json
import os
import random
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

API = "https://api.adzuna.com/v1/api/jobs"
CACHE_FILE = Path("cache.json")
SNAPSHOT_FILE = Path("snapshots.json")
OUT_DIR = Path("output")
STALE_DAYS = 7
MIN_SALARY_POSTINGS = 3   # below this a company average is not shown as a ranking

# ----------------------------------------------------------------- skills
SKILLS = [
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
ALIASES = {
    "Scikit-learn": ["sklearn", "scikit learn"],
    "Kubernetes": ["k8s"],
    "Generative AI": ["genai", "gen ai"],
    "Golang": ["go lang"],
    "Machine Learning": ["ml engineer"],
    "REST API": ["restful", "rest apis"],
    "Node.js": ["nodejs", "node js"],
}
CASE_SENSITIVE = {"R", "SAP", "NLP", "LLM", "AWS", "GCP"}
_LB, _LA = r"(?<![A-Za-z0-9+#.&])", r"(?![A-Za-z0-9+#&])"


def _build_patterns():
    pats = []
    for skill in SKILLS:
        forms = [skill] + ALIASES.get(skill, [])
        flags = 0 if skill in CASE_SENSITIVE else re.IGNORECASE
        regex = _LB + "(?:" + "|".join(re.escape(f) for f in forms) + ")" + _LA
        pats.append((skill, re.compile(regex, flags)))
    return pats


PATTERNS = _build_patterns()


def extract_skills(text):
    return sorted({skill for skill, rx in PATTERNS if rx.search(text or "")})


# ------------------------------------------------------------------ utils
def norm(name):
    name = re.sub(r"[^a-z0-9 ]", " ", name.lower())
    stop = {"ltd", "limited", "inc", "llc", "pvt", "private", "corp", "corporation",
            "co", "plc", "the", "india", "services"}
    return " ".join(w for w in name.split() if w not in stop)


def same_company(wanted, display):
    a, b = norm(wanted), norm(display)
    return bool(a) and bool(b) and (a in b or b in a)


def money(value, country):
    if value is None:
        return "n/a"
    if country == "in":
        return f"{value / 100000:.1f} LPA"
    codes = {"gb": "GBP", "us": "USD", "au": "AUD", "ca": "CAD", "de": "EUR", "fr": "EUR"}
    return f"{codes.get(country, '')} {value:,.0f}".strip()


def load_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default


# -------------------------------------------------------------- fetching
class Budget:
    def __init__(self, n):
        self.left = n


def api_get(session, url, params, budget):
    if budget.left <= 0:
        raise RuntimeError("budget exhausted")
    budget.left -= 1
    for attempt in range(3):
        r = session.get(url, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code >= 400:
            raise RuntimeError(f"Adzuna error {r.status_code}: {r.text[:200]}")
        time.sleep(0.4)
        return r.json()
    raise RuntimeError("Adzuna rate limit - try again later")


def fetch_company(company, country, category, pages, session, budget):
    postings = []
    for page in range(1, pages + 1):
        params = {
            "app_id": os.environ["ADZUNA_APP_ID"],
            "app_key": os.environ["ADZUNA_APP_KEY"],
            "what_phrase": company,
            "results_per_page": 50,
            "content-type": "application/json",
        }
        if category:
            params["category"] = category
        data = api_get(session, f"{API}/{country}/search/{page}", params, budget)
        results = data.get("results", [])
        for j in results:
            if not same_company(company, j.get("company", {}).get("display_name", "")):
                continue
            postings.append({
                "title": j.get("title", ""),
                "smin": j.get("salary_min"),
                "smax": j.get("salary_max"),
                "pred": str(j.get("salary_is_predicted", "0")) == "1",
                "created": (j.get("created") or "")[:10],
                "skills": extract_skills((j.get("title") or "") + " " + (j.get("description") or "")),
            })
        if len(results) < 50:
            break
    return postings


def fetch_salary_history(roles, country, session, budget):
    out = {}
    for role in roles:
        try:
            params = {"app_id": os.environ["ADZUNA_APP_ID"],
                      "app_key": os.environ["ADZUNA_APP_KEY"],
                      "what": role, "months": 12}
            data = api_get(session, f"{API}/{country}/history", params, budget)
            out[role] = data.get("month", {})
        except RuntimeError as e:
            print(f"  history for '{role}' skipped: {e}")
    return out


def run_fetch(args, companies):
    for var in ("ADZUNA_APP_ID", "ADZUNA_APP_KEY"):
        if var not in os.environ:
            sys.exit(f"Set {var} first (free keys: developer.adzuna.com)")
    cache = load_json(CACHE_FILE, {"companies": {}, "history": {}})
    session, budget = requests.Session(), Budget(args.max_calls)
    cutoff = datetime.utcnow() - timedelta(days=STALE_DAYS)
    todo = [c for c in companies
            if c not in cache["companies"]
            or datetime.fromisoformat(cache["companies"][c]["fetched"]) < cutoff]
    print(f"{len(companies)} companies, {len(todo)} need fetching, budget {args.max_calls} calls")
    for company in todo:
        if budget.left <= 0:
            print("Call budget used up - run again later to continue (cache is saved).")
            break
        try:
            postings = fetch_company(company, args.country, args.category, args.pages, session, budget)
        except RuntimeError as e:
            print(f"  {company}: {e}")
            if "budget" in str(e):
                break
            continue
        cache["companies"][company] = {"fetched": datetime.utcnow().isoformat(), "postings": postings}
        CACHE_FILE.write_text(json.dumps(cache))
        print(f"  {company}: {len(postings)} postings")
    if budget.left > 0 and (not cache["history"] or args.refresh_history):
        cache["history"] = fetch_salary_history(args.roles, args.country, session, budget)
        CACHE_FILE.write_text(json.dumps(cache))
    return cache


# ------------------------------------------------------------- demo data
def make_demo_cache(companies):
    random.seed(7)
    rng_skills = random.sample(SKILLS, 25)
    cache = {"companies": {}, "history": {}}
    for c in companies:
        base = random.randint(600000, 3500000)
        postings = []
        for _ in range(random.randint(2, 30)):
            month = random.choice(["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"])
            stated = random.random() < 0.6
            postings.append({
                "title": "DEMO", "smin": base * 0.9 if stated else None,
                "smax": base * 1.2 if stated else None, "pred": False,
                "created": f"{month}-15",
                "skills": random.sample(rng_skills, random.randint(3, 8)),
            })
        cache["companies"][c] = {"fetched": datetime.utcnow().isoformat(), "postings": postings}
    for role in ["Data Scientist", "Software Engineer"]:
        start = random.randint(900000, 1500000)
        cache["history"][role] = {f"2025-{m:02d}": start + m * 15000 + random.randint(-20000, 20000)
                                  for m in range(11, 13)}
        cache["history"][role].update({f"2026-{m:02d}": start + (m + 12) * 15000 + random.randint(-20000, 20000)
                                       for m in range(1, 11)})
    return cache


# ---------------------------------------------------------- aggregation
def aggregate(cache):
    rows, all_postings = [], []
    for company, rec in cache["companies"].items():
        posts = rec["postings"]
        if not posts:
            continue
        all_postings += posts
        stated = [mean([p["smin"], p["smax"]]) for p in posts
                  if p["smin"] and p["smax"] and not p["pred"]]
        skill_counts = Counter(s for p in posts for s in p["skills"])
        rows.append({
            "company": company, "n": len(posts), "n_sal": len(stated),
            "avg": mean(stated) if stated else None,
            "lo": min(stated) if stated else None,
            "hi": max(stated) if stated else None,
            "skills": [(s, round(c / len(posts) * 100)) for s, c in skill_counts.most_common(6)],
        })
    return rows, all_postings


def month_skill_share(postings, top_skills):
    by_month = defaultdict(lambda: [0, Counter()])
    for p in postings:
        if len(p["created"]) < 7:
            continue
        m = p["created"][:7]
        by_month[m][0] += 1
        by_month[m][1].update(p["skills"])
    months = sorted(by_month)
    share = {s: [round(by_month[m][1][s] / by_month[m][0] * 100, 1) for m in months] for s in top_skills}
    return months, share


# --------------------------------------------------------------- PDF bits
STY = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=STY["Heading1"], fontSize=20, textColor=colors.HexColor("#1F3A5F"))
H2 = ParagraphStyle("H2", parent=STY["Heading2"], fontSize=13, textColor=colors.HexColor("#1F3A5F"))
BODY = ParagraphStyle("B", parent=STY["BodyText"], fontSize=9.5, leading=13)
SMALL = ParagraphStyle("S", parent=BODY, fontSize=8, textColor=colors.HexColor("#555555"))
CELL = ParagraphStyle("C", parent=BODY, fontSize=8, leading=10)


def table(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("FONTSIZE", (0, 0), (-1, -1), 8), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CCCCCC")),
             ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F6FA")])]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    t.setStyle(TableStyle(style))
    return t


def make_doc(path, title, demo):
    stamp = datetime.now().strftime("%d %b %Y")

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        label = f"Skill Bridge AI  |  {title}  |  Data: Adzuna API, fetched {stamp}  |  Page {doc.page}"
        canvas.drawString(15 * mm, 8 * mm, label)
        if demo:
            canvas.setFillColor(colors.red)
            canvas.setFont("Helvetica-Bold", 9)
            canvas.drawRightString(A4[0] - 15 * mm, A4[1] - 8 * mm, "DEMO DATA - NOT REAL")
        canvas.restoreState()

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=16 * mm, title=title, author="Skill Bridge AI")
    return doc, footer


def cover(title, subtitle, notes):
    items = [Spacer(1, 50 * mm), Paragraph(title, ParagraphStyle("T", parent=H1, fontSize=28, leading=34)),
             Spacer(1, 4 * mm), Paragraph(subtitle, H2), Spacer(1, 10 * mm)]
    items += [Paragraph(n, BODY) for n in notes]
    items.append(PageBreak())
    return items


def chart_path(name):
    d = OUT_DIR / "_charts"
    d.mkdir(parents=True, exist_ok=True)
    return d / name


# ---------------------------------------------------------------- brochures
def build_salaries(rows, country, demo):
    path = OUT_DIR / "salaries_brochure.pdf"
    doc, footer = make_doc(path, "Salary Brochure", demo)
    ranked = sorted([r for r in rows if r["avg"] and r["n_sal"] >= MIN_SALARY_POSTINGS],
                    key=lambda r: r["avg"], reverse=True)
    thin = [r for r in rows if r not in ranked]
    story = cover("Top Companies: Salary Brochure", f"{len(rows)} companies analysed", [
        "Average salary is computed only from postings that <b>state</b> a salary range "
        "(midpoint of min and max). Salaries estimated by the job site are excluded.",
        f"A company is ranked only if at least {MIN_SALARY_POSTINGS} of its postings state a salary. "
        "Others are listed separately as 'limited data'.",
        "Figures reflect current job postings, not actual pay, and vary by role and seniority."])
    story.append(Paragraph("Ranked by average stated salary", H1))
    data = [["#", "Company", "Postings", "With salary", "Average", "Lowest", "Highest"]]
    for i, r in enumerate(ranked, 1):
        data.append([i, Paragraph(r["company"], CELL), r["n"], r["n_sal"], money(r["avg"], country),
                     money(r["lo"], country), money(r["hi"], country)])
    story.append(table(data, [10 * mm, 52 * mm, 20 * mm, 22 * mm, 26 * mm, 26 * mm, 26 * mm]))
    story += [PageBreak(), Paragraph("Limited salary data", H1),
              Paragraph("These companies had too few postings with a stated salary to rank.", BODY), Spacer(1, 3 * mm)]
    data = [["Company", "Postings", "With salary"]]
    data += [[Paragraph(r["company"], CELL), r["n"], r["n_sal"]] for r in sorted(thin, key=lambda r: r["company"])]
    story.append(table(data, [90 * mm, 30 * mm, 30 * mm]))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path


def build_skills(rows, postings, demo):
    path = OUT_DIR / "skills_brochure.pdf"
    doc, footer = make_doc(path, "Skills Brochure", demo)
    counts = Counter(s for p in postings for s in p["skills"])
    top = counts.most_common(20)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh([s for s, _ in top][::-1], [round(c / len(postings) * 100, 1) for _, c in top][::-1], color="#1F3A5F")
    ax.set_xlabel("% of postings mentioning the skill")
    ax.set_title("Most in-demand skills across all companies")
    fig.tight_layout()
    img = chart_path("top_skills.png")
    fig.savefig(img, dpi=160)
    plt.close(fig)
    story = cover("Top Companies: Skills Brochure", f"{len(postings)} postings across {len(rows)} companies", [
        "Skills are detected by matching a curated skill list against posting titles and descriptions.",
        "Percentages show how many of a company's analysed postings mention the skill. "
        "Descriptions from the job site can be snippets, so mentions may be understated."])
    story += [Paragraph("Skills in demand overall", H1), Image(str(img), width=170 * mm, height=121 * mm),
              PageBreak(), Paragraph("Skills each company hires for most", H1)]
    data = [["Company", "Postings", "Top skills (% of postings)"]]
    for r in sorted(rows, key=lambda r: r["n"], reverse=True):
        txt = ", ".join(f"{s} {p}%" for s, p in r["skills"]) or "-"
        data.append([Paragraph(r["company"], CELL), r["n"], Paragraph(txt, CELL)])
    story.append(table(data, [48 * mm, 20 * mm, 112 * mm]))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path


def build_trends(postings, history, country, demo):
    path = OUT_DIR / "trends_brochure.pdf"
    doc, footer = make_doc(path, "Trends Brochure", demo)
    counts = Counter(s for p in postings for s in p["skills"])
    top = [s for s, _ in counts.most_common(8)]
    months, share = month_skill_share(postings, top)
    story = cover("Hiring Trends Brochure", "Skill demand and salary movement", [
        "Skill trends use the posting date of each job, so they only cover the period that the job site "
        "still lists as active. Run the generator regularly to build a longer history (snapshots.json).",
        "Salary history comes from the job site's monthly average-salary series for each role."])
    story.append(Paragraph("Skill demand by month", H1))
    if len(months) >= 2:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        for s in top:
            ax.plot(months, share[s], marker="o", label=s)
        ax.set_ylabel("% of that month's postings")
        ax.legend(fontsize=7, ncol=2)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        img = chart_path("skill_trend.png")
        fig.savefig(img, dpi=160)
        plt.close(fig)
        story.append(Image(str(img), width=170 * mm, height=110 * mm))
        if len(months) >= 4:
            half = len(months) // 2
            delta = []
            for s in counts:
                m2, sh = month_skill_share(postings, [s])
                v = sh[s]
                delta.append((s, mean(v[half:]) - mean(v[:half])))
            delta.sort(key=lambda x: x[1], reverse=True)
            story += [Spacer(1, 4 * mm), Paragraph("Rising vs falling (later half vs earlier half of period)", H2)]
            data = [["Rising skill", "Change (pts)", "Falling skill", "Change (pts)"]]
            for a, b in zip(delta[:8], delta[::-1][:8]):
                data.append([a[0], f"{a[1]:+.1f}", b[0], f"{b[1]:+.1f}"])
            story.append(table(data, [45 * mm, 30 * mm, 45 * mm, 30 * mm]))
    else:
        story.append(Paragraph("Not enough dated postings yet to show a monthly trend.", BODY))
    story += [PageBreak(), Paragraph("Average advertised salary by role (12 months)", H1)]
    if history:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        for role, series in history.items():
            ms = sorted(series)
            ax.plot(ms, [series[m] / (100000 if country == "in" else 1) for m in ms], marker="o", label=role)
        ax.set_ylabel("LPA" if country == "in" else "Average salary")
        ax.legend(fontsize=8)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        img = chart_path("salary_history.png")
        fig.savefig(img, dpi=160)
        plt.close(fig)
        story.append(Image(str(img), width=170 * mm, height=110 * mm))
    else:
        story.append(Paragraph("Salary history was not fetched (call budget used or endpoint unavailable).", BODY))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return path


def save_snapshot(postings):
    if not postings:
        return
    snaps = load_json(SNAPSHOT_FILE, [])
    counts = Counter(s for p in postings for s in p["skills"])
    snaps.append({"date": datetime.utcnow().date().isoformat(), "n": len(postings),
                  "share": {s: round(c / len(postings) * 100, 2) for s, c in counts.items()}})
    SNAPSHOT_FILE.write_text(json.dumps(snaps))


# -------------------------------------------------------------------- main
def read_companies(path):
    with open(path, newline="", encoding="utf-8") as f:
        names = [row[0].strip() for row in csv.reader(f) if row and row[0].strip()]
    if names and names[0].lower() in ("company", "name"):
        names = names[1:]
    return list(dict.fromkeys(names))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--companies", default="companies.csv")
    ap.add_argument("--country", default="in", help="Adzuna country code (in, gb, us, au, ca, de...)")
    ap.add_argument("--category", default="it-jobs", help="Adzuna category tag, '' for all jobs")
    ap.add_argument("--pages", type=int, default=2, help="pages of 50 results per company")
    ap.add_argument("--max-calls", type=int, default=400, help="API call budget for this run")
    ap.add_argument("--roles", nargs="*", default=["Data Scientist", "Software Engineer", "Data Analyst"])
    ap.add_argument("--refresh-history", action="store_true")
    ap.add_argument("--build-only", action="store_true")
    ap.add_argument("--demo", action="store_true", help="use FAKE data to test the layout")
    args = ap.parse_args()

    companies = read_companies(args.companies)
    OUT_DIR.mkdir(exist_ok=True)
    if args.demo:
        cache = make_demo_cache(companies)
    elif args.build_only:
        cache = load_json(CACHE_FILE, None) or sys.exit("No cache.json yet - run without --build-only first.")
    else:
        cache = run_fetch(args, companies)

    rows, postings = aggregate(cache)
    if not rows:
        sys.exit("No postings collected, nothing to build.")
    if not args.demo:
        save_snapshot(postings)
    paths = [build_salaries(rows, args.country, args.demo),
             build_skills(rows, postings, args.demo),
             build_trends(postings, cache.get("history", {}), args.country, args.demo)]
    print("Built:", *paths, sep="\n  ")


if __name__ == "__main__":
    main()
