"""Build four college presentation decks for Skill Bridge AI.

Run:  python make_decks.py
Out:  presentations/*.pptx
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

OUT = Path(__file__).resolve().parent / "presentations"
OUT.mkdir(exist_ok=True)

TEAM = "Swayam Kaserniya  ·  Sumit Pawar  ·  Swaraj"

# ---------------- palette ----------------
BG      = RGBColor(0x0B, 0x12, 0x20)
BG2     = RGBColor(0x10, 0x1A, 0x2E)
CARD    = RGBColor(0x16, 0x21, 0x38)
CARD2   = RGBColor(0x1C, 0x29, 0x44)
LINE    = RGBColor(0x2A, 0x3A, 0x55)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
TEXT    = RGBColor(0xE2, 0xE8, 0xF0)
MUTED   = RGBColor(0x94, 0xA3, 0xB8)
INDIGO  = RGBColor(0x63, 0x66, 0xF1)
CYAN    = RGBColor(0x22, 0xD3, 0xEE)
GREEN   = RGBColor(0x34, 0xD3, 0x99)
AMBER   = RGBColor(0xF5, 0x9E, 0x0B)
ROSE    = RGBColor(0xFB, 0x71, 0x85)

FONT = "Segoe UI"
MONO = "Consolas"


# ---------------- primitives ----------------
def new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def blank(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(slide, x, y, w, h, fill=None, line=None, radius=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    shp.text_frame.word_wrap = True
    return shp


def text(slide, s, x, y, w, h, size=16, color=TEXT, bold=False, font=FONT,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = font
    return box


def bullets(slide, items, x, y, w, h, size=16, gap=13, marker_color=CYAN):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    first = True
    for level, text_value in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap if level == 0 else max(4, gap - 6))
        p.line_spacing = 1.18
        if level == 0:
            p.level = 0
            mark = p.add_run()
            mark.text = "▸  "
            mark.font.size = Pt(size)
            mark.font.bold = True
            mark.font.color.rgb = marker_color
            mark.font.name = FONT
            r = p.add_run()
            r.text = text_value
            r.font.size = Pt(size)
            r.font.color.rgb = TEXT
            r.font.name = FONT
        else:
            p.level = 1
            mark = p.add_run()
            mark.text = "–  "
            mark.font.size = Pt(size - 3)
            mark.font.color.rgb = MUTED
            mark.font.name = FONT
            r = p.add_run()
            r.text = text_value
            r.font.size = Pt(size - 3)
            r.font.color.rgb = MUTED
            r.font.name = FONT
    return box


def card(slide, x, y, w, h, title, body, num=None, accent=CYAN, title_size=15, body_size=12):
    box = rect(slide, x, y, w, h, fill=CARD, line=LINE,
               shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.055)
    rect(slide, x, y, 0.055, h, fill=accent)
    tx = x + 0.28
    tw = w - 0.5
    if num:
        text(slide, num, tx, y + 0.22, tw, 0.3, size=10, color=accent, bold=True)
        ty = y + 0.52
    else:
        ty = y + 0.28
    text(slide, title, tx, ty, tw, 0.5, size=title_size, color=WHITE, bold=True)
    text(slide, body, tx, ty + 0.55, tw, h - (ty - y) - 0.65, size=body_size, color=MUTED, spacing=1.25)
    return box


def header(slide, kicker, title, accent=CYAN):
    text(slide, kicker.upper(), 0.75, 0.55, 12.0, 0.3, size=11, color=accent, bold=True)
    text(slide, title, 0.72, 0.9, 12.0, 0.8, size=30, color=WHITE, bold=True)
    rect(slide, 0.78, 1.72, 1.25, 0.05, fill=accent)


def footer(slide, deck_name, page, total):
    rect(slide, 0, 7.18, 13.333, 0.012, fill=LINE)
    text(slide, "Skill Bridge AI", 0.75, 7.26, 3.0, 0.25, size=9, color=MUTED)
    text(slide, f"{deck_name}   ·   {TEAM}", 3.4, 7.26, 8.2, 0.25, size=9, color=MUTED)
    text(slide, f"{page:02d}", 12.05, 7.26, 0.55, 0.25, size=9, color=MUTED, align=PP_ALIGN.RIGHT)


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body


def base_slide(prs, deck_name, page, total):
    slide = blank(prs)
    rect(slide, 0, 0, 13.333, 7.5, fill=BG)
    # soft corner accents
    rect(slide, 11.4, -0.9, 2.6, 2.6, fill=BG2, shape=MSO_SHAPE.OVAL)
    rect(slide, -1.1, 6.3, 2.3, 2.3, fill=BG2, shape=MSO_SHAPE.OVAL)
    footer(slide, deck_name, page, total)
    return slide


def section(prs, deck_name, page, total, num, title, subtitle, note=""):
    slide = base_slide(prs, deck_name, page, total)
    text(slide, num, 0.78, 2.25, 2.2, 1.4, size=76, color=INDIGO, bold=True)
    text(slide, title, 0.75, 3.55, 11.5, 0.9, size=40, color=WHITE, bold=True)
    text(slide, subtitle, 0.78, 4.55, 10.5, 0.9, size=16, color=MUTED, spacing=1.3)
    if note:
        notes(slide, note)
    return slide


def title_slide(prs, deck_name, kicker, title, subtitle, meta, page_info=None):
    slide = blank(prs)
    rect(slide, 0, 0, 13.333, 7.5, fill=BG)
    rect(slide, 8.2, -2.2, 7.6, 7.6, fill=BG2, shape=MSO_SHAPE.OVAL)
    rect(slide, 10.1, 2.2, 5.6, 5.6, fill=RGBColor(0x14, 0x1F, 0x36), shape=MSO_SHAPE.OVAL)
    rect(slide, 0.75, 1.05, 0.09, 1.55, fill=INDIGO)

    text(slide, kicker.upper(), 1.05, 1.05, 9.0, 0.3, size=12, color=CYAN, bold=True)
    text(slide, title, 1.02, 1.45, 9.6, 2.2, size=46, color=WHITE, bold=True, spacing=1.05)
    text(slide, subtitle, 1.05, 3.35, 8.6, 1.0, size=17, color=MUTED, spacing=1.35)
    rect(slide, 1.08, 4.42, 4.2, 0.03, fill=LINE)
    text(slide, meta, 1.05, 4.65, 8.4, 0.35, size=13, color=WHITE, bold=True)
    text(slide, "Department of Computer Engineering  ·  Academic Project Presentation", 1.05, 5.08, 9.0, 0.3, size=11, color=MUTED)
    text(slide, deck_name, 1.05, 6.62, 6.0, 0.3, size=11, color=MUTED)
    text(slide, "Skill Bridge AI  ·  2026", 9.6, 6.62, 3.0, 0.3, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    notes(slide, "Introduce the project name, the team, and the one-line purpose: helping students find "
                 "the shortest honest path from their current skills to a real job.")
    return slide


def closing(prs, deck_name, page, total, message="Thank you", sub="Questions & discussion welcome"):
    slide = base_slide(prs, deck_name, page, total)
    rect(slide, 0, 0, 13.333, 7.5, fill=BG)
    rect(slide, 4.3, -3.6, 9.0, 9.0, fill=BG2, shape=MSO_SHAPE.OVAL)
    text(slide, message, 0.85, 2.35, 11.6, 1.1, size=52, color=WHITE, bold=True)
    text(slide, sub, 0.88, 3.55, 10.0, 0.5, size=18, color=CYAN)
    rect(slide, 0.9, 4.35, 3.4, 0.04, fill=INDIGO)
    text(slide, TEAM, 0.88, 4.6, 10.5, 0.4, size=15, color=TEXT, bold=True)
    text(slide, "Skill Bridge AI  —  know your gap. follow the plan. get hired.", 0.88, 5.15, 10.5, 0.4,
         size=12, color=MUTED)
    notes(slide, "Close with the single idea you want remembered: the platform turns a vague career "
                 "goal into a measurable, step-by-step plan.")
    return slide


def stat_row(slide, stats, y=2.55, h=2.1):
    n = len(stats)
    gap = 0.28
    w = (11.83 - gap * (n - 1)) / n
    for i, (value, label, accent) in enumerate(stats):
        x = 0.75 + i * (w + gap)
        rect(slide, x, y, w, h, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(slide, x, y, w, 0.055, fill=accent)
        text(slide, value, x + 0.25, y + 0.42, w - 0.5, 0.75, size=34, color=WHITE, bold=True)
        text(slide, label, x + 0.25, y + 1.22, w - 0.5, 0.7, size=12, color=MUTED, spacing=1.2)


def table(slide, data, x, y, w, col_widths=None, header_size=12, body_size=11, row_h=0.38):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(row_h * rows))
    tbl = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Emu(int(Inches(w) * cw / total))
    for r in range(rows):
        tbl.rows[r].height = Inches(row_h)
        for c in range(cols):
            cell = tbl.cell(r, c)
            cell.text = ""
            cell.margin_left = Inches(0.12)
            cell.margin_right = Inches(0.1)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = INDIGO if r == 0 else (CARD if r % 2 else BG2)
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = str(data[r][c])
            run.font.size = Pt(header_size if r == 0 else body_size)
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else TEXT
            run.font.name = FONT
    return tbl


def formula(slide, code, x, y, w, h, caption=None):
    rect(slide, x, y, w, h, fill=RGBColor(0x02, 0x06, 0x17), line=LINE,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    text(slide, code, x + 0.28, y + 0.22, w - 0.56, h - 0.4, size=12, color=CYAN, font=MONO, spacing=1.35)
    if caption:
        text(slide, caption, x + 0.28, y + h + 0.1, w - 0.56, 0.4, size=11, color=MUTED, italic=True)


# =========================================================
# DECK 1 — INTRODUCTION
# =========================================================
def deck_intro():
    name = "Introduction"
    prs = new_deck()
    S = []  # (builder, notes)

    title_slide(
        prs, name,
        "Academic project · 2026",
        "Skill Bridge AI",
        "An intelligent career-guidance platform that measures your real skill gap and builds a "
        "personalised, basics-first roadmap to a target job.",
        "Team: Swayam Kaserniya · Sumit Pawar · Swaraj",
    )
    total = 13

    s = base_slide(prs, name, 2, total); S.append(s)
    header(s, "The problem", "Students do not know what to learn next")
    bullets(s, [
        (0, "Advice is generic — “learn AI”, “do DSA”, “make projects” — with no link to a real job."),
        (0, "Students cannot tell how far they are from a specific role at a specific company."),
        (0, "Learning resources are scattered across YouTube, docs and paid courses, in random order."),
        (0, "Beginners jump to advanced tools before mastering fundamentals, then quit."),
        (0, "Nobody tells them the honest cost: how many hours, how many weeks, what first."),
    ], 0.78, 2.15, 11.6, 4.4, size=17, gap=16)
    notes(s, "Ask the audience: how many of you know exactly which 5 skills you are missing for your "
             "dream role? Most hands stay down — that is the problem.")

    s = base_slide(prs, name, 3, total); S.append(s)
    header(s, "The problem", "The gap is invisible until the interview")
    bullets(s, [
        (0, "Students judge themselves by marks, not by market demand."),
        (0, "Job descriptions list skills, but not the order or the effort required."),
        (0, "Career advice is one-size-fits-all, while every student starts from a different base."),
        (0, "Result: rejection, self-doubt, and months spent learning the wrong thing."),
    ], 0.78, 2.15, 6.4, 3.6, size=16, gap=16)
    card(s, 7.45, 2.15, 5.1, 1.55, "What a student needs", "A clear gap, a correct order, an honest time estimate, and someone to ask questions.",
         num="01", accent=INDIGO, body_size=12.5)
    card(s, 7.45, 3.9, 5.1, 1.55, "What they usually get", "A playlist, a motivational quote, and no measurement of progress.",
         num="02", accent=ROSE, body_size=12.5)
    notes(s, "Contrast the need with what is actually available today.")

    s = base_slide(prs, name, 4, total); S.append(s)
    header(s, "Our solution", "One platform: measure, plan, mentor")
    stat_row(s, [
        ("Measure", "Skill gap against a real company + role", CYAN),
        ("Plan", "Basics-first roadmap with hours and weeks", INDIGO),
        ("Mentor", "AI chat that knows your numbers", GREEN),
    ], y=2.35, h=2.35)
    text(s, "Skill Bridge AI turns a vague ambition into a measurable plan — and keeps a mentor beside the student while they follow it.",
         0.78, 5.2, 11.6, 1.0, size=16, color=TEXT, spacing=1.35)
    notes(s, "This three-step rhythm is the spine of the whole project; every later slide maps to it.")

    s = base_slide(prs, name, 5, total); S.append(s)
    header(s, "Product tour", "What the user actually gets")
    items = [
        ("01", "Profile intake", "Type your skills or upload a resume (PDF / DOCX).", CYAN),
        ("02", "Company + role", "Pick from 97 seeded companies, or type any role.", INDIGO),
        ("03", "Readiness score", "A single number with a per-skill explanation.", GREEN),
        ("04", "Gap report", "Have / partial / missing skills, ranked by impact.", AMBER),
        ("05", "Learning plan", "Basics-first paths, effort hours, week-by-week schedule.", ROSE),
        ("06", "AI mentor", "ChatGPT-style chat grounded in your own gap data.", CYAN),
    ]
    for i, (num, title, body, accent) in enumerate(items):
        col, row = i % 3, i // 3
        card(s, 0.75 + col * 4.03, 2.05 + row * 2.15, 3.78, 1.9, title, body, num=num, accent=accent,
             title_size=14, body_size=11.5)
    notes(s, "Walk through the six screens in the order a student uses them.")

    s = base_slide(prs, name, 6, total); S.append(s)
    header(s, "How it works", "Four steps, under two minutes")
    steps = [
        ("1", "Create profile", "Manual skills or resume upload"),
        ("2", "Choose target", "Company + role, e.g. Infosys / Data Scientist"),
        ("3", "Analyse", "Gap, readiness, ranked recommendations"),
        ("4", "Follow the plan", "Weekly schedule + AI mentor for doubts"),
    ]
    for i, (num, head, sub) in enumerate(steps):
        x = 0.75 + i * 3.05
        rect(s, x, 2.35, 2.75, 2.6, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
        text(s, num, x + 0.25, 2.55, 0.8, 0.7, size=30, color=INDIGO, bold=True)
        text(s, head, x + 0.25, 3.25, 2.3, 0.5, size=15, color=WHITE, bold=True)
        text(s, sub, x + 0.25, 3.78, 2.25, 1.0, size=11.5, color=MUTED, spacing=1.25)
    text(s, "No sign-up wall. The browser gets its own private workspace, so several students can use the same server at once.",
         0.78, 5.45, 11.6, 0.9, size=14, color=TEXT, spacing=1.3)
    notes(s, "Emphasise the speed: the first useful answer arrives in under two minutes.")

    s = base_slide(prs, name, 7, total); S.append(s)
    header(s, "Who it is for", "Built for the student, not the recruiter")
    for i, (head, body, accent) in enumerate([
        ("Final-year students", "Know exactly what to close before placement season.", CYAN),
        ("First-year beginners", "Start with the right basics instead of random tutorials.", INDIGO),
        ("Career switchers", "Convert existing skills into a realistic transition plan.", GREEN),
        ("Colleges & mentors", "A shared, measurable view of student readiness.", AMBER),
    ]):
        col, row = i % 2, i // 2
        card(s, 0.8 + col * 5.95, 2.1 + row * 2.05, 5.65, 1.8, head, body, accent=accent, title_size=15)
    notes(s, "Four audiences, same core value: an honest, measurable plan.")

    s = base_slide(prs, name, 8, total); S.append(s)
    header(s, "Big picture", "The project in numbers")
    stat_row(s, [
        ("97", "Companies pre-seeded for instant targeting", CYAN),
        ("40+", "Canonical skills with aliases and categories", INDIGO),
        ("3", "PDF report types generated on demand", GREEN),
        ("1", "API key to switch the AI mentor on", AMBER),
    ], y=2.5, h=2.2)
    text(s, "Rule-based scoring keeps every number explainable; the language model is used only where language matters.",
         0.78, 5.35, 11.5, 0.8, size=14, color=MUTED, spacing=1.3)
    notes(s, "Point out the deliberate split: maths for measurement, AI for conversation.")

    s = base_slide(prs, name, 9, total); S.append(s)
    header(s, "Technology", "A small, modern, practical stack")
    for i, (head, body, accent) in enumerate([
        ("Frontend", "React 18 + Vite, hand-built CSS design system, no heavy UI kit.", CYAN),
        ("Backend", "FastAPI (Python 3.10), SQLAlchemy ORM, Pydantic schemas.", INDIGO),
        ("Database", "SQLite in WAL mode — zero setup, fully local, per-user rows.", GREEN),
        ("AI layer", "OpenRouter / Groq / Gemini / OpenAI by key detection, with free-model fallback.", AMBER),
    ]):
        col, row = i % 2, i // 2
        card(s, 0.8 + col * 5.95, 2.1 + row * 2.05, 5.65, 1.8, head, body, accent=accent, title_size=15)
    notes(s, "Stress that everything runs locally — no paid infrastructure needed for a college demo.")

    s = base_slide(prs, name, 10, total); S.append(s)
    header(s, "Differentiation", "Why not just ask a chatbot?")
    table(s, [
        ["Aspect", "Generic chatbot", "Skill Bridge AI"],
        ["Your own numbers", "Only if you type them", "Read from your saved profile"],
        ["Readiness score", "Guessed", "Deterministic, explainable formula"],
        ["Learning order", "Generic list", "Prerequisite-aware, basics first"],
        ["Time estimate", "Rough", "Per-skill effort hours + weekly plan"],
        ["Follow-through", "New chat, lost context", "Persistent plan + what-if simulator"],
    ], 0.8, 2.15, 11.7, col_widths=[2.4, 4.0, 4.6], row_h=0.62, body_size=12)
    notes(s, "The key difference: measurement is deterministic and stored; the AI explains, it does not invent.")

    s = base_slide(prs, name, 11, total); S.append(s)
    header(s, "Status", "What is already working")
    bullets(s, [
        (0, "End-to-end flow live: profile → analysis → recommendations → plan → chat → PDF."),
        (0, "Multi-user by design: each browser gets an isolated workspace on one shared server."),
        (0, "Resume parsing for PDF and DOCX, with manual entry as a fallback."),
        (0, "Company autocomplete over 97 seeded companies."),
        (0, "ChatGPT-style mentor with streaming answers, tables and code blocks."),
        (0, "Automated backend tests passing; production frontend build passing."),
    ], 0.78, 2.1, 11.5, 4.3, size=15.5, gap=14, marker_color=GREEN)
    notes(s, "Be honest: this is a working MVP, not a finished commercial product.")

    s = base_slide(prs, name, 12, total); S.append(s)
    header(s, "Scope", "What this project deliberately is not")
    bullets(s, [
        (0, "Not a job portal — it prepares you for a role, it does not apply for you."),
        (0, "Not a replacement for a human counsellor — it scales the first conversation."),
        (0, "Not a live salary database — salary figures are labelled as approximate baselines."),
        (0, "Not a course seller — every recommended resource is free and public."),
    ], 0.78, 2.15, 11.5, 3.4, size=16, gap=17, marker_color=AMBER)
    text(s, "Honest boundaries make the claims believable.", 0.8, 5.6, 10.0, 0.5, size=14, color=MUTED, italic=True)
    notes(s, "Examiners reward honesty about scope. Say this confidently.")

    closing(prs, name, 13, total, "Thank you", "Questions & discussion welcome")
    prs.save(OUT / "01_Skill_Bridge_AI_Introduction.pptx")


# =========================================================
# DECK 2 — TECHNIQUES USED
# =========================================================
def deck_techniques():
    name = "Techniques Used"
    prs = new_deck()
    total = 17

    title_slide(
        prs, name,
        "Technical deep dive",
        "Techniques Used",
        "The algorithms, data design and engineering patterns behind Skill Bridge AI — "
        "from skill normalisation to grounded AI mentoring.",
        "Team: Swayam Kaserniya · Sumit Pawar · Swaraj",
    )

    s = base_slide(prs, name, 2, total)
    header(s, "System design", "Three layers, one clean contract")
    for i, (head, body, accent) in enumerate([
        ("Presentation", "React + Vite SPA. State per tab, streaming chat renderer, typed API client.", CYAN),
        ("Application", "FastAPI routers, Pydantic validation, service layer for all business rules.", INDIGO),
        ("Data + AI", "SQLite (WAL) for facts; LLM provider abstraction for language.", GREEN),
    ]):
        y = 2.1 + i * 1.42
        rect(s, 0.8, y, 8.0, 1.2, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, 0.8, y, 0.06, 1.2, fill=accent)
        text(s, head, 1.1, y + 0.18, 2.0, 0.4, size=14, color=WHITE, bold=True)
        text(s, body, 3.15, y + 0.2, 5.45, 0.85, size=11.5, color=MUTED, spacing=1.2)
    rect(s, 9.15, 2.1, 3.4, 3.85, fill=BG2, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, "Request path", 9.4, 2.3, 3.0, 0.3, size=11, color=CYAN, bold=True)
    text(s, "Browser\n  ↓  JSON + X-User-Id\nFastAPI route\n  ↓\nService layer\n  ↓\nSQLite / LLM\n  ↓\nJSON response",
         9.4, 2.7, 2.9, 3.0, size=11.5, color=TEXT, font=MONO, spacing=1.35)
    notes(s, "One contract, no hidden magic: every screen reads data produced by a named service function.")

    s = base_slide(prs, name, 3, total)
    header(s, "Skill extraction", "Normalising messy human input")
    bullets(s, [
        (0, "A canonical skill dictionary with aliases: “js” → JavaScript, “sklearn” → Scikit-learn."),
        (0, "Category tagging: language, frontend, backend, data, cloud, devops, soft skill."),
        (0, "Case-insensitive, word-boundary matching so “R” does not match “React”."),
        (0, "Evidence capture: the sentence where a skill was found is stored, not discarded."),
        (0, "Duplicate collapse keeps one skill per profile with the highest confidence."),
    ], 0.78, 2.1, 11.5, 3.5, size=15.5, gap=14)
    formula(s, "ALIASES = {\"python\": [\"py\", \"python3\"],\n          \"javascript\": [\"js\", \"ecmascript\"],\n          \"scikit-learn\": [\"sklearn\", \"scikit learn\"]}",
            0.8, 5.05, 11.5, 1.35)
    notes(s, "Alias mapping is the single biggest accuracy win for free-text resumes.")

    s = base_slide(prs, name, 4, total)
    header(s, "Resume parsing", "From document to structured profile")
    table(s, [
        ["Step", "Technique", "Why"],
        ["1. Extract", "pdfplumber for PDF, python-docx for DOCX", "Pure Python, no external service"],
        ["2. Clean", "Whitespace + bullet normalisation", "Resumes are visually formatted"],
        ["3. Match", "Alias-aware regex over the full text", "Fast and explainable"],
        ["4. Score", "Frequency + section weighting", "Skills in Experience weigh more"],
        ["5. Review", "Returned as editable chips in the UI", "User can fix false positives"],
    ], 0.8, 2.15, 11.7, col_widths=[1.9, 4.9, 4.4], row_h=0.66, body_size=11.5)
    text(s, "The parser is deliberately a helper, never an authority — the student confirms the final list.",
         0.8, 6.15, 11.4, 0.5, size=12, color=MUTED, italic=True)
    notes(s, "Human-in-the-loop parsing avoids the classic failure of silent bad data.")

    s = base_slide(prs, name, 5, total)
    header(s, "Gap analysis", "Three buckets, weighted by market demand")
    for i, (head, body, accent) in enumerate([
        ("Have", "Skill is in the profile and meets the required level.", GREEN),
        ("Partial", "Present but weaker than the role expects — counts half.", AMBER),
        ("Missing", "Not present at all — ranked by market share.", ROSE),
    ]):
        card(s, 0.8 + i * 3.95, 2.1, 3.7, 1.9, head, body, accent=accent, title_size=16, body_size=12)
    bullets(s, [
        (0, "Each required skill carries a share_pct — how often it appears in postings for that role."),
        (0, "The gap is computed per (company, role) pair, not globally, so advice stays specific."),
        (0, "Output keeps the raw weights so every later number can be audited."),
    ], 0.8, 4.35, 11.5, 2.2, size=14.5, gap=12)
    notes(s, "Explain why partial counts half: it rewards progress without overstating readiness.")

    s = base_slide(prs, name, 6, total)
    header(s, "Readiness score", "Explainable, deterministic, rule-based")
    formula(s, "have_w  = Σ share_pct            (skills you have)\npartial_w = Σ share_pct × 0.5      (skills you half-have)\ntotal_w  = have_w + partial_w + Σ share_pct (missing)\n\nscore = 100 × (have_w + partial_w) / total_w",
            0.8, 2.1, 6.9, 2.5)
    card(s, 8.0, 2.1, 4.55, 1.5, "Why rule-based?", "No training data needed, no black box, and the same input always gives the same score.",
         accent=GREEN, title_size=14, body_size=11.5)
    card(s, 8.0, 3.85, 4.55, 1.5, "Explainability", "Each missing skill reports its contribution, so the UI can show the top 5 reasons.",
         accent=CYAN, title_size=14, body_size=11.5)
    text(s, "Example: Python + SQL against Infosys / Data Scientist → 23.3% ready, with the exact missing-skill weights shown.",
         0.8, 5.35, 11.5, 0.6, size=12, color=MUTED, italic=True)
    notes(s, "This slide is the mathematical core; speak slowly and write the formula on the board if allowed.")

    s = base_slide(prs, name, 7, total)
    header(s, "Recommendation engine", "Weighted scoring, not a magic ranking")
    formula(s, "score = 0.40 × demand      (market share of the skill)\n      + 0.20 × fit         (similarity to skills you already have)\n      + 0.30 × gap_impact  (share of the gap this skill closes)\n      − 0.10 × effort      (learning hours, normalised)",
            0.8, 2.05, 7.4, 3.2)
    for i, (head, body) in enumerate([
        ("Demand first", "What employers actually ask for."),
        ("Fit reward", "Neighbouring skills are easier to add."),
        ("Effort penalty", "Cheap wins rise to the top."),
    ]):
        text(s, "▸  " + head, 8.5, 2.15 + i * 1.0, 4.0, 0.3, size=13, color=CYAN, bold=True)
        text(s, body, 8.75, 2.45 + i * 1.0, 3.8, 0.5, size=11.5, color=MUTED)
    text(s, "Weights live in config, so the ranking can be tuned without touching code.",
         0.8, 5.6, 11.5, 0.5, size=12, color=MUTED, italic=True)
    notes(s, "Mention that fit uses difflib SequenceMatcher plus substring boosting.")

    s = base_slide(prs, name, 8, total)
    header(s, "Learning paths", "Prerequisites before ambition")
    bullets(s, [
        (0, "A per-skill prerequisite graph defines what must come first."),
        (0, "Skills are grouped into three phases: Basics → Core → Job-ready."),
        (0, "Paths are combined and de-duplicated so shared fundamentals are taught once."),
        (0, "Ordering is topological: no advanced tool appears before its base."),
    ], 0.8, 2.1, 6.4, 3.4, size=15, gap=14)
    for i, (phase, examples, accent) in enumerate([
        ("Basics", "Python · SQL · Git · Linux", CYAN),
        ("Core", "Pandas · NumPy · Scikit-learn", INDIGO),
        ("Job-ready", "TensorFlow · MLOps · Projects", GREEN),
    ]):
        y = 2.15 + i * 1.25
        rect(s, 7.5, y, 5.0, 1.0, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, 7.5, y, 0.06, 1.0, fill=accent)
        text(s, phase, 7.75, y + 0.13, 1.6, 0.3, size=12, color=accent, bold=True)
        text(s, examples, 7.75, y + 0.45, 4.5, 0.4, size=11.5, color=TEXT)
    notes(s, "The prerequisite graph is what makes the plan teachable rather than a wish list.")

    s = base_slide(prs, name, 9, total)
    header(s, "Planning", "Turning hours into weeks")
    bullets(s, [
        (0, "Every skill has an estimated effort in hours (Python 40h, ML 80h, Docker 25h…)."),
        (0, "The student's available hours per week convert effort into calendar weeks."),
        (0, "The first six ranked skills form the visible schedule to avoid overwhelm."),
        (0, "Each block shows a range (Week 1–3) plus the total hours, so progress is checkable."),
    ], 0.8, 2.1, 7.0, 3.5, size=15, gap=15)
    formula(s, "weeks = max(1, round(effort_hours / hours_per_week))\n\nML: 80h ÷ 6h per week → 13 weeks\nDocker: 25h ÷ 6h per week → 4 weeks",
            8.0, 2.15, 4.55, 2.5)
    text(s, "Honest estimates prevent the “I'll learn AI in two weeks” trap.",
         8.0, 5.0, 4.4, 0.8, size=12, color=MUTED, italic=True, spacing=1.2)
    notes(s, "Realism is a feature: the plan respects the student's actual available time.")

    s = base_slide(prs, name, 10, total)
    header(s, "What-if simulator", "Counterfactual planning without guessing")
    bullets(s, [
        (0, "The student selects a skill they might learn and asks: “what happens if I add this?”"),
        (0, "The engine recomputes the gap with that skill injected as ‘have’."),
        (0, "It returns the new readiness score and the delta versus the current score."),
        (0, "All other inputs stay fixed, so the comparison is a true controlled experiment."),
    ], 0.8, 2.1, 7.0, 3.6, size=15, gap=15)
    rect(s, 8.05, 2.15, 4.45, 2.5, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, "Current", 8.3, 2.32, 1.5, 0.3, size=10, color=MUTED)
    text(s, "23.3%", 8.3, 2.6, 1.8, 0.6, size=26, color=WHITE, bold=True)
    text(s, "→ Add Pandas", 10.2, 2.32, 2.1, 0.3, size=10, color=CYAN)
    text(s, "41.8%", 10.2, 2.6, 2.0, 0.6, size=26, color=GREEN, bold=True)
    text(s, "+18.5 points", 8.3, 3.45, 3.8, 0.4, size=12, color=GREEN, bold=True)
    text(s, "Illustrative values from the running app.", 8.3, 3.85, 3.9, 0.5, size=10.5, color=MUTED, italic=True)
    notes(s, "Controlled comparison is what makes the simulator trustworthy.")

    s = base_slide(prs, name, 11, total)
    header(s, "AI mentor", "Provider-agnostic by design")
    bullets(s, [
        (0, "One key is enough: the provider is detected from the key prefix."),
        (0, "Supported: OpenRouter, Groq, Gemini, Hugging Face, OpenAI-compatible endpoints."),
        (0, "OpenRouter requests cascade through free models if one is rate-limited or retired."),
        (0, "The key is read from a local .env file, never sent to the browser."),
    ], 0.8, 2.1, 7.1, 3.3, size=15, gap=14)
    formula(s, "key prefix        → provider\n\"sk-or-v1-…\"     → OpenRouter\n\"gsk_…\"          → Groq\n\"AIza…\"          → Gemini\n\"hf_…\"           → Hugging Face",
            8.1, 2.1, 4.45, 2.3)
    notes(s, "This abstraction is why the demo cannot be killed by one model going offline.")

    s = base_slide(prs, name, 12, total)
    header(s, "Prompt engineering", "Grounded, warm, and bounded")
    for i, (head, body, accent) in enumerate([
        ("Grounding", "Real profile, gap, score, salary and plan are injected as tool data every turn.", CYAN),
        ("Guardrails", "Never invent the student's numbers; salary must be labelled approximate.", ROSE),
        ("Tone", "Senior-mentor voice, short paragraphs, no template-shaped answers.", GREEN),
        ("Scope", "Any career/tech/company topic, but always tied back to the student's goal.", INDIGO),
    ]):
        col, row = i % 2, i // 2
        card(s, 0.8 + col * 5.95, 2.1 + row * 2.05, 5.65, 1.85, head, body, accent=accent, title_size=15, body_size=12)
    notes(s, "Grounding is the difference between a career mentor and a generic chatbot.")

    s = base_slide(prs, name, 13, total)
    header(s, "Multi-user architecture", "Many browsers, one server, zero leakage")
    bullets(s, [
        (0, "Every request carries an X-User-Id header generated by the browser."),
        (0, "All profile, chat and report rows are filtered by that user id at query level."),
        (0, "No shared mutable global state between requests — FastAPI workers stay stateless."),
        (0, "SQLite WAL mode allows concurrent readers with a single writer."),
    ], 0.8, 2.1, 7.2, 3.4, size=15, gap=13)
    formula(s, "GET  /api/v1/companies?q=Info\nPOST /api/v1/profile/manual\nPOST /api/v1/analyze\nPOST /api/v1/recommend\nPOST /api/v1/whatif\nPOST /api/v1/chat\nPOST /api/v1/report",
            8.2, 2.1, 4.35, 2.7)
    notes(s, "Isolation is enforced in the query, not in the UI — that is the important detail.")

    s = base_slide(prs, name, 14, total)
    header(s, "Reliability", "Degrade gracefully, never break")
    bullets(s, [
        (0, "If every LLM call fails, a deterministic rule-based answer is returned instead of an error."),
        (0, "Model fallbacks are tried in order, so a retired free tier does not break the demo."),
        (0, "Company autocomplete falls back to live database search if the cache is cold."),
        (0, "Analysis results are cached with a TTL to keep repeat requests fast."),
    ], 0.8, 2.1, 11.5, 3.2, size=15.5, gap=14)
    stat_row(s, [
        ("0", "Setup steps for a new user", CYAN),
        ("100%", "Offline-capable core analysis", GREEN),
        ("<2 min", "Profile to first plan", INDIGO),
    ], y=5.15, h=1.45)
    notes(s, "A college demo must survive bad Wi-Fi. This is how.")

    s = base_slide(prs, name, 15, total)
    header(s, "Quality", "How we know it works")
    bullets(s, [
        (0, "Pytest suite exercises the full flow: profile → analyze → recommend → chat."),
        (0, "Frontend production build is run before every submission to catch broken imports."),
        (0, "Manual live checks: two different questions must produce two different answers."),
        (0, "Response length and structure are inspected to detect silent fallback to templates."),
    ], 0.8, 2.1, 11.4, 3.2, size=15.5, gap=14)
    formula(s, "pytest tests -q                  # backend behaviour\nnpm run build                   # frontend integrity\nPOST /api/v1/chat × 2           # uniqueness check",
            0.8, 5.0, 11.5, 1.45)
    notes(s, "Testing the AI path matters: a template fallback looks like success unless you measure it.")

    s = base_slide(prs, name, 16, total)
    header(s, "Reporting", "Printable output with ReportLab")
    bullets(s, [
        (0, "Three report types: skill-gap report, learning roadmap, company profile."),
        (0, "Generated server-side as PDF and cached with a report id."),
        (0, "Charts are rendered with Matplotlib and embedded as images."),
        (0, "Every report is scoped to the requesting user's profile."),
    ], 0.8, 2.1, 7.1, 3.3, size=15, gap=14)
    for i, (label, accent) in enumerate([("Skill-gap PDF", CYAN), ("Roadmap PDF", INDIGO), ("Company PDF", GREEN)]):
        y = 2.15 + i * 1.12
        rect(s, 8.15, y, 4.3, 0.85, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        text(s, "⬇  " + label, 8.45, y + 0.22, 3.8, 0.4, size=13, color=accent, bold=True)
    notes(s, "Tangible output matters for evaluation — students can hand a report to a mentor.")

    closing(prs, name, 17, total, "Thank you", "Happy to go deeper on any technique")
    prs.save(OUT / "02_Skill_Bridge_AI_Techniques_Used.pptx")


# =========================================================
# DECK 3 — ADDITIONAL FEATURES
# =========================================================
def deck_extras():
    name = "Additional Features"
    prs = new_deck()
    total = 15

    title_slide(
        prs, name,
        "Beyond the core",
        "Additional Features & Smart Touches",
        "The details that turn a working prototype into something a student would actually keep using.",
        "Team: Swayam Kaserniya · Sumit Pawar · Swaraj",
    )

    s = base_slide(prs, name, 2, total)
    header(s, "Overview", "Nine additions that changed the experience")
    items = [
        ("01", "ChatGPT-style chat", "Streaming, markdown, tables, copy, chips"),
        ("02", "Resume upload", "PDF / DOCX auto-fill with review"),
        ("03", "Company autocomplete", "97 seeded employers, instant search"),
        ("04", "What-if simulator", "Test a skill before spending hours"),
        ("05", "Basics-first paths", "Prerequisites, not random lists"),
        ("06", "Effort estimates", "Hours per skill, weeks per plan"),
        ("07", "PDF reports", "Three printable deliverables"),
        ("08", "Graceful offline", "Never shows a broken screen"),
        ("09", "One-key AI setup", "Provider auto-detected from the key"),
    ]
    for i, (num, head, body) in enumerate(items):
        col, row = i % 3, i // 3
        x, y = 0.75 + col * 4.03, 1.95 + row * 1.62
        rect(s, x, y, 3.78, 1.42, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07)
        text(s, num, x + 0.22, y + 0.18, 0.6, 0.3, size=10, color=CYAN, bold=True)
        text(s, head, x + 0.22, y + 0.48, 3.3, 0.3, size=12.5, color=WHITE, bold=True)
        text(s, body, x + 0.22, y + 0.82, 3.35, 0.5, size=10, color=MUTED)
    notes(s, "Frame this deck as the ‘polish and practicality’ layer on top of the core engine.")

    s = base_slide(prs, name, 3, total)
    header(s, "Addition 01", "A chat window that feels like ChatGPT")
    bullets(s, [
        (0, "Answers stream in word by word instead of appearing after a long pause."),
        (0, "Markdown is rendered properly: headings, bold, lists, tables and code blocks."),
        (0, "Each message has an avatar, a timestamp and a one-click copy button."),
        (0, "Suggestion chips turn a blank page into a guided first question."),
        (0, "Enter sends, Shift+Enter is reserved for multi-line input."),
    ], 0.8, 2.1, 7.1, 3.8, size=14.5, gap=13)
    rect(s, 8.15, 2.1, 4.35, 3.1, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(s, 8.38, 2.28, 0.58, 0.58, fill=INDIGO, shape=MSO_SHAPE.OVAL)
    text(s, "SB", 8.38, 2.28, 0.58, 0.58, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, "Career Mentor", 9.1, 2.3, 2.4, 0.3, size=11, color=WHITE, bold=True)
    text(s, "● online", 9.1, 2.58, 2.4, 0.25, size=9.5, color=GREEN)
    text(s, "You: how do I start as a beginner?", 8.4, 3.05, 3.85, 0.3, size=10, color=MUTED)
    rect(s, 8.4, 3.38, 3.85, 1.15, fill=BG2, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    text(s, "Start with Python basics, then SQL.\nThat is ~70 hours of work —\nabout 10 weeks at 6h/week.",
         8.55, 3.5, 3.55, 1.0, size=9.5, color=TEXT, spacing=1.25)
    notes(s, "If possible, switch to the live app here for ten seconds of demo.")

    s = base_slide(prs, name, 4, total)
    header(s, "Addition 02", "Resume upload that saves real time")
    for i, (head, body, accent) in enumerate([
        ("PDF", "Text extracted with pdfplumber page by page.", CYAN),
        ("DOCX", "Paragraphs and tables read with python-docx.", INDIGO),
        ("Review", "Detected skills appear as editable chips, not hidden state.", GREEN),
    ]):
        card(s, 0.8 + i * 3.95, 2.1, 3.7, 1.7, head, body, accent=accent, title_size=15, body_size=12)
    bullets(s, [
        (0, "Upload limit of 5 MB protects the server from accidental large files."),
        (0, "If parsing fails, manual entry is still available — no dead end."),
        (0, "The extracted text is stored with the profile so analysis is repeatable."),
    ], 0.8, 4.15, 11.4, 2.0, size=14, gap=12)
    notes(s, "The review step is important: it keeps the student in control of their own data.")

    s = base_slide(prs, name, 5, total)
    header(s, "Addition 03", "Company search that never stalls")
    bullets(s, [
        (0, "97 companies are seeded from a CSV at first startup — no internet needed."),
        (0, "Typing “Info” matches Infosys instantly; “OpenAi” matches OpenAI."),
        (0, "Matching is case-insensitive and substring-based, so partial input works."),
        (0, "If a company is absent, the student can still target the role and proceed."),
    ], 0.8, 2.1, 7.1, 3.3, size=15, gap=14)
    for i, company in enumerate(["Infosys", "TCS", "OpenAI", "Google", "Accenture"]):
        y = 2.15 + i * 0.68
        rect(s, 8.15, y, 4.3, 0.55, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
        text(s, "🏢  " + company, 8.4, y + 0.13, 3.8, 0.3, size=12, color=TEXT)
    notes(s, "Small detail, big effect: a search box that hesitates makes the whole app feel slow.")

    s = base_slide(prs, name, 6, total)
    header(s, "Addition 04", "What-if before you commit")
    bullets(s, [
        (0, "Students often ask “should I learn Kubernetes or AWS first?”"),
        (0, "The simulator injects one hypothetical skill and recomputes readiness."),
        (0, "It shows the new score and the exact point gain or loss."),
        (0, "No commitment, no rewrites — the real profile is untouched."),
    ], 0.8, 2.1, 7.2, 3.1, size=15, gap=14)
    formula(s, "POST /api/v1/whatif\n{ profile_id, company, role,\n  add_skills: [\"Pandas\"] }\n\n→ { new_score, delta, updated_gap }",
            8.2, 2.1, 4.35, 2.6)
    text(s, "Decisions become experiments instead of guesses.", 8.2, 5.0, 4.3, 0.7, size=12, color=MUTED, italic=True)
    notes(s, "This is the feature students react to most in demos — it answers a real question.")

    s = base_slide(prs, name, 7, total)
    header(s, "Addition 05", "Basics-first, not buzzword-first")
    bullets(s, [
        (0, "Each recommendation is expanded into phases instead of one flat list."),
        (0, "Shared fundamentals are merged, so Python is not taught twice for two tracks."),
        (0, "Advanced tools appear only after their prerequisites are satisfied."),
        (0, "The plan is honest about sequence: fundamentals take longer, and that is fine."),
    ], 0.8, 2.1, 7.2, 3.2, size=15, gap=14)
    for i, (phase, color) in enumerate([("Basics", CYAN), ("Core", INDIGO), ("Job-ready", GREEN)]):
        y = 2.2 + i * 1.1
        rect(s, 8.2, y, 4.3, 0.82, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        rect(s, 8.2, y, 0.07, 0.82, fill=color)
        text(s, phase, 8.5, y + 0.22, 3.7, 0.4, size=13, color=color, bold=True)
    notes(s, "This is the pedagogical stance of the project — worth stating explicitly.")

    s = base_slide(prs, name, 8, total)
    header(s, "Addition 06", "Time is part of the advice")
    table(s, [
        ["Skill", "Effort", "At 6 h/week"],
        ["Git / Linux", "12 h / 30 h", "2 – 5 weeks"],
        ["Python", "40 h", "7 weeks"],
        ["Pandas / NumPy", "25 h / 20 h", "4 – 5 weeks"],
        ["Machine Learning", "80 h", "13 weeks"],
        ["Deep Learning", "90 h", "15 weeks"],
    ], 0.8, 2.05, 7.3, col_widths=[2.6, 2.2, 2.5], row_h=0.6, body_size=12)
    bullets(s, [
        (0, "Every estimate is visible before the student starts."),
        (0, "Weekly hours are user-controlled, so the plan adapts to real life."),
        (0, "Ranges, not fake precision."),
    ], 8.5, 2.15, 3.9, 2.8, size=12.5, gap=12)
    notes(s, "Numbers make the advice credible and stop unrealistic expectations.")

    s = base_slide(prs, name, 9, total)
    header(s, "Addition 07", "Reports you can hand to a mentor")
    for i, (head, body, accent) in enumerate([
        ("Skill-gap report", "Have versus missing, with demand weights and the readiness score.", CYAN),
        ("Roadmap report", "Phase-wise plan with effort hours and weekly blocks.", INDIGO),
        ("Company report", "Role expectations, baseline salary band and top skills.", GREEN),
    ]):
        card(s, 0.8 + i * 3.95, 2.1, 3.7, 2.0, head, body, accent=accent, title_size=14, body_size=11.5)
    bullets(s, [
        (0, "Generated server-side with ReportLab, charts embedded from Matplotlib."),
        (0, "Opens in the browser as a shareable PDF, linked to a report id."),
        (0, "Useful for placement cells, parent meetings and project evaluation."),
    ], 0.8, 4.45, 11.4, 1.9, size=14, gap=12)
    notes(s, "Tangible artefacts score well in college evaluations.")

    s = base_slide(prs, name, 10, total)
    header(s, "Addition 08", "Designed to survive a bad demo")
    bullets(s, [
        (0, "No API key? The platform still analyses and plans; chat degrades to a rule-based mentor."),
        (0, "All free models rate-limited? Fallbacks run in order before giving up."),
        (0, "No internet at all? Core gap analysis and planning work entirely offline."),
        (0, "No sign-up? A browser id is enough, and data is scoped to it."),
    ], 0.8, 2.1, 11.4, 3.0, size=15.5, gap=15, marker_color=GREEN)
    stat_row(s, [
        ("Core", "Works offline", GREEN),
        ("Chat", "Falls back safely", CYAN),
        ("Demo", "Cannot hard-fail", INDIGO),
    ], y=5.2, h=1.4)
    notes(s, "This is engineering maturity: plan for failure of every external dependency.")

    s = base_slide(prs, name, 11, total)
    header(s, "Addition 09", "One key, any provider")
    bullets(s, [
        (0, "Paste a single key into .env — no provider dropdown, no model name required."),
        (0, "The prefix identifies OpenRouter, Groq, Gemini, Hugging Face or OpenAI."),
        (0, "Defaults are chosen automatically, with fallbacks for free tiers."),
        (0, "Swapping providers is a one-line change, not a code rewrite."),
    ], 0.8, 2.1, 7.1, 3.2, size=15, gap=14)
    formula(s, "# backend/.env\nLLM_API_KEY=sk-or-v1-****************\nLLM_PROVIDER=        # optional\nLLM_MODEL=           # optional",
            8.1, 2.15, 4.45, 2.1)
    text(s, "Setup time for a new machine: under one minute.", 8.1, 4.5, 4.4, 0.5, size=12, color=MUTED, italic=True)
    notes(s, "Judges often ask about setup cost — this answers it.")

    s = base_slide(prs, name, 12, total)
    header(s, "Privacy", "What we store and what we do not")
    for i, (head, body, accent) in enumerate([
        ("Stored", "Skills, target role, generated plans, report files — scoped by user id.", CYAN),
        ("Not stored", "Passwords, payment data, or the API key inside the browser.", GREEN),
        ("Sent to AI", "Only the current question plus a compact summary of your gap.", AMBER),
        ("Control", "A new browser id starts a clean workspace instantly.", INDIGO),
    ]):
        col, row = i % 2, i // 2
        card(s, 0.8 + col * 5.95, 2.1 + row * 2.05, 5.65, 1.85, head, body, accent=accent, title_size=15, body_size=12)
    notes(s, "Be precise here; vague privacy claims invite hard questions.")

    s = base_slide(prs, name, 13, total)
    header(s, "Roadmap", "What we would add with more time")
    bullets(s, [
        (0, "Live job-posting ingestion so demand weights update from real listings."),
        (0, "Accounts with email login and cross-device profile sync."),
        (0, "Progress tracking: mark skills complete and watch readiness climb."),
        (0, "Mock interviews generated from the target role's actual skill set."),
        (0, "College dashboard for mentors to monitor a whole batch."),
        (0, "Regional languages for Tier-2 and Tier-3 students."),
    ], 0.8, 2.05, 11.4, 3.6, size=15, gap=13)
    notes(s, "Show ambition but keep it plausible and clearly separated from what exists now.")

    s = base_slide(prs, name, 14, total)
    header(s, "Impact", "Why these additions matter")
    bullets(s, [
        (0, "Readiness and effort numbers replace anxiety with a checklist."),
        (0, "Basics-first sequencing reduces dropout in self-learning."),
        (0, "Grounded chat means advice references the student's actual situation."),
        (0, "Free resources and a local stack keep the platform accessible."),
    ], 0.8, 2.1, 11.3, 3.0, size=15.5, gap=15)
    text(s, "A student should finish a session knowing exactly what to do tomorrow morning.",
         0.82, 5.5, 11.3, 0.7, size=16, color=CYAN, bold=True)
    notes(s, "End the body of the deck on the student outcome, not the feature list.")

    closing(prs, name, 15, total, "Thank you", "Questions & live demo welcome")
    prs.save(OUT / "03_Skill_Bridge_AI_Additional_Features.pptx")


# =========================================================
# DECK 4 — FULL PROJECT PRESENTATION
# =========================================================
def deck_full():
    name = "Full Project"
    prs = new_deck()
    total = 28

    title_slide(
        prs, name,
        "Full project presentation · 2026",
        "Skill Bridge AI",
        "A multi-user career-guidance platform that measures skill gaps, builds basics-first "
        "roadmaps, and mentors students with a grounded AI assistant.",
        "Team: Swayam Kaserniya · Sumit Pawar · Swaraj",
    )

    s = base_slide(prs, name, 2, total)
    header(s, "Agenda", "What this presentation covers")
    left = [("01", "Problem & motivation"), ("02", "Existing solutions & gaps"), ("03", "Objectives"),
            ("04", "Proposed system"), ("05", "Architecture & stack"), ("06", "Data model")]
    right = [("07", "Core modules"), ("08", "AI mentor design"), ("09", "Multi-user & security"),
             ("10", "Results & testing"), ("11", "Limitations"), ("12", "Future scope")]
    for col, group in enumerate([left, right]):
        for i, (num, label) in enumerate(group):
            x = 0.8 + col * 6.0
            y = 2.0 + i * 0.78
            text(s, num, x, y, 0.5, 0.3, size=11, color=CYAN, bold=True)
            text(s, label, x + 0.55, y - 0.02, 4.9, 0.4, size=15, color=TEXT)
            rect(s, x, y + 0.5, 5.1, 0.012, fill=LINE)
    notes(s, "Signpost the structure so the audience knows where the technical depth sits.")

    s = base_slide(prs, name, 3, total)
    header(s, "Abstract", "The project in one paragraph")
    rect(s, 0.8, 2.0, 11.7, 2.6, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    text(s, "Skill Bridge AI is a web platform that turns an ambiguous career ambition into a measurable plan. "
            "A student enters their current skills or uploads a resume, selects a target company and role, and "
            "receives a deterministic readiness score, a ranked skill gap and a prerequisites-aware learning "
            "roadmap with honest hour estimates. A grounded AI mentor answers follow-up questions using the "
            "student's own numbers rather than generic advice. The system is multi-user, runs locally on a "
            "single FastAPI server with SQLite, and degrades gracefully without an internet connection.",
         1.1, 2.25, 11.1, 2.1, size=14, color=TEXT, spacing=1.4)
    notes(s, "Read the abstract at a measured pace; it is the elevator pitch.")

    s = base_slide(prs, name, 4, total)
    header(s, "Problem statement", "Advice without measurement is just noise")
    bullets(s, [
        (0, "Students cannot quantify how far they are from a specific role at a specific company."),
        (0, "Learning order is arbitrary; beginners start with advanced tools and abandon the path."),
        (0, "Effort is invisible: nobody says “this skill needs 80 hours” before you start."),
        (0, "Guidance is generic and one-shot, with no follow-up when the student gets stuck."),
        (0, "Colleges lack an objective, comparable view of student readiness."),
    ], 0.8, 2.1, 11.4, 3.6, size=15.5, gap=15)
    text(s, "The gap is not a lack of content. It is a lack of measurement, sequence and feedback.",
         0.82, 5.9, 11.2, 0.6, size=15, color=CYAN, bold=True)
    notes(s, "State the problem in one sentence at the end — examiners remember the summary, not the list.")

    s = base_slide(prs, name, 5, total)
    header(s, "Existing solutions", "Good content, missing structure")
    table(s, [
        ["Approach", "What it does well", "What is missing"],
        ["YouTube / blogs", "Free, abundant, current", "No sequence, no measurement"],
        ["Online course platforms", "Structured curricula", "Generic, not tied to a company/role"],
        ["Generic LLM chatbots", "Fluid explanations", "No stored profile, invents readiness"],
        ["College placement cells", "Human judgement", "Does not scale, not data-driven"],
        ["Job portals", "Real openings", "No preparation, only matching"],
    ], 0.8, 2.0, 11.7, col_widths=[3.0, 3.9, 4.5], row_h=0.66, body_size=11.5)
    notes(s, "Never disparage existing tools; position the project as the missing measurement layer.")

    s = base_slide(prs, name, 6, total)
    header(s, "Objectives", "Five measurable goals")
    for i, (num, head, body) in enumerate([
        ("O1", "Quantify readiness", "Produce a reproducible score for any profile–company–role combination."),
        ("O2", "Rank the gap", "Order missing skills by demand, fit, impact and effort."),
        ("O3", "Sequence learning", "Generate prerequisites-aware, basics-first paths with hour estimates."),
        ("O4", "Ground the mentor", "Answer career questions using the student's real stored data."),
        ("O5", "Serve many users", "Isolate data per browser on one shared server with no setup."),
    ]):
        col, row = i % 3, i // 3
        if i == 4:
            card(s, 4.03, 2.05 + 1 * 2.15, 3.78, 1.9, head, body, num=num, accent=GREEN, title_size=14, body_size=11.5)
        else:
            card(s, 0.75 + col * 4.03, 2.05 + row * 2.15, 3.78, 1.9, head, body, num=num,
                 accent=[CYAN, INDIGO, GREEN][col], title_size=14, body_size=11.5)
    notes(s, "Tie each objective to a later results slide; that is what a rubric looks for.")

    s = base_slide(prs, name, 7, total)
    header(s, "Proposed system", "Measure → Plan → Mentor")
    stat_row(s, [
        ("1", "Profile: skills or resume", CYAN),
        ("2", "Target: company + role", INDIGO),
        ("3", "Output: score, gap, plan, chat", GREEN),
    ], y=2.3, h=2.2)
    text(s, "The loop is repeatable: every new skill the student learns is fed back into the profile, and the "
            "readiness score moves immediately — visible proof of progress.",
         0.8, 5.15, 11.5, 0.9, size=15, color=TEXT, spacing=1.35)
    notes(s, "Emphasise the feedback loop: this is what keeps students returning.")

    s = base_slide(prs, name, 8, total)
    header(s, "Architecture", "Layered and deliberately small")
    # layered diagram
    for i, (label, body, color) in enumerate([
        ("Client", "React 18 · Vite · CSS design system", CYAN),
        ("API", "FastAPI routers · Pydantic schemas", INDIGO),
        ("Services", "extraction · gap · readiness · recommendation · paths · mentor · reports", GREEN),
        ("Storage", "SQLite (WAL) + generated report files", AMBER),
        ("External", "LLM provider via one-key abstraction", ROSE),
    ]):
        y = 1.95 + i * 0.98
        rect(s, 0.8, y, 9.6, 0.82, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, 0.8, y, 0.06, 0.82, fill=color)
        text(s, label, 1.1, y + 0.22, 1.6, 0.4, size=12.5, color=color, bold=True)
        text(s, body, 2.85, y + 0.24, 7.3, 0.4, size=11, color=MUTED)
    rect(s, 10.75, 1.95, 1.8, 4.7, fill=BG2, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    text(s, "HTTP\nJSON\n\nX-User-Id\non every\ncall", 10.9, 2.3, 1.5, 2.6, size=10, color=CYAN, font=MONO, spacing=1.3)
    notes(s, "One diagram, five boxes; do not read every word, just point to the boundaries.")

    s = base_slide(prs, name, 9, total)
    header(s, "Technology stack", "Chosen for clarity, not novelty")
    table(s, [
        ["Layer", "Technology", "Reason"],
        ["Frontend", "React 18, Vite 5", "Fast dev loop, component state, tiny bundle"],
        ["Styling", "Hand-written CSS variables", "Full control, no UI-kit lock-in"],
        ["Backend", "FastAPI + Uvicorn", "Typed request models, async-ready, auto docs"],
        ["ORM", "SQLAlchemy 2.0", "Portable models, easy migration to Postgres"],
        ["Database", "SQLite (WAL)", "Zero setup for a demo, safe concurrent reads"],
        ["AI", "OpenRouter / Groq / Gemini", "One key, free tiers, cascading fallbacks"],
        ["Reports", "ReportLab + Matplotlib", "Server-side PDF with embedded charts"],
    ], 0.8, 1.95, 11.7, col_widths=[1.9, 4.2, 5.6], row_h=0.56, body_size=10.5, header_size=11)
    notes(s, "Every choice has a reason — say the reason, not just the name.")

    s = base_slide(prs, name, 10, total)
    header(s, "Data model", "Seven tables carry the whole product")
    table(s, [
        ["Table", "Purpose"],
        ["users", "One row per browser workspace"],
        ["profiles / profile_skills", "Raw input plus normalised skills with level and evidence"],
        ["skills / skill_aliases", "Canonical dictionary and alias resolution"],
        ["companies", "97 seeded employers with industry and type"],
        ["company_role_skills", "Requirement matrix: share_pct per company + role"],
        ["salary_stats", "Baseline bands, explicitly labelled approximate"],
        ["reports / chat_sessions / chat_messages", "Generated artefacts and conversation history"],
    ], 0.8, 1.95, 11.7, col_widths=[4.3, 7.4], row_h=0.56, body_size=11)
    notes(s, "The requirement matrix is the heart of the data model — it is what makes the gap computable.")

    s = section(prs, name, 11, total, "02", "Core Modules", "Six services that turn raw input into a plan",
                note="Signal the shift from architecture to implementation. Each following slide is one service; "
                     "keep each to under a minute unless the panel asks for depth.")

    s = base_slide(prs, name, 12, total)
    header(s, "Module 1", "Profile intake & resume parsing")
    bullets(s, [
        (0, "Manual entry: free-text description plus an explicit skill list."),
        (0, "Upload: PDF via pdfplumber, DOCX via python-docx, 5 MB limit."),
        (0, "Extracted text is cleaned, then matched against the alias dictionary."),
        (0, "Skills are returned as editable chips so the student can correct mistakes."),
        (0, "Stored per user with the source format for auditability."),
    ], 0.8, 2.1, 7.2, 3.3, size=14.5, gap=13)
    formula(s, "POST /api/v1/profile/manual\n{ text, skills[] }\n\nPOST /api/v1/profile/upload\nmultipart: file (pdf | docx)\n\n→ { profile_id, skills[] }",
            8.2, 2.1, 4.35, 2.7)
    notes(s, "The human review step is a deliberate design decision, not a limitation.")

    s = base_slide(prs, name, 13, total)
    header(s, "Module 2", "Skill extraction & normalisation")
    bullets(s, [
        (0, "Canonical dictionary of 40+ skills across seven categories."),
        (0, "Alias table resolves abbreviations (“js”, “sklearn”, “py”)."),
        (0, "Word-boundary matching prevents false positives such as “R” inside “React”."),
        (0, "Level inference: beginner, intermediate or advanced from context words."),
        (0, "Evidence snippet stored alongside each skill for traceability."),
    ], 0.8, 2.1, 11.4, 3.2, size=15, gap=14)
    formula(s, "IF alias in text  →  canonical skill\nIF level word nearby  →  assign level\nELSE  →  intermediate (safe default)",
            0.8, 5.0, 11.5, 1.2)
    notes(s, "Normalisation is unglamorous but it decides whether the rest of the system is correct.")

    s = base_slide(prs, name, 14, total)
    header(s, "Module 3", "Gap analysis & readiness score")
    formula(s, "score = 100 × (Σ have + 0.5 × Σ partial) / (Σ have + Σ partial + Σ missing)",
            0.8, 2.0, 11.5, 0.85)
    bullets(s, [
        (0, "Each requirement is compared against the profile and classified have / partial / missing."),
        (0, "Weights come from share_pct — the proportion of postings asking for that skill."),
        (0, "The response includes top_gaps with a contribution percentage per missing skill."),
        (0, "Model label is returned as “rule-based” so the method is never ambiguous."),
    ], 0.8, 3.15, 11.4, 2.8, size=14.5, gap=13)
    text(s, "Example output: Infosys / Data Scientist → 23.3% with Python and SQL only.",
         0.82, 6.05, 11.2, 0.5, size=12, color=CYAN, italic=True)
    notes(s, "If asked about machine learning for scoring, explain the choice: explainability over complexity.")

    s = base_slide(prs, name, 15, total)
    header(s, "Module 4", "Recommendation engine")
    formula(s, "score = 0.40·demand + 0.20·fit + 0.30·gap_impact − 0.10·effort",
            0.8, 2.0, 11.5, 0.7)
    table(s, [
        ["Term", "Meaning", "Weight"],
        ["demand", "How often the skill appears in target postings", "0.40"],
        ["fit", "Similarity to skills the student already has", "0.20"],
        ["gap_impact", "Share of the total gap this skill closes", "0.30"],
        ["effort", "Learning hours, normalised to 0–100", "−0.10"],
    ], 0.8, 2.95, 11.6, col_widths=[2.2, 7.4, 2.0], row_h=0.55, body_size=11.5)
    text(s, "Each ranked skill carries a human-readable reason and a free learning resource.",
         0.82, 6.15, 11.2, 0.5, size=12, color=MUTED, italic=True)
    notes(s, "Explain the effort penalty: it avoids recommending a 90-hour skill as the quickest win.")

    s = base_slide(prs, name, 16, total)
    header(s, "Module 5", "Learning paths & weekly plan")
    bullets(s, [
        (0, "Prerequisite graph per skill track, resolved topologically."),
        (0, "Three phases: Basics, Core, Job-ready — merged across tracks."),
        (0, "Effort hours per skill convert to weeks at the student's weekly availability."),
        (0, "Output is a timeline of week ranges, each with a skill and total hours."),
    ], 0.8, 2.1, 7.2, 3.2, size=15, gap=14)
    for i, (week, skill, hours) in enumerate([("Week 1–4", "Python", "40h"), ("Week 5–8", "SQL", "30h"),
                                              ("Week 9–15", "Pandas + NumPy", "45h")]):
        y = 2.15 + i * 1.05
        rect(s, 8.2, y, 4.35, 0.82, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        text(s, week, 8.45, y + 0.12, 1.7, 0.3, size=10, color=CYAN, bold=True)
        text(s, skill, 8.45, y + 0.4, 2.6, 0.3, size=11.5, color=WHITE)
        text(s, hours, 11.5, y + 0.26, 0.9, 0.3, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    notes(s, "Show that the plan is a schedule, not a shopping list.")

    s = base_slide(prs, name, 17, total)
    header(s, "Module 6", "AI mentor chat")
    bullets(s, [
        (0, "Receives the question plus a compact context of the student's profile, gap and plan."),
        (0, "System prompt enforces grounding, approximate salary labelling and a natural tone."),
        (0, "Provider abstraction with model fallbacks; offline rule-based answer as last resort."),
        (0, "Frontend streams the reply, renders markdown, tables and code blocks."),
        (0, "Conversation history is stored per user and per session."),
    ], 0.8, 2.1, 7.3, 3.4, size=14.5, gap=13)
    formula(s, "messages = [ system(+ctx),\n             ...history,\n             user(question) ]\n\nprovider → model → fallback → offline",
            8.25, 2.1, 4.3, 2.9)
    notes(s, "The mentor is an explainer over deterministic data, not the source of truth.")

    s = base_slide(prs, name, 18, total)
    header(s, "Multi-user design", "One server, many isolated workspaces")
    bullets(s, [
        (0, "The browser generates a user id and sends it as X-User-Id on every request."),
        (0, "Every query filters on that id; there is no cross-user read path."),
        (0, "Application state is kept in the database, so restarts do not leak sessions."),
        (0, "SQLite WAL mode supports concurrent readers with one writer."),
        (0, "CORS is configurable, allowing access from other machines on the LAN."),
    ], 0.8, 2.1, 11.4, 3.4, size=15, gap=14)
    text(s, "This is what allows a classroom demo: everyone opens the same URL and sees only their own data.",
         0.82, 5.85, 11.2, 0.7, size=14, color=CYAN)
    notes(s, "Multi-user was an explicit requirement; state how it is enforced technically.")

    s = base_slide(prs, name, 19, total)
    header(s, "Interface", "Screens and interaction model")
    for i, (head, body, accent) in enumerate([
        ("Tabbed workspace", "Profile, Analyze, Plan, Mentor — one screen, no page reloads.", CYAN),
        ("Live validation", "Buttons enable only when the required data exists.", INDIGO),
        ("Streaming chat", "Word-by-word output with avatars, timestamps and copy.", GREEN),
        ("One-click exports", "Three PDF reports generated on demand.", AMBER),
    ]):
        col, row = i % 2, i // 2
        card(s, 0.8 + col * 5.95, 2.1 + row * 2.05, 5.65, 1.85, head, body, accent=accent, title_size=15, body_size=12)
    notes(s, "If a laptop is available, this is the moment to switch to the live application.")

    s = base_slide(prs, name, 20, total)
    header(s, "Results", "What the running system produces")
    stat_row(s, [
        ("23.3%", "Readiness: Python + SQL → Infosys Data Scientist", CYAN),
        ("5", "Missing skills ranked by impact", INDIGO),
        ("~25h", "Fastest win identified (Pandas)", GREEN),
        ("97", "Companies available for targeting", AMBER),
    ], y=2.25, h=2.3)
    bullets(s, [
        (0, "Two different career questions produce two different long-form answers — no template reuse."),
        (0, "Answers include tables where comparison genuinely helps, and prose elsewhere."),
        (0, "Reports generate and open correctly for all three types."),
    ], 0.8, 5.0, 11.4, 1.8, size=13, gap=10)
    notes(s, "Quote real numbers from the live system; avoid invented statistics.")

    s = base_slide(prs, name, 21, total)
    header(s, "Testing", "How correctness was checked")
    table(s, [
        ["Test", "Method", "Result"],
        ["End-to-end flow", "Pytest: profile → analyze → recommend → chat", "Passing"],
        ["Frontend integrity", "Production build with Vite", "Passing"],
        ["AI answer uniqueness", "Two questions compared for identical output", "Distinct answers"],
        ["Fallback behaviour", "Invalid model name forced", "Graceful degradation"],
        ["Report generation", "All three report types requested", "PDFs produced"],
    ], 0.8, 1.95, 11.7, col_widths=[3.2, 6.0, 2.5], row_h=0.62, body_size=11.5)
    notes(s, "Mention that testing the AI path was necessary because a template fallback can masquerade as success.")

    s = base_slide(prs, name, 22, total)
    header(s, "Advantages", "What this design gets right")
    bullets(s, [
        (0, "Measurable: every recommendation traces back to a transparent formula."),
        (0, "Personal: advice is computed from the student's own stored profile."),
        (0, "Honest: effort hours and salary caveats are shown, not hidden."),
        (0, "Accessible: free resources, zero setup, runs on a laptop."),
        (0, "Resilient: works offline; AI failure never blocks the core product."),
        (0, "Extensible: provider and database can be swapped without rewriting logic."),
    ], 0.8, 2.05, 11.4, 3.8, size=15, gap=13, marker_color=GREEN)
    notes(s, "Six advantages, six design decisions — keep them paired in your mind.")

    s = base_slide(prs, name, 23, total)
    header(s, "Limitations", "Stated plainly")
    bullets(s, [
        (0, "Requirement weights come from a seeded baseline, not live job-posting data."),
        (0, "Salary figures are approximate bands and must not be read as offers."),
        (0, "Skill detection is dictionary-based, so unusual phrasing can be missed."),
        (0, "No authentication: identity is a browser-scoped id, suitable for demos only."),
        (0, "No progress tracking yet — readiness updates only when the profile changes."),
    ], 0.8, 2.05, 11.4, 3.4, size=15, gap=14, marker_color=AMBER)
    text(s, "Each limitation has a clear next step, covered on the following slide.",
         0.82, 5.85, 11.2, 0.5, size=13, color=MUTED, italic=True)
    notes(s, "Volunteering limitations before questions builds credibility.")

    s = base_slide(prs, name, 24, total)
    header(s, "Future scope", "The next three iterations")
    for i, (head, body, accent) in enumerate([
        ("Data", "Ingest live postings to refresh demand weights weekly; add salary sources with dates.", CYAN),
        ("Product", "Accounts, cross-device sync, progress tracking and mock interviews per role.", INDIGO),
        ("Scale", "Move to PostgreSQL, add caching and a college dashboard for batch monitoring.", GREEN),
    ]):
        card(s, 0.8 + i * 3.95, 2.15, 3.7, 2.3, head, body, accent=accent, title_size=16, body_size=12)
    bullets(s, [
        (0, "Short term: progress tracking and a progress-aware readiness score."),
        (0, "Medium term: verified company requirement data and mentor review workflow."),
        (0, "Long term: regional-language support and a placement-cell analytics view."),
    ], 0.8, 4.85, 11.4, 1.9, size=13, gap=9)
    notes(s, "Tie each future item to a limitation from the previous slide.")

    s = base_slide(prs, name, 25, total)
    header(s, "Conclusion", "From vague ambition to a dated plan")
    bullets(s, [
        (0, "The project replaces generic advice with a measured gap and a sequenced plan."),
        (0, "Deterministic scoring keeps the numbers trustworthy; the LLM adds explanation, not invention."),
        (0, "Basics-first paths and effort hours make the plan realistic enough to follow."),
        (0, "A multi-user local stack makes it demonstrable in a classroom without infrastructure."),
        (0, "Every limitation identified points to a concrete, achievable next iteration."),
    ], 0.8, 2.05, 11.4, 3.6, size=15, gap=14)
    text(s, "A student should leave the platform knowing exactly what to study tomorrow morning.",
         0.82, 5.95, 11.2, 0.6, size=15.5, color=CYAN, bold=True)
    notes(s, "Close the argument, then move to the team slide and invite questions.")

    s = base_slide(prs, name, 26, total)
    header(s, "Team", "Who built what")
    for i, (person, role) in enumerate([
        ("Swayam Kaserniya", "Project lead · backend architecture · recommendation engine"),
        ("Sumit Pawar", "AI integration · prompt design · testing & validation"),
        ("Swaraj", "Frontend experience · chat interface · reporting & documentation"),
    ]):
        y = 2.05 + i * 1.5
        rect(s, 0.85, y, 11.6, 1.25, fill=CARD, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
        rect(s, 1.08, y + 0.28, 0.7, 0.7, fill=INDIGO, shape=MSO_SHAPE.OVAL)
        text(s, person[:1], 1.08, y + 0.28, 0.7, 0.7, size=20, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, person, 2.0, y + 0.24, 4.0, 0.4, size=16, color=WHITE, bold=True)
        text(s, role, 2.0, y + 0.68, 9.5, 0.35, size=12, color=MUTED)
    notes(s, "Credit the team evenly; the roles above reflect the division of work.")

    s = base_slide(prs, name, 27, total)
    header(s, "References", "Sources and tools")
    bullets(s, [
        (0, "FastAPI documentation — fastapi.tiangolo.com"),
        (0, "React documentation — react.dev"),
        (0, "SQLAlchemy 2.0 documentation — docs.sqlalchemy.org"),
        (0, "OpenRouter API reference — openrouter.ai/docs"),
        (0, "ReportLab user guide — reportlab.com/docs"),
        (0, "Python-docx and pdfplumber documentation"),
        (0, "Free learning resources referenced in the app (py4e, SQLBolt, Google ML Crash Course, roadmap.sh)"),
    ], 0.8, 2.05, 11.4, 3.8, size=14, gap=11)
    notes(s, "Keep this slide brief; it exists for completeness.")

    closing(prs, name, 28, total, "Thank you", "Questions & live demonstration")
    prs.save(OUT / "04_Skill_Bridge_AI_Full_Presentation.pptx")


if __name__ == "__main__":
    deck_intro()
    deck_techniques()
    deck_extras()
    deck_full()
    for f in sorted(OUT.glob("*.pptx")):
        print(f"{f.name}  ({f.stat().st_size/1024:.0f} KB)")
