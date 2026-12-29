#!/usr/bin/env python3
"""
build_market_entry.py — Market-Entry Assessment generator.

Chains PESTEL + Porter's Five Forces + SWOT into one weighted Market
Attractiveness Score and a GO / CONDITIONAL-GO / NO-GO verdict per market,
then writes:
  1. <entrant>_market_entry_analysis.xlsx — scorecard + comparison chart and
     PESTEL, Five Forces, and SWOT detail per market.
  2. <entrant>_market_entry_memo.docx     — a decision memo, verdict up front.

Usage:
    python3 build_market_entry.py spec.json --outdir ./out

See references/frameworks.md for the scoring model and JSON schema.
"""

import argparse
import json
import os

PESTEL_DIMS = ["Political", "Economic", "Social", "Technological",
               "Environmental", "Legal"]
FORCES = ["Competitive rivalry", "Threat of new entrants",
          "Threat of substitutes", "Buyer power", "Supplier power"]

DEFAULT_WEIGHTS = {"pestel": 0.30, "five_forces": 0.40, "swot": 0.30}
DEFAULT_GO = 65
DEFAULT_CONDITIONAL = 45

VERDICT_COLORS = {
    "GO": "C6EFCE",
    "CONDITIONAL-GO": "FFEB9C",
    "NO-GO": "FFC7CE",
}
VERDICT_FONT = {
    "GO": "006100",
    "CONDITIONAL-GO": "9C6500",
    "NO-GO": "9C0006",
}


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def _mean(vals, fallback=3.0):
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else fallback


def compute_market(m, weights, go, conditional):
    # PESTEL
    favs = []
    for d in PESTEL_DIMS:
        block = m["pestel"].get(d)
        if not block or "favorability" not in block:
            raise ValueError(f"Market '{m['name']}': PESTEL dimension '{d}' "
                             "is missing a favorability score.")
        favs.append(block["favorability"])
    pestel_score = (_mean(favs) - 1) / 4 * 100

    # Five Forces
    intensities = []
    for f in FORCES:
        block = m["five_forces"].get(f)
        if not block or "intensity" not in block:
            raise ValueError(f"Market '{m['name']}': Five Forces '{f}' "
                             "is missing an intensity score.")
        intensities.append(block["intensity"])
    ff_score = (5 - _mean(intensities)) / 4 * 100

    # SWOT
    sw = m.get("swot", {})

    def q_mean(key):
        items = sw.get(key, []) or []
        return _mean([it.get("impact", 3) for it in items], fallback=3.0)

    s, o = q_mean("strengths"), q_mean("opportunities")
    w, t = q_mean("weaknesses"), q_mean("threats")
    fit_raw = (s + o) - (w + t)
    swot_score = (fit_raw + 8) / 16 * 100

    composite = (weights["pestel"] * pestel_score
                 + weights["five_forces"] * ff_score
                 + weights["swot"] * swot_score)

    if composite >= go:
        verdict = "GO"
    elif composite >= conditional:
        verdict = "CONDITIONAL-GO"
    else:
        verdict = "NO-GO"

    return {
        "name": m["name"],
        "pestel_score": pestel_score,
        "ff_score": ff_score,
        "swot_score": swot_score,
        "composite": composite,
        "verdict": verdict,
        "swot_means": {"s": s, "o": o, "w": w, "t": t},
        "raw": m,
    }


def compute(spec):
    settings = spec.get("settings", {}) or {}
    weights = dict(DEFAULT_WEIGHTS)
    weights.update(settings.get("weights", {}) or {})
    tot = sum(weights.values()) or 1.0
    weights = {k: v / tot for k, v in weights.items()}
    go = settings.get("verdict_go", DEFAULT_GO)
    conditional = settings.get("verdict_conditional", DEFAULT_CONDITIONAL)

    results = [compute_market(m, weights, go, conditional)
               for m in spec["markets"]]
    results.sort(key=lambda r: r["composite"], reverse=True)
    return results, weights, go, conditional


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, results, weights, go, conditional):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.chart import BarChart, Reference

    meta = spec.get("meta", {}) or {}
    entrant = meta.get("entrant", "Entrant")

    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF", size=11)
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BAND_FILL = PatternFill("solid", fgColor="D9E1F2")
    BOLD = Font(bold=True)
    ITAL = Font(italic=True, color="595959")
    thin = Side(style="thin", color="BFBFBF")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
    LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)

    wb = Workbook()

    def header_row(ws, row, c1, c2):
        for col in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = HEAD
            cell.fill = HEAD_FILL
            cell.alignment = CENTER
            cell.border = BORDER

    # ---- Read Me ----
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = f"{entrant}: Market-Entry Assessment"
    ws["A1"].font = TITLE
    rows = [
        ("Decision:", meta.get("decision", "")),
        ("Analyst:", meta.get("analyst", "")),
        ("Date:", meta.get("date", "")),
        ("Markets assessed:", ", ".join(r["name"] for r in results)),
    ]
    r = 3
    for label, val in rows:
        ws.cell(row=r, column=1, value=label).font = BOLD
        ws.cell(row=r, column=2, value=val)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Method").font = SUB
    r += 1
    method = [
        "Three frameworks are chained into one score. PESTEL scans the macro "
        "environment; Porter's Five Forces reads industry structure; SWOT weighs "
        "the entrant's fit against the opportunities and threats the first two expose.",
        f"Composite = PESTEL x {weights['pestel']:.0%} + Five Forces x "
        f"{weights['five_forces']:.0%} + SWOT x {weights['swot']:.0%} (each 0-100).",
        f"Verdict: GO >= {go}, CONDITIONAL-GO {conditional}-{go - 1}, NO-GO < {conditional}.",
        "Five Forces intensity is inverted into attractiveness: intense forces lower "
        "the score. SWOT fit is balanced at 50; strong entrant position lifts it.",
    ]
    for line in method:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30
        r += 1
    ws.column_dimensions["A"].width = 22
    for c in "BCDEF":
        ws.column_dimensions[c].width = 16

    # ---- Scorecard ----
    ws = wb.create_sheet("Scorecard")
    ws.cell(row=1, column=1, value="Market Attractiveness Scorecard").font = TITLE
    hh = 3
    cols = ["Market", "PESTEL", "Five Forces", "SWOT Fit", "Composite", "Verdict"]
    for k, label in enumerate(cols):
        ws.cell(row=hh, column=1 + k, value=label)
    header_row(ws, hh, 1, len(cols))
    for j, res in enumerate(results):
        rr = hh + 1 + j
        ws.cell(row=rr, column=1, value=res["name"]).border = BORDER
        for k, key in enumerate(["pestel_score", "ff_score", "swot_score", "composite"]):
            c = ws.cell(row=rr, column=2 + k, value=round(res[key], 1))
            c.alignment = CENTER; c.border = BORDER
            c.number_format = "0.0"
            if key == "composite":
                c.font = BOLD; c.fill = BAND_FILL
        vc = ws.cell(row=rr, column=6, value=res["verdict"])
        vc.alignment = CENTER; vc.border = BORDER
        vc.fill = PatternFill("solid", fgColor=VERDICT_COLORS[res["verdict"]])
        vc.font = Font(bold=True, color=VERDICT_FONT[res["verdict"]])
    ws.column_dimensions["A"].width = 26
    for c in "BCDEF":
        ws.column_dimensions[c].width = 15

    # bar chart of composites
    chart = BarChart()
    chart.type = "col"
    chart.title = "Composite Attractiveness by Market"
    chart.y_axis.title = "Composite (0-100)"
    chart.x_axis.title = "Market"
    chart.y_axis.scaling.min = 0
    chart.y_axis.scaling.max = 100
    chart.height = 9; chart.width = 16
    data = Reference(ws, min_col=5, min_row=hh, max_row=hh + len(results))
    cats = Reference(ws, min_col=1, min_row=hh + 1, max_row=hh + len(results))
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.legend = None
    ws.add_chart(chart, f"H{hh}")

    note = hh + len(results) + 2
    ws.cell(row=note, column=1,
            value=(f"Weights: PESTEL {weights['pestel']:.0%}, Five Forces "
                   f"{weights['five_forces']:.0%}, SWOT {weights['swot']:.0%}. "
                   f"Bands: GO >= {go}, CONDITIONAL {conditional}-{go-1}, NO-GO < {conditional}.")
            ).font = ITAL

    # ---- PESTEL detail ----
    ws = wb.create_sheet("PESTEL")
    ws.cell(row=1, column=1, value="PESTEL: Macro-Environment Scan").font = TITLE
    r = 3
    for res in results:
        m = res["raw"]
        ws.cell(row=r, column=1, value=res["name"]).font = SUB
        ws.cell(row=r, column=1).fill = BAND_FILL
        r += 1
        ws.cell(row=r, column=1, value="Dimension")
        ws.cell(row=r, column=2, value="Favorability (1-5)")
        ws.cell(row=r, column=3, value="Factors (tag · impact)")
        header_row(ws, r, 1, 3)
        r += 1
        for d in PESTEL_DIMS:
            block = m["pestel"][d]
            ws.cell(row=r, column=1, value=d).border = BORDER
            fc = ws.cell(row=r, column=2, value=block["favorability"])
            fc.alignment = CENTER; fc.border = BORDER
            factors = block.get("factors", []) or []
            txt = "\n".join(
                f"• [{f.get('tag','-')}, impact {f.get('impact','-')}] {f.get('text','')}"
                for f in factors) or "(none provided)"
            tc = ws.cell(row=r, column=3, value=txt)
            tc.alignment = LEFT; tc.border = BORDER
            ws.row_dimensions[r].height = max(15, 15 * max(1, len(factors)))
            r += 1
        pc = ws.cell(row=r, column=1, value="PESTEL score (0-100)")
        pc.font = BOLD
        sc = ws.cell(row=r, column=2, value=round(res["pestel_score"], 1))
        sc.font = BOLD; sc.alignment = CENTER; sc.fill = BAND_FILL
        r += 3
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 80

    # ---- Five Forces detail ----
    ws = wb.create_sheet("Five Forces")
    ws.cell(row=1, column=1, value="Porter's Five Forces: Industry Structure").font = TITLE
    r = 3
    for res in results:
        m = res["raw"]
        ws.cell(row=r, column=1, value=res["name"]).font = SUB
        ws.cell(row=r, column=1).fill = BAND_FILL
        r += 1
        for k, label in enumerate(["Force", "Intensity (1-5)", "Attractiveness (6-intensity)", "Drivers"]):
            ws.cell(row=r, column=1 + k, value=label)
        header_row(ws, r, 1, 4)
        r += 1
        for f in FORCES:
            block = m["five_forces"][f]
            ws.cell(row=r, column=1, value=f).border = BORDER
            ic = ws.cell(row=r, column=2, value=block["intensity"])
            ic.alignment = CENTER; ic.border = BORDER
            ac = ws.cell(row=r, column=3, value=6 - block["intensity"])
            ac.alignment = CENTER; ac.border = BORDER
            drivers = block.get("drivers", []) or []
            dc = ws.cell(row=r, column=4,
                         value="\n".join(f"• {d}" for d in drivers) or "(none provided)")
            dc.alignment = LEFT; dc.border = BORDER
            ws.row_dimensions[r].height = max(15, 15 * max(1, len(drivers)))
            r += 1
        fc = ws.cell(row=r, column=1, value="Five Forces score (0-100)")
        fc.font = BOLD
        sc = ws.cell(row=r, column=3, value=round(res["ff_score"], 1))
        sc.font = BOLD; sc.alignment = CENTER; sc.fill = BAND_FILL
        r += 3
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 15
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 70

    # ---- SWOT detail ----
    ws = wb.create_sheet("SWOT")
    ws.cell(row=1, column=1, value="SWOT: Entrant Fit and Strategic Options").font = TITLE
    r = 3
    green = PatternFill("solid", fgColor="E2EFDA")
    red = PatternFill("solid", fgColor="FCE4E4")
    for res in results:
        sw = res["raw"].get("swot", {})
        ws.cell(row=r, column=1, value=res["name"]).font = SUB
        ws.cell(row=r, column=1).fill = BAND_FILL
        r += 1

        def quad(title, key, fill, col):
            items = sw.get(key, []) or []
            hc = ws.cell(row=r, column=col, value=title)
            hc.font = BOLD; hc.fill = fill; hc.border = BORDER
            for i, it in enumerate(items):
                cc = ws.cell(row=r + 1 + i, column=col,
                             value=f"[{it.get('impact',3)}] {it.get('text','')}")
                cc.alignment = LEFT; cc.border = BORDER; cc.fill = fill
            return len(items)

        n1 = quad("Strengths", "strengths", green, 1)
        n2 = quad("Weaknesses", "weaknesses", red, 2)
        n3 = quad("Opportunities", "opportunities", green, 3)
        n4 = quad("Threats", "threats", red, 4)
        r += 1 + max(n1, n2, n3, n4, 1) + 1

        opts = sw.get("options", {}) or {}
        if opts:
            ws.cell(row=r, column=1, value="Strategic options").font = BOLD
            r += 1
            labels = {
                "SO": "SO (strength -> opportunity)",
                "WO": "WO (fix weakness -> opportunity)",
                "ST": "ST (strength -> counter threat)",
                "WT": "WT (defensive)",
            }
            for key, lab in labels.items():
                vals = opts.get(key, []) or []
                lc = ws.cell(row=r, column=1, value=lab)
                lc.font = BOLD; lc.border = BORDER
                tc = ws.cell(row=r, column=2, value="\n".join(f"• {v}" for v in vals) or "-")
                tc.alignment = LEFT; tc.border = BORDER
                ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
                ws.row_dimensions[r].height = max(15, 15 * max(1, len(vals)))
                r += 1
        sc = ws.cell(row=r, column=1, value="SWOT fit score (0-100)")
        sc.font = BOLD
        vc = ws.cell(row=r, column=2, value=round(res["swot_score"], 1))
        vc.font = BOLD; vc.alignment = CENTER; vc.fill = BAND_FILL
        r += 3
    for c, w_ in zip("ABCD", [34, 34, 34, 34]):
        ws.column_dimensions[c].width = w_

    wb.save(path)


# ----------------------------------------------------------------------------
# Word memo
# ----------------------------------------------------------------------------
def build_docx(path, spec, results, weights, go, conditional):
    from docx import Document
    from docx.shared import Pt, RGBColor

    meta = spec.get("meta", {}) or {}
    entrant = meta.get("entrant", "Entrant")
    multi = len(results) > 1

    NAVY = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def heading(text, size=14):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.bold = True; run.font.size = Pt(size); run.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(f"{entrant}: Market-Entry Assessment")
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(
        f"{meta.get('decision','')}   |   Frameworks: PESTEL + Porter's Five "
        f"Forces + SWOT   |   {meta.get('date','')}")
    sr.italic = True; sr.font.size = Pt(9); sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    top = results[0]

    # BLUF
    heading("Verdict")
    bluf = doc.add_paragraph()
    if multi:
        ranking = "; ".join(f"{r['name']} {r['composite']:.0f} ({r['verdict']})"
                            for r in results)
        bluf.add_run(
            f"Recommended market: {top['name']}, the highest composite attractiveness "
            f"at {top['composite']:.0f}/100 ({top['verdict']}). Full ranking: {ranking}.")
    else:
        bluf.add_run(
            f"{top['verdict']} on {top['name']}. Composite market attractiveness is "
            f"{top['composite']:.0f}/100 (PESTEL {top['pestel_score']:.0f}, Five Forces "
            f"{top['ff_score']:.0f}, SWOT fit {top['swot_score']:.0f}).")

    # Recommendation rationale
    heading("Recommendation and rationale", 12)
    rc = doc.add_paragraph()
    strongest = max([("macro environment (PESTEL)", top["pestel_score"]),
                     ("industry structure (Five Forces)", top["ff_score"]),
                     ("entrant fit (SWOT)", top["swot_score"])], key=lambda x: x[1])
    weakest = min([("macro environment (PESTEL)", top["pestel_score"]),
                   ("industry structure (Five Forces)", top["ff_score"]),
                   ("entrant fit (SWOT)", top["swot_score"])], key=lambda x: x[1])
    rc.add_run(
        f"For {top['name']}, the strongest pillar is the {strongest[0]} at "
        f"{strongest[1]:.0f}/100; the binding constraint is the {weakest[0]} at "
        f"{weakest[1]:.0f}/100. ")
    if top["verdict"] == "CONDITIONAL-GO":
        rc.add_run("Because this is a conditional call, entry should hinge on the "
                   "WO and WT options below being executable; if they are not, treat "
                   "it as a no-go.")
    elif top["verdict"] == "GO":
        rc.add_run("The combination supports proceeding to detailed entry planning.")
    else:
        rc.add_run("The combination does not justify entry now; revisit if the "
                   "constraint above shifts materially.")

    # Per-market detail
    for res in results:
        m = res["raw"]
        heading(f"{res['name']}: attractiveness {res['composite']:.0f}/100 ({res['verdict']})"
                if multi else "Findings")

        # PESTEL
        heading("PESTEL (macro environment)", 12)
        p = doc.add_paragraph()
        p.add_run(f"PESTEL score {res['pestel_score']:.0f}/100. ")
        for d in PESTEL_DIMS:
            block = m["pestel"][d]
            factors = block.get("factors", []) or []
            if factors:
                lead = "; ".join(f"{f.get('text','')} ({f.get('tag','-')})"
                                 for f in factors)
                doc.add_paragraph(f"{d} (favorability {block['favorability']}/5): {lead}",
                                  style="List Bullet")

        # Five Forces
        heading("Porter's Five Forces (industry structure)", 12)
        doc.add_paragraph(
            f"Industry-attractiveness score {res['ff_score']:.0f}/100 (higher means "
            "the forces are more benign to a newcomer).")
        for f in FORCES:
            block = m["five_forces"][f]
            drivers = "; ".join(block.get("drivers", []) or [])
            doc.add_paragraph(
                f"{f}: intensity {block['intensity']}/5"
                + (f" ({drivers})" if drivers else ""),
                style="List Bullet")

        # SWOT
        heading("SWOT (entrant fit) and strategic options", 12)
        sw = m.get("swot", {})
        doc.add_paragraph(f"SWOT fit score {res['swot_score']:.0f}/100.")
        for label, key in [("Strengths", "strengths"), ("Weaknesses", "weaknesses"),
                           ("Opportunities", "opportunities"), ("Threats", "threats")]:
            items = sw.get(key, []) or []
            if items:
                txt = "; ".join(f"{it.get('text','')} [{it.get('impact',3)}]"
                                for it in items)
                doc.add_paragraph(f"{label}: {txt}", style="List Bullet")
        opts = sw.get("options", {}) or {}
        if opts:
            for key, lab in [("SO", "SO"), ("WO", "WO"), ("ST", "ST"), ("WT", "WT")]:
                for v in opts.get(key, []) or []:
                    doc.add_paragraph(f"{lab}: {v}", style="List Bullet 2")

    # Entry conditions / risks
    heading("Entry conditions, risks, and next steps")
    conds = [
        "Validate the lowest-scoring pillar above with primary research before "
        "committing capital; it is the factor most likely to move the verdict.",
        "Treat any dimension scored on assumption rather than evidence as a research "
        "task in the next phase.",
        "For a conditional verdict, make the WO/WT options concrete (owners, cost, "
        "timeline) and re-run the score; entry is justified only if they hold.",
        "Re-assess when macro conditions or the competitive structure shift, since "
        "both feed the composite directly.",
    ]
    for c in conds:
        doc.add_paragraph(c, style="List Bullet")

    # normalize any unicode em dash that slipped into headings
    for p in doc.paragraphs:
        for run in p.runs:
            if "—" in run.text:
                run.text = run.text.replace("—", "-")

    doc.save(path)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build market-entry assessment outputs.")
    ap.add_argument("spec", help="Path to the JSON spec.")
    ap.add_argument("--outdir", default=".", help="Output directory.")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    results, weights, go, conditional = compute(spec)

    meta = spec.get("meta", {}) or {}
    entrant = meta.get("entrant", "Entrant")
    slug = "".join(c if c.isalnum() else "_" for c in entrant).strip("_") or "entrant"
    os.makedirs(args.outdir, exist_ok=True)
    xlsx_path = os.path.join(args.outdir, f"{slug}_market_entry_analysis.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_market_entry_memo.docx")

    build_xlsx(xlsx_path, spec, results, weights, go, conditional)
    build_docx(docx_path, spec, results, weights, go, conditional)

    print("Wrote:")
    print("  " + xlsx_path)
    print("  " + docx_path)
    print()
    print(f"{'Market':<22}{'PESTEL':>8}{'5Forces':>9}{'SWOT':>7}{'Composite':>11}  Verdict")
    for r in results:
        print(f"{r['name'][:21]:<22}{r['pestel_score']:>8.1f}{r['ff_score']:>9.1f}"
              f"{r['swot_score']:>7.1f}{r['composite']:>11.1f}  {r['verdict']}")


if __name__ == "__main__":
    main()
