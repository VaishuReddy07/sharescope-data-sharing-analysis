"""Build the ShareScope Excel workbook with live formulas.

Edit the blue input cells (scores, weights, capability flags) and every
weighted score, rank and recommendation recalculates in Excel.
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .scoring import CAPABILITIES, CRITERIA, Inputs

FONT = "Arial"
INPUT = Font(name=FONT, color="0000FF")
LINK = Font(name=FONT, color="008000")
BODY = Font(name=FONT)
BOLD = Font(name=FONT, bold=True)
HEADER = Font(name=FONT, bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
KEY_FILL = PatternFill("solid", fgColor="FFFF00")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def _header(ws, row: int, values: list[str]) -> None:
    for i, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=i, value=v)
        c.font, c.fill, c.border = HEADER, HEADER_FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")


def _widths(ws, widths: list[int]) -> None:
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _readme(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "README"
    lines = [
        ("ShareScope - Cloud data sharing method comparison", BOLD),
        ("", BODY),
        ("How to use", BOLD),
        ("1. Criteria sheet: change the global weights (yellow cells). They must sum to 100%.", BODY),
        ("2. Methods sheet: change the 1-5 scores (blue). 5 is always better: for Cost and Setup, 5 = cheapest / easiest.", BODY),
        ("3. Needs sheet: each customer need has its own weights and a required capability.", BODY),
        ("4. Decision Matrix: fit scores and the recommended method update automatically.", BODY),
        ("", BODY),
        ("Colour code: blue = input, black = formula, green = link to another sheet, yellow = key assumption.", BODY),
        ("Scores are analyst judgements based on the vendor documentation listed on the Sources sheet.", BODY),
    ]
    for r, (text, font) in enumerate(lines, start=1):
        ws.cell(row=r, column=1, value=text).font = font
    ws.column_dimensions["A"].width = 110


def _criteria(wb: Workbook, inputs: Inputs) -> None:
    ws = wb.create_sheet("Criteria")
    _header(ws, 1, ["Criterion ID", "Criterion", "Weight", "A score of 5 means"])
    for r, row in enumerate(inputs.criteria.itertuples(index=False), start=2):
        ws.cell(row=r, column=1, value=row.criterion_id).font = BODY
        ws.cell(row=r, column=2, value=row.criterion).font = BODY
        w = ws.cell(row=r, column=3, value=float(row.weight))
        w.font, w.fill, w.number_format = INPUT, KEY_FILL, "0.0%"
        ws.cell(row=r, column=4, value=row.higher_is_better_means).font = BODY
    total_row = len(inputs.criteria) + 2
    ws.cell(row=total_row, column=2, value="Total (must be 100%)").font = BOLD
    t = ws.cell(row=total_row, column=3, value=f"=SUM(C2:C{total_row - 1})")
    t.font, t.number_format = BOLD, "0.0%"
    ws.cell(row=total_row, column=4,
            value=f'=IF(ABS(C{total_row}-1)<0.0001,"OK","Weights do not sum to 100%")').font = BOLD
    _widths(ws, [16, 34, 10, 80])


def _methods(wb: Workbook, inputs: Inputs) -> None:
    ws = wb.create_sheet("Methods")
    n = len(inputs.methods)
    first, last = 4, 3 + n
    ws.cell(row=1, column=2, value="Criteria weights (linked)").font = BOLD
    for i in range(len(CRITERIA)):
        c = ws.cell(row=1, column=3 + i, value=f"=Criteria!C{2 + i}")
        c.font, c.number_format = LINK, "0.0%"
    headers = ["Method ID", "Method", "Security", "Latency", "Cost", "Cross-cloud", "Setup",
               "Weighted score", "Rank", *CAPABILITIES, "Example products", "Strengths", "Limitations"]
    _header(ws, 3, headers)
    for r, m in enumerate(inputs.methods.itertuples(index=False), start=first):
        ws.cell(row=r, column=1, value=m.method_id).font = BODY
        ws.cell(row=r, column=2, value=m.method).font = BODY
        for i, crit in enumerate(CRITERIA):
            ws.cell(row=r, column=3 + i, value=int(getattr(m, crit))).font = INPUT
        s = ws.cell(row=r, column=8, value=f"=SUMPRODUCT(C{r}:G{r},$C$1:$G$1)")
        s.font, s.number_format = BOLD, "0.00"
        ws.cell(row=r, column=9, value=f"=RANK(H{r},$H${first}:$H${last})").font = BODY
        for i, cap in enumerate(CAPABILITIES):
            ws.cell(row=r, column=10 + i, value=int(getattr(m, cap))).font = INPUT
        for i, field in enumerate(["example_products", "strengths", "limitations"]):
            c = ws.cell(row=r, column=14 + i, value=getattr(m, field))
            c.font, c.alignment = BODY, WRAP
    for row in ws.iter_rows(min_row=first, max_row=last, max_col=len(headers)):
        for c in row:
            c.border = BOX
    ws.conditional_formatting.add(
        f"C{first}:G{last}",
        ColorScaleRule(start_type="num", start_value=1, start_color="F8696B",
                       mid_type="num", mid_value=3, mid_color="FFEB84",
                       end_type="num", end_value=5, end_color="63BE7B"))
    ws.cell(row=last + 2, column=1,
            value="Scores 1-5, 5 = better. Capability flags: 1 = supported, 0 = not supported.").font = BODY
    _widths(ws, [15, 36, 10, 10, 10, 12, 10, 14, 8, 12, 16, 14, 20, 34, 50, 50])
    ws.freeze_panes = "C4"


def _needs(wb: Workbook, inputs: Inputs) -> None:
    ws = wb.create_sheet("Needs")
    _header(ws, 1, ["Need ID", "Customer need", "Required capability", "Security", "Latency",
                    "Cost", "Cross-cloud", "Setup", "Weight check", "Example"])
    for r, nd in enumerate(inputs.needs.itertuples(index=False), start=2):
        ws.cell(row=r, column=1, value=nd.need_id).font = BODY
        ws.cell(row=r, column=2, value=nd.customer_need).font = BODY
        ws.cell(row=r, column=3, value=nd.required_capability).font = INPUT
        for i, crit in enumerate(CRITERIA):
            c = ws.cell(row=r, column=4 + i, value=float(getattr(nd, crit)))
            c.font, c.number_format = INPUT, "0%"
        ws.cell(row=r, column=9, value=f'=IF(ABS(SUM(D{r}:H{r})-1)<0.0001,"OK","Fix weights")').font = BODY
        c = ws.cell(row=r, column=10, value=nd.example)
        c.font, c.alignment = BODY, WRAP
    _widths(ws, [20, 44, 20, 10, 10, 10, 12, 10, 13, 60])


def _decision_matrix(wb: Workbook, inputs: Inputs) -> None:
    ws = wb.create_sheet("Decision Matrix")
    n_methods = len(inputs.methods)
    first_m, last_m_col = 3, 2 + n_methods
    last_letter = get_column_letter(last_m_col)
    rec_col = last_m_col + 1
    headers = ["Need ID", "Customer need", *inputs.methods["method"],
               "Recommended method", "Fit score", "Runner-up", "Runner-up score"]
    _header(ws, 1, headers)
    cap_hdr = f"Methods!$J$3:${get_column_letter(9 + len(CAPABILITIES))}$3"
    for r in range(2, 2 + len(inputs.needs)):
        need_row = r  # same row index on the Needs sheet
        ws.cell(row=r, column=1, value=f"=Needs!A{need_row}").font = LINK
        ws.cell(row=r, column=2, value=f"=Needs!B{need_row}").font = LINK
        for j in range(n_methods):
            mrow = 4 + j
            cap_range = f"Methods!$J${mrow}:${get_column_letter(9 + len(CAPABILITIES))}${mrow}"
            formula = (f"=IF(INDEX({cap_range},MATCH(Needs!$C${need_row},{cap_hdr},0))=1,"
                       f"SUMPRODUCT(Methods!$C${mrow}:$G${mrow},Needs!$D${need_row}:$H${need_row}),0)")
            c = ws.cell(row=r, column=first_m + j, value=formula)
            c.font, c.number_format = BODY, "0.00"
        rng = f"C{r}:{last_letter}{r}"
        ws.cell(row=r, column=rec_col,
                value=f"=INDEX($C$1:${last_letter}$1,MATCH(MAX({rng}),{rng},0))").font = BOLD
        c = ws.cell(row=r, column=rec_col + 1, value=f"=MAX({rng})")
        c.font, c.number_format = BOLD, "0.00"
        ws.cell(row=r, column=rec_col + 2,
                value=f'=IF(LARGE({rng},2)>0,INDEX($C$1:${last_letter}$1,MATCH(LARGE({rng},2),{rng},0)),"-")').font = BODY
        c = ws.cell(row=r, column=rec_col + 3, value=f"=LARGE({rng},2)")
        c.font, c.number_format = BODY, "0.00"
    last_row = 1 + len(inputs.needs)
    for row in ws.iter_rows(min_row=2, max_row=last_row, max_col=len(headers)):
        for c in row:
            c.border = BOX
            c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.conditional_formatting.add(
        f"C2:{last_letter}{last_row}",
        ColorScaleRule(start_type="num", start_value=0, start_color="F2F2F2",
                       end_type="num", end_value=5, end_color="63BE7B"))
    ws.cell(row=last_row + 2, column=1,
            value="A method scores 0 for a need when it lacks the need's required capability "
                  "(Methods sheet, columns J-M).").font = BODY
    ws.row_dimensions[1].height = 45
    _widths(ws, [20, 40, *([16] * n_methods), 30, 10, 30, 14])
    ws.freeze_panes = "C2"


def _vendors(wb: Workbook, inputs: Inputs) -> None:
    ws = wb.create_sheet("Vendor Benchmark")
    cols = ["vendor", "sharing_offer", "clean_room_offer", "cross_cloud_reach", "pricing_model",
            "recipient_requirement", "positioning", "source_url"]
    _header(ws, 1, ["Vendor", "Sharing offer", "Clean room offer", "Cross-cloud reach",
                    "Pricing model", "Recipient requirement", "Positioning", "Source"])
    for r, v in enumerate(inputs.vendors[cols].itertuples(index=False), start=2):
        for i, val in enumerate(v, start=1):
            c = ws.cell(row=r, column=i, value=val)
            c.font, c.alignment, c.border = BODY, WRAP, BOX
    _widths(ws, [14, 34, 38, 38, 40, 30, 38, 45])
    ws.freeze_panes = "B2"


def build_workbook(inputs: Inputs, path: str | Path) -> Path:
    wb = Workbook()
    wb.properties.creator = "Vaishnavi Putta"
    wb.properties.title = "ShareScope decision matrix"
    _readme(wb)
    _criteria(wb, inputs)
    _methods(wb, inputs)
    _needs(wb, inputs)
    _decision_matrix(wb, inputs)
    _vendors(wb, inputs)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path
