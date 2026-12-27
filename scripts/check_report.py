"""Check the PDF contents and render representative pages for visual review."""
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "report/Zippto_Night_Owl_Report.pdf"
pdf = pymupdf.open(str(path))
text = "\n".join(page.get_text() for page in pdf)
required = [
    "CFO decision memo",
    "Data quality and cleaning",
    "The 12 business questions and SQL",
    "Free-delivery experiment",
    "Store schedule scenario",
    "Daytime ordering",
    "Demand forecast",
    "AI judgment",
]
for phrase in required:
    if phrase not in text:
        raise AssertionError(f"Missing PDF section: {phrase}")
if text.count("Source") < 12:
    raise AssertionError("The PDF is missing answer query references.")
print("Pages", len(pdf))
print("All report sections and answer sources are present.")
out = ROOT / "data/work"
for index in (0, 2, 3, 4, len(pdf) - 1):
    page = pdf[index]
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5))
    image = out / f"report_page_{index + 1}.png"
    pixmap.save(str(image))
    print(image)
