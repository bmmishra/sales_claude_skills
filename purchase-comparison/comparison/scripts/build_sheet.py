#!/usr/bin/env python3
"""
Purchase Vendor Comparison - LOCKED Excel builder.

The workbook layout (sheets, columns, order, styles, formulas) is defined ONLY
in this file. Claude supplies data as JSON; this script validates it and writes
the same format every time. Do not change the layout per request - change this
file, bump FORMAT_VERSION, and redistribute the skill.

Usage:
    python3 build_sheet.py --input data.json --output Vendor_Comparison.xlsx
    python3 build_sheet.py --example > example.json     # print a sample input
"""
import argparse
import json
import re
import sys
from datetime import date

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

FORMAT_VERSION = "1.0"
MAX_VENDORS = 5                      # SOP: India's top 5 -> always 5 rows
NA = "Not available"

STAGES = ("Preliminary", "Final")
VENDOR_TYPES = ("Manufacturer", "Authorised Dealer", "Distributor", "Trader", NA)
QUOTE_STATUSES = ("Not sent", "RFQ sent", "Quote received", "Declined", "No response", "Follow-up sent")
DATA_BASIS = ("Quote", "Web research", "Estimate")
DEFAULT_WEIGHTS = {"rank": 30, "north": 40, "payment": 30, "price": 0}

# ---------------------------------------------------------------- styles
NAVY = "1F3864"
BLUE = "2F5597"
LIGHT = "D9E2F3"
INPUT = "FFF2CC"      # yellow = user-editable
GREEN = "C6EFCE"
GREY = "F2F2F2"
WHITE = "FFFFFF"

thin = Side(style="thin", color="A6A6A6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
H_FONT = Font(name="Calibri", bold=True, color=WHITE, size=11)
T_FONT = Font(name="Calibri", bold=True, color=NAVY, size=16)
B_FONT = Font(name="Calibri", bold=True, size=11)
N_FONT = Font(name="Calibri", size=11)
S_FONT = Font(name="Calibri", italic=True, size=9, color="595959")
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def fill(hex_):
    return PatternFill("solid", start_color=hex_, end_color=hex_)


def header_row(ws, row, headers, widths=None, color=BLUE):
    for i, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = H_FONT
        c.fill = fill(color)
        c.alignment = CENTER
        c.border = BORDER
        if widths:
            ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    ws.row_dimensions[row].height = 32


def body(c, value=None, fmt=None, bold=False, bg=None, align=WRAP):
    if value is not None:
        c.value = value
    c.font = B_FONT if bold else N_FONT
    c.border = BORDER
    c.alignment = align
    if fmt:
        c.number_format = fmt
    if bg:
        c.fill = fill(bg)
    return c


# ---------------------------------------------------------------- validation
class DataError(Exception):
    pass


def _num(v, field, vendor, lo=None, hi=None):
    """Return a number, or None if missing/NA. Raise on junk."""
    if v is None or v == "" or v == NA:
        return None
    if isinstance(v, bool):
        raise DataError(f"{vendor}: '{field}' must be a number, got {v!r}")
    if isinstance(v, str):
        s = v.replace(",", "").replace("₹", "").replace("%", "").strip()
        try:
            v = float(s)
        except ValueError:
            raise DataError(f"{vendor}: '{field}' must be a number (or null), got {v!r}")
    if lo is not None and v < lo or hi is not None and v > hi:
        raise DataError(f"{vendor}: '{field}'={v} outside allowed range [{lo}, {hi}]")
    return v


def _txt(v):
    if v is None or (isinstance(v, str) and not v.strip()):
        return NA
    return str(v).strip()


def validate(d):
    errors = []
    if not isinstance(d, dict):
        raise DataError("Top-level JSON must be an object")

    stage = d.get("stage")
    if stage not in STAGES:
        errors.append(f"'stage' must be one of {STAGES}, got {stage!r}")

    rfq_id = d.get("rfq_id", "")
    if not re.fullmatch(r"RFQ-[A-Z0-9]+(-[A-Z0-9]+)*", str(rfq_id)):
        errors.append(f"'rfq_id' must look like RFQ-TMT-LDH-20261202, got {rfq_id!r}")

    req = d.get("request") or {}
    for k in ("item", "quantity", "delivery_city"):
        if not req.get(k):
            errors.append(f"request.{k} is required")

    w = {**DEFAULT_WEIGHTS, **(d.get("weights") or {})}
    for k in DEFAULT_WEIGHTS:
        try:
            w[k] = _num(w[k], f"weights.{k}", "weights", 0, 100) or 0
        except DataError as e:
            errors.append(str(e))
    if not errors and sum(w.values()) <= 0:
        errors.append("weights must add up to more than 0")

    vendors = d.get("vendors") or []
    if not 1 <= len(vendors) <= MAX_VENDORS:
        errors.append(f"vendors: need 1 to {MAX_VENDORS}, got {len(vendors)}")

    clean = []
    for i, v in enumerate(vendors[:MAX_VENDORS], start=1):
        name = _txt(v.get("name"))
        tag = f"vendor #{i} ({name})"
        if name == NA:
            errors.append(f"{tag}: name is required")
        try:
            row = {
                "name": name,
                "type": v.get("type") if v.get("type") in VENDOR_TYPES else NA,
                "india_rank": _num(v.get("india_rank"), "india_rank", tag, 1, 50),
                "hq": _txt(v.get("hq")),
                "north_facility": _txt(v.get("north_india_facility")),
                "distance_km": _num(v.get("distance_km"), "distance_km", tag, 0, 5000),
                "lead_time_days": _num(v.get("lead_time_days"), "lead_time_days", tag, 0, 365),
                "dealer_network": _txt(v.get("dealer_network")),
                "unit_price": _num(v.get("unit_price"), "unit_price", tag, 0),
                "gst_pct": _num(v.get("gst_pct"), "gst_pct", tag, 0, 40),
                "freight_per_unit": _num(v.get("freight_per_unit"), "freight_per_unit", tag, 0),
                "moq": _txt(v.get("moq")),
                "advance_pct": _num(v.get("advance_pct"), "advance_pct", tag, 0, 100),
                "credit_days": _num(v.get("credit_days"), "credit_days", tag, 0, 365),
                "payment_terms": _txt(v.get("payment_terms")),
                "warranty": _txt(v.get("warranty")),
                "certifications": _txt(v.get("certifications")),
                "price_validity": _txt(v.get("price_validity")),
                "north_score": _num(v.get("north_india_score"), "north_india_score", tag, 0, 10),
                "north_reason": _txt(v.get("north_india_reason")),
                "data_basis": v.get("data_basis") if v.get("data_basis") in DATA_BASIS else "Estimate",
                "contact_name": _txt(v.get("contact_name")),
                "contact_email": _txt(v.get("contact_email")),
                "contact_phone": _txt(v.get("contact_phone")),
                "quote_status": v.get("quote_status") if v.get("quote_status") in QUOTE_STATUSES else "Not sent",
                "rfq_sent_date": _txt(v.get("rfq_sent_date")),
                "quote_received_date": _txt(v.get("quote_received_date")),
                "quote_ref": _txt(v.get("quote_ref")),
                "follow_up_due": _txt(v.get("follow_up_due")),
                "remarks": _txt(v.get("remarks")),
            }
            if row["north_score"] is None:
                errors.append(f"{tag}: north_india_score (0-10) is required - score it with reference/scoring.md")
            clean.append(row)
        except DataError as e:
            errors.append(str(e))

    if stage == "Final":
        for r in clean:
            if r["quote_status"] == "Quote received" and r["data_basis"] != "Quote":
                errors.append(f"{r['name']}: quote received, so data_basis must be 'Quote'")
    if w.get("price", 0) > 0 and not any(r["unit_price"] for r in clean):
        errors.append("weights.price > 0 but no vendor has a unit_price")

    rec = d.get("recommendation") or {}
    sources = d.get("sources") or []
    if not sources:
        errors.append("sources: at least one source row is required (where did the data come from?)")

    if errors:
        raise DataError("\n".join(f"- {e}" for e in errors))
    return stage, rfq_id, req, w, clean, rec, sources


# ---------------------------------------------------------------- sheets
DET_HEADERS = [
    "#", "Vendor", "Type", "India Rank", "HQ", "North India Plant / Depot", "Distance to Site (km)",
    "Lead Time (days)", "Dealer / Service Network", "Unit Price (₹, ex-GST)", "GST %", "Freight / Unit (₹)",
    "Landed Cost / Unit (₹)", "MOQ", "Advance %", "Credit Days", "Payment Terms (as stated)", "Warranty",
    "Certifications", "Price Validity", "North India Score (0-10)", "North India Reason", "Data Basis",
]
DET_WIDTHS = [4, 26, 16, 10, 16, 30, 12, 10, 26, 14, 8, 12, 14, 14, 10, 10, 30, 16, 20, 14, 12, 36, 14]
DET_FIRST = 4   # first vendor row on Details


def build_details(ws, req, vendors):
    ws.title = "Details"
    ws["A1"] = "Vendor Details"
    ws["A1"].font = T_FONT
    ws["A2"] = f"Item: {req.get('item')}  |  Delivery: {req.get('delivery_city')}  |  'Not available' = data not found / not quoted"
    ws["A2"].font = S_FONT
    header_row(ws, 3, DET_HEADERS, DET_WIDTHS)
    for i in range(MAX_VENDORS):
        r = DET_FIRST + i
        v = vendors[i] if i < len(vendors) else None
        g = lambda k: (v.get(k) if v else None)

        def put(col, key=None, value=None, fmt=None):
            val = value if key is None else g(key)
            if val is None:
                val = NA if v else "—"
            body(ws.cell(row=r, column=col), val, fmt)

        put(1, value=i + 1)
        put(2, "name"); put(3, "type"); put(4, "india_rank", fmt="0"); put(5, "hq")
        put(6, "north_facility"); put(7, "distance_km", fmt="#,##0"); put(8, "lead_time_days", fmt="0")
        put(9, "dealer_network"); put(10, "unit_price", fmt="₹#,##0.00"); put(11, "gst_pct", fmt="0.0")
        put(12, "freight_per_unit", fmt="₹#,##0.00")
        # Landed cost = price + freight (ex-GST; GST shown separately as it is usually input credit)
        body(ws.cell(row=r, column=13),
             f'=IF(ISNUMBER(J{r}),J{r}+IF(ISNUMBER(L{r}),L{r},0),"{NA if v else "—"}")',
             "₹#,##0.00", bold=True)
        put(14, "moq"); put(15, "advance_pct", fmt="0"); put(16, "credit_days", fmt="0")
        put(17, "payment_terms"); put(18, "warranty"); put(19, "certifications"); put(20, "price_validity")
        put(21, "north_score", fmt="0.0"); put(22, "north_reason"); put(23, "data_basis")
        if v and v["data_basis"] != "Quote":
            for col in (10, 12, 15, 16, 17):
                ws.cell(row=r, column=col).fill = fill(GREY)
        ws.row_dimensions[r].height = 48
    ws.freeze_panes = "C4"
    n = DET_FIRST + MAX_VENDORS + 1
    ws.cell(row=n, column=1, value="Grey cells = estimate / web research, not from a vendor quote. "
            "Landed cost = Unit price + Freight (ex-GST).").font = S_FONT


DEC_FIRST = 14  # first vendor row on Decision


def build_decision(ws, stage, rfq_id, req, w, vendors, rec):
    ws.title = "Decision"
    widths = [4, 28, 16, 14, 14, 14, 14, 16, 10, 18, 40]
    for i, wd in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = wd

    ws.merge_cells("A1:K1")
    ws["A1"] = f"Purchase Vendor Comparison — {stage.upper()}"
    ws["A1"].font = T_FONT

    info = [
        ("RFQ ID", rfq_id), ("Item / Spec", f"{req.get('item')} — {req.get('spec') or ''}".strip(" —")),
        ("Quantity", req.get("quantity")), ("Delivery City", req.get("delivery_city")),
        ("Required By", req.get("required_by") or NA), ("Prepared On", req.get("date") or date.today().isoformat()),
    ]
    for k, (label, val) in enumerate(info):
        r = 3 + k // 2
        col = 1 + (k % 2) * 5
        ws.merge_cells(start_row=r, start_column=col, end_row=r, end_column=col + 1)
        body(ws.cell(row=r, column=col), label, bold=True, bg=LIGHT)
        ws.cell(row=r, column=col + 1).border = BORDER
        ws.merge_cells(start_row=r, start_column=col + 2, end_row=r, end_column=col + 4)
        body(ws.cell(row=r, column=col + 2), str(val))
        for cc in range(col + 3, col + 5):
            ws.cell(row=r, column=cc).border = BORDER

    # weights (editable)
    body(ws.cell(row=7, column=1), None)
    ws.merge_cells("A7:B7")
    body(ws["A7"], "SOP Weights (edit yellow cells)", bold=True, bg=LIGHT)
    labels = [("India Top-5 Rank", "rank"), ("North India Suitability", "north"),
              ("Payment Terms", "payment"), ("Landed Price", "price")]
    for j, (lab, key) in enumerate(labels):
        body(ws.cell(row=8, column=3 + j), lab, bold=True, bg=LIGHT, align=CENTER)
        body(ws.cell(row=9, column=3 + j), w[key] / 100, "0%", bg=INPUT, align=CENTER)
    body(ws.cell(row=8, column=7), "Total", bold=True, bg=LIGHT, align=CENTER)
    body(ws.cell(row=9, column=7), "=SUM(C9:F9)", "0%", bold=True, align=CENTER)
    ws["H9"] = '=IF(ROUND(G9,4)<>1,"⚠ Weights must total 100%","✓")'
    ws["H9"].font = B_FONT

    # recommendation line (formula-driven so it follows weight edits)
    last = DEC_FIRST + MAX_VENDORS - 1
    ws.merge_cells("A11:B11")
    body(ws["A11"], "RECOMMENDED VENDOR", bold=True, bg=GREEN)
    ws.merge_cells("C11:K11")
    body(ws["C11"],
         f'=IFERROR(INDEX(B{DEC_FIRST}:B{last},MATCH(1,I{DEC_FIRST}:I{last},0))&"  —  Score "'
         f'&TEXT(MAX(H{DEC_FIRST}:H{last}),"0")&"/100","Not available")',
         bold=True, bg=GREEN)
    ws["C11"].font = Font(name="Calibri", bold=True, size=14, color="006100")

    hdr = ["#", "Vendor", "Type", "India Rank Score (0-10)", "North India Score (0-10)",
           "Payment Score (0-10)", "Price Score (0-10)", "Weighted Total (/100)", "Rank", "Quote Status",
           "Key Note"]
    header_row(ws, DEC_FIRST - 1, hdr)
    for i in range(MAX_VENDORS):
        r = DEC_FIRST + i
        d = DET_FIRST + i
        v = vendors[i] if i < len(vendors) else None
        body(ws.cell(row=r, column=1), i + 1, align=CENTER)
        if not v:
            for col in range(2, 12):
                body(ws.cell(row=r, column=col), "—", align=CENTER)
            continue
        body(ws.cell(row=r, column=2), f"=Details!B{d}", bold=True)
        body(ws.cell(row=r, column=3), f"=Details!C{d}")
        # Rank score: #1 -> 10 ... #5 -> 6; not in top list -> 3
        body(ws.cell(row=r, column=4), f"=IF(ISNUMBER(Details!D{d}),MAX(0,11-Details!D{d}),3)", "0.0", align=CENTER)
        body(ws.cell(row=r, column=5), f"=Details!U{d}", "0.0", align=CENTER)
        # Payment score: 4 + credit_days/10 - advance%*0.04, capped 0..10; unknown -> 5 (neutral)
        body(ws.cell(row=r, column=6),
             f"=IF(AND(NOT(ISNUMBER(Details!O{d})),NOT(ISNUMBER(Details!P{d}))),5,"
             f"MAX(0,MIN(10,4+IF(ISNUMBER(Details!P{d}),Details!P{d},0)/10"
             f"-IF(ISNUMBER(Details!O{d}),Details!O{d},0)*0.04)))", "0.0", align=CENTER)
        # Price score: lowest landed cost -> 10, others proportional; unknown -> 5 (neutral)
        body(ws.cell(row=r, column=7),
             f"=IF(ISNUMBER(Details!M{d}),10*MIN(Details!M${DET_FIRST}:M${DET_FIRST + MAX_VENDORS - 1})/Details!M{d},5)",
             "0.0", align=CENTER)
        score = f"ROUND(10*SUMPRODUCT(D{r}:G{r},$C$9:$F$9)/$G$9,1)"
        if stage == "Final":   # only vendors who actually quoted can win the final comparison
            score = f'IF(J{r}="Quote received",{score},"No quote")'
        body(ws.cell(row=r, column=8), "=" + score, "0.0", bold=True, align=CENTER)
        body(ws.cell(row=r, column=9),
             f'=IF(ISNUMBER(H{r}),RANK(H{r},$H${DEC_FIRST}:$H${DEC_FIRST + len(vendors) - 1}),"—")',
             "0", bold=True, align=CENTER)
        body(ws.cell(row=r, column=10), f"='RFQ Tracker'!G{DET_FIRST + i}", align=CENTER)
        body(ws.cell(row=r, column=11), v["north_reason"] if v["north_reason"] != NA else v["remarks"])
        ws.row_dimensions[r].height = 36

    ws.conditional_formatting.add(
        f"I{DEC_FIRST}:I{last}", CellIsRule(operator="equal", formula=["1"], fill=fill(GREEN)))
    ws.conditional_formatting.add(
        f"H{DEC_FIRST}:H{last}", CellIsRule(operator="greaterThanOrEqual", formula=["75"], fill=fill(GREEN)))

    # narrative
    r = last + 2
    blocks = [("Why this vendor", rec.get("reasons")), ("Risks / watch-outs", rec.get("risks")),
              ("Next steps", rec.get("next_steps"))]
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
    body(ws.cell(row=r, column=1), "Summary", bold=True, bg=LIGHT)
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=11)
    body(ws.cell(row=r, column=3), _txt(rec.get("summary")))
    ws.row_dimensions[r].height = 48
    for title, items in blocks:
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        body(ws.cell(row=r, column=1), title, bold=True, bg=LIGHT)
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=11)
        text = "\n".join(f"• {x}" for x in (items or [])) or NA
        body(ws.cell(row=r, column=3), text)
        ws.row_dimensions[r].height = max(20, 16 * (text.count("\n") + 1))
    r += 2
    note = ("PRELIMINARY: based on web research and estimates. Send RFQs and use the FINAL sheet for the "
            "purchase decision." if stage == "Preliminary" else
            "FINAL: based on vendor quotations received. Verify quote validity before issuing the PO.")
    ws.cell(row=r, column=1, value=note).font = Font(name="Calibri", italic=True, bold=True, color="C00000")
    ws.cell(row=r + 1, column=1, value=(
        "Scoring: Rank score = 11 − India rank (not ranked = 3). Payment score = 4 + credit days/10 − advance%×0.04 "
        "(0–10; unknown = 5). Price score = 10 × lowest landed cost ÷ this vendor's landed cost (unknown = 5). "
        f"North India score per reference/scoring.md. Format v{FORMAT_VERSION}.")).font = S_FONT
    ws.freeze_panes = f"A{DEC_FIRST}"


RFQ_HEADERS = ["#", "Vendor", "Contact Person", "Email", "Phone", "RFQ Sent On", "Quote Status",
               "Quote Received On", "Quote Ref", "Follow-up Due", "Remarks"]
RFQ_WIDTHS = [4, 26, 20, 28, 16, 13, 16, 15, 16, 13, 36]


def build_rfq(ws, rfq_id, vendors):
    ws.title = "RFQ Tracker"
    ws["A1"] = f"RFQ Tracker — {rfq_id}"
    ws["A1"].font = T_FONT
    ws["A2"] = f"Search your mailbox for '{rfq_id}' to find all RFQ emails and replies."
    ws["A2"].font = S_FONT
    header_row(ws, 3, RFQ_HEADERS, RFQ_WIDTHS)
    dv = DataValidation(type="list", formula1='"' + ",".join(QUOTE_STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    for i in range(MAX_VENDORS):
        r = DET_FIRST + i
        v = vendors[i] if i < len(vendors) else None
        vals = [i + 1, f"=Details!B{r}" if v else "—"] + (
            [v["contact_name"], v["contact_email"], v["contact_phone"], v["rfq_sent_date"], v["quote_status"],
             v["quote_received_date"], v["quote_ref"], v["follow_up_due"], v["remarks"]] if v else ["—"] * 9)
        for col, val in enumerate(vals, start=1):
            body(ws.cell(row=r, column=col), val, align=CENTER if col in (1, 6, 7, 8, 10) else WRAP)
        if v:
            dv.add(ws.cell(row=r, column=7))
        ws.row_dimensions[r].height = 30
    rng = f"G{DET_FIRST}:G{DET_FIRST + MAX_VENDORS - 1}"
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Quote received"'], fill=fill(GREEN)))
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"No response"'], fill=fill("FFC7CE")))
    r = DET_FIRST + MAX_VENDORS + 1
    ws.cell(row=r, column=1, value="Quotes received:").font = B_FONT
    ws.cell(row=r, column=3, value=f'=COUNTIF({rng},"Quote received")&" of "&COUNTIF({rng},"<>—")').font = B_FONT


SRC_HEADERS = ["Vendor", "Field", "Value", "Source", "Link / Document", "Basis"]
SRC_WIDTHS = [26, 22, 30, 34, 50, 14]


def build_sources(ws, sources):
    ws.title = "Sources"
    ws["A1"] = "Sources & Assumptions"
    ws["A1"].font = T_FONT
    header_row(ws, 3, SRC_HEADERS, SRC_WIDTHS)
    for i, s in enumerate(sources):
        r = 4 + i
        basis = s.get("basis") if s.get("basis") in DATA_BASIS else "Estimate"
        vals = [_txt(s.get("vendor")), _txt(s.get("field")), _txt(s.get("value")), _txt(s.get("source")),
                _txt(s.get("url")), basis]
        for col, val in enumerate(vals, start=1):
            c = body(ws.cell(row=r, column=col), val)
            if col == 5 and isinstance(val, str) and val.startswith("https://"):
                c.hyperlink = val
                c.font = Font(name="Calibri", size=11, color="0563C1", underline="single")
    ws.freeze_panes = "A4"


def build(data, out):
    stage, rfq_id, req, w, vendors, rec, sources = validate(data)
    wb = Workbook()
    build_decision(wb.active, stage, rfq_id, req, w, vendors, rec)
    build_details(wb.create_sheet(), req, vendors)
    build_rfq(wb.create_sheet(), rfq_id, vendors)
    build_sources(wb.create_sheet(), sources)
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
    wb.properties.title = f"Vendor Comparison {rfq_id} ({stage})"
    wb.properties.subject = f"format v{FORMAT_VERSION}"
    wb.save(out)


EXAMPLE = {
    "stage": "Preliminary",
    "rfq_id": "RFQ-TMT-LDH-20261202",
    "request": {"item": "TMT Bars", "spec": "Fe 500D, 12 mm, IS 1786", "quantity": "200 MT / month",
                "delivery_city": "Ludhiana, Punjab", "required_by": "2027-01-15", "date": "2026-12-02"},
    "weights": {"rank": 30, "north": 40, "payment": 30, "price": 0},
    "vendors": [{
        "name": "Example Steel Ltd", "type": "Manufacturer", "india_rank": 1, "hq": "Mumbai",
        "north_india_facility": "Stockyard, Mandi Gobindgarh (Punjab)", "distance_km": 60, "lead_time_days": 5,
        "dealer_network": "12 dealers in Punjab", "unit_price": None, "gst_pct": 18, "freight_per_unit": None,
        "moq": "25 MT", "advance_pct": 0, "credit_days": 30, "payment_terms": "Typical: 30 days credit (estimate)",
        "warranty": NA, "certifications": "BIS IS 1786", "price_validity": NA,
        "north_india_score": 9, "north_india_reason": "Stockyard 60 km from site; 5-day lead time",
        "data_basis": "Web research", "contact_name": None, "contact_email": "sales@example.com",
        "contact_phone": None, "quote_status": "Not sent", "remarks": ""}],
    "recommendation": {"summary": "…", "reasons": ["…"], "risks": ["…"], "next_steps": ["Send RFQs"]},
    "sources": [{"vendor": "Example Steel Ltd", "field": "North India facility", "value": "Mandi Gobindgarh",
                 "source": "Company website - locations page", "url": "https://example.com", "basis": "Web research"}],
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="JSON data file")
    ap.add_argument("--output", help="output .xlsx path")
    ap.add_argument("--example", action="store_true", help="print an example input JSON")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=2, ensure_ascii=False))
        return
    if not a.input or not a.output:
        ap.error("--input and --output are required")
    with open(a.input, encoding="utf-8") as f:
        data = json.load(f)
    try:
        build(data, a.output)
    except DataError as e:
        print("DATA CHECK FAILED - fix the JSON and run again:\n" + str(e), file=sys.stderr)
        sys.exit(2)
    print(f"OK: {a.output} (format v{FORMAT_VERSION})")


if __name__ == "__main__":
    main()
