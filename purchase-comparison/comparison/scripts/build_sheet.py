#!/usr/bin/env python3
"""
Purchase Quotation Comparative - LOCKED Excel builder (company format).

Sheet 1 "Purchase Comparison" is the company's own template
(assets/company_template.xlsx), filled cell by cell. Headers in rows 6-7 and all
styling come from the template and are never changed. Sheet 2 "RFQ Tracker" is
added by this script in the same colours. No other sheets.

Claude supplies data as JSON. This script validates it and writes the workbook.
To change the format, replace the template / edit this file, bump FORMAT_VERSION,
and redistribute the skill.

Usage:
    python3 build_sheet.py --input data.json --output out.xlsx   # build / rebuild
    python3 build_sheet.py --read existing.xlsx > data.json      # read a sheet back to JSON (to edit it)
    python3 build_sheet.py --example > example.json              # sample input
"""
import argparse
import copy
import json
import os
import re
import sys

from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

FORMAT_VERSION = "2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "company_template.xlsx")

# ---- template geometry (from the company file) ----
SHEET1 = "Purchase Comparison"
ITEM_FIRST = 8          # first line-item row (I1)
TEMPLATE_ITEM_ROWS = 2  # template has I1, I2
TOTAL_ROW = 10          # "Total Amount" row in the template
FOOTER = {               # label -> template row; vendor text goes in the block's first column
    "location": 12,      # Vendor Location
    "freight_insurance": 13,   # Freight & Insurance
    "payment_terms": 14,       # Payment Terms
    "lead_time": 15,           # Lead Time
}
REQ_NAME_CELL = "B3"
REQ_DEPT_CELL = "B4"
MAX_VENDORS = 5
MAX_ITEMS = 50
VENDOR_COL0 = 5         # column E = Vendor 1 "Vendor Name"; each vendor block is 3 columns


def vcols(i):
    """(name_col, price_col, amount_col) for vendor index i (0-based)."""
    c = VENDOR_COL0 + 3 * i
    return c, c + 1, c + 2


STAGES = ("Preliminary", "Final")
QUOTE_STATUSES = ("Not sent", "RFQ sent", "Quote received", "Declined", "No response", "Follow-up sent")
DATA_BASIS = ("Quote", "Web research", "Estimate")

# colours matching the company template
NAVY, LIGHT, WHITE = "1F4E78", "D9EAF7", "FFFFFF"
thin = Side(style="thin", color="A6A6A6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


class DataError(Exception):
    pass


# ---------------------------------------------------------------- validation
def _num(v, field, tag, lo=None):
    if v is None or v == "":
        return None
    if isinstance(v, bool):
        raise DataError(f"{tag}: '{field}' must be a number, got {v!r}")
    if isinstance(v, str):
        s = v.replace(",", "").replace("₹", "").strip()
        try:
            v = float(s)
        except ValueError:
            raise DataError(f"{tag}: '{field}' must be a number (or null), got {v!r}")
    if lo is not None and v < lo:
        raise DataError(f"{tag}: '{field}'={v} must be ≥ {lo}")
    return int(v) if float(v).is_integer() else v


def _txt(v):
    return None if v is None or (isinstance(v, str) and not v.strip()) else str(v).strip()


def validate(d):
    errs = []
    if not isinstance(d, dict):
        raise DataError("top-level JSON must be an object")
    stage = d.get("stage")
    if stage not in STAGES:
        errs.append(f"'stage' must be one of {STAGES}, got {stage!r}")
    rfq_id = str(d.get("rfq_id", ""))
    if not re.fullmatch(r"RFQ-[A-Z0-9]+(-[A-Z0-9]+)*", rfq_id):
        errs.append(f"'rfq_id' must look like RFQ-TMT-LDH-20261202, got {rfq_id!r}")

    req = d.get("requisitioner") or {}
    req = {"name": _txt(req.get("name")), "department": _txt(req.get("department"))}
    if not (req["name"] and req["department"]):
        errs.append("requisitioner.name and requisitioner.department are required in every stage - ask the user")

    items = []
    raw_items = d.get("items") or []
    if not 1 <= len(raw_items) <= MAX_ITEMS:
        errs.append(f"items: need 1 to {MAX_ITEMS}, got {len(raw_items)}")
    for k, it in enumerate(raw_items[:MAX_ITEMS], start=1):
        tag = f"item I{k}"
        try:
            desc = _txt(it.get("description"))
            if not desc:
                errs.append(f"{tag}: description is required")
            items.append({"description": desc, "qty": _num(it.get("qty"), "qty", tag, 0),
                          "uom": _txt(it.get("uom"))})
        except DataError as e:
            errs.append(str(e))

    vendors = []
    raw_v = d.get("vendors") or []
    if not 1 <= len(raw_v) <= MAX_VENDORS:
        errs.append(f"vendors: need 1 to {MAX_VENDORS}, got {len(raw_v)}")
    for i, v in enumerate(raw_v[:MAX_VENDORS], start=1):
        name = _txt(v.get("name"))
        tag = f"vendor {i} ({name})"
        if not name:
            errs.append(f"vendor {i}: name is required")
        prices = v.get("prices") or []
        if len(prices) != len(raw_items):
            errs.append(f"{tag}: 'prices' must have one entry per item ({len(raw_items)}), use null if unknown")
        try:
            pr = [_num(p, f"prices[{j}]", tag, 0) for j, p in enumerate(prices)]
        except DataError as e:
            errs.append(str(e))
            pr = []
        status = v.get("quote_status") if v.get("quote_status") in QUOTE_STATUSES else "Not sent"
        basis = v.get("data_basis") if v.get("data_basis") in DATA_BASIS else "Web research"
        if status == "Quote received" and basis != "Quote":
            errs.append(f"{tag}: quote received, so data_basis must be 'Quote'")
        vendors.append({
            "name": name, "prices": pr,
            "location": _txt(v.get("location")), "freight_insurance": _txt(v.get("freight_insurance")),
            "payment_terms": _txt(v.get("payment_terms")), "lead_time": _txt(v.get("lead_time")),
            "contact_name": _txt(v.get("contact_name")), "contact_email": _txt(v.get("contact_email")),
            "contact_phone": _txt(v.get("contact_phone")), "rfq_sent_date": _txt(v.get("rfq_sent_date")),
            "quote_status": status, "quote_received_date": _txt(v.get("quote_received_date")),
            "quote_ref": _txt(v.get("quote_ref")), "follow_up_due": _txt(v.get("follow_up_due")),
            "data_basis": basis, "remarks": _txt(v.get("remarks")),
        })
    if errs:
        raise DataError("\n".join(f"- {e}" for e in errs))
    return stage, rfq_id, req, items, vendors


# ---------------------------------------------------------------- row shifting
def shift_rows_down(ws, start_row, k):
    """Move rows start_row..max_row down by k, keeping values, styles, heights and merges."""
    if k <= 0:
        return
    max_row, max_col = ws.max_row, ws.max_column
    moved = [m for m in list(ws.merged_cells.ranges) if m.min_row >= start_row]
    for m in moved:
        ws.unmerge_cells(str(m))
    for r in range(max_row, start_row - 1, -1):
        for c in range(1, max_col + 1):
            src, dst = ws.cell(row=r, column=c), ws.cell(row=r + k, column=c)
            dst.value = src.value
            dst._style = copy.copy(src._style)
            src.value = None
        h = ws.row_dimensions[r].height
        ws.row_dimensions[r + k].height = h
        ws.row_dimensions[r].height = None
    for m in moved:
        ws.merge_cells(start_row=m.min_row + k, start_column=m.min_col,
                       end_row=m.max_row + k, end_column=m.max_col)


def copy_row_style(ws, src_row, dst_row):
    for c in range(1, ws.max_column + 1):
        ws.cell(row=dst_row, column=c)._style = copy.copy(ws.cell(row=src_row, column=c)._style)


# ---------------------------------------------------------------- build
def fill_sheet1(ws, req, items, vendors):
    n = len(items)
    extra = max(0, n - TEMPLATE_ITEM_ROWS)
    if extra:
        shift_rows_down(ws, TOTAL_ROW, extra)
        for r in range(ITEM_FIRST + TEMPLATE_ITEM_ROWS, ITEM_FIRST + n):
            copy_row_style(ws, ITEM_FIRST + TEMPLATE_ITEM_ROWS - 1, r)
            ws.row_dimensions[r].height = ws.row_dimensions[ITEM_FIRST].height
    total_row = TOTAL_ROW + extra
    last_item = ITEM_FIRST + max(n, TEMPLATE_ITEM_ROWS) - 1
    if extra and ws.print_area:   # keep the template's print area covering the moved footer
        m = re.search(r"\$([A-Z]+)\$(\d+):\$([A-Z]+)\$(\d+)", str(ws.print_area))
        if m:
            ws.print_area = f"{m.group(1)}{m.group(2)}:{m.group(3)}{int(m.group(4)) + extra}"

    ws[REQ_NAME_CELL] = req["name"]
    ws[REQ_DEPT_CELL] = req["department"]

    for k in range(max(n, TEMPLATE_ITEM_ROWS)):
        r = ITEM_FIRST + k
        it = items[k] if k < n else None
        ws.cell(row=r, column=1, value=f"I{k + 1}" if it else None)
        ws.cell(row=r, column=2, value=it["description"] if it else None)
        ws.cell(row=r, column=3, value=it["qty"] if it else None)
        ws.cell(row=r, column=4, value=it["uom"] if it else None)
        for i in range(MAX_VENDORS):
            nc, pc, ac = vcols(i)
            v = vendors[i] if i < len(vendors) else None
            if it and v:
                ws.cell(row=r, column=nc, value=v["name"])
                ws.cell(row=r, column=pc, value=v["prices"][k] if k < len(v["prices"]) else None)
                p, q = get_column_letter(pc), f"$C{r}"
                ws.cell(row=r, column=ac, value=f'=IF(AND(ISNUMBER({q}),ISNUMBER({p}{r})),{q}*{p}{r},"")')
            else:
                for c in (nc, pc, ac):
                    ws.cell(row=r, column=c, value=None)

    for i in range(MAX_VENDORS):
        nc, pc, ac = vcols(i)
        v = vendors[i] if i < len(vendors) else None
        a = get_column_letter(ac)
        ws.cell(row=total_row, column=ac,
                value=f'=IF(COUNT({a}{ITEM_FIRST}:{a}{last_item})=0,"",SUM({a}{ITEM_FIRST}:{a}{last_item}))'
                if v else None)
        for key, base_row in FOOTER.items():
            ws.cell(row=base_row + extra, column=nc, value=v[key] if v else None)


TRK_HEADERS = ["#", "Vendor", "Contact Person", "Email", "Phone", "RFQ Sent On", "Quote Status",
               "Quote Received On", "Quote Ref", "Follow-up Due", "Data Basis", "Remarks"]
TRK_WIDTHS = [5, 28, 20, 30, 16, 13, 16, 16, 16, 13, 14, 40]
TRK_HDR_ROW, TRK_FIRST = 4, 5


def build_tracker(wb, stage, rfq_id, vendors):
    ws = wb.create_sheet("RFQ Tracker")
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(TRK_HEADERS))
    ws["A1"] = "RFQ Tracker"
    ws["A1"].font = Font(name="Calibri", bold=True, size=16)
    ws["A1"].alignment = Alignment(horizontal="center")
    ws["A2"], ws["B2"] = "RFQ ID", rfq_id
    ws["D2"], ws["E2"] = "Stage", stage
    ws["G2"], ws["H2"] = "Format", f"v{FORMAT_VERSION}"
    for c in ("A2", "D2", "G2"):
        ws[c].font = Font(name="Calibri", bold=True)
    for c in ("B2", "E2", "H2"):
        ws[c].font = Font(name="Calibri", bold=True, color=NAVY)
    for col, (h, w) in enumerate(zip(TRK_HEADERS, TRK_WIDTHS), start=1):
        cell = ws.cell(row=TRK_HDR_ROW, column=col, value=h)
        cell.font = Font(name="Calibri", bold=True, color=WHITE)
        cell.fill = PatternFill("solid", start_color=NAVY, end_color=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(col)].width = w
    ws.row_dimensions[TRK_HDR_ROW].height = 30
    dv = DataValidation(type="list", formula1='"' + ",".join(QUOTE_STATUSES) + '"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"' + ",".join(DATA_BASIS) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    ws.add_data_validation(dv2)
    for i in range(MAX_VENDORS):
        r = TRK_FIRST + i
        v = vendors[i] if i < len(vendors) else None
        vals = [i + 1] + ([v["name"], v["contact_name"], v["contact_email"], v["contact_phone"],
                           v["rfq_sent_date"], v["quote_status"], v["quote_received_date"], v["quote_ref"],
                           v["follow_up_due"], v["data_basis"], v["remarks"]] if v else [None] * 11)
        for col, val in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=col, value=val)
            cell.border = BORDER
            cell.font = Font(name="Calibri", bold=(col == 2))
            cell.alignment = Alignment(vertical="top", wrap_text=True,
                                       horizontal="center" if col in (1, 6, 7, 8, 10, 11) else None)
            if col == 2:
                cell.fill = PatternFill("solid", start_color=LIGHT, end_color=LIGHT)
        if v:
            dv.add(ws.cell(row=r, column=7))
            dv2.add(ws.cell(row=r, column=11))
        ws.row_dimensions[r].height = 30
    rng = f"G{TRK_FIRST}:G{TRK_FIRST + MAX_VENDORS - 1}"
    green = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")
    red = PatternFill("solid", start_color="FFC7CE", end_color="FFC7CE")
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Quote received"'], fill=green))
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"No response"'], fill=red))
    r = TRK_FIRST + MAX_VENDORS + 1
    ws.cell(row=r, column=1, value="Quotes received:").font = Font(name="Calibri", bold=True)
    ws.cell(row=r, column=3, value=f'=COUNTIF({rng},"Quote received")&" of "&COUNTA(B{TRK_FIRST}:B{TRK_FIRST + MAX_VENDORS - 1})'
            ).font = Font(name="Calibri", bold=True)
    ws.cell(row=r + 1, column=1, value=(
        "Data Basis: 'Quote' = from the vendor's written quotation; 'Web research' / 'Estimate' = figures on the "
        "Purchase Comparison sheet are indicative only, not confirmed by the vendor.")).font = Font(
        name="Calibri", italic=True, size=9, color="666666")
    ws.freeze_panes = f"C{TRK_FIRST}"
    ws.page_setup.orientation = "landscape"


def build(data, out):
    stage, rfq_id, req, items, vendors = validate(data)
    wb = load_workbook(TEMPLATE)
    if wb.sheetnames != [SHEET1]:
        raise DataError(f"template must contain exactly one sheet named '{SHEET1}'")
    fill_sheet1(wb[SHEET1], req, items, vendors)
    build_tracker(wb, stage, rfq_id, vendors)
    wb.active = 0
    wb.properties.title = f"Purchase Quotation Comparative {rfq_id} ({stage})"
    wb.properties.subject = f"format v{FORMAT_VERSION}"
    wb.save(out)


# ---------------------------------------------------------------- read back
def read(path):
    wb = load_workbook(path)
    if SHEET1 not in wb.sheetnames or "RFQ Tracker" not in wb.sheetnames:
        raise DataError(f"not a comparison workbook: needs sheets '{SHEET1}' and 'RFQ Tracker'")
    ws, tr = wb[SHEET1], wb["RFQ Tracker"]
    total_row = next(r for r in range(ITEM_FIRST, ws.max_row + 1)
                     if str(ws.cell(row=r, column=1).value or "").strip().lower() == "total amount")
    extra = total_row - TOTAL_ROW
    item_rows = [r for r in range(ITEM_FIRST, total_row) if ws.cell(row=r, column=2).value not in (None, "")]
    items = [{"description": ws.cell(row=r, column=2).value, "qty": ws.cell(row=r, column=3).value,
              "uom": ws.cell(row=r, column=4).value} for r in item_rows]
    vendors = []
    for i in range(MAX_VENDORS):
        tr_row = TRK_FIRST + i
        name = tr.cell(row=tr_row, column=2).value
        if not name:
            continue
        nc, pc, _ = vcols(i)
        t = [tr.cell(row=tr_row, column=c).value for c in range(1, len(TRK_HEADERS) + 1)]
        vendors.append({
            "name": name,
            "prices": [ws.cell(row=r, column=pc).value for r in item_rows],
            **{key: ws.cell(row=base + extra, column=nc).value for key, base in FOOTER.items()},
            "contact_name": t[2], "contact_email": t[3], "contact_phone": t[4], "rfq_sent_date": t[5],
            "quote_status": t[6], "quote_received_date": t[7], "quote_ref": t[8], "follow_up_due": t[9],
            "data_basis": t[10], "remarks": t[11],
        })
    return {"stage": tr["E2"].value, "rfq_id": tr["B2"].value,
            "requisitioner": {"name": ws[REQ_NAME_CELL].value, "department": ws[REQ_DEPT_CELL].value},
            "items": items, "vendors": vendors}


EXAMPLE = {
    "stage": "Preliminary",
    "rfq_id": "RFQ-TMT-LDH-20261202",
    "requisitioner": {"name": "Ravi Kumar", "department": "Projects - Kashipur Plant"},
    "items": [{"description": "TMT Bar Fe 500D, 12 mm, IS 1786", "qty": 200, "uom": "MT"}],
    "vendors": [{
        "name": "Example Steel Ltd", "prices": [None],
        "location": "Stockyard, Mandi Gobindgarh (Punjab)", "freight_insurance": "Extra, ~₹800/MT (estimate)",
        "payment_terms": "30 days credit (typical, estimate)", "lead_time": "5-7 days",
        "contact_name": None, "contact_email": "sales@example.com", "contact_phone": None,
        "quote_status": "Not sent", "data_basis": "Web research", "remarks": "Indicative only - RFQ pending",
    }],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input")
    ap.add_argument("--output")
    ap.add_argument("--read", metavar="XLSX")
    ap.add_argument("--example", action="store_true")
    a = ap.parse_args()
    try:
        if a.example:
            print(json.dumps(EXAMPLE, indent=2, ensure_ascii=False))
        elif a.read:
            print(json.dumps(read(a.read), indent=2, ensure_ascii=False, default=str))
        elif a.input and a.output:
            with open(a.input, encoding="utf-8") as f:
                build(json.load(f), a.output)
            print(f"OK: {a.output} (format v{FORMAT_VERSION})")
        else:
            ap.error("use --input/--output, --read, or --example")
    except DataError as e:
        print("DATA CHECK FAILED - fix the data and run again:\n" + str(e), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
