#!/usr/bin/env python3
"""
build_process_improvement.py — RCA / DMAIC / DMADV walkthrough generator.

Reads a JSON spec (method + ordered phases + tool blocks) and produces:
  1. <slug>_walkthrough.docx — phase-by-phase document with embedded tools.
  2. <slug>_toolkit.xlsx      — charter, SIPOC, fishbone, FMEA(RPN), Pareto
                                chart, control/measurement plans, phase summary.
  3. <slug>_fishbone.png      — Ishikawa cause diagram (embedded in docx/html).
  4. <slug>_walkthrough.html  — interactive phase sections with tools inline.

Usage:
    python3 build_process_improvement.py spec.json --outdir ./out

See references/frameworks.md for the phase maps, scoring, and JSON schema.
"""

import argparse
import base64
import html
import json
import os

RPN_HIGH = 200
RPN_MED = 100
BAND_FILL = {"High": "FFC7CE", "Medium": "FFEB9C", "Low": "C6EFCE", None: "FFFFFF"}
BAND_FONT = {"High": "9C0006", "Medium": "9C6500", "Low": "006100", None: "000000"}
BAND_HEX = {"High": "#c62828", "Medium": "#b8860b", "Low": "#2e7d32", None: "#9aa4b2"}
METHOD_NAME = {"rca": "Root Cause Analysis", "dmaic": "DMAIC", "dmadv": "DMADV"}


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def rpn_band(rpn, high, med):
    if rpn is None:
        return None
    if rpn >= high:
        return "High"
    if rpn >= med:
        return "Medium"
    return "Low"


def compute(spec):
    s = spec.get("settings", {}) or {}
    high = s.get("rpn_high", RPN_HIGH)
    med = s.get("rpn_medium", RPN_MED)
    for ph in spec.get("phases", []) or []:
        for f in ph.get("fmea", []) or []:
            sev, occ, det = f.get("severity"), f.get("occurrence"), f.get("detection")
            if None not in (sev, occ, det):
                f["_rpn"] = sev * occ * det
                f["_band"] = rpn_band(f["_rpn"], high, med)
            else:
                f["_rpn"] = None
                f["_band"] = None
        if ph.get("pareto"):
            items = sorted(ph["pareto"], key=lambda x: x.get("count", 0), reverse=True)
            total = sum(x.get("count", 0) for x in items) or 1
            cum = 0
            for x in items:
                cum += x.get("count", 0)
                x["_cum_pct"] = cum / total
                x["_vital"] = x["_cum_pct"] <= 0.8001
            ph["pareto"] = items
    return high, med


def first_block(spec, key):
    for ph in spec.get("phases", []) or []:
        if ph.get(key):
            return ph[key], ph
    return None, None


# ----------------------------------------------------------------------------
# Fishbone (graphviz)
# ----------------------------------------------------------------------------
def render_fishbone(fishbone, effect, out_base):
    if not fishbone:
        return None
    try:
        from graphviz import Digraph
    except Exception:
        return None
    g = Digraph("fishbone", format="png")
    g.attr(rankdir="LR", nodesep="0.15", ranksep="0.6", dpi="150")
    g.attr("node", fontname="Helvetica", fontsize="10")
    g.node("EFFECT", effect, shape="box", style="filled", fillcolor="#1F3864",
           fontcolor="#ffffff", fontsize="12", margin="0.15,0.1")
    palette = ["#2E5496", "#2E7D32", "#7A4F01", "#5B2C83", "#0F6E7A", "#8A2A2A"]
    for i, (cat, causes) in enumerate(fishbone.items()):
        cid = f"cat{i}"
        color = palette[i % len(palette)]
        g.node(cid, cat, shape="box", style="rounded,filled", fillcolor=color,
               fontcolor="#ffffff", margin="0.12,0.06")
        g.edge(cid, "EFFECT", color="#5b6472", penwidth="1.6")
        for j, cause in enumerate(causes or []):
            nid = f"c{i}_{j}"
            g.node(nid, cause, shape="plaintext", fontcolor="#1a1a1a")
            g.edge(nid, cid, color="#9aa4b2", arrowsize="0.6")
    try:
        return g.render(filename=out_base, cleanup=True)
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, high, med, fishbone_png):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    meta = spec.get("meta", {}) or {}
    method = meta.get("method", "dmaic")
    NAVY = RGBColor(0x1F, 0x38, 0x64)
    GREY = RGBColor(0x59, 0x59, 0x59)
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def heading(text, size=14):
        p = doc.add_paragraph()
        run = p.add_run(text); run.bold = True
        run.font.size = Pt(size); run.font.color.rgb = NAVY
        return p

    def table(headers, rows):
        t = doc.add_table(rows=1, cols=len(headers)); t.style = "Light Grid Accent 1"
        for i, h in enumerate(headers):
            t.rows[0].cells[i].text = str(h)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = "" if v is None else str(v)
        return t

    title = doc.add_paragraph()
    tr = title.add_run(meta.get("project", "Process Improvement"))
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(f"{METHOD_NAME.get(method, method.upper())} walkthrough   |   "
                     f"{meta.get('owner','')}   |   {meta.get('date','')}")
    sr.italic = True; sr.font.size = Pt(9); sr.font.color.rgb = GREY

    heading("Problem")
    doc.add_paragraph(meta.get("problem", ""))
    if meta.get("goal"):
        gp = doc.add_paragraph(); gp.add_run("Goal: ").bold = True
        gp.add_run(meta["goal"])

    charter = spec.get("charter")
    if charter:
        heading("Project charter", 13)
        if charter.get("business_case"):
            p = doc.add_paragraph(); p.add_run("Business case: ").bold = True
            p.add_run(charter["business_case"])
        if charter.get("scope_in") or charter.get("scope_out"):
            p = doc.add_paragraph(); p.add_run("Scope: ").bold = True
            p.add_run("in - " + ", ".join(charter.get("scope_in", []) or []) +
                      "; out - " + ", ".join(charter.get("scope_out", []) or []))
        if charter.get("ctqs"):
            p = doc.add_paragraph(); p.add_run("Critical to quality: ").bold = True
            p.add_run(", ".join(charter["ctqs"]))
        if charter.get("team"):
            table(["Name", "Role"], [[m.get("name", ""), m.get("role", "")]
                                     for m in charter["team"]])

    for idx, ph in enumerate(spec.get("phases", []) or [], 1):
        heading(f"Phase {idx}: {ph.get('name','')}", 14)
        if ph.get("objective"):
            op = doc.add_paragraph(); r = op.add_run(ph["objective"]); r.italic = True
        if ph.get("activities"):
            doc.add_paragraph("Activities", style=None).runs[0].bold = True
            for a in ph["activities"]:
                doc.add_paragraph(a, style="List Bullet")

        if ph.get("sipoc"):
            sp = ph["sipoc"]
            doc.add_paragraph().add_run("SIPOC").bold = True
            maxlen = max((len(sp.get(k, []) or []) for k in
                          ["suppliers", "inputs", "process", "outputs", "customers"]), default=0)
            rows = []
            for i in range(maxlen):
                rows.append([
                    (sp.get("suppliers", []) or [None] * maxlen)[i] if i < len(sp.get("suppliers", []) or []) else "",
                    (sp.get("inputs", []) or [])[i] if i < len(sp.get("inputs", []) or []) else "",
                    (sp.get("process", []) or [])[i] if i < len(sp.get("process", []) or []) else "",
                    (sp.get("outputs", []) or [])[i] if i < len(sp.get("outputs", []) or []) else "",
                    (sp.get("customers", []) or [])[i] if i < len(sp.get("customers", []) or []) else "",
                ])
            table(["Suppliers", "Inputs", "Process", "Outputs", "Customers"], rows)

        if ph.get("five_whys"):
            doc.add_paragraph().add_run("5 Whys").bold = True
            for i, w in enumerate(ph["five_whys"], 1):
                doc.add_paragraph(f"{i}. {w}", style="List Number" if False else None)

        if ph.get("fishbone") and fishbone_png and os.path.exists(fishbone_png):
            doc.add_paragraph().add_run("Fishbone (Ishikawa) diagram").bold = True
            doc.add_picture(fishbone_png, width=Inches(6.3))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

        if ph.get("pareto"):
            doc.add_paragraph().add_run("Pareto (ranked causes)").bold = True
            rows = [[x.get("cause", ""), x.get("count", ""),
                     f"{x.get('_cum_pct',0)*100:.0f}%",
                     "vital few" if x.get("_vital") else ""] for x in ph["pareto"]]
            table(["Cause", "Count", "Cumulative %", "Priority"], rows)

        if ph.get("fmea"):
            doc.add_paragraph().add_run("FMEA (risk-ranked failure modes)").bold = True
            rows = [[f.get("failure_mode", ""), f.get("effect", ""), f.get("cause", ""),
                     f.get("severity", ""), f.get("occurrence", ""), f.get("detection", ""),
                     f.get("_rpn", ""), f.get("_band", ""), f.get("action", "")]
                    for f in sorted(ph["fmea"], key=lambda x: x.get("_rpn") or 0, reverse=True)]
            table(["Failure mode", "Effect", "Cause", "S", "O", "D", "RPN", "Band", "Action"], rows)

        if ph.get("measurement_plan"):
            doc.add_paragraph().add_run("Measurement plan").bold = True
            table(["Metric", "Definition", "Source", "Frequency", "Owner"],
                  [[m.get("metric", ""), m.get("definition", ""), m.get("source", ""),
                    m.get("frequency", ""), m.get("owner", "")] for m in ph["measurement_plan"]])

        if ph.get("control_plan"):
            doc.add_paragraph().add_run("Control plan").bold = True
            table(["Metric", "Target", "Method", "Frequency", "Owner", "Reaction"],
                  [[c.get("metric", ""), c.get("target", ""), c.get("method", ""),
                    c.get("frequency", ""), c.get("owner", ""), c.get("reaction", "")]
                   for c in ph["control_plan"]])

        for tbl in ph.get("tables", []) or []:
            doc.add_paragraph().add_run(tbl.get("title", "")).bold = True
            table(tbl.get("headers", []), tbl.get("rows", []))

        if ph.get("findings"):
            doc.add_paragraph().add_run("Findings").bold = True
            for f in ph["findings"]:
                doc.add_paragraph(f, style="List Bullet")

        if ph.get("gate"):
            gm = ph.get("gate_met")
            tag = "PASS" if gm else ("PENDING" if gm is not None else "")
            gp = doc.add_paragraph()
            rr = gp.add_run(f"Tollgate {tag}: ".strip() + " ")
            rr.bold = True
            rr.font.color.rgb = RGBColor(0x00, 0x61, 0x00) if gm else RGBColor(0x9C, 0x00, 0x06)
            gp.add_run(ph["gate"])

    if spec.get("root_causes"):
        heading("Verified root causes", 13)
        table(["Root cause", "Verified", "Evidence"],
              [[r.get("cause", ""), "yes" if r.get("verified") else "no",
                r.get("evidence", "")] for r in spec["root_causes"]])

    if spec.get("countermeasures"):
        heading("Countermeasures", 13)
        table(["Root cause", "Action", "Owner", "Due"],
              [[c.get("root_cause", ""), c.get("action", ""), c.get("owner", ""),
                c.get("due", "")] for c in spec["countermeasures"]])

    heading("Next steps", 13)
    pending = [ph.get("name") for ph in spec.get("phases", []) or []
               if ph.get("gate") and ph.get("gate_met") is False]
    if pending:
        doc.add_paragraph(
            f"Clear the open tollgate(s): {', '.join(pending)}. Do not advance work that "
            "depends on them until the gate criteria are met.", style="List Bullet")
    doc.add_paragraph("Confirm each root cause is a controllable driver, not a restated "
                      "symptom, before committing to its countermeasure.", style="List Bullet")
    doc.add_paragraph("Hand every sustained metric to a named owner with a monitoring "
                      "cadence so the gains hold after the project closes.", style="List Bullet")
    doc.save(path)


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, high, med, fishbone_png):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import BarChart, LineChart, Reference

    meta = spec.get("meta", {}) or {}
    TITLE = Font(bold=True, size=16, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="D0D0D0")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment("left", "top", wrap_text=True)
    CENTER = Alignment("center", "center", wrap_text=True)

    wb = Workbook()

    def sheet(name):
        return wb.create_sheet(name)

    def head_row(ws, row, headers):
        for i, h in enumerate(headers, 1):
            c = ws.cell(row=row, column=i, value=h)
            c.font = HEAD; c.fill = HEAD_FILL; c.alignment = CENTER; c.border = BORDER

    def widths(ws, ws_widths):
        from openpyxl.utils import get_column_letter
        for i, w in enumerate(ws_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # Read Me
    ws = wb.active; ws.title = "Read Me"
    ws["A1"] = meta.get("project", "Process Improvement"); ws["A1"].font = TITLE
    r = 3
    for k, v in [("Method:", METHOD_NAME.get(meta.get("method", ""), meta.get("method", ""))),
                 ("Problem:", meta.get("problem", "")), ("Goal:", meta.get("goal", "")),
                 ("Owner:", meta.get("owner", "")), ("Date:", meta.get("date", ""))]:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v); r += 1
    ws.cell(row=r + 1, column=1,
            value=(f"FMEA RPN = Severity x Occurrence x Detection. Bands: High >= {high}, "
                   f"Medium {med}-{high-1}, Low < {med}. Pareto marks the vital few "
                   "(<= 80% cumulative)."))
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=6)
    ws.cell(row=r + 1, column=1).alignment = LEFT
    widths(ws, [16, 60])

    # Phase Summary
    phases = spec.get("phases", []) or []
    if phases:
        ws = sheet("Phase Summary")
        ws["A1"] = "Phase Summary"; ws["A1"].font = TITLE
        head_row(ws, 3, ["#", "Phase", "Objective", "Tollgate", "Gate met"])
        for i, ph in enumerate(phases, 1):
            rr = 3 + i
            ws.cell(row=rr, column=1, value=i).alignment = CENTER
            ws.cell(row=rr, column=2, value=ph.get("name", "")).font = BOLD
            ws.cell(row=rr, column=3, value=ph.get("objective", "")).alignment = LEFT
            ws.cell(row=rr, column=4, value=ph.get("gate", "")).alignment = LEFT
            gm = ph.get("gate_met")
            g = ws.cell(row=rr, column=5,
                        value=("PASS" if gm else ("PENDING" if gm is not None else "")))
            g.alignment = CENTER
            if gm is not None:
                g.fill = PatternFill("solid", fgColor="C6EFCE" if gm else "FFC7CE")
                g.font = Font(bold=True, color="006100" if gm else "9C0006")
            for c in range(1, 6):
                ws.cell(row=rr, column=c).border = BORDER
        widths(ws, [5, 20, 46, 40, 12])

    # Charter
    charter = spec.get("charter")
    if charter:
        ws = sheet("Charter")
        ws["A1"] = "Project Charter"; ws["A1"].font = TITLE
        r = 3
        for label, key in [("Business case", "business_case"), ("Goal", "goal")]:
            ws.cell(row=r, column=1, value=label).font = BOLD
            ws.cell(row=r, column=2, value=charter.get(key, "")).alignment = LEFT
            r += 1
        ws.cell(row=r, column=1, value="Scope in").font = BOLD
        ws.cell(row=r, column=2, value=", ".join(charter.get("scope_in", []) or [])); r += 1
        ws.cell(row=r, column=1, value="Scope out").font = BOLD
        ws.cell(row=r, column=2, value=", ".join(charter.get("scope_out", []) or [])); r += 1
        ws.cell(row=r, column=1, value="CTQs").font = BOLD
        ws.cell(row=r, column=2, value=", ".join(charter.get("ctqs", []) or [])); r += 2
        if charter.get("team"):
            head_row(ws, r, ["Name", "Role"]); r += 1
            for m in charter["team"]:
                ws.cell(row=r, column=1, value=m.get("name", "")).border = BORDER
                ws.cell(row=r, column=2, value=m.get("role", "")).border = BORDER
                r += 1
        widths(ws, [18, 70])

    # SIPOC
    sipoc, _ = first_block(spec, "sipoc")
    if sipoc:
        ws = sheet("SIPOC")
        ws["A1"] = "SIPOC"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Suppliers", "Inputs", "Process", "Outputs", "Customers"])
        keys = ["suppliers", "inputs", "process", "outputs", "customers"]
        maxlen = max((len(sipoc.get(k, []) or []) for k in keys), default=0)
        for i in range(maxlen):
            for c, k in enumerate(keys, 1):
                lst = sipoc.get(k, []) or []
                val = lst[i] if i < len(lst) else ""
                cell = ws.cell(row=4 + i, column=c, value=val)
                cell.alignment = LEFT; cell.border = BORDER
        widths(ws, [22, 22, 26, 22, 22])

    # Fishbone
    fb, _ = first_block(spec, "fishbone")
    if fb:
        ws = sheet("Fishbone")
        ws["A1"] = "Fishbone (Ishikawa) causes"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Category", "Candidate causes"])
        r = 4
        for cat, causes in fb.items():
            ws.cell(row=r, column=1, value=cat).font = BOLD
            ws.cell(row=r, column=1).border = BORDER
            ws.cell(row=r, column=2, value="\n".join(f"• {c}" for c in (causes or []))).alignment = LEFT
            ws.cell(row=r, column=2).border = BORDER
            ws.row_dimensions[r].height = max(15, 15 * max(1, len(causes or [])))
            r += 1
        widths(ws, [24, 80])

    # FMEA (combined)
    fmea = []
    for ph in phases:
        fmea.extend(ph.get("fmea", []) or [])
    if fmea:
        ws = sheet("FMEA")
        ws["A1"] = "FMEA - Risk-ranked failure modes"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Failure mode", "Effect", "Cause", "S", "O", "D", "RPN", "Band", "Action"])
        for i, f in enumerate(sorted(fmea, key=lambda x: x.get("_rpn") or 0, reverse=True)):
            rr = 4 + i
            vals = [f.get("failure_mode", ""), f.get("effect", ""), f.get("cause", ""),
                    f.get("severity"), f.get("occurrence"), f.get("detection"),
                    f.get("_rpn"), f.get("_band"), f.get("action", "")]
            for c, v in enumerate(vals, 1):
                cell = ws.cell(row=rr, column=c, value=v)
                cell.border = BORDER
                cell.alignment = CENTER if c in (4, 5, 6, 7, 8) else LEFT
            band = f.get("_band")
            if band:
                for c in (7, 8):
                    ws.cell(row=rr, column=c).fill = PatternFill("solid", fgColor=BAND_FILL[band])
                    ws.cell(row=rr, column=c).font = Font(bold=True, color=BAND_FONT[band])
        widths(ws, [26, 22, 22, 5, 5, 5, 7, 9, 34])

    # Pareto (first)
    pareto, _ = first_block(spec, "pareto")
    if pareto:
        ws = sheet("Pareto")
        ws["A1"] = "Pareto analysis"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Cause", "Count", "Cumulative %"])
        for i, x in enumerate(pareto):
            rr = 4 + i
            ws.cell(row=rr, column=1, value=x.get("cause", "")).border = BORDER
            ws.cell(row=rr, column=2, value=x.get("count", 0)).border = BORDER
            cc = ws.cell(row=rr, column=3, value=x.get("_cum_pct", 0))
            cc.number_format = "0%"; cc.border = BORDER
        last = 3 + len(pareto)
        bar = BarChart(); bar.type = "col"; bar.title = "Pareto of causes"
        bar.y_axis.title = "Count"
        data = Reference(ws, min_col=2, min_row=3, max_row=last)
        cats = Reference(ws, min_col=1, min_row=4, max_row=last)
        bar.add_data(data, titles_from_data=True); bar.set_categories(cats)
        bar.legend = None
        line = LineChart()
        ldata = Reference(ws, min_col=3, min_row=3, max_row=last)
        line.add_data(ldata, titles_from_data=True)
        line.y_axis.axId = 200
        line.y_axis.title = "Cumulative %"
        line.y_axis.majorGridlines = None
        bar.y_axis.crosses = "autoZero"
        line.y_axis.crosses = "max"
        bar += line
        bar.height = 9; bar.width = 17
        ws.add_chart(bar, "E3")
        widths(ws, [30, 10, 14])

    # Control plan (combined)
    cp = []
    for ph in phases:
        cp.extend(ph.get("control_plan", []) or [])
    if cp:
        ws = sheet("Control Plan")
        ws["A1"] = "Control Plan"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Metric", "Target", "Method", "Frequency", "Owner", "Reaction"])
        for i, c in enumerate(cp):
            rr = 4 + i
            vals = [c.get("metric", ""), c.get("target", ""), c.get("method", ""),
                    c.get("frequency", ""), c.get("owner", ""), c.get("reaction", "")]
            for cc, v in enumerate(vals, 1):
                cell = ws.cell(row=rr, column=cc, value=v)
                cell.border = BORDER; cell.alignment = LEFT
        widths(ws, [26, 16, 20, 14, 16, 34])

    # Measurement plan (combined)
    mp = []
    for ph in phases:
        mp.extend(ph.get("measurement_plan", []) or [])
    if mp:
        ws = sheet("Measurement Plan")
        ws["A1"] = "Measurement Plan"; ws["A1"].font = TITLE
        head_row(ws, 3, ["Metric", "Definition", "Source", "Frequency", "Owner"])
        for i, m in enumerate(mp):
            rr = 4 + i
            vals = [m.get("metric", ""), m.get("definition", ""), m.get("source", ""),
                    m.get("frequency", ""), m.get("owner", "")]
            for cc, v in enumerate(vals, 1):
                cell = ws.cell(row=rr, column=cc, value=v)
                cell.border = BORDER; cell.alignment = LEFT
        widths(ws, [24, 40, 18, 14, 16])

    # Countermeasures
    if spec.get("countermeasures") or spec.get("root_causes"):
        ws = sheet("Root Causes")
        ws["A1"] = "Root causes and countermeasures"; ws["A1"].font = TITLE
        r = 3
        if spec.get("root_causes"):
            head_row(ws, r, ["Root cause", "Verified", "Evidence"]); r += 1
            for rc in spec["root_causes"]:
                ws.cell(row=r, column=1, value=rc.get("cause", "")).border = BORDER
                v = ws.cell(row=r, column=2, value="yes" if rc.get("verified") else "no")
                v.alignment = CENTER; v.border = BORDER
                v.fill = PatternFill("solid", fgColor="C6EFCE" if rc.get("verified") else "FFEB9C")
                ws.cell(row=r, column=3, value=rc.get("evidence", "")).border = BORDER
                r += 1
            r += 1
        if spec.get("countermeasures"):
            head_row(ws, r, ["Root cause", "Action", "Owner", "Due"]); r += 1
            for cm in spec["countermeasures"]:
                for cc, key in enumerate(["root_cause", "action", "owner", "due"], 1):
                    ws.cell(row=r, column=cc, value=cm.get(key, "")).border = BORDER
                r += 1
        widths(ws, [34, 34, 16, 12])

    wb.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def build_html(path, spec, high, med, fishbone_png):
    meta = spec.get("meta", {}) or {}
    method = meta.get("method", "dmaic")

    fb_img = ""
    if fishbone_png and os.path.exists(fishbone_png):
        with open(fishbone_png, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        fb_img = f'<img class="fb" src="data:image/png;base64,{b64}" alt="fishbone"/>'

    def esc(x):
        return html.escape(str(x)) if x is not None else ""

    def tbl(headers, rows):
        h = "".join(f"<th>{esc(x)}</th>" for x in headers)
        body = ""
        for row in rows:
            body += "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
        return f'<table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'

    sections = ""
    for idx, ph in enumerate(spec.get("phases", []) or [], 1):
        blocks = ""
        if ph.get("objective"):
            blocks += f'<p class="obj">{esc(ph["objective"])}</p>'
        if ph.get("activities"):
            blocks += "<div class='sub'>Activities</div><ul>" + "".join(
                f"<li>{esc(a)}</li>" for a in ph["activities"]) + "</ul>"
        if ph.get("sipoc"):
            sp = ph["sipoc"]
            cols = ""
            for k in ["suppliers", "inputs", "process", "outputs", "customers"]:
                items = "".join(f"<li>{esc(x)}</li>" for x in (sp.get(k, []) or []))
                cols += f'<div class="sipoc-col"><h4>{k.title()}</h4><ul>{items}</ul></div>'
            blocks += f'<div class="sub">SIPOC</div><div class="sipoc">{cols}</div>'
        if ph.get("five_whys"):
            items = "".join(f'<li><span class="wnum">Why {i}</span> {esc(w)}</li>'
                            for i, w in enumerate(ph["five_whys"], 1))
            blocks += f'<div class="sub">5 Whys</div><ol class="whys">{items}</ol>'
        if ph.get("fishbone") and fb_img:
            blocks += f'<div class="sub">Fishbone (Ishikawa)</div>{fb_img}'
        if ph.get("pareto"):
            rows = [[x.get("cause", ""), x.get("count", ""),
                     f"{x.get('_cum_pct',0)*100:.0f}%",
                     "vital few" if x.get("_vital") else ""] for x in ph["pareto"]]
            blocks += '<div class="sub">Pareto</div>' + tbl(
                ["Cause", "Count", "Cumulative %", "Priority"], rows)
        if ph.get("fmea"):
            rows = ""
            for f in sorted(ph["fmea"], key=lambda x: x.get("_rpn") or 0, reverse=True):
                band = f.get("_band")
                chip = (f'<span class="chip" style="background:{BAND_HEX[band]}">'
                        f'{f.get("_rpn")}</span>' if band else esc(f.get("_rpn")))
                rows += ("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in [
                    f.get("failure_mode", ""), f.get("effect", ""), f.get("cause", ""),
                    f.get("severity"), f.get("occurrence"), f.get("detection")])
                    + f"<td>{chip}</td><td>{esc(f.get('action',''))}</td></tr>")
            blocks += ('<div class="sub">FMEA</div><table><thead><tr>'
                       '<th>Failure mode</th><th>Effect</th><th>Cause</th><th>S</th>'
                       '<th>O</th><th>D</th><th>RPN</th><th>Action</th></tr></thead>'
                       f'<tbody>{rows}</tbody></table>')
        if ph.get("measurement_plan"):
            blocks += '<div class="sub">Measurement plan</div>' + tbl(
                ["Metric", "Definition", "Source", "Frequency", "Owner"],
                [[m.get("metric", ""), m.get("definition", ""), m.get("source", ""),
                  m.get("frequency", ""), m.get("owner", "")] for m in ph["measurement_plan"]])
        if ph.get("control_plan"):
            blocks += '<div class="sub">Control plan</div>' + tbl(
                ["Metric", "Target", "Method", "Frequency", "Owner", "Reaction"],
                [[c.get("metric", ""), c.get("target", ""), c.get("method", ""),
                  c.get("frequency", ""), c.get("owner", ""), c.get("reaction", "")]
                 for c in ph["control_plan"]])
        for t in ph.get("tables", []) or []:
            blocks += f'<div class="sub">{esc(t.get("title",""))}</div>' + tbl(
                t.get("headers", []), t.get("rows", []))
        if ph.get("findings"):
            blocks += "<div class='sub'>Findings</div><ul>" + "".join(
                f"<li>{esc(f)}</li>" for f in ph["findings"]) + "</ul>"
        gate = ""
        if ph.get("gate"):
            gm = ph.get("gate_met")
            cls = "pass" if gm else ("pending" if gm is not None else "")
            lab = "PASS" if gm else ("PENDING" if gm is not None else "GATE")
            gate = f'<div class="gate {cls}"><b>Tollgate {lab}</b> — {esc(ph["gate"])}</div>'
        sections += (f'<section class="phase"><div class="pnum">{idx}</div>'
                     f'<h2>{esc(ph.get("name",""))}</h2>{blocks}{gate}</section>')

    extra = ""
    if spec.get("root_causes"):
        extra += '<section class="phase"><h2>Verified root causes</h2>' + tbl(
            ["Root cause", "Verified", "Evidence"],
            [[r.get("cause", ""), "yes" if r.get("verified") else "no", r.get("evidence", "")]
             for r in spec["root_causes"]]) + "</section>"
    if spec.get("countermeasures"):
        extra += '<section class="phase"><h2>Countermeasures</h2>' + tbl(
            ["Root cause", "Action", "Owner", "Due"],
            [[c.get("root_cause", ""), c.get("action", ""), c.get("owner", ""), c.get("due", "")]
             for c in spec["countermeasures"]]) + "</section>"

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get('project','Process Improvement'))}</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:20px 28px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:21px}}
  header .meta{{font-size:13px;opacity:.92;margin-top:6px;max-width:900px}}
  .phase{{position:relative;background:#fff;margin:18px 28px;padding:16px 22px 18px 54px;
          border-radius:10px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  .pnum{{position:absolute;left:16px;top:16px;width:26px;height:26px;border-radius:50%;
         background:#1F3864;color:#fff;font-weight:700;display:flex;align-items:center;
         justify-content:center;font-size:13px}}
  h2{{font-size:16px;color:#1F3864;margin:0 0 8px}}
  .obj{{font-style:italic;color:#444;margin:2px 0 10px}}
  .sub{{font-weight:700;font-size:12px;text-transform:uppercase;letter-spacing:.05em;
        color:#5b6472;margin:14px 0 6px}}
  ul,ol{{margin:4px 0 4px 18px}}
  li{{margin:3px 0}}
  table{{border-collapse:collapse;width:100%;font-size:13px;margin:4px 0}}
  th,td{{border:1px solid #e3e6ec;padding:5px 8px;text-align:left;vertical-align:top}}
  th{{background:#eef1f6;color:#1F3864}}
  .chip{{color:#fff;font-weight:700;padding:1px 8px;border-radius:10px}}
  .fb{{max-width:100%;border:1px solid #e3e6ec;border-radius:8px;margin:4px 0}}
  .sipoc{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}}
  .sipoc-col h4{{margin:0 0 4px;font-size:12px;color:#1F3864}}
  .sipoc-col ul{{margin:0 0 0 16px;font-size:13px}}
  .whys li{{margin:5px 0}}
  .wnum{{display:inline-block;background:#eef1f6;color:#1F3864;font-weight:700;font-size:11px;
         padding:1px 7px;border-radius:8px;margin-right:6px}}
  .gate{{margin-top:14px;padding:8px 12px;border-radius:8px;font-size:13px;
         background:#eef1f6;border-left:4px solid #9aa4b2}}
  .gate.pass{{background:#e6f4ea;border-left-color:#2e7d32}}
  .gate.pending{{background:#fdecec;border-left-color:#c62828}}
</style></head><body>
<header>
  <div class="kicker">{esc(METHOD_NAME.get(method, method.upper()))} walkthrough</div>
  <h1>{esc(meta.get('project','Process Improvement'))}</h1>
  <div class="meta">{esc(meta.get('problem',''))}"""
    if meta.get("goal"):
        doc += f' <b>Goal:</b> {esc(meta["goal"])}'
    doc += f"""</div>
</header>
{sections}
{extra}
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build RCA/DMAIC/DMADV walkthrough outputs.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    high, med = compute(spec)

    meta = spec.get("meta", {}) or {}
    base = meta.get("project") or "process_improvement"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "process_improvement"
    os.makedirs(args.outdir, exist_ok=True)

    fb, fb_phase = first_block(spec, "fishbone")
    effect = meta.get("problem") or meta.get("project") or "Effect"
    fishbone_png = render_fishbone(fb, effect[:60],
                                   os.path.join(args.outdir, f"{slug}_fishbone")) if fb else None

    docx_path = os.path.join(args.outdir, f"{slug}_walkthrough.docx")
    xlsx_path = os.path.join(args.outdir, f"{slug}_toolkit.xlsx")
    html_path = os.path.join(args.outdir, f"{slug}_walkthrough.html")

    build_docx(docx_path, spec, high, med, fishbone_png)
    build_xlsx(xlsx_path, spec, high, med, fishbone_png)
    build_html(html_path, spec, high, med, fishbone_png)

    print("Wrote:")
    for p in (docx_path, xlsx_path, html_path):
        print("  " + p)
    if fishbone_png:
        print("  " + fishbone_png + " (embedded in docx and html)")
    print(f"\nMethod: {METHOD_NAME.get(meta.get('method',''), meta.get('method',''))} | "
          f"phases: {len(spec.get('phases', []) or [])}")
    fmea = [f for ph in spec.get('phases', []) or [] for f in ph.get('fmea', []) or []]
    top = sorted([f for f in fmea if f.get('_rpn')], key=lambda x: x['_rpn'], reverse=True)[:3]
    for f in top:
        print(f"  FMEA RPN {f['_rpn']:>4} [{f['_band']}]  {f.get('failure_mode','')}")


if __name__ == "__main__":
    main()
