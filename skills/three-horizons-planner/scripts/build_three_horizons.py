#!/usr/bin/env python3
"""
build_three_horizons.py, Three Horizons Planner generator.

Reads a JSON spec describing a growth initiative portfolio and produces:
  1. <company>_three_horizons.xlsx, initiatives grouped and color-coded by
     horizon, investment and expected-value totals with share %, and a
     balance-check section against a benchmark split.
  2. <company>_three_horizons.html, a self-contained interactive view with
     three horizon columns of initiative cards and an investment-share
     summary.
  3. <company>_three_horizons.docx, a written growth-portfolio memo.
  4. <company>_three_horizons.png, the classic Three Horizons chart (time on
     the x-axis, value/impact on the y-axis) with each initiative plotted as
     a point on its horizon curve.

Usage:
    python3 build_three_horizons.py spec.json --outdir ./out

See references/frameworks.md for the JSON schema and the balance-check logic.
"""

import argparse
import base64
import json
import os
import sys

# ----------------------------------------------------------------------------
# Defaults
# ----------------------------------------------------------------------------
DEFAULT_BENCHMARK = {"h1": 0.70, "h2": 0.20, "h3": 0.10}

HORIZON_LABEL = {
    1: "Horizon 1, Core",
    2: "Horizon 2, Emerging",
    3: "Horizon 3, Future",
}
HORIZON_SHORT = {1: "H1", 2: "H2", 3: "H3"}
HORIZON_DESC = {
    1: "Defend and extend the core business",
    2: "Build emerging and adjacent businesses",
    3: "Create viable options for the future",
}

# Navy, green, amber/brown. White font on all three.
HORIZON_COLOR = {1: "1F3864", 2: "2E7D32", 3: "7A4F01"}
HORIZON_FONT_ON_FILL = "FFFFFF"


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def compute(spec):
    benchmark = dict(DEFAULT_BENCHMARK)
    benchmark.update(spec.get("benchmark", {}) or {})
    bt = benchmark.get("h1", 0) + benchmark.get("h2", 0) + benchmark.get("h3", 0)
    if bt <= 0:
        benchmark = dict(DEFAULT_BENCHMARK)
    elif abs(bt - 1.0) > 1e-6:
        benchmark = {k: v / bt for k, v in benchmark.items()}

    initiatives = []
    for i, raw in enumerate(spec.get("initiatives", [])):
        h = int(raw["horizon"])
        if h not in (1, 2, 3):
            raise ValueError(f"Initiative '{raw.get('name','?')}' has invalid horizon: {h}")
        initiatives.append({
            "name": raw["name"],
            "horizon": h,
            "description": raw.get("description", ""),
            "investment": float(raw.get("investment", 0) or 0),
            "expected_value": float(raw.get("expected_value", 0) or 0),
            "time_to_impact_months": float(raw.get("time_to_impact_months", 0) or 0),
            "risk": int(raw.get("risk", 3) or 3),
        })

    total_investment = sum(i["investment"] for i in initiatives) or 0.0
    total_value = sum(i["expected_value"] for i in initiatives) or 0.0

    by_horizon = {1: [], 2: [], 3: []}
    for i in initiatives:
        by_horizon[i["horizon"]].append(i)

    summary = {}
    for h in (1, 2, 3):
        items = by_horizon[h]
        inv = sum(i["investment"] for i in items)
        val = sum(i["expected_value"] for i in items)
        summary[h] = {
            "count": len(items),
            "investment": inv,
            "expected_value": val,
            "investment_share": (inv / total_investment) if total_investment else 0.0,
            "value_share": (val / total_value) if total_value else 0.0,
            "benchmark_share": benchmark.get(f"h{h}", 0.0),
        }

    # Balance-check flags
    flags = []
    h1_share = summary[1]["investment_share"]
    h2_share = summary[2]["investment_share"]
    h3_share = summary[3]["investment_share"]

    if total_investment > 0:
        if h3_share < 0.05:
            flags.append({
                "level": "Warning",
                "title": "Starving the future",
                "detail": (
                    f"Horizon 3 receives only {h3_share*100:.1f}% of investment "
                    f"(benchmark {benchmark.get('h3',0)*100:.0f}%). Options for the future "
                    "are underfunded, which puts long-term growth at risk."
                ),
            })
        if h1_share > 0.90:
            flags.append({
                "level": "Warning",
                "title": "Over-indexed on the core",
                "detail": (
                    f"Horizon 1 absorbs {h1_share*100:.1f}% of investment "
                    f"(benchmark {benchmark.get('h1',0)*100:.0f}%). Almost nothing is left to "
                    "build the next businesses, which risks a growth gap once the core matures."
                ),
            })
        if h2_share < 0.03 or summary[2]["count"] == 0:
            flags.append({
                "level": "Warning",
                "title": "Gap in the pipeline",
                "detail": (
                    f"Horizon 2 has {summary[2]['count']} initiative(s) and "
                    f"{h2_share*100:.1f}% of investment (benchmark {benchmark.get('h2',0)*100:.0f}%). "
                    "There is little in the pipeline to replace the core as it matures."
                ),
            })
    if not flags and total_investment > 0:
        flags.append({
            "level": "OK",
            "title": "Portfolio is broadly balanced",
            "detail": (
                "Investment shares across horizons are within a reasonable range of the "
                "benchmark split. Keep monitoring as initiatives move through the pipeline."
            ),
        })

    return {
        "initiatives": initiatives,
        "by_horizon": by_horizon,
        "summary": summary,
        "benchmark": benchmark,
        "total_investment": total_investment,
        "total_value": total_value,
        "flags": flags,
    }


# ----------------------------------------------------------------------------
# Matplotlib chart: the classic Three Horizons picture
# ----------------------------------------------------------------------------
def render_chart(result, out_png):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        from PIL import Image  # noqa: F401  (guarded together with matplotlib)
    except Exception:
        return None

    initiatives = result["initiatives"]
    max_month = max([i["time_to_impact_months"] for i in initiatives] + [42])
    x_max = max(48.0, max_month * 1.15)
    x = np.linspace(0, x_max, 400)

    def bell(x, center, width, height, floor=0.0):
        return floor + height * np.exp(-((x - center) ** 2) / (2 * width ** 2))

    # H1: high now, declining over the period.
    h1 = 8.0 * np.exp(-x / (x_max * 0.55)) + 1.0
    # H2: rises to a peak in the medium term.
    h2 = bell(x, center=x_max * 0.42, width=x_max * 0.20, height=8.0, floor=0.4)
    # H3: rises later from a low base.
    h3 = bell(x, center=x_max * 0.88, width=x_max * 0.28, height=7.0, floor=0.2)
    h3 = np.where(x < x_max * 0.15, 0.2 + (x / (x_max * 0.15)) * 0.3, h3)

    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    NAVY = "#1F3864"
    GREEN = "#2E7D32"
    AMBER = "#7A4F01"

    ax.plot(x, h1, color=NAVY, linewidth=2.6, label="Horizon 1, Core")
    ax.fill_between(x, 0, h1, color=NAVY, alpha=0.08)
    ax.plot(x, h2, color=GREEN, linewidth=2.6, label="Horizon 2, Emerging")
    ax.fill_between(x, 0, h2, color=GREEN, alpha=0.08)
    ax.plot(x, h3, color=AMBER, linewidth=2.6, label="Horizon 3, Future")
    ax.fill_between(x, 0, h3, color=AMBER, alpha=0.08)

    color_by_horizon = {1: NAVY, 2: GREEN, 3: AMBER}
    for i in initiatives:
        c = color_by_horizon[i["horizon"]]
        px = min(i["time_to_impact_months"], x_max)
        py = max(i["expected_value"], 0)
        ax.scatter([px], [0], marker="|", s=1)  # placeholder to keep autoscale sane
        ax._px = None

    # Scale initiative expected_value onto the chart's 0-9 display range so
    # points sit sensibly against the curves regardless of currency units.
    values = [i["expected_value"] for i in initiatives if i["expected_value"] > 0]
    vmax = max(values) if values else 1.0
    for i in initiatives:
        c = color_by_horizon[i["horizon"]]
        px = min(i["time_to_impact_months"], x_max)
        py = 1.0 + 7.5 * (i["expected_value"] / vmax if vmax else 0)
        ax.scatter([px], [py], color=c, s=110, zorder=5, edgecolor="white", linewidth=1.2)
        ax.annotate(
            i["name"], (px, py),
            textcoords="offset points", xytext=(6, 6),
            fontsize=8, color="#333333",
        )

    ax.set_xlim(0, x_max)
    ax.set_ylim(0, 10)
    ax.set_xlabel("Time")
    ax.set_ylabel("Value / Impact")
    ax.set_title("Three Horizons of Growth", fontsize=15, fontweight="bold", color=NAVY, pad=14)
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    fig.savefig(out_png, facecolor="white")
    plt.close(fig)
    return out_png


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, result, png_path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Growth Portfolio")
    title = meta.get("title", "Three Horizons Growth Plan")

    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    ITAL = Font(italic=True, color="595959")
    thin = Side(style="thin", color="BFBFBF")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
    LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)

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
    ws["A1"] = f"{company}: {title}"
    ws["A1"].font = TITLE
    ws["A3"] = "Prepared by:"; ws["B3"] = meta.get("author", "")
    ws["A4"] = "Date:"; ws["B4"] = meta.get("date", "")
    ws["A5"] = "Total investment:"; ws["B5"] = result["total_investment"]
    ws["B5"].number_format = "#,##0"
    ws["A6"] = "Total expected value:"; ws["B6"] = result["total_value"]
    ws["B6"].number_format = "#,##0"
    for r in (3, 4, 5, 6):
        ws.cell(row=r, column=1).font = BOLD

    bm = result["benchmark"]
    notes = [
        "",
        "How to read this workbook",
        "The Three Horizons framework sorts growth initiatives into three time horizons:",
        "H1, Core: defend and extend the current business (near term).",
        "H2, Emerging: build adjacent and emerging businesses (medium term).",
        "H3, Future: create viable options for the future (long term, higher risk).",
        "",
        "Initiatives sheet: every initiative, grouped and color-coded by horizon.",
        "Horizon Summary: investment and expected-value totals and share % per horizon.",
        "Balance Check: compares investment shares to the benchmark split and flags imbalance.",
        "Three Horizons Chart: the classic picture, initiatives plotted by time to impact and expected value.",
        "",
        f"Benchmark split: H1 {bm.get('h1',0)*100:.0f}%, H2 {bm.get('h2',0)*100:.0f}%, H3 {bm.get('h3',0)*100:.0f}%.",
    ]
    r = 8
    for n in notes:
        cell = ws.cell(row=r, column=1, value=n)
        if n == "How to read this workbook":
            cell.font = SUB
        r += 1
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 60

    # ---- Initiatives (grouped by horizon, color-coded) ----
    ws = wb.create_sheet("Initiatives")
    ws.cell(row=1, column=1, value="Growth Initiatives by Horizon").font = TITLE
    cols = ["Initiative", "Horizon", "Description", "Investment", "Expected Value",
            "Time to Impact (months)", "Risk (1-5)"]
    row = 3
    for h in (1, 2, 3):
        items = result["by_horizon"][h]
        hdr = ws.cell(row=row, column=1, value=f"{HORIZON_LABEL[h]}, {HORIZON_DESC[h]}")
        hdr.font = Font(bold=True, size=12, color=HORIZON_FONT_ON_FILL)
        hdr.fill = PatternFill("solid", fgColor=HORIZON_COLOR[h])
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=len(cols))
        row += 1
        thr = row
        for k, label in enumerate(cols):
            ws.cell(row=thr, column=1 + k, value=label)
        style_header(ws, thr, 1, len(cols))
        row += 1
        if not items:
            cc = ws.cell(row=row, column=1, value="(no initiatives in this horizon)")
            cc.font = ITAL
            row += 1
        for it in items:
            ws.cell(row=row, column=1, value=it["name"]).border = BORDER
            hc = ws.cell(row=row, column=2, value=HORIZON_SHORT[h])
            hc.border = BORDER; hc.alignment = CENTER
            hc.fill = PatternFill("solid", fgColor=HORIZON_COLOR[h])
            hc.font = Font(bold=True, color=HORIZON_FONT_ON_FILL)
            dc = ws.cell(row=row, column=3, value=it["description"])
            dc.border = BORDER; dc.alignment = LEFT
            ic = ws.cell(row=row, column=4, value=it["investment"])
            ic.number_format = "#,##0"; ic.border = BORDER; ic.alignment = CENTER
            ec = ws.cell(row=row, column=5, value=it["expected_value"])
            ec.number_format = "#,##0"; ec.border = BORDER; ec.alignment = CENTER
            tc = ws.cell(row=row, column=6, value=it["time_to_impact_months"])
            tc.border = BORDER; tc.alignment = CENTER
            rc = ws.cell(row=row, column=7, value=it["risk"])
            rc.border = BORDER; rc.alignment = CENTER
            row += 1
        row += 1  # blank spacer row between horizons

    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 10
    ws.column_dimensions["C"].width = 50
    ws.column_dimensions["D"].width = 16
    ws.column_dimensions["E"].width = 16
    ws.column_dimensions["F"].width = 20
    ws.column_dimensions["G"].width = 12

    # ---- Horizon Summary ----
    ws = wb.create_sheet("Horizon Summary")
    ws.cell(row=1, column=1, value="Investment and Expected Value by Horizon").font = TITLE
    hh = 3
    cols2 = ["Horizon", "Initiatives", "Investment", "Investment Share %",
             "Expected Value", "Value Share %"]
    for k, label in enumerate(cols2):
        ws.cell(row=hh, column=1 + k, value=label)
    style_header(ws, hh, 1, len(cols2))
    for j, h in enumerate((1, 2, 3)):
        s = result["summary"][h]
        rr = hh + 1 + j
        nc = ws.cell(row=rr, column=1, value=f"{HORIZON_SHORT[h]}, {HORIZON_LABEL[h].split(',')[1].strip()}")
        nc.fill = PatternFill("solid", fgColor=HORIZON_COLOR[h])
        nc.font = Font(bold=True, color=HORIZON_FONT_ON_FILL)
        nc.border = BORDER; nc.alignment = CENTER
        cc = ws.cell(row=rr, column=2, value=s["count"])
        cc.alignment = CENTER; cc.border = BORDER
        ic = ws.cell(row=rr, column=3, value=s["investment"])
        ic.number_format = "#,##0"; ic.alignment = CENTER; ic.border = BORDER
        pc = ws.cell(row=rr, column=4, value=s["investment_share"])
        pc.number_format = "0.0%"; pc.alignment = CENTER; pc.border = BORDER
        ec = ws.cell(row=rr, column=5, value=s["expected_value"])
        ec.number_format = "#,##0"; ec.alignment = CENTER; ec.border = BORDER
        vc = ws.cell(row=rr, column=6, value=s["value_share"])
        vc.number_format = "0.0%"; vc.alignment = CENTER; vc.border = BORDER
    tr = hh + 4
    ws.cell(row=tr, column=1, value="TOTAL").font = BOLD
    tic = ws.cell(row=tr, column=3, value=result["total_investment"])
    tic.number_format = "#,##0"; tic.font = BOLD
    tpc = ws.cell(row=tr, column=4, value=1.0 if result["total_investment"] else 0)
    tpc.number_format = "0.0%"; tpc.font = BOLD
    tec = ws.cell(row=tr, column=5, value=result["total_value"])
    tec.number_format = "#,##0"; tec.font = BOLD
    tvc = ws.cell(row=tr, column=6, value=1.0 if result["total_value"] else 0)
    tvc.number_format = "0.0%"; tvc.font = BOLD
    for c in "ABCDEF":
        ws.column_dimensions[c].width = 20
    ws.column_dimensions["A"].width = 26

    # ---- Balance Check ----
    ws = wb.create_sheet("Balance Check")
    ws.cell(row=1, column=1, value="Portfolio Balance Check").font = TITLE
    ws.cell(row=2, column=1,
            value="Compares actual investment share per horizon to the benchmark split."
            ).font = ITAL
    hh = 4
    cols3 = ["Horizon", "Actual Share %", "Benchmark Share %", "Difference (pts)"]
    for k, label in enumerate(cols3):
        ws.cell(row=hh, column=1 + k, value=label)
    style_header(ws, hh, 1, len(cols3))
    for j, h in enumerate((1, 2, 3)):
        s = result["summary"][h]
        rr = hh + 1 + j
        nc = ws.cell(row=rr, column=1, value=HORIZON_SHORT[h])
        nc.fill = PatternFill("solid", fgColor=HORIZON_COLOR[h])
        nc.font = Font(bold=True, color=HORIZON_FONT_ON_FILL)
        nc.border = BORDER; nc.alignment = CENTER
        ac = ws.cell(row=rr, column=2, value=s["investment_share"])
        ac.number_format = "0.0%"; ac.alignment = CENTER; ac.border = BORDER
        bc = ws.cell(row=rr, column=3, value=s["benchmark_share"])
        bc.number_format = "0.0%"; bc.alignment = CENTER; bc.border = BORDER
        dc = ws.cell(row=rr, column=4, value=(s["investment_share"] - s["benchmark_share"]))
        dc.number_format = "+0.0%;-0.0%"; dc.alignment = CENTER; dc.border = BORDER

    frow = hh + 6
    ws.cell(row=frow, column=1, value="Flags").font = SUB
    frow += 1
    if result["flags"]:
        for fl in result["flags"]:
            color = "C6EFCE" if fl["level"] == "OK" else "FFC7CE"
            fontc = "006100" if fl["level"] == "OK" else "9C0006"
            tc = ws.cell(row=frow, column=1, value=f"{fl['level']}: {fl['title']}")
            tc.font = Font(bold=True, color=fontc)
            tc.fill = PatternFill("solid", fgColor=color)
            ws.merge_cells(start_row=frow, start_column=1, end_row=frow, end_column=4)
            frow += 1
            dc = ws.cell(row=frow, column=1, value=fl["detail"])
            dc.alignment = LEFT
            ws.merge_cells(start_row=frow, start_column=1, end_row=frow, end_column=4)
            ws.row_dimensions[frow].height = 32
            frow += 2
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 18

    # ---- Three Horizons Chart (embedded image) ----
    if png_path and os.path.exists(png_path):
        try:
            from openpyxl.drawing.image import Image as XLImage
            ws = wb.create_sheet("Three Horizons Chart")
            ws.cell(row=1, column=1, value="Three Horizons Chart").font = TITLE
            ws.cell(row=2, column=1,
                    value="X = time, Y = value/impact. Points are initiatives colored by horizon."
                    ).font = ITAL
            img = XLImage(png_path)
            scale = 640.0 / img.width if img.width else 1.0
            img.width = int(img.width * scale)
            img.height = int(img.height * scale)
            ws.add_image(img, "A4")
        except Exception:
            pass

    wb.save(path)


# ----------------------------------------------------------------------------
# Word document
# ----------------------------------------------------------------------------
def build_docx(path, spec, result, png_path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Growth Portfolio")
    title = meta.get("title", "Three Horizons Growth Plan")

    NAVY = RGBColor(0x1F, 0x38, 0x64)
    GREY = RGBColor(0x59, 0x59, 0x59)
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

    t = doc.add_paragraph()
    tr = t.add_run(f"{company}: {title}")
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    ml = doc.add_paragraph()
    mlr = ml.add_run(
        f"Framework: Three Horizons of Growth. Prepared by: {meta.get('author','(not specified)')}. "
        f"Date: {meta.get('date','(not specified)')}."
    )
    mlr.italic = True; mlr.font.size = Pt(9); mlr.font.color.rgb = GREY

    # BLUF
    heading("Bottom line up front")
    s1, s2, s3 = result["summary"][1], result["summary"][2], result["summary"][3]
    bluf = doc.add_paragraph()
    bluf_txt = (
        f"The portfolio invests {s1['investment_share']*100:.0f}% in Horizon 1 (core), "
        f"{s2['investment_share']*100:.0f}% in Horizon 2 (emerging), and "
        f"{s3['investment_share']*100:.0f}% in Horizon 3 (future), against a benchmark split of "
        f"{result['benchmark'].get('h1',0)*100:.0f}/{result['benchmark'].get('h2',0)*100:.0f}/"
        f"{result['benchmark'].get('h3',0)*100:.0f}. "
    )
    if result["flags"]:
        lead = result["flags"][0]
        bluf_txt += f"{lead['level']}: {lead['title']}. {lead['detail']}"
    bluf.add_run(bluf_txt)

    # Methodology
    heading("Methodology")
    doc.add_paragraph(
        "Each initiative was classified into one of three horizons. Horizon 1 initiatives "
        "defend and extend the core business and pay back in the near term. Horizon 2 "
        "initiatives build emerging or adjacent businesses over the medium term. Horizon 3 "
        "initiatives create viable options for the future, are longer dated, and carry "
        "higher risk. Investment and expected value are totaled per horizon, and the "
        "investment share of each horizon is compared to a benchmark split "
        f"(H1 {result['benchmark'].get('h1',0)*100:.0f}%, H2 {result['benchmark'].get('h2',0)*100:.0f}%, "
        f"H3 {result['benchmark'].get('h3',0)*100:.0f}%)."
    )

    # Horizon summary table
    heading("Horizon summary")
    tbl = doc.add_table(rows=1, cols=6)
    tbl.style = "Light Grid Accent 1"
    hdr = tbl.rows[0].cells
    for i, h in enumerate(["Horizon", "Initiatives", "Investment", "Investment Share",
                            "Expected Value", "Value Share"]):
        hdr[i].text = h
    for h in (1, 2, 3):
        s = result["summary"][h]
        row = tbl.add_row().cells
        row[0].text = f"{HORIZON_SHORT[h]}, {HORIZON_LABEL[h].split(',')[1].strip()}"
        row[1].text = str(s["count"])
        row[2].text = f"{s['investment']:,.0f}"
        row[3].text = f"{s['investment_share']*100:.1f}%"
        row[4].text = f"{s['expected_value']:,.0f}"
        row[5].text = f"{s['value_share']*100:.1f}%"

    # Balance check
    heading("Balance check")
    for fl in result["flags"]:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(f"{fl['level']}: {fl['title']}. ")
        r.bold = True
        p.add_run(fl["detail"])

    # Initiatives by horizon
    heading("Initiatives by horizon")
    for h in (1, 2, 3):
        items = result["by_horizon"][h]
        hp = doc.add_paragraph()
        hr = hp.add_run(f"{HORIZON_LABEL[h]}, {HORIZON_DESC[h]}")
        hr.bold = True; hr.font.size = Pt(12); hr.font.color.rgb = NAVY
        if not items:
            doc.add_paragraph("(no initiatives in this horizon)", style="List Bullet")
            continue
        t2 = doc.add_table(rows=1, cols=5)
        t2.style = "Light Grid Accent 1"
        hdr2 = t2.rows[0].cells
        for i, hh in enumerate(["Initiative", "Description", "Investment", "Expected Value", "Time to Impact"]):
            hdr2[i].text = hh
        for it in items:
            row = t2.add_row().cells
            row[0].text = it["name"]
            row[1].text = it["description"]
            row[2].text = f"{it['investment']:,.0f}"
            row[3].text = f"{it['expected_value']:,.0f}"
            row[4].text = f"{it['time_to_impact_months']:.0f} months"

    # Chart
    heading("Three Horizons chart")
    if png_path and os.path.exists(png_path):
        doc.add_picture(png_path, width=Inches(6.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph(
            "(Chart unavailable in this environment. Install matplotlib and pillow to "
            "generate the Three Horizons picture.)"
        )

    # Next steps
    heading("Next steps")
    for txt in [
        "Re-check the balance after every planning cycle. A healthy pipeline needs a "
        "steady flow of Horizon 2 bets and a small, protected pool of Horizon 3 options.",
        "Fund Horizon 3 as options, not commitments. Size the bet to the learning, not to "
        "the eventual payoff, and expect most options to be killed or re-scoped.",
        "Protect Horizon 2 initiatives from being starved by Horizon 1 budget pressure; "
        "they are the future core and need a separate governance track.",
    ]:
        doc.add_paragraph(txt, style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def html_escape(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def build_html(path, spec, result, png_path):
    meta = spec.get("meta", {}) or {}
    company = html_escape(meta.get("company", "Growth Portfolio"))
    title = html_escape(meta.get("title", "Three Horizons Growth Plan"))

    img_tag = ""
    if png_path and os.path.exists(png_path):
        with open(png_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        img_tag = f'<img class="chart" src="data:image/png;base64,{b64}" alt="Three Horizons chart"/>'

    def money(v):
        return f"{v:,.0f}"

    columns_html = []
    for h in (1, 2, 3):
        items = result["by_horizon"][h]
        cards = []
        for it in items:
            cards.append(f"""
            <div class="card">
              <div class="card-name">{html_escape(it['name'])}</div>
              <div class="card-desc">{html_escape(it['description'])}</div>
              <div class="card-row"><span>Investment</span><span>{money(it['investment'])}</span></div>
              <div class="card-row"><span>Expected value</span><span>{money(it['expected_value'])}</span></div>
              <div class="card-row"><span>Time to impact</span><span>{it['time_to_impact_months']:.0f} months</span></div>
              <div class="card-row"><span>Risk</span><span>{it['risk']}/5</span></div>
            </div>""")
        if not cards:
            cards.append('<div class="card empty">No initiatives in this horizon.</div>')
        s = result["summary"][h]
        columns_html.append(f"""
        <div class="col col-{h}">
          <div class="col-head">
            <div class="col-title">{HORIZON_SHORT[h]}, {HORIZON_LABEL[h].split(',')[1].strip()}</div>
            <div class="col-sub">{HORIZON_DESC[h]}</div>
            <div class="col-stats">
              <div>Investment share: <b>{s['investment_share']*100:.1f}%</b></div>
              <div>Value share: <b>{s['value_share']*100:.1f}%</b></div>
            </div>
          </div>
          <div class="cards">{''.join(cards)}</div>
        </div>""")

    bm = result["benchmark"]
    flags_html = []
    for fl in result["flags"]:
        cls = "flag-ok" if fl["level"] == "OK" else "flag-warn"
        flags_html.append(
            f'<div class="flag {cls}"><div class="flag-title">{fl["level"]}, {html_escape(fl["title"])}</div>'
            f'<div class="flag-detail">{html_escape(fl["detail"])}</div></div>'
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{company}, {title}</title>
<style>
  :root {{
    --navy: #1F3864;
    --green: #2E7D32;
    --amber: #7A4F01;
    --grey: #595959;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, Segoe UI, Helvetica, Arial, sans-serif;
    margin: 0; padding: 24px; background: #F5F6F8; color: #222;
  }}
  h1 {{ color: var(--navy); margin: 0 0 4px 0; font-size: 24px; }}
  .subtitle {{ color: var(--grey); font-size: 13px; margin-bottom: 20px; }}
  .summary {{
    display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 22px;
  }}
  .summary .stat {{
    background: white; border-radius: 8px; padding: 14px 18px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.08); min-width: 160px;
  }}
  .summary .stat .label {{ font-size: 11px; color: var(--grey); text-transform: uppercase; letter-spacing: 0.04em; }}
  .summary .stat .value {{ font-size: 20px; font-weight: 700; color: var(--navy); }}
  .share-bars {{ background: white; border-radius: 8px; padding: 16px 18px; margin-bottom: 22px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
  .share-bars h2 {{ margin: 0 0 10px 0; font-size: 15px; color: var(--navy); }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 8px; font-size: 13px; }}
  .bar-row .bar-label {{ width: 150px; }}
  .bar-track {{ flex: 1; background: #E9EBEF; border-radius: 6px; overflow: hidden; height: 18px; position: relative; }}
  .bar-fill {{ height: 100%; }}
  .bar-bench {{ position: absolute; top: 0; bottom: 0; width: 2px; background: #333; }}
  .bar-pct {{ width: 60px; text-align: right; font-weight: 600; }}
  .flags {{ margin-bottom: 22px; display: flex; flex-direction: column; gap: 8px; }}
  .flag {{ border-radius: 8px; padding: 10px 14px; font-size: 13px; }}
  .flag-warn {{ background: #FDECEC; border-left: 4px solid #C0392B; }}
  .flag-ok {{ background: #EAF6EC; border-left: 4px solid var(--green); }}
  .flag-title {{ font-weight: 700; margin-bottom: 2px; }}
  .columns {{ display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap; }}
  .col {{ flex: 1; min-width: 260px; background: white; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); overflow: hidden; }}
  .col-head {{ color: white; padding: 14px 16px; }}
  .col-1 .col-head {{ background: var(--navy); }}
  .col-2 .col-head {{ background: var(--green); }}
  .col-3 .col-head {{ background: var(--amber); }}
  .col-title {{ font-weight: 700; font-size: 15px; }}
  .col-sub {{ font-size: 12px; opacity: 0.9; margin-top: 2px; }}
  .col-stats {{ font-size: 12px; margin-top: 8px; opacity: 0.95; }}
  .cards {{ padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
  .card {{ border: 1px solid #E4E6EA; border-radius: 8px; padding: 10px 12px; }}
  .card.empty {{ color: var(--grey); font-style: italic; border-style: dashed; }}
  .card-name {{ font-weight: 700; font-size: 13px; margin-bottom: 4px; color: #222; }}
  .card-desc {{ font-size: 12px; color: var(--grey); margin-bottom: 8px; }}
  .card-row {{ display: flex; justify-content: space-between; font-size: 12px; padding: 2px 0; }}
  .card-row span:first-child {{ color: var(--grey); }}
  .chart-wrap {{ margin-top: 24px; background: white; border-radius: 10px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); text-align: center; }}
  .chart {{ max-width: 100%; height: auto; }}
</style>
</head>
<body>
  <h1>{company}, {title}</h1>
  <div class="subtitle">Three Horizons of Growth. Prepared by {html_escape(meta.get('author','(not specified)'))}, {html_escape(meta.get('date','(not specified)'))}.</div>

  <div class="summary">
    <div class="stat"><div class="label">Total investment</div><div class="value">{money(result['total_investment'])}</div></div>
    <div class="stat"><div class="label">Total expected value</div><div class="value">{money(result['total_value'])}</div></div>
    <div class="stat"><div class="label">Initiatives</div><div class="value">{len(result['initiatives'])}</div></div>
  </div>

  <div class="share-bars">
    <h2>Investment share by horizon (benchmark marked)</h2>
    {''.join(
        f'<div class="bar-row"><div class="bar-label">{HORIZON_SHORT[h]}, {HORIZON_LABEL[h].split(",")[1].strip()}</div>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{result["summary"][h]["investment_share"]*100:.1f}%; background:#{HORIZON_COLOR[h]};"></div>'
        f'<div class="bar-bench" style="left:{bm.get(f"h{h}",0)*100:.1f}%;"></div></div>'
        f'<div class="bar-pct">{result["summary"][h]["investment_share"]*100:.1f}%</div></div>'
        for h in (1, 2, 3)
    )}
  </div>

  <div class="flags">
    {''.join(flags_html)}
  </div>

  <div class="columns">
    {''.join(columns_html)}
  </div>

  <div class="chart-wrap">
    <h2 style="color:#1F3864; font-size:15px; margin-top:0;">Three Horizons chart</h2>
    {img_tag if img_tag else '<div style="color:#595959; font-style:italic;">Chart unavailable in this environment.</div>'}
  </div>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build Three Horizons growth-plan outputs.")
    ap.add_argument("spec", help="Path to the JSON spec.")
    ap.add_argument("--outdir", default=".", help="Output directory.")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    if not spec.get("initiatives"):
        print("Spec has no initiatives. Add at least one initiative per horizon and re-run.",
              file=sys.stderr)
        sys.exit(1)

    result = compute(spec)

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Growth Portfolio")
    slug = "".join(c if c.isalnum() else "_" for c in company).strip("_") or "growth_portfolio"
    os.makedirs(args.outdir, exist_ok=True)

    png_path = os.path.join(args.outdir, f"{slug}_three_horizons.png")
    rendered_png = render_chart(result, png_path)

    xlsx_path = os.path.join(args.outdir, f"{slug}_three_horizons.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_three_horizons.docx")
    html_path = os.path.join(args.outdir, f"{slug}_three_horizons.html")

    build_xlsx(xlsx_path, spec, result, rendered_png)
    build_docx(docx_path, spec, result, rendered_png)
    build_html(html_path, spec, result, rendered_png)

    print("Wrote:")
    print("  " + xlsx_path)
    print("  " + docx_path)
    print("  " + html_path)
    if rendered_png:
        print("  " + rendered_png)
    else:
        print("  (chart PNG skipped, matplotlib/pillow not available)")
    print()
    print(f"Total investment: {result['total_investment']:,.0f}   "
          f"Total expected value: {result['total_value']:,.0f}")
    print(f"{'Horizon':<28}{'Count':>7}{'Investment':>16}{'Inv Share':>12}{'Value':>16}{'Val Share':>12}")
    for h in (1, 2, 3):
        s = result["summary"][h]
        print(f"{HORIZON_LABEL[h]:<28}{s['count']:>7}{s['investment']:>16,.0f}"
              f"{s['investment_share']*100:>11.1f}%{s['expected_value']:>16,.0f}"
              f"{s['value_share']*100:>11.1f}%")
    print()
    print("Flags:")
    for fl in result["flags"]:
        print(f"  [{fl['level']}] {fl['title']}: {fl['detail']}")


if __name__ == "__main__":
    main()
