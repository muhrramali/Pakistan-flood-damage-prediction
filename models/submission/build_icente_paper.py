from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import os

PROJECT = r"d:\7TH SEM\Pakistan Flood Research\Flood_AI_Code_Package"
TEMPLATE = r"C:\Users\Pcw\Downloads\paper_template_eng (1).docx"
OUT = r"C:\Users\Pcw\Downloads\ICENTE26_District_Level_Flood_Damage_Paper.docx"
FIG = os.path.join(PROJECT, "models", "reproduction", "results", "figs")

doc = Document(TEMPLATE)
body = doc._element.body
sect_pr = body.sectPr
for child in list(body):
    if child is not sect_pr:
        body.remove(child)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing = 1.05
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.first_line_indent = Inches(0.20)

for name in ("Heading 1", "Heading 2", "Title"):
    style = doc.styles[name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
doc.styles["Heading 1"].font.size = Pt(11)
doc.styles["Heading 1"].font.bold = True
doc.styles["Heading 1"].paragraph_format.keep_with_next = True
doc.styles["Heading 1"].paragraph_format.space_before = Pt(8)
doc.styles["Heading 1"].paragraph_format.space_after = Pt(4)

for sec in doc.sections:
    sec.top_margin = Inches(0.65)
    sec.bottom_margin = Inches(0.65)
    sec.left_margin = Inches(0.65)
    sec.right_margin = Inches(0.65)


def heading(text):
    p = doc.add_paragraph(text, style="Heading 1")
    p.paragraph_format.first_line_indent = Inches(0)
    return p


def para(text, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0.20 if indent else 0)
    p.add_run(text)
    return p


def centered_picture(path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    p.add_run().add_picture(path, width=Inches(6.8))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.first_line_indent = Inches(0)
    cp.add_run(caption).bold = True


def table_caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_before = Pt(4)
    p.add_run(text).bold = True


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for j, value in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = value
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Inches(0)
            for r in p.runs:
                r.bold = True
                r.font.name = "Times New Roman"
                r.font.size = Pt(9)
    for row in rows:
        cells = table.add_row().cells
        for j, value in enumerate(row):
            cells[j].text = str(value)
            for p in cells[j].paragraphs:
                p.paragraph_format.first_line_indent = Inches(0)
                p.paragraph_format.space_after = Pt(0)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(9)
    return table


def equation(text, number):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    p.add_run(text).italic = True
    p.add_run(" " * 55 + number)


p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(3)
r = p.add_run("District-Level Flood Damage Prediction in Pakistan with Hierarchical Models and Conformal Intervals")
r.bold = True
r.font.name = "Times New Roman"
r.font.size = Pt(16)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
r = p.add_run("A Reproducible Hierarchical Regression and Disjoint-Event Uncertainty Study")
r.italic = True
r.font.name = "Times New Roman"
r.font.size = Pt(11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Muhrram Ali¹ and Sumayyea Salahuddin²")
r.bold = True
r.font.name = "Times New Roman"
r.font.size = Pt(10)

for text in (
    "¹Department of Computer Science, Faculty of Engineering and Technology, Institution, City, Pakistan",
    "²Department, Faculty, University, City, Pakistan",
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(9)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Inches(0)
p.paragraph_format.space_after = Pt(7)
r = p.add_run("Corresponding author: muhrram.ali@example.com   |   ORCID: 0000-0000-0000-0000")
r.font.name = "Times New Roman"
r.font.size = Pt(9)

heading("ABSTRACT")
para(
    "District-level flood impact estimates can support post-event assessment when direct reports are incomplete. "
    "This study evaluates predictive models for damaged houses and fatalities using 30 district-event records from "
    "four Pakistan floods observed between 2010 and 2025. Leave-one-event-out validation compared a nested two-level "
    "regression with event and district components against simple baselines and flat regressors. On the log1p scale, "
    "the nested gated model achieved mean absolute errors of 1.416 for damaged houses and 0.417 for fatalities. It "
    "did not improve on the provincial mean for houses or random forest for fatalities. Disjoint fitting, calibration "
    "and test events produced unbounded nominal 90% intervals in nine of twelve allocations for each outcome, "
    "demonstrating that limited event coverage substantially constrains uncertainty estimation.",
    indent=False,
)
p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Inches(0)
r = p.add_run("Keywords: ")
r.bold = True
p.add_run("flood damage; Pakistan; hierarchical regression; leave-one-event-out; conformal prediction")

heading("1. INTRODUCTION")
para("Flood damage estimation is required to prioritize emergency response, allocate recovery support and assess long-term exposure, particularly when district-level reporting is delayed or incomplete [1]. Pakistan provides a high-impact application setting because the timing, scale and spatial concentration of flooding vary substantially between events. National totals do not reveal whether individual districts experienced relatively severe housing loss or mortality, while district records remain sparse and uneven across floods [2].")
para("Prior work in flood damage assessment has considered statistical, machine-learning and geospatial approaches. However, many validation designs evaluate individual observations and may therefore allow observations from the same event to appear in both training and testing. This can overstate transferability because event characteristics are shared across districts. The problem is especially important for small compilations: an apparently acceptable pooled accuracy or coverage value may conceal substantial differences between held-out floods.")
para("The objectives of this study are to (i) compare hierarchical, baseline and flat models under leave-one-event-out (LOEO) validation; (ii) quantify the sensitivity of point accuracy to event, district, row and chronological splits; and (iii) evaluate whether district-pooled conformal intervals remain useful when fitting, calibration and testing are separated between events. The principal contribution is a corrected nested hierarchical benchmark that avoids inner-fold leakage and explicitly exposes limitations arising from only four observed flood events.")

heading("1.1. Research Scope")
para("The study is retrospective rather than operational. Predictor variables describe each record as compiled, while the evaluated task is estimation of recorded district-level damaged-house and fatality counts for an unseen event. No claim is made that the observed figures are complete or directly comparable in reporting boundary, source or cutoff time.")

heading("2. MATERIALS AND METHODS")
heading("2.1. Data")
para("The compilation contains 30 district-event observations across 21 province-district pairs and four event years: 2010, 2011, 2022 and 2025. The year-specific counts are 8, 4, 11 and 7 records, respectively. Damaged-house counts range from 779 to 120,000, and fatalities range from 12 to 210. Fifteen districts occur only once. Because reporting sources and cutoff conventions are not fully harmonized, all counts are interpreted as recorded in the supplied compilation rather than as verified harm totals.")
para("Administrative predictors include affected-district totals, latitude, longitude and smoothed district and province deviations. Hazard predictors include rainfall anomaly, flooded area and flood category. Broad source labels identify assessment and situation-report families, but row-level source tables and harmonized reporting cutoffs were unavailable. Both outcomes are modeled on the natural logarithm of one plus count, written log(1+y).")

heading("2.2. Hierarchical Model")
para("The event-level branch estimates the median log outcome for a held-out event from event-level predictors. The district-level branch estimates deviations from the event median using smoothed district and province encodings, geography and flood-type indicators. Smoothed encodings default to zero for an unseen group. A fitted gate combines the event and district branch predictions.")
para("In the nested variant, event branches are refitted inside each inner fold, and gate weights and shrinkage parameters are learned from corresponding out-of-fold branch predictions.")
equation("ŷ = g(x)ŷ_event + [1 − g(x)]ŷ_district", "(1)")
para("where ŷ_event is the event-level Ridge estimate, ŷ_district is the district-level estimate, and g(x) is a fitted gate.")
equation("MAE = (1/n) Σᵢ₌₁ⁿ |yᵢ − ŷᵢ|", "(2)")
para("where n is the number of held-out observations and yᵢ and ŷᵢ are observed and predicted log counts, respectively. Eq. (2) is the main point-performance metric.")

heading("2.3. Validation and Uncertainty")
para("The primary validation design uses LOEO folds, reserving one of the four event years for testing and fitting all remaining components on the other three years. The nested gate is compared with training mean, province mean, Ridge, random forest, XGBoost, LightGBM and additional flat or hierarchical baselines.")
para("Sensitivity analyses use random rows, district-grouped rows, event-grouped rows and chronological forward splits. The fixed standardized Ridge predictors are coordinates, rainfall anomaly, log flooded area and log calamity-hit districts. Metrics are computed on the log1p target, and row-wise inferential comparisons are excluded because districts within an event share characteristics.")
para("For the disjoint-event diagnostic, Ridge is fitted on two events, one event is used for calibration and the remaining event is tested. Twelve ordered allocations are evaluated for each outcome. For m calibration rows, the radius is the rank ceil[0.90(m+1)] absolute residual; the radius is infinite if this rank exceeds m [3].")

heading("3. RESULTS AND DISCUSSION")
heading("3.1. Dataset and National Context")
para("Figure 1 summarizes the national context and district-event records. The data contain substantial event-level variation, while district observations remain sparse and uneven. The design therefore prioritizes transparent event holdout over a larger but potentially leakage-prone row-level split.")
centered_picture(os.path.join(FIG, "fig1_overview.png"), "Figure 1. National event-year context and district-level damage records.")

heading("3.2. Main LOEO Comparison")
para("As shown in Table 1, the province mean achieved the lowest house MAE, while random forest achieved the lowest fatality MAE. The nested gate achieved a house MAE of 1.416 and a fatality MAE of 0.417.")
table_caption("Table 1. Leave-one-event-out model comparison.")
add_table(
    ["Model", "Houses MAE", "Fatalities MAE"],
    [
        ["Training mean", "0.941", "0.440"],
        ["Province mean", "0.929", "0.430"],
        ["Random forest", "1.111", "0.407"],
        ["XGBoost", "1.048", "0.483"],
        ["Original gated", "1.454", "0.412"],
        ["Nested gated", "1.416", "0.417"],
    ],
)
para("Table 1 reports MAE on the log1p scale. Rankings should be interpreted descriptively because four events provide limited empirical support for model selection.")
centered_picture(os.path.join(FIG, "fig3_model_comparison.png"), "Figure 2. Pooled and event-fold model mean absolute errors on the log1p scale.")

heading("3.3. Held-Out Prediction Behavior")
para("Figure 3 compares observed and predicted held-out values for both outcomes. The scatter pattern shows substantial dispersion and emphasizes that a pooled error measure is not sufficient to describe event-specific performance.")
centered_picture(os.path.join(FIG, "fig2_loeo_scatter.png"), "Figure 3. Observed versus LOEO-predicted log counts for houses and fatalities.")

heading("3.4. Validation Sensitivity")
para("Table 2 summarizes the fixed standardized Ridge and mean-baseline sensitivity analysis. House Ridge MAE increased from 0.817 under random rows to 1.489 under unseen-event holdout and 1.385 under forward holdout. The corresponding fatality values were 0.440, 0.819 and 0.753.")
table_caption("Table 2. Sensitivity of fixed Ridge and mean baselines across validation designs.")
add_table(
    ["Outcome", "Design", "Training mean", "Ridge"],
    [
        ["Houses", "Random rows", "0.801", "0.817"],
        ["Houses", "Unseen district", "0.808", "0.789"],
        ["Houses", "Unseen event", "0.941", "1.489"],
        ["Houses", "Forward event", "0.930", "1.385"],
        ["Fatalities", "Random rows", "0.460", "0.440"],
        ["Fatalities", "Unseen district", "0.494", "0.446"],
        ["Fatalities", "Unseen event", "0.440", "0.819"],
        ["Fatalities", "Forward event", "0.373", "0.753"],
    ],
)
para("The results demonstrate sensitivity to validation design and test composition. Random-row and district-grouped designs estimate more favorable regimes than genuinely forward or unseen-event application.")

heading("3.5. Conformal Uncertainty")
para("Exploratory pooled coverage for the corrected nested gate was 26/30 for both outcomes, with mean transformed widths of 5.123 for houses and 2.235 for fatalities.")
centered_picture(os.path.join(FIG, "fig4_gate_uncertainty.png"), "Figure 4. LOEO-conformal coverage and interval scale by holdout event.")
para("In the disjoint-event analysis, only allocations calibrated on the 11 records from 2022 produced finite intervals. Nine of twelve allocations per outcome had infinite radius. Against 2025, the finite interval covered 3/7 house counts and 6/7 fatality counts.")
table_caption("Table 3. Disjoint fit, calibration and test event diagnostic.")
add_table(
    ["Outcome", "Test event", "Calibration event", "Finite radius", "Coverage", "Log radius"],
    [
        ["Houses", "2010", "2022", "Yes", "8/8", "3.859"],
        ["Houses", "2011", "2022", "Yes", "4/4", "2.416"],
        ["Houses", "2025", "2022", "Yes", "3/7", "2.235"],
        ["Fatalities", "2010", "2022", "Yes", "7/8", "1.238"],
        ["Fatalities", "2011", "2022", "Yes", "4/4", "1.821"],
        ["Fatalities", "2025", "2022", "Yes", "6/7", "4.530"],
    ],
)
para("Table 3 is a sensitivity diagnostic rather than evidence of 90% predictive coverage. Within-event correlation also limits the usual row-exchangeability interpretation.")

heading("3.6. Practical Implications and Limitations")
para("The findings indicate that a complex hierarchical model can provide an auditable benchmark without outperforming simpler methods on this small dataset. Future work should collect independently observed floods, harmonize reporting cutoffs and source quality, and document the time at which predictive variables become available.")

heading("4. CONCLUSION")
para("This study evaluated district-level flood damage prediction in Pakistan using 30 district-event records and four held-out flood years. The corrected nested hierarchical model did not improve on the strongest simple or flat comparisons: the province mean had lower house MAE, and random forest had lower fatality MAE.")
para("The disjoint-event uncertainty diagnostic revealed that nominal 90% intervals were unbounded in nine of twelve allocations per outcome. Apparent pooled coverage should therefore not be treated as evidence of calibrated event transfer. The present benchmark provides a transparent basis for stronger future studies once additional independent events and documented district-level exposure records become available.")

heading("ACKNOWLEDGMENT")
para("Institutional, technical or financial support may be acknowledged here when applicable. Grant or project numbers should be included if available.", indent=False)

heading("DECLARATIONS")
for text in (
    "Funding: State whether the study received funding.",
    "Conflict of interest: The authors declare no known competing financial or personal interests.",
    "Ethics approval: Not applicable to the compiled retrospective dataset.",
    "Data availability: The district, national, province and event data are included in the accompanying reproducible code package.",
    "Author contributions: Muhrram Ali and Sumayyea Salahuddin developed and interpreted the study; specific contribution details should be completed before submission.",
):
    para(text, indent=False)

heading("REFERENCES")
refs = [
    "[1] Pakistan Floods 2022: Post-Disaster Needs Assessment, United Nations Development Programme, 2022. https://www.undp.org/pakistan/publications/pakistan-floods-2022-post-disaster-needs-assessment-pdna",
    "[2] B. Merz, H. Kreibich, R. Schwarze, and A. Thieken, “Review article: Assessment of economic flood damage,” Natural Hazards and Earth System Sciences, vol. 10, pp. 1697-1724, 2010. https://doi.org/10.5194/nhess-10-1697-2010",
    "[3] A. N. Angelopoulos and S. Bates, “A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification,” arXiv:2107.07511, revised 2022. https://arxiv.org/abs/2107.07511",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.20)
    p.paragraph_format.first_line_indent = Inches(-0.20)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(ref)

doc.save(OUT)
print(OUT)
