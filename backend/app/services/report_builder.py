from __future__ import annotations

from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = Path(__file__).resolve().parents[3] / "data" / "reports"
STY = getSampleStyleSheet()


def _footer(title: str, source: str, updated: str):
    def fn(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(15 * mm, 8 * mm, f"Skill Bridge AI | {title} | Data: {source}, {updated} | Figures approximate | Page {doc.page}")
        canvas.restoreState()
    return fn


def build_pdf(kind: str, ctx: dict) -> str:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{kind}-{ctx['profile_id']}-{int(datetime.now().timestamp())}.pdf"
    title = {"skill-gap": "Skill-Gap Report", "roadmap": "Learning Roadmap", "company": "Company Brochure"}.get(kind, kind)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=15 * mm, bottomMargin=16 * mm)
    story = [Paragraph(title, STY["Heading1"]), Paragraph(f"Role: {ctx.get('role','')} | Company: {ctx.get('company','')}", STY["BodyText"]), Spacer(1, 4 * mm)]
    story.append(Paragraph(f"Readiness: {ctx.get('score','-')}% ({ctx.get('model','rule-based')})", STY["Heading2"]))

    gap = ctx.get("gap", {})
    rows = [["Skill", "Share %", "Status"]]
    for s in gap.get("have", []):
        rows.append([s["skill"], s.get("share_pct", ""), "have"])
    for s in gap.get("partial", []):
        rows.append([s["skill"], s.get("share_pct", ""), "partial"])
    for s in gap.get("missing", []):
        rows.append([s["skill"], s.get("share_pct", ""), "missing"])
    t = Table(rows, colWidths=[80 * mm, 30 * mm, 40 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3A5F")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.25, colors.grey)]))
    story += [t, Spacer(1, 4 * mm)]

    recs = ctx.get("recommendations", [])[:8]
    if recs:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.barh([r["skill"] for r in recs][::-1], [r["score"] for r in recs][::-1], color="#1F3A5F")
        ax.set_title("Recommended skills (score)")
        fig.tight_layout()
        img = path.with_suffix(".png")
        fig.savefig(img, dpi=140)
        plt.close(fig)
        story.append(Image(str(img), width=160 * mm, height=93 * mm))

    doc.build(story, onFirstPage=_footer(title, ctx.get("source", "baseline"), ctx.get("updated_on", "")), onLaterPages=_footer(title, ctx.get("source", "baseline"), ctx.get("updated_on", "")))
    return str(path)
