"""The review file for one client. Paste sales in the yellow cells; the finding, weekly trend and totals are formulas."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from .diagnose import FINDING
from .sales import Line

SPARE = 300  # empty rows ready for more sales


def write(lines: list[Line], result: dict, steps: list[dict], cfg: dict, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    head, pale, bold = PatternFill("solid", fgColor="1F7A78"), PatternFill("solid", fgColor="FFF3D1"), Font(bold=True)
    wb = Workbook()
    rev = wb.active
    rev.title = "Review"
    data = wb.create_sheet("Sales")
    data.append(["Date", "Order", "Product", "Amount", "Half", "New order"])
    n = len(lines) + SPARE + 1
    for i in range(2, n + 1):
        x = lines[i - 2] if i - 2 < len(lines) else None
        data.append([date.fromordinal(x.day), x.order, x.product, x.amount] if x else [None] * 4)
        data.cell(i, 5, f'=IF(A{i}="","",IF(AND(A{i}>Review!$B$2-Review!$B$3,A{i}<=Review!$B$2),"Now",IF(AND(A{i}>Review!$B$2-2*Review!$B$3,A{i}<=Review!$B$2-Review!$B$3),"Before","")))')
        data.cell(i, 6, f'=IF(B{i}="","",IF(COUNTIF(B$2:B{i},B{i})=1,1,0))')

    goods = sorted(result["products"], key=lambda r: (-r["before"], r["product"]))
    top, last = 19, 18 + len(goods) + 15

    def col(c):
        return f"Sales!${c}$2:${c}${n}"

    rows = [
        ["Client review", None, None],
        ["Last day of sales", date.fromisoformat(result["end"]), "Change this to move the review"],
        ["Days in each half", cfg["days"], None],
        ["One product is to blame from", cfg["one_product"], "Share of the drop"],
        [None, "Before", "Now"],
        ["Sales", f'=SUMIFS({col("D")},{col("E")},"Before")', f'=SUMIFS({col("D")},{col("E")},"Now")'],
        ["Orders", f'=SUMIFS({col("F")},{col("E")},"Before")', f'=SUMIFS({col("F")},{col("E")},"Now")'],
        ["Sales per order", "=IF(B7=0,0,B6/B7)", "=IF(C7=0,0,C6/C7)"],
        ["Change in sales", "=IF(B6=0,0,C6/B6-1)", None],
        ["Drop explained by fewer orders", '=IF(OR(B9>-Review!B16,C6=0,B6=0),"",LN(C7/B7)/LN(C6/B6))', None],
        ["Product that lost most", f'=INDEX(A{top}:A{last},MATCH(MAX(D{top}:D{last}),D{top}:D{last},0))', None],
        ["Its share of the drop", f'=IF(B6<=C6,"",MAX(D{top}:D{last})/(B6-C6))', None],
        ["Finding", f'=IF(B9>-B16,"{FINDING["steady"]}",IF(C6=0,"{FINDING["stopped"]}",IF(B12>=B4,"{FINDING["one"]}",IF(B10>=0.5,"{FINDING["shelf"]}","{FINDING["price"]}"))))', None],
        ["Sales with no product in the list below", f"=ROUND(B6+C6-SUM(B{top}:C{last}),2)", "Must be 0. If not, add the product below"],
        [None, None, None],
        ["Sales count as down from", cfg["fell"], None],
        [None, None, None],
        ["Product", "Before", "Now", "Lost"],
    ]
    for r in rows:
        rev.append(r)
    for i in range(top, last + 1):
        rev.cell(i, 1, goods[i - top]["product"] if i - top < len(goods) else None).fill = pale
        for c, half in ((2, "Before"), (3, "Now")):
            rev.cell(i, c, f'=IF($A{i}="",0,SUMIFS({col("D")},{col("C")},$A{i},{col("E")},"{half}"))')
        rev.cell(i, 4, f"=B{i}-C{i}")

    week = wb.create_sheet("Weekly")
    week.append(["Week ending", "Sales", "Orders"])
    for i in range(2, 54):
        week.append([f"=Review!$B$2-7*{53 - i}"] + [f'=SUMIFS({col(c)},{col("A")},">"&A{i}-7,{col("A")},"<="&A{i})' for c in "DF"])

    act = wb.create_sheet("Action tracker")
    act.append(["Step", "Owner", "Due", "What we measure", "At the start", "Now", "Status"])
    for s in steps:
        act.append([s["step"], s["owner"], date.fromisoformat(s["due"]), s["measure"], None, None, "Not started"])
    status = DataValidation(type="list", formula1='"Not started,In progress,Done,Stuck"', allow_blank=True)
    act.add_data_validation(status)
    status.add("G2:G40")
    act.conditional_formatting.add("A2:G40", FormulaRule(formula=['AND($C2<>"",$C2<TODAY(),$G2<>"Done")'], fill=PatternFill("solid", bgColor="F7D4C4")))

    line = LineChart()
    line.title, line.height, line.width, line.legend = "Orders each week", 7, 17, None
    line.add_data(Reference(week, min_col=3, min_row=1, max_row=53), titles_from_data=True)
    line.set_categories(Reference(week, min_col=1, min_row=2, max_row=53))
    line.x_axis.number_format, line.x_axis.delete, line.y_axis.delete, line.x_axis.tickLblSkip = "d mmm", False, False, 8
    rev.add_chart(line, "F2")
    bars = BarChart()
    bars.type, bars.title, bars.height, bars.width = "bar", "Eight biggest products", 9, 17
    bars.add_data(Reference(rev, min_col=2, max_col=3, min_row=top - 1, max_row=top + 7), titles_from_data=True)
    bars.set_categories(Reference(rev, min_col=1, min_row=top, max_row=top + 7))
    bars.x_axis.scaling.orientation, bars.x_axis.delete, bars.y_axis.delete = "maxMin", False, False
    rev.add_chart(bars, "F18")

    for sheet, area in ((data, f"A2:D{n}"), (rev, "B2:B4"), (rev, "B16:B16"), (act, "A2:G12")):
        for r in sheet[area]:
            for c in r:
                c.fill = pale
    for r in range(2, n + 1):
        data.cell(r, 1).number_format = "yyyy-mm-dd"
    for r in range(2, 54):
        week.cell(r, 1).number_format, week.cell(r, 2).number_format = "d mmm yyyy", "#,##0"
    for r in range(2, 41):
        act.cell(r, 3).number_format = "d mmm yyyy"
    for r in range(top, last + 1):
        for c in (2, 3, 4):
            rev.cell(r, c).number_format = "#,##0"
    rev["B2"].number_format = "d mmm yyyy"
    for a, f in (("B4", "0%"), ("B9", "0%"), ("B10", "0%"), ("B12", "0%"), ("B16", "0%"), ("B6", "#,##0"), ("C6", "#,##0"), ("B8", "#,##0"), ("C8", "#,##0")):
        rev[a].number_format = f
    for r in (1, 5, top - 1):
        for c in range(1, 5):
            rev.cell(r, c).font, rev.cell(r, c).fill = Font(bold=True, color="FFFFFF"), head
    rev["A13"].font = rev["B13"].font = bold
    for sheet, widths in ((rev, (36, 26, 14, 12)), (data, (12, 12, 14, 11, 9, 11)), (week, (14, 11, 9)), (act, (62, 22, 13, 30, 13, 11, 13))):
        for i, w in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(i)].width = w
        if sheet is not rev:
            sheet.freeze_panes = "A2"
            for c in sheet[1]:
                c.font, c.fill = Font(bold=True, color="FFFFFF"), head
    for r in act["A2:A12"]:
        r[0].alignment = Alignment(wrap_text=True, vertical="top")
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
