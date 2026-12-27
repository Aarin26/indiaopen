"""Assemble a shareable report and render it to PDF with embedded SQL."""
from html import escape
from pathlib import Path
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, LongTable, PageBreak, PageTemplate, Paragraph,
    Preformatted, Spacer, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
PARTS = [
    ("CFO decision memo", REPORT / "cfo_memo.md"),
    ("Data quality and cleaning", ROOT / "docs/cleaning_audit.md"),
    ("Metric definitions and unit economics", ROOT / "docs/metrics.md"),
    ("Unit economics by city and hour band", REPORT / "unit_economics.md"),
    ("The 12 business questions and SQL", REPORT / "answers.md"),
    ("Free-delivery experiment", REPORT / "experiment.md"),
    ("Store schedule scenario", REPORT / "schedule.md"),
    ("Daytime ordering", REPORT / "daytime.md"),
    ("Demand forecast", REPORT / "forecast.md"),
    ("AI judgment", ROOT / "docs/ai_usage.md"),
]

sections = []
for title, path in PARTS:
    content = path.read_text(encoding="utf-8").strip()
    content = re.sub(r"^# .+\n", "", content, count=1)
    sections.append(f"# {title}\n\n{content}")
markdown = (
    "# Zippto Night Owl | Final analysis report\n\n"
    "Prepared for Zippto's CFO. Dataset v1.1, 16 weeks of orders, "
    "with night service beginning 28 September 2026. Amounts are in INR.\n\n"
    + "\n\n".join(sections) + "\n"
)
(REPORT / "FINAL_REPORT.md").write_text(markdown, encoding="utf-8")

font = Path("C:/Windows/Fonts/arial.ttf")
bold = Path("C:/Windows/Fonts/arialbd.ttf")
if font.exists() and bold.exists():
    pdfmetrics.registerFont(TTFont("ReportSans", str(font)))
    pdfmetrics.registerFont(TTFont("ReportSans-Bold", str(bold)))
    pdfmetrics.registerFontFamily(
        "ReportSans", normal="ReportSans", bold="ReportSans-Bold"
    )
    body_font = "ReportSans"
    bold_font = "ReportSans-Bold"
else:
    body_font = "Helvetica"
    bold_font = "Helvetica-Bold"

navy = colors.HexColor("#14243A")
muted = colors.HexColor("#40556C")
pale = colors.HexColor("#EDF1F4")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle", fontName=bold_font, fontSize=19, leading=24,
    textColor=navy, spaceAfter=14,
))
styles.add(ParagraphStyle(
    name="Section", fontName=bold_font, fontSize=13, leading=17,
    textColor=navy, spaceBefore=16, spaceAfter=8, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="Subsection", fontName=bold_font, fontSize=10, leading=13,
    textColor=navy, spaceBefore=11, spaceAfter=6, keepWithNext=True,
))
styles.add(ParagraphStyle(
    name="ReportBody", fontName=body_font, fontSize=8.7, leading=12.5,
    textColor=navy, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="TableCell", fontName=body_font, fontSize=7.2, leading=9.5,
    textColor=navy,
))
styles.add(ParagraphStyle(
    name="TableHeader", fontName=bold_font, fontSize=7.2, leading=9.5,
    textColor=colors.white,
))
styles.add(ParagraphStyle(
    name="Footer", fontName=body_font, fontSize=7.2, leading=9,
    textColor=muted, alignment=TA_CENTER,
))


def inline_markup(value: str) -> str:
    value = escape(value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.+?)`", r"<font color='#355A78'>\1</font>", value)
    value = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", value)
    return value


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CDD6DE"))
    canvas.line(42, 38, A4[0] - 42, 38)
    text = f"Zippto Night Owl  |  Page {doc.page}"
    Paragraph(text, styles["Footer"]).wrapOn(canvas, 300, 15)
    canvas.setFont(body_font, 7.2)
    canvas.setFillColor(muted)
    canvas.drawCentredString(A4[0] / 2, 24, text)
    canvas.restoreState()


doc = BaseDocTemplate(
    str(REPORT / "Zippto_Night_Owl_Report.pdf"), pagesize=A4,
    leftMargin=42, rightMargin=42, topMargin=42, bottomMargin=48,
)
doc.addPageTemplates(PageTemplate(
    id="body",
    frames=Frame(42, 48, A4[0] - 84, A4[1] - 90, id="body"),
    onPage=footer,
))

story = []
lines = markdown.splitlines()
index = 0
section_number = 0
while index < len(lines):
    line = lines[index].strip()
    if not line:
        index += 1
        continue
    if line.startswith("# "):
        section_number += 1
        if section_number == 3:
            story.append(PageBreak())
        story.append(Paragraph(inline_markup(line[2:]), styles[
            "ReportTitle" if section_number == 1 else "Section"
        ]))
    elif line.startswith("### "):
        story.append(Paragraph(inline_markup(line[4:]), styles["Subsection"]))
    elif line.startswith("## "):
        story.append(Paragraph(inline_markup(line[3:]), styles["Subsection"]))
    elif line.startswith("```"):
        code = []
        index += 1
        while index < len(lines) and not lines[index].startswith("```"):
            code.extend(textwrap.wrap(
                lines[index], width=96, break_long_words=False,
                break_on_hyphens=False, subsequent_indent="  ",
            ) or [""])
            index += 1
        story.append(Preformatted(
            "\n".join(code),
            ParagraphStyle(
                "SQL", fontName="Courier", fontSize=6.8, leading=9.1,
                textColor=navy, backColor=pale, leftIndent=6,
                rightIndent=6, spaceBefore=4, spaceAfter=8,
            ),
            maxLineLength=96,
        ))
    elif line.startswith("| "):
        rows = []
        while index < len(lines) and lines[index].startswith("| "):
            cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                rows.append(cells)
            index += 1
        index -= 1
        if rows:
            width = (A4[0] - 84) / len(rows[0])
            table = LongTable(
                [
                    [Paragraph(inline_markup(cell), styles[
                        "TableHeader" if row_index == 0 else "TableCell"
                    ]) for cell in row]
                    for row_index, row in enumerate(rows)
                ],
                colWidths=[width] * len(rows[0]),
                repeatRows=1, hAlign="LEFT",
            )
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, pale]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([Spacer(1, 4), table, Spacer(1, 8)])
    elif re.match(r"^\d+\. ", line):
        story.append(Paragraph(inline_markup(line), styles["Subsection"]))
    else:
        story.append(Paragraph(inline_markup(line), styles["ReportBody"]))
    index += 1
doc.build(story)
print("Wrote report/FINAL_REPORT.md and report/Zippto_Night_Owl_Report.pdf")
