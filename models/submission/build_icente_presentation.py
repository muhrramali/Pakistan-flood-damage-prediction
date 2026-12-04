from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
import os

PROJECT = r"d:\7TH SEM\Pakistan Flood Research\Flood_AI_Code_Package"
FIG = os.path.join(PROJECT, "models", "reproduction", "results", "figs")
OUT = os.path.join(PROJECT, "models", "submission", "ICENTE26_Flood_Damage_Conference_Presentation.pptx")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

NAVY = RGBColor(18, 38, 63)
BLUE = RGBColor(48, 105, 152)
CYAN = RGBColor(60, 166, 180)
CORAL = RGBColor(232, 119, 97)
GOLD = RGBColor(226, 174, 73)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(34, 44, 56)
MUTED = RGBColor(103, 116, 130)
LIGHT = RGBColor(239, 244, 247)
PALE = RGBColor(248, 250, 252)


def rect(slide, x, y, w, h, fill, radius=False, line=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def textbox(slide, x, y, w, h, text="", size=18, color=INK, bold=False,
            align=PP_ALIGN.LEFT, font="Aptos", valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return box


def title(slide, text, subtitle=None, number=None):
    textbox(slide, 0.65, 0.38, 11.9, 0.55, text, 26, NAVY, True)
    rect(slide, 0.65, 1.02, 12.03, 0.025, CYAN)
    if subtitle:
        textbox(slide, 0.65, 1.12, 11.9, 0.38, subtitle, 11, MUTED)
    if number:
        textbox(slide, 12.35, 0.42, 0.35, 0.35, str(number), 10, MUTED, True, PP_ALIGN.RIGHT)


def footer(slide, source="ICENTE 2026"):
    textbox(slide, 0.65, 7.12, 8.5, 0.18, source, 8, MUTED)
    textbox(slide, 12.05, 7.12, 0.65, 0.18, "RESEARCH", 8, MUTED, True, PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, kicker, headline, body, accent=CYAN):
    rect(slide, x, y, w, h, WHITE, True, RGBColor(220, 227, 232))
    rect(slide, x, y, 0.08, h, accent, True)
    textbox(slide, x + 0.25, y + 0.22, w - 0.45, 0.25, kicker.upper(), 9, accent, True)
    textbox(slide, x + 0.25, y + 0.58, w - 0.45, 0.55, headline, 20, NAVY, True)
    textbox(slide, x + 0.25, y + 1.18, w - 0.45, h - 1.38, body, 11, MUTED)


def bullet_list(slide, x, y, w, h, bullets, size=16, color=INK, accent=CYAN):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Aptos"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(10)
        p.text = "●  " + item


# 1. Title
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
rect(slide, 0, 0, 0.16, 7.5, CYAN)
textbox(slide, 0.85, 1.15, 11.6, 0.9,
        "District-Level Flood Damage Prediction\nin Pakistan",
        34, NAVY, True)
textbox(slide, 0.85, 2.25, 10.8, 0.72,
        "Hierarchical Models and Conformal Intervals",
        24, BLUE, True)
rect(slide, 0.85, 3.18, 2.0, 0.06, CORAL)
textbox(slide, 0.85, 3.48, 8.8, 0.55,
        "Muhrram Ali  •  Sumayyea Salahuddin",
        16, INK, True)
textbox(slide, 0.85, 4.02, 8.8, 0.4,
        "ICENTE 2026  |  Full Research Presentation",
        12, MUTED)
textbox(slide, 0.85, 6.55, 11.6, 0.35,
        "Reproducible event-level holdout • hierarchical prediction • uncertainty diagnostics",
        11, MUTED)

# 2. Executive takeaway
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, WHITE)
title(slide, "Executive takeaway", "The key result is what did not improve—and why that matters", "02")
card(slide, 0.65, 1.65, 3.85, 4.55, "Main finding",
     "Simplicity remained competitive",
     "The province mean was strongest for houses damaged; random forest was strongest for fatalities.",
     CYAN)
card(slide, 4.74, 1.65, 3.85, 4.55, "Validation",
     "Event holdout is demanding",
     "A genuinely unseen flood exposes substantial error growth compared with row-level and district-grouped splits.",
     BLUE)
card(slide, 8.83, 1.65, 3.85, 4.55, "Uncertainty",
     "Coverage was not calibrated",
     "Nine of twelve disjoint allocations produced unbounded nominal 90% intervals for each outcome.",
     CORAL)
footer(slide)

# 3. Context
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
title(slide, "Why district-level prediction matters", "National totals conceal highly unequal local impacts", "03")
textbox(slide, 0.75, 1.55, 5.2, 1.0,
        "A district estimate can support\npost-event prioritization",
        24, NAVY, True)
bullet_list(slide, 0.75, 2.75, 5.25, 2.8, [
    "Rapidly identify districts needing housing and humanitarian support",
    "Separate local impact from national-scale totals",
    "Benchmark models before future floods arrive",
], 15)
slide.shapes.add_picture(os.path.join(FIG, "fig1_overview.png"), Inches(6.35), Inches(1.55), width=Inches(6.25))
footer(slide)

# 4. Data
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, WHITE)
title(slide, "Study data", "A small, reproducible compilation spanning four flood events", "04")

stats = [
    ("30", "district–event records"),
    ("21", "province–district pairs"),
    ("4", "held-out flood events"),
    ("15", "districts observed once"),
]
for i, (n, label) in enumerate(stats):
    x = 0.75 + i * 3.08
    rect(slide, x, 1.55, 2.78, 1.42, LIGHT, True)
    textbox(slide, x + 0.18, 1.76, 2.42, 0.55, n, 28, NAVY, True, PP_ALIGN.CENTER)
    textbox(slide, x + 0.18, 2.36, 2.42, 0.35, label, 11, MUTED, True, PP_ALIGN.CENTER)

rect(slide, 0.75, 3.35, 5.85, 2.75, PALE, True)
textbox(slide, 1.05, 3.68, 5.25, 0.38, "OUTCOMES", 10, CYAN, True)
textbox(slide, 1.05, 4.15, 5.25, 0.55, "Damaged houses", 18, NAVY, True)
textbox(slide, 1.05, 4.63, 5.25, 0.55, "779 – 120,000", 22, BLUE, True)
textbox(slide, 1.05, 5.18, 5.25, 0.55, "Fatalities: 12 – 210", 18, NAVY, True)

rect(slide, 6.83, 3.35, 5.85, 2.75, PALE, True)
textbox(slide, 7.13, 3.68, 5.25, 0.38, "DATA LIMIT", 10, CORAL, True)
textbox(slide, 7.13, 4.13, 5.05, 1.55,
        "Reporting cutoffs and source tables\nare not fully harmonized.",
        20, NAVY, True)
textbox(slide, 7.13, 5.54, 5.05, 0.35,
        "Counts are interpreted as recorded.",
        11, MUTED)
footer(slide)

# 5. Objective
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
title(slide, "Research questions", "Three questions designed to test transferability", "05")
card(slide, 0.75, 1.65, 3.75, 4.65, "RQ 1", "Prediction",
     "Does hierarchical fusion outperform baselines under a held-out event?",
     CYAN)
card(slide, 4.79, 1.65, 3.75, 4.65, "RQ 2", "Validation",
     "How sensitive is accuracy to event, district, row and time-based splits?",
     BLUE)
card(slide, 8.83, 1.65, 3.75, 4.65, "RQ 3", "Uncertainty",
     "Do conformal intervals remain informative when events are disjoint?",
     CORAL)
footer(slide)

# 6. Method
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, WHITE)
title(slide, "Hierarchical modeling method", "Separate event-scale structure from district-scale deviations", "06")

# Flow
rect(slide, 0.75, 2.05, 2.55, 1.55, NAVY, True)
textbox(slide, 1.02, 2.35, 2.02, 0.38, "EVENT LEVEL", 10, CYAN, True)
textbox(slide, 1.02, 2.80, 2.02, 0.55, "Rainfall • flooded area\ncalamity-hit districts", 13, WHITE, True)

textbox(slide, 3.35, 2.55, 0.55, 0.35, "→", 24, MUTED, True, PP_ALIGN.CENTER)

rect(slide, 3.95, 2.05, 2.55, 1.55, BLUE, True)
textbox(slide, 4.22, 2.35, 2.02, 0.38, "DISTRICT LEVEL", 10, WHITE, True)
textbox(slide, 4.22, 2.80, 2.02, 0.55, "Location • flood type\nsmoothed local memory", 13, WHITE, True)

textbox(slide, 6.55, 2.55, 0.55, 0.35, "→", 24, MUTED, True, PP_ALIGN.CENTER)

rect(slide, 7.15, 1.82, 2.72, 2.02, NAVY, True)
textbox(slide, 7.45, 2.15, 2.12, 0.38, "FITTED GATE", 10, CYAN, True)
textbox(slide, 7.45, 2.58, 2.12, 0.78, "Learns how to combine\nthe two branches", 14, WHITE, True)

textbox(slide, 9.95, 2.55, 0.55, 0.35, "→", 24, MUTED, True, PP_ALIGN.CENTER)

rect(slide, 10.55, 2.05, 2.05, 1.55, CORAL, True)
textbox(slide, 10.82, 2.35, 1.52, 0.38, "PREDICTION", 10, WHITE, True)
textbox(slide, 10.82, 2.78, 1.52, 0.55, "log(1 + impact)", 13, WHITE, True)

textbox(slide, 0.75, 4.55, 11.85, 0.45,
        "Correction: in the nested design, event models are refitted inside each inner fold.",
        16, NAVY, True, PP_ALIGN.CENTER)
textbox(slide, 0.75, 5.25, 11.85, 0.65,
        "Gate fitting, shrinkage and branch predictions use only corresponding training folds.",
        13, MUTED, False, PP_ALIGN.CENTER)
footer(slide)

# 7. Validation
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
title(slide, "Leave-one-event-out validation", "One complete flood is held out at a time", "07")

years = [2010, 2011, 2022, 2025]
colors = [CYAN, BLUE, GOLD, CORAL]
for i, (year, col) in enumerate(zip(years, colors)):
    x = 1.05 + i * 2.85
    rect(slide, x, 2.05, 2.35, 1.15, col, True)
    textbox(slide, x, 2.38, 2.35, 0.42, str(year), 22, WHITE, True, PP_ALIGN.CENTER)
    textbox(slide, x, 3.35, 2.35, 0.38,
            "TRAIN" if year != 2025 else "HELD OUT",
            10, NAVY if year != 2025 else CORAL, True, PP_ALIGN.CENTER)

textbox(slide, 1.05, 4.35, 11.25, 0.42,
        "Repeat the process for 2010, 2011, 2022 and 2025.",
        18, NAVY, True, PP_ALIGN.CENTER)
textbox(slide, 1.05, 5.05, 11.25, 0.75,
        "Metric: mean absolute error on log(1 + damaged houses) and log(1 + fatalities)",
        14, MUTED, False, PP_ALIGN.CENTER)
footer(slide)

# 8. Main results
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, WHITE)
title(slide, "Primary results", "The hierarchical model did not outperform the strongest simple or flat baseline", "08")

slide.shapes.add_picture(os.path.join(FIG, "fig3_model_comparison.png"), Inches(0.65), Inches(1.55), width=Inches(7.55))

rect(slide, 8.55, 1.55, 4.12, 2.05, LIGHT, True)
textbox(slide, 8.85, 1.82, 3.52, 0.34, "Houses damaged", 11, CYAN, True)
textbox(slide, 8.85, 2.25, 3.52, 0.43, "Province mean  0.929", 19, NAVY, True)
textbox(slide, 8.85, 2.78, 3.52, 0.43, "Nested gate  1.416", 16, MUTED, True)

rect(slide, 8.55, 3.85, 4.12, 2.05, LIGHT, True)
textbox(slide, 8.85, 4.12, 3.52, 0.34, "Fatalities", 11, CORAL, True)
textbox(slide, 8.85, 4.55, 3.52, 0.43, "Random forest  0.407", 19, NAVY, True)
textbox(slide, 8.85, 5.08, 3.52, 0.43, "Nested gate  0.417", 16, MUTED, True)

textbox(slide, 8.55, 6.18, 4.12, 0.45,
        "Lower MAE is better",
        11, MUTED, True, PP_ALIGN.CENTER)
footer(slide, "Source: Leave-one-event-out reproduction; MAE on log1p scale")

# 9. Sensitivity
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
title(slide, "Validation sensitivity", "How the split changes the apparent difficulty", "09")

table_data = [
    ("Design", "Houses Ridge", "Fatalities Ridge"),
    ("Random rows", "0.817", "0.440"),
    ("Unseen district", "0.789", "0.446"),
    ("Unseen event", "1.489", "0.819"),
    ("Forward event", "1.385", "0.753"),
]
shape = slide.shapes.add_table(len(table_data), 3, Inches(0.75), Inches(1.75), Inches(7.2), Inches(4.25))
table = shape.table
table.columns[0].width = Inches(3.2)
table.columns[1].width = Inches(2.0)
table.columns[2].width = Inches(2.0)
for r in range(len(table_data)):
    for c in range(3):
        cell = table.cell(r, c)
        cell.text = table_data[r][c]
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if r == 0 else (WHITE if r % 2 else LIGHT)
        cell.margin_left = Inches(0.12)
        cell.margin_right = Inches(0.12)
        cell.margin_top = Inches(0.10)
        cell.margin_bottom = Inches(0.10)
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            p.font.name = "Aptos"
            p.font.size = Pt(13)
            p.font.bold = r == 0
            p.font.color.rgb = WHITE if r == 0 else INK

rect(slide, 8.35, 1.75, 4.28, 4.25, WHITE, True, RGBColor(220, 227, 232))
textbox(slide, 8.65, 2.10, 3.68, 0.38, "Interpretation", 11, CORAL, True)
textbox(slide, 8.65, 2.65, 3.68, 1.12,
        "A random split is easier\nthan an unseen flood.",
        24, NAVY, True)
textbox(slide, 8.65, 4.20, 3.68, 1.15,
        "MAE rises for both outcomes\nwhen event membership is excluded.",
        14, MUTED)
footer(slide)

# 10. Uncertainty
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, WHITE)
title(slide, "Uncertainty diagnostic", "Pooled coverage can coexist with unbounded intervals", "10")

slide.shapes.add_picture(os.path.join(FIG, "fig4_gate_uncertainty.png"), Inches(0.65), Inches(1.55), width=Inches(7.1))

rect(slide, 8.05, 1.55, 4.62, 1.55, LIGHT, True)
textbox(slide, 8.35, 1.82, 4.02, 0.38, "DISJOINT ALLOCATION", 10, CORAL, True)
textbox(slide, 8.35, 2.23, 4.02, 0.55, "9 / 12 unbounded", 24, NAVY, True)

rect(slide, 8.05, 3.35, 4.62, 2.55, PALE, True)
textbox(slide, 8.35, 3.65, 4.02, 0.38, "2025 held out", 10, BLUE, True)
textbox(slide, 8.35, 4.10, 4.02, 0.50, "3 / 7  houses covered", 17, NAVY, True)
textbox(slide, 8.35, 4.70, 4.02, 0.50, "6 / 7  fatalities covered", 17, NAVY, True)
textbox(slide, 8.35, 5.28, 4.02, 0.35, "Finite intervals used 2022 calibration.", 10, MUTED)
footer(slide)

# 11. Contribution and limitations
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, PALE)
title(slide, "Contribution and limitations", "What this benchmark establishes—and what it cannot establish", "11")
card(slide, 0.75, 1.65, 3.75, 4.65, "Contribution", "A corrected nested benchmark",
     "Event branches are refitted inside inner folds, with leakage-free gate and shrinkage fitting.",
     CYAN)
card(slide, 4.79, 1.65, 3.75, 4.65, "Evidence", "Event transfer is difficult",
     "Only four flood events limit model ranking, calibration and statistical inference.",
     BLUE)
card(slide, 8.83, 1.65, 3.75, 4.65, "Limitation", "Not operational",
     "Consistent source cutoffs, district exposure and future independently observed floods are required.",
     CORAL)
footer(slide)

# 12. Conclusion
slide = prs.slides.add_slide(prs.slide_layouts[6])
rect(slide, 0, 0, 13.333, 7.5, NAVY)
textbox(slide, 0.85, 0.75, 11.7, 0.55, "Conclusion", 26, CYAN, True)
textbox(slide, 0.85, 1.75, 11.4, 1.05,
        "Event-aware validation shows that flood impact\nprediction remains highly uncertain.",
        32, WHITE, True)
rect(slide, 0.85, 3.15, 11.55, 0.04, CYAN)
bullet_list(slide, 0.85, 3.55, 11.2, 2.1, [
    "The province mean and random forest outperformed the nested gate on this compilation.",
    "Unseen-event performance was worse than random-row and district-grouped performance.",
    "Disjoint conformal calibration often produced unbounded intervals.",
], 16, WHITE, CYAN)
textbox(slide, 0.85, 6.45, 11.4, 0.42,
        "Questions  •  Discussion  •  Collaboration",
        16, WHITE, True, PP_ALIGN.CENTER)

prs.save(OUT)
print(OUT)
