#!/usr/bin/env python3
"""
build_portfolio.py — Portfolio Analyzer generator.

Reads a JSON spec describing a portfolio of business units and produces:
  1. <company>_portfolio_analysis.xlsx  — weighted scoring, Nine-Box grid,
     BCG bubble matrix, and an investment-allocation table.
  2. <company>_portfolio_memo.docx      — a strategy memo (BLUF verdict,
     methodology, findings, cross-check, allocation, risks).

Usage:
    python3 build_portfolio.py spec.json --outdir ./out

See references/frameworks.md for the JSON schema and the scoring logic.
"""

import argparse
import json
import os
import sys

# ----------------------------------------------------------------------------
# Defaults
# ----------------------------------------------------------------------------
DEFAULT_SETTINGS = {
    "growth_threshold_pct": 10.0,
    "relative_share_threshold": 1.0,
    "zone_low_cut": 4.0,
    "zone_high_cut": 7.0,
    "zone_factors": {
        "Invest/Grow": 1.0,
        "Selective/Earnings": 0.5,
        "Harvest/Divest": 0.15,
    },
}

ZONE_COLORS = {
    "Invest/Grow": "C6EFCE",       # green
    "Selective/Earnings": "FFEB9C",  # amber
    "Harvest/Divest": "FFC7CE",    # red
}
ZONE_FONT = {
    "Invest/Grow": "006100",
    "Selective/Earnings": "9C6500",
    "Harvest/Divest": "9C0006",
}
QUADRANT_COLORS = {
    "Star": "C6EFCE",
    "Cash Cow": "BDD7EE",
    "Question Mark": "FFEB9C",
    "Dog": "FFC7CE",
}


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def normalize_weights(criteria):
    total = sum(c["weight"] for c in criteria)
    if total <= 0:
        raise ValueError("Criterion weights sum to zero.")
    for c in criteria:
        c["weight"] = c["weight"] / total
    return total


def level_index(x, low, high):
    if x < low:
        return 0  # Low
    if x >= high:
        return 2  # High
    return 1      # Medium


LEVEL_NAME = {0: "Low", 1: "Medium", 2: "High"}


def zone_for(attractiveness, strength, low, high):
    s = level_index(attractiveness, low, high) + level_index(strength, low, high)
    if s >= 3:
        return "Invest/Grow"
    if s <= 1:
        return "Harvest/Divest"
    return "Selective/Earnings"


def bcg_quadrant(growth_pct, rel_share, growth_thr, share_thr):
    high_growth = growth_pct >= growth_thr
    high_share = rel_share >= share_thr
    if high_growth and high_share:
        return "Star"
    if not high_growth and high_share:
        return "Cash Cow"
    if high_growth and not high_share:
        return "Question Mark"
    return "Dog"


def compute(spec):
    settings = dict(DEFAULT_SETTINGS)
    settings.update(spec.get("settings", {}) or {})
    zone_factors = dict(DEFAULT_SETTINGS["zone_factors"])
    zone_factors.update(settings.get("zone_factors", {}) or {})
    settings["zone_factors"] = zone_factors

    attr_crit = spec["attractiveness_criteria"]
    str_crit = spec["strength_criteria"]
    normalize_weights(attr_crit)
    normalize_weights(str_crit)

    low = settings["zone_low_cut"]
    high = settings["zone_high_cut"]
    gthr = settings["growth_threshold_pct"]
    sthr = settings["relative_share_threshold"]

    units = []
    for u in spec["units"]:
        name = u["name"]
        a_scores = u.get("attractiveness_scores", {})
        s_scores = u.get("strength_scores", {})
        missing = [c["name"] for c in attr_crit if c["name"] not in a_scores]
        missing += [c["name"] for c in str_crit if c["name"] not in s_scores]
        if missing:
            raise ValueError(
                f"Unit '{name}' is missing scores for: {', '.join(missing)}"
            )
        attractiveness = sum(c["weight"] * a_scores[c["name"]] for c in attr_crit)
        strength = sum(c["weight"] * s_scores[c["name"]] for c in str_crit)
        z = zone_for(attractiveness, strength, low, high)
        growth = u.get("market_growth_pct")
        rel = u.get("relative_market_share")
        quad = None
        if growth is not None and rel is not None:
            quad = bcg_quadrant(growth, rel, gthr, sthr)
        units.append({
            "name": name,
            "revenue": u.get("revenue"),
            "attractiveness": attractiveness,
            "strength": strength,
            "attr_level": LEVEL_NAME[level_index(attractiveness, low, high)],
            "str_level": LEVEL_NAME[level_index(strength, low, high)],
            "zone": z,
            "composite": (attractiveness + strength) / 2.0,
            "growth": growth,
            "rel_share": rel,
            "quadrant": quad,
            "a_scores": a_scores,
            "s_scores": s_scores,
        })

    # Allocation
    budget = (spec.get("meta", {}) or {}).get("total_budget")
    if budget:
        raw = []
        for u in units:
            zf = zone_factors.get(u["zone"], 0.0)
            rev_factor = 1.0
            # composite already captures score; keep allocation score-driven,
            # revenue used only as a mild tie-breaker if present
            w = zf * u["composite"]
            raw.append(w)
        tot = sum(raw) or 1.0
        for u, w in zip(units, raw):
            u["alloc_weight"] = w
            u["allocation"] = budget * w / tot
    return units, attr_crit, str_crit, settings


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, units, attr_crit, str_crit, settings):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.chart import ScatterChart, BubbleChart, Series, Reference
    from openpyxl.chart.marker import Marker

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Portfolio")
    currency = meta.get("currency", "USD")
    budget = meta.get("total_budget")

    HEAD = Font(bold=True, color="FFFFFF", size=11)
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="BFBFBF")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
    LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)

    wb = Workbook()

    def style_header(ws, row, c1, c2):
        for col in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = HEAD
            cell.fill = HEAD_FILL
            cell.alignment = CENTER
            cell.border = BORDER

    # ---- Read Me ----
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = f"{company}: Portfolio Analysis"
    ws["A1"].font = TITLE
    ws["A3"] = "Prepared by:"; ws["B3"] = meta.get("prepared_by", "")
    ws["A4"] = "Date:"; ws["B4"] = meta.get("date", "")
    ws["A5"] = "Currency:"; ws["B5"] = currency
    if budget:
        ws["A6"] = "Total investment budget:"
        ws["B6"] = budget
        ws["B6"].number_format = f'#,##0'
    for r in (3, 4, 5, 6):
        ws.cell(row=r, column=1).font = BOLD

    notes = [
        "",
        "How to read this workbook",
        "• Nine-Box Scoring: change any 1-10 score and the composite axis updates automatically (SUMPRODUCT of weights x scores).",
        "• Nine-Box Grid: units placed by composite Attractiveness (vertical) and Competitive Strength (horizontal), colored by strategic zone.",
        "• BCG Scoring / BCG Matrix: market growth vs. relative market share; bubble size = revenue.",
        "• Investment Allocation: budget split by rule (zone factor x composite score).",
        "",
        f"Zone cut points: Low 1-{settings['zone_low_cut']:g}, Medium {settings['zone_low_cut']:g}-{settings['zone_high_cut']:g}, High {settings['zone_high_cut']:g}-10.",
        f"BCG thresholds: market growth {settings['growth_threshold_pct']:g}% ; relative market share {settings['relative_share_threshold']:g}x.",
        f"Allocation zone factors: Invest/Grow {settings['zone_factors']['Invest/Grow']:g}, "
        f"Selective/Earnings {settings['zone_factors']['Selective/Earnings']:g}, "
        f"Harvest/Divest {settings['zone_factors']['Harvest/Divest']:g}.",
    ]
    r = 8
    for n in notes:
        ws.cell(row=r, column=1, value=n)
        if n in ("How to read this workbook",):
            ws.cell(row=r, column=1).font = SUB
        r += 1
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 60

    # ---- Nine-Box Scoring ----
    ws = wb.create_sheet("Nine-Box Scoring")
    unit_names = [u["name"] for u in units]
    n = len(units)
    first_unit_col = 3  # col C
    last_unit_col = first_unit_col + n - 1

    ws.cell(row=1, column=1, value="GE-McKinsey Nine-Box: Weighted Scoring").font = TITLE

    # Attractiveness block
    ws.cell(row=3, column=1, value="Industry Attractiveness").font = SUB
    hdr = 4
    ws.cell(row=hdr, column=1, value="Criterion")
    ws.cell(row=hdr, column=2, value="Weight")
    for j, nm in enumerate(unit_names):
        ws.cell(row=hdr, column=first_unit_col + j, value=nm)
    style_header(ws, hdr, 1, last_unit_col)

    attr_first = hdr + 1
    for i, c in enumerate(attr_crit):
        rr = attr_first + i
        ws.cell(row=rr, column=1, value=c["name"]).border = BORDER
        wc = ws.cell(row=rr, column=2, value=c["weight"])
        wc.number_format = "0%"; wc.border = BORDER; wc.alignment = CENTER
        for j, u in enumerate(units):
            cc = ws.cell(row=rr, column=first_unit_col + j,
                         value=u["a_scores"][c["name"]])
            cc.alignment = CENTER; cc.border = BORDER
    attr_last = attr_first + len(attr_crit) - 1

    attr_total_row = attr_last + 1
    tc = ws.cell(row=attr_total_row, column=1, value="Composite Attractiveness (1-10)")
    tc.font = BOLD
    ws.cell(row=attr_total_row, column=2, value="")
    wcol = get_column_letter(2)
    for j in range(n):
        col = get_column_letter(first_unit_col + j)
        f = (f"=SUMPRODUCT(${wcol}${attr_first}:${wcol}${attr_last},"
             f"{col}{attr_first}:{col}{attr_last})")
        cell = ws.cell(row=attr_total_row, column=first_unit_col + j, value=f)
        cell.number_format = "0.00"; cell.font = BOLD
        cell.fill = PatternFill("solid", fgColor="D9E1F2"); cell.alignment = CENTER

    # Strength block
    str_title = attr_total_row + 2
    ws.cell(row=str_title, column=1, value="Competitive Strength").font = SUB
    shdr = str_title + 1
    ws.cell(row=shdr, column=1, value="Criterion")
    ws.cell(row=shdr, column=2, value="Weight")
    for j, nm in enumerate(unit_names):
        ws.cell(row=shdr, column=first_unit_col + j, value=nm)
    style_header(ws, shdr, 1, last_unit_col)

    str_first = shdr + 1
    for i, c in enumerate(str_crit):
        rr = str_first + i
        ws.cell(row=rr, column=1, value=c["name"]).border = BORDER
        wc = ws.cell(row=rr, column=2, value=c["weight"])
        wc.number_format = "0%"; wc.border = BORDER; wc.alignment = CENTER
        for j, u in enumerate(units):
            cc = ws.cell(row=rr, column=first_unit_col + j,
                         value=u["s_scores"][c["name"]])
            cc.alignment = CENTER; cc.border = BORDER
    str_last = str_first + len(str_crit) - 1

    str_total_row = str_last + 1
    tc = ws.cell(row=str_total_row, column=1, value="Composite Strength (1-10)")
    tc.font = BOLD
    for j in range(n):
        col = get_column_letter(first_unit_col + j)
        f = (f"=SUMPRODUCT(${wcol}${str_first}:${wcol}${str_last},"
             f"{col}{str_first}:{col}{str_last})")
        cell = ws.cell(row=str_total_row, column=first_unit_col + j, value=f)
        cell.number_format = "0.00"; cell.font = BOLD
        cell.fill = PatternFill("solid", fgColor="D9E1F2"); cell.alignment = CENTER

    # Results table with live zone formula
    res_title = str_total_row + 2
    ws.cell(row=res_title, column=1, value="Results").font = SUB
    rh = res_title + 1
    for k, label in enumerate(["Business Unit", "Attractiveness", "Strength", "Strategic Zone"]):
        ws.cell(row=rh, column=1 + k, value=label)
    style_header(ws, rh, 1, 4)
    low = settings["zone_low_cut"]; high = settings["zone_high_cut"]
    for j, u in enumerate(units):
        rr = rh + 1 + j
        ws.cell(row=rr, column=1, value=u["name"]).border = BORDER
        col = get_column_letter(first_unit_col + j)
        acell = f"{col}{attr_total_row}"
        scell = f"{col}{str_total_row}"
        a_ref = ws.cell(row=rr, column=2, value=f"={acell}")
        a_ref.number_format = "0.00"; a_ref.alignment = CENTER; a_ref.border = BORDER
        s_ref = ws.cell(row=rr, column=3, value=f"={scell}")
        s_ref.number_format = "0.00"; s_ref.alignment = CENTER; s_ref.border = BORDER
        # zone = f(level(A)+level(S)); level = 0/1/2
        la = f"IF({acell}<{low},0,IF({acell}>={high},2,1))"
        ls = f"IF({scell}<{low},0,IF({scell}>={high},2,1))"
        zexpr = (f'=IF(({la}+{ls})>=3,"Invest/Grow",'
                 f'IF(({la}+{ls})<=1,"Harvest/Divest","Selective/Earnings"))')
        zc = ws.cell(row=rr, column=4, value=zexpr)
        zc.alignment = CENTER; zc.border = BORDER; zc.font = BOLD
        zc.fill = PatternFill("solid", fgColor=ZONE_COLORS[u["zone"]])
        zc.font = Font(bold=True, color=ZONE_FONT[u["zone"]])

    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 14
    ws.column_dimensions["D"].width = 20
    for j in range(n):
        ws.column_dimensions[get_column_letter(first_unit_col + j)].width = 14

    # ---- Nine-Box Grid ----
    ws = wb.create_sheet("Nine-Box Grid")
    ws.cell(row=1, column=1, value="GE-McKinsey Nine-Box: Grid").font = TITLE
    ws.cell(row=2, column=1,
            value="Vertical = Industry Attractiveness · Horizontal = Competitive Strength").font = Font(italic=True, color="595959")

    # grid placement: rows attr High/Med/Low, cols str Low/Med/High
    attr_rows = ["High", "Medium", "Low"]
    str_cols = ["Low", "Medium", "High"]
    placement = {(a, s): [] for a in attr_rows for s in str_cols}
    for u in units:
        placement[(u["attr_level"], u["str_level"])].append(u["name"])

    top = 4
    left = 2  # col B for grid; col A holds attractiveness labels
    # header row for strength
    ws.cell(row=top, column=left - 1, value="")
    for cidx, sname in enumerate(str_cols):
        hc = ws.cell(row=top, column=left + cidx, value=f"Strength: {sname}")
        hc.font = HEAD; hc.fill = HEAD_FILL; hc.alignment = CENTER; hc.border = BORDER
    for ridx, aname in enumerate(attr_rows):
        rr = top + 1 + ridx
        lc = ws.cell(row=rr, column=left - 1, value=f"Attractiveness: {aname}")
        lc.font = HEAD; lc.fill = HEAD_FILL; lc.alignment = CENTER; lc.border = BORDER
        ws.row_dimensions[rr].height = 64
        for cidx, sname in enumerate(str_cols):
            z = zone_for(
                {"High": 8.5, "Medium": 5.5, "Low": 2.5}[aname],
                {"High": 8.5, "Medium": 5.5, "Low": 2.5}[sname],
                low, high)
            names = placement[(aname, sname)]
            txt = "\n".join(names) if names else "(none)"
            cc = ws.cell(row=rr, column=left + cidx, value=txt)
            cc.alignment = CENTER
            cc.border = BORDER
            cc.fill = PatternFill("solid", fgColor=ZONE_COLORS[z])
            cc.font = Font(color=ZONE_FONT[z], bold=bool(names))
    # legend
    lg = top + 5
    ws.cell(row=lg, column=1, value="Zones:").font = BOLD
    for i, (zname, color) in enumerate(ZONE_COLORS.items()):
        cc = ws.cell(row=lg + 1 + i, column=1, value=zname)
        cc.fill = PatternFill("solid", fgColor=color)
        cc.font = Font(bold=True, color=ZONE_FONT[zname])
    ws.column_dimensions["A"].width = 22
    for c in range(left, left + 3):
        ws.column_dimensions[get_column_letter(c)].width = 26

    # scatter chart data block (hidden-ish, off to the right)
    dcol = left + 4
    ws.cell(row=top, column=dcol, value="Unit")
    ws.cell(row=top, column=dcol + 1, value="Strength")
    ws.cell(row=top, column=dcol + 2, value="Attractiveness")
    for j, u in enumerate(units):
        ws.cell(row=top + 1 + j, column=dcol, value=u["name"])
        ws.cell(row=top + 1 + j, column=dcol + 1, value=round(u["strength"], 3))
        ws.cell(row=top + 1 + j, column=dcol + 2, value=round(u["attractiveness"], 3))

    chart = ScatterChart()
    chart.title = "Nine-Box Positioning"
    chart.x_axis.title = "Competitive Strength (1-10)"
    chart.y_axis.title = "Industry Attractiveness (1-10)"
    chart.x_axis.scaling.min = 1; chart.x_axis.scaling.max = 10
    chart.y_axis.scaling.min = 1; chart.y_axis.scaling.max = 10
    chart.x_axis.majorGridlines = None
    chart.height = 11; chart.width = 17
    for j, u in enumerate(units):
        xr = Reference(ws, min_col=dcol + 1, min_row=top + 1 + j, max_row=top + 1 + j)
        yr = Reference(ws, min_col=dcol + 2, min_row=top + 1 + j, max_row=top + 1 + j)
        s = Series(yr, xr, title=u["name"])
        s.marker = Marker(symbol="circle", size=9)
        s.graphicalProperties.line.noFill = True
        chart.series.append(s)
    ws.add_chart(chart, f"{get_column_letter(left)}{lg + 6}")

    # ---- BCG Scoring ----
    has_bcg = all(u["quadrant"] for u in units)
    if has_bcg:
        ws = wb.create_sheet("BCG Scoring")
        ws.cell(row=1, column=1, value="BCG Growth-Share: Classification").font = TITLE
        hh = 3
        cols = ["Business Unit", f"Revenue ({currency})", "Market Growth %",
                "Relative Mkt Share (x)", "Quadrant"]
        for k, label in enumerate(cols):
            ws.cell(row=hh, column=1 + k, value=label)
        style_header(ws, hh, 1, len(cols))
        for j, u in enumerate(units):
            rr = hh + 1 + j
            ws.cell(row=rr, column=1, value=u["name"]).border = BORDER
            rev = ws.cell(row=rr, column=2, value=u["revenue"])
            rev.number_format = "#,##0"; rev.border = BORDER; rev.alignment = CENTER
            g = ws.cell(row=rr, column=3, value=u["growth"] / 100.0)
            g.number_format = "0.0%"; g.border = BORDER; g.alignment = CENTER
            rs = ws.cell(row=rr, column=4, value=u["rel_share"])
            rs.number_format = "0.00"; rs.border = BORDER; rs.alignment = CENTER
            q = ws.cell(row=rr, column=5, value=u["quadrant"])
            q.alignment = CENTER; q.border = BORDER
            q.fill = PatternFill("solid", fgColor=QUADRANT_COLORS[u["quadrant"]])
            q.font = BOLD
        ws.cell(row=hh + len(units) + 2, column=1,
                value=(f"Thresholds: growth {settings['growth_threshold_pct']:g}% ; "
                       f"relative share {settings['relative_share_threshold']:g}x")
                ).font = Font(italic=True, color="595959")
        ws.column_dimensions["A"].width = 30
        for c in "BCDE":
            ws.column_dimensions[c].width = 20

        # ---- BCG Matrix (bubble) ----
        ws2 = wb.create_sheet("BCG Matrix")
        ws2.cell(row=1, column=1, value="BCG Growth-Share: Matrix").font = TITLE
        ws2.cell(row=2, column=1,
                 value="X = Relative Market Share · Y = Market Growth % · Bubble = Revenue"
                 ).font = Font(italic=True, color="595959")
        d = 4
        ws2.cell(row=d, column=1, value="Unit")
        ws2.cell(row=d, column=2, value="RelShare")
        ws2.cell(row=d, column=3, value="Growth%")
        ws2.cell(row=d, column=4, value="Revenue")
        revs = [u["revenue"] or 0 for u in units]
        maxrev = max(revs) if any(revs) else 1
        for j, u in enumerate(units):
            ws2.cell(row=d + 1 + j, column=1, value=u["name"])
            ws2.cell(row=d + 1 + j, column=2, value=u["rel_share"])
            ws2.cell(row=d + 1 + j, column=3, value=u["growth"])
            ws2.cell(row=d + 1 + j, column=4, value=u["revenue"] or maxrev)
        bubble = BubbleChart()
        bubble.title = "BCG Matrix (bubble size = revenue)"
        bubble.x_axis.title = "Relative Market Share (x)"
        bubble.y_axis.title = "Market Growth (%)"
        bubble.height = 12; bubble.width = 18
        for j, u in enumerate(units):
            xr = Reference(ws2, min_col=2, min_row=d + 1 + j, max_row=d + 1 + j)
            yr = Reference(ws2, min_col=3, min_row=d + 1 + j, max_row=d + 1 + j)
            zr = Reference(ws2, min_col=4, min_row=d + 1 + j, max_row=d + 1 + j)
            s = Series(yr, xr, zvalues=zr, title=u["name"])
            bubble.series.append(s)
        ws2.add_chart(bubble, f"F{d}")
        ws2.cell(row=d + len(units) + 2, column=1,
                 value=(f"Reference lines: growth {settings['growth_threshold_pct']:g}% "
                        f"and relative share {settings['relative_share_threshold']:g}x "
                        "separate the four quadrants.")
                 ).font = Font(italic=True, color="595959")
        ws2.column_dimensions["A"].width = 26

    # ---- Investment Allocation ----
    if budget:
        ws = wb.create_sheet("Investment Allocation")
        ws.cell(row=1, column=1, value=f"Investment Allocation: {currency} {budget:,.0f}").font = TITLE
        ws.cell(row=2, column=1,
                value="Rule: allocation weight = zone factor x composite score (0-10), distributed pro-rata."
                ).font = Font(italic=True, color="595959")
        hh = 4
        cols = ["Business Unit", "Zone", "Composite (0-10)", "Zone Factor",
                "Alloc. Weight", f"Allocation ({currency})", "% of Budget"]
        for k, label in enumerate(cols):
            ws.cell(row=hh, column=1 + k, value=label)
        style_header(ws, hh, 1, len(cols))
        zf = settings["zone_factors"]
        ordered = sorted(units, key=lambda x: x["allocation"], reverse=True)
        for j, u in enumerate(ordered):
            rr = hh + 1 + j
            ws.cell(row=rr, column=1, value=u["name"]).border = BORDER
            zc = ws.cell(row=rr, column=2, value=u["zone"])
            zc.fill = PatternFill("solid", fgColor=ZONE_COLORS[u["zone"]])
            zc.font = Font(bold=True, color=ZONE_FONT[u["zone"]])
            zc.alignment = CENTER; zc.border = BORDER
            c3 = ws.cell(row=rr, column=3, value=round(u["composite"], 2))
            c3.number_format = "0.00"; c3.alignment = CENTER; c3.border = BORDER
            c4 = ws.cell(row=rr, column=4, value=zf.get(u["zone"], 0))
            c4.number_format = "0.00"; c4.alignment = CENTER; c4.border = BORDER
            c5 = ws.cell(row=rr, column=5, value=round(u["alloc_weight"], 3))
            c5.number_format = "0.000"; c5.alignment = CENTER; c5.border = BORDER
            c6 = ws.cell(row=rr, column=6, value=round(u["allocation"], 0))
            c6.number_format = "#,##0"; c6.alignment = CENTER; c6.border = BORDER
            c7 = ws.cell(row=rr, column=7, value=u["allocation"] / budget)
            c7.number_format = "0.0%"; c7.alignment = CENTER; c7.border = BORDER
        # total row
        tr = hh + 1 + len(ordered)
        ws.cell(row=tr, column=1, value="TOTAL").font = BOLD
        tc6 = ws.cell(row=tr, column=6, value=budget)
        tc6.number_format = "#,##0"; tc6.font = BOLD
        tc7 = ws.cell(row=tr, column=7, value=1.0)
        tc7.number_format = "0.0%"; tc7.font = BOLD
        ws.column_dimensions["A"].width = 30
        for c in "BCDEFG":
            ws.column_dimensions[c].width = 17

    wb.save(path)


# ----------------------------------------------------------------------------
# Word memo
# ----------------------------------------------------------------------------
def build_docx(path, spec, units, attr_crit, str_crit, settings):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Portfolio")
    currency = meta.get("currency", "USD")
    budget = meta.get("total_budget")

    NAVY = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    styles = doc.styles["Normal"]
    styles.font.name = "Calibri"
    styles.font.size = Pt(11)

    def heading(text, size=14):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(f"{company}: Portfolio Strategy Memo")
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    meta_line = doc.add_paragraph()
    ml = meta_line.add_run(
        f"Frameworks: GE-McKinsey Nine-Box + BCG Growth-Share   |   "
        f"Prepared by: {meta.get('prepared_by','—')}   |   Date: {meta.get('date','—')}")
    ml.italic = True; ml.font.size = Pt(9); ml.font.color.rgb = RGBColor(0x59,0x59,0x59)

    invest = [u for u in units if u["zone"] == "Invest/Grow"]
    selective = [u for u in units if u["zone"] == "Selective/Earnings"]
    harvest = [u for u in units if u["zone"] == "Harvest/Divest"]

    def names(lst):
        return ", ".join(u["name"] for u in lst) if lst else "none"

    # BLUF
    heading("Bottom line up front")
    bluf = doc.add_paragraph()
    top_alloc = max(units, key=lambda x: x.get("allocation", 0)) if budget else None
    bluf_txt = (
        f"Across {len(units)} units, {len(invest)} warrant priority investment "
        f"({names(invest)}), {len(selective)} should be managed selectively "
        f"({names(selective)}), and {len(harvest)} are candidates to harvest or divest "
        f"({names(harvest)}). ")
    if budget:
        bluf_txt += (
            f"The recommended split of the {currency} {budget:,.0f} budget concentrates "
            f"{top_alloc['allocation']/budget*100:.0f}% in {top_alloc['name']}, the "
            f"strongest position in an attractive market.")
    bluf.add_run(bluf_txt)

    # Methodology
    heading("Methodology")
    doc.add_paragraph(
        "Each unit was scored 1-10 against weighted criteria on two Nine-Box axes: "
        "Industry Attractiveness (external market quality) and Competitive Strength "
        "(ability to win). Composite scores place each unit in one of three strategic "
        "zones. The BCG Growth-Share matrix cross-checks this using market growth and "
        "relative market share. Zone cut points: Low 1-"
        f"{settings['zone_low_cut']:g}, Medium {settings['zone_low_cut']:g}-{settings['zone_high_cut']:g}, "
        f"High {settings['zone_high_cut']:g}-10. BCG thresholds: growth "
        f"{settings['growth_threshold_pct']:g}%, relative share "
        f"{settings['relative_share_threshold']:g}x.")

    # Nine-Box findings table
    heading("Nine-Box findings")
    t = doc.add_table(rows=1, cols=4)
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, h in enumerate(["Business Unit", "Attractiveness", "Strength", "Zone"]):
        hdr[i].text = h
    for u in sorted(units, key=lambda x: x["composite"], reverse=True):
        row = t.add_row().cells
        row[0].text = u["name"]
        row[1].text = f"{u['attractiveness']:.2f} ({u['attr_level']})"
        row[2].text = f"{u['strength']:.2f} ({u['str_level']})"
        row[3].text = u["zone"]

    # BCG findings
    if all(u["quadrant"] for u in units):
        heading("BCG findings")
        t = doc.add_table(rows=1, cols=4)
        t.style = "Light Grid Accent 1"
        hdr = t.rows[0].cells
        for i, h in enumerate(["Business Unit", "Growth %", "Rel. Share (x)", "Quadrant"]):
            hdr[i].text = h
        for u in units:
            row = t.add_row().cells
            row[0].text = u["name"]
            row[1].text = f"{u['growth']:.1f}%"
            row[2].text = f"{u['rel_share']:.2f}"
            row[3].text = u["quadrant"]

        # cross-check
        conflicts = []
        for u in units:
            invest_like = u["zone"] == "Invest/Grow"
            bcg_weak = u["quadrant"] in ("Dog", "Question Mark")
            divest_like = u["zone"] == "Harvest/Divest"
            bcg_strong = u["quadrant"] in ("Star", "Cash Cow")
            if (invest_like and bcg_weak) or (divest_like and bcg_strong):
                conflicts.append(u)
        if conflicts:
            heading("Where the two frameworks disagree", 12)
            for u in conflicts:
                doc.add_paragraph(
                    f"{u['name']}: Nine-Box zone is {u['zone']} but BCG reads "
                    f"{u['quadrant']}. Treat as a decision point. The weighted Nine-Box "
                    "captures factors a pure share/growth read misses, so validate the "
                    "underlying scores before committing capital.",
                    style="List Bullet")

    # Allocation
    if budget:
        heading("Investment allocation")
        doc.add_paragraph(
            "Budget is distributed by allocation weight (zone factor x composite score), "
            "sending the most capital to strong units in attractive markets and a "
            "maintenance level to harvest candidates. Zone factors: Invest/Grow "
            f"{settings['zone_factors']['Invest/Grow']:g}, Selective/Earnings "
            f"{settings['zone_factors']['Selective/Earnings']:g}, Harvest/Divest "
            f"{settings['zone_factors']['Harvest/Divest']:g}.")
        t = doc.add_table(rows=1, cols=3)
        t.style = "Light Grid Accent 1"
        hdr = t.rows[0].cells
        for i, h in enumerate(["Business Unit", f"Allocation ({currency})", "% of Budget"]):
            hdr[i].text = h
        for u in sorted(units, key=lambda x: x["allocation"], reverse=True):
            row = t.add_row().cells
            row[0].text = u["name"]
            row[1].text = f"{u['allocation']:,.0f}"
            row[2].text = f"{u['allocation']/budget*100:.1f}%"

    # Risks / next steps
    heading("Risks and next steps")
    for txt in [
        "Scores are judgments; re-run the workbook after pressure-testing the criteria "
        "weights and any raw-to-score conversions with the units' leaders.",
        "Divestment recommendations should be validated against strategic "
        "interdependencies (shared customers, technology, or cost base) before action.",
        "Revisit placements when a market's growth or the competitive share position "
        "shifts materially; the workbook re-computes composites the moment scores change.",
    ]:
        doc.add_paragraph(txt, style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build portfolio analysis outputs.")
    ap.add_argument("spec", help="Path to the JSON spec.")
    ap.add_argument("--outdir", default=".", help="Output directory.")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    units, attr_crit, str_crit, settings = compute(spec)

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Portfolio")
    slug = "".join(c if c.isalnum() else "_" for c in company).strip("_") or "portfolio"
    os.makedirs(args.outdir, exist_ok=True)
    xlsx_path = os.path.join(args.outdir, f"{slug}_portfolio_analysis.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_portfolio_memo.docx")

    build_xlsx(xlsx_path, spec, units, attr_crit, str_crit, settings)
    build_docx(docx_path, spec, units, attr_crit, str_crit, settings)

    print("Wrote:")
    print("  " + xlsx_path)
    print("  " + docx_path)
    print()
    print(f"{'Unit':<28}{'Attr':>6}{'Str':>6}  {'Zone':<20}{'BCG':<15}{'Allocation':>14}")
    for u in units:
        alloc = f"{u.get('allocation',0):,.0f}" if meta.get("total_budget") else "-"
        print(f"{u['name'][:27]:<28}{u['attractiveness']:>6.2f}{u['strength']:>6.2f}  "
              f"{u['zone']:<20}{str(u['quadrant'] or '-'):<15}{alloc:>14}")


if __name__ == "__main__":
    main()
