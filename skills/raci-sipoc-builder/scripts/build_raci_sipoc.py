#!/usr/bin/env python3
"""
build_raci_sipoc.py — RACI / RASCI / RACI-VS + SIPOC builder.

Reads a JSON spec (a SIPOC map and/or a RACI matrix) and produces:
  1. <slug>_raci_sipoc.xlsx — SIPOC + process-flow diagram, color-coded RACI
     matrix with a per-activity status, and a Validation sheet.
  2. <slug>_operations.docx — SIPOC table + diagram, RACI matrix, legend,
     validation findings.
  3. <slug>_raci_sipoc.html — interactive SIPOC + color-coded RACI grid +
     validation panel. Self-contained.
  4. <slug>_process.png     — the SIPOC process-flow diagram.

Usage:
    python3 build_raci_sipoc.py spec.json --outdir ./out

See references/frameworks.md for variant codes, validation rules, and schema.
"""

import argparse
import base64
import html
import json
import os

VARIANTS = {
    "raci": {"codes": ["R", "A", "C", "I"],
             "labels": {"R": "Responsible", "A": "Accountable", "C": "Consulted", "I": "Informed"}},
    "rasci": {"codes": ["R", "A", "S", "C", "I"],
              "labels": {"R": "Responsible", "A": "Accountable", "S": "Support", "C": "Consulted", "I": "Informed"}},
    "racivs": {"codes": ["R", "A", "C", "I", "V", "S"],
               "labels": {"R": "Responsible", "A": "Accountable", "C": "Consulted", "I": "Informed", "V": "Verify", "S": "Sign-off"}},
}
PRIORITY = ["A", "R", "V", "S", "C", "I"]
CODE_FILL = {"R": "C6EFCE", "A": "1F3864", "C": "FFEB9C", "I": "E7E6E6", "S": "BDD7EE", "V": "E4D6F0"}
CODE_FONT = {"R": "006100", "A": "FFFFFF", "C": "9C6500", "I": "595959", "S": "1F4E79", "V": "5B2C83"}
CODE_HEX = {"R": "#c6efce", "A": "#1F3864", "C": "#ffeb9c", "I": "#e7e6e6", "S": "#bdd7ee", "V": "#e4d6f0"}
SEV_FILL = {"ok": "C6EFCE", "warning": "FFEB9C", "error": "FFC7CE"}
SEV_FONT = {"ok": "006100", "warning": "9C6500", "error": "9C0006"}
SEV_HEX = {"ok": "#2e7d32", "warning": "#b8860b", "error": "#c62828"}


# ----------------------------------------------------------------------------
# Validation
# ----------------------------------------------------------------------------
def parse_codes(cellval, allowed):
    if not cellval:
        return []
    seen = []
    for ch in str(cellval):
        if ch.isalpha():
            u = ch.upper()
            if u in allowed and u not in seen:
                seen.append(u)
    return seen


def top_code(codes):
    for c in PRIORITY:
        if c in codes:
            return c
    return None


def validate(raci):
    variant = raci.get("variant", "raci")
    allowed = VARIANTS.get(variant, VARIANTS["raci"])["codes"]
    roles = raci.get("roles", []) or []
    activities = raci.get("activities", []) or []
    threshold = raci.get("overload_threshold", 0.6)

    role_a = {r: 0 for r in roles}
    role_used = {r: False for r in roles}
    status = {}
    issues = []  # (scope, item, severity, message)

    for act in activities:
        name = act.get("name", "")
        assigns = act.get("assignments", {}) or {}
        codes_by_role = {r: parse_codes(assigns.get(r, ""), allowed) for r in roles}
        a_cnt = sum(1 for r in roles if "A" in codes_by_role[r])
        r_cnt = sum(1 for r in roles if "R" in codes_by_role[r])
        c_cnt = sum(1 for r in roles if "C" in codes_by_role[r])
        s_cnt = sum(1 for r in roles if "S" in codes_by_role[r])
        total = sum(1 for r in roles if codes_by_role[r])
        for r in roles:
            if codes_by_role[r]:
                role_used[r] = True
            if "A" in codes_by_role[r]:
                role_a[r] += 1
        errs, warns = [], []
        if total == 0:
            errs.append("No assignments on this activity")
        else:
            if a_cnt == 0:
                errs.append("No Accountable (assign exactly one A)")
            elif a_cnt > 1:
                errs.append(f"{a_cnt} Accountable (only one allowed)")
            if r_cnt == 0:
                errs.append("No Responsible (no one does the work)")
        if c_cnt > 4:
            warns.append(f"{c_cnt} Consulted (bottleneck risk)")
        if variant == "racivs" and s_cnt > 1:
            warns.append(f"{s_cnt} Sign-off (should be a single gate)")
        sev = "error" if errs else ("warning" if warns else "ok")
        status[name] = {"severity": sev, "issues": errs + warns, "codes_by_role": codes_by_role}
        for m in errs:
            issues.append(("Activity", name, "error", m))
        for m in warns:
            issues.append(("Activity", name, "warning", m))

    n = len(activities) or 1
    for r in roles:
        if not role_used[r]:
            issues.append(("Role", r, "warning", "Unused role (never assigned)"))
        elif role_a[r] / n > threshold:
            issues.append(("Role", r, "warning",
                            f"Accountable on {role_a[r]}/{n} activities "
                            f"({role_a[r]/n*100:.0f}%) - overload"))

    errors = sum(1 for i in issues if i[2] == "error")
    warnings = sum(1 for i in issues if i[2] == "warning")
    return {"variant": variant, "roles": roles, "activities": activities,
            "status": status, "issues": issues, "role_a": role_a,
            "errors": errors, "warnings": warnings, "allowed": allowed}


# ----------------------------------------------------------------------------
# Process-flow diagram
# ----------------------------------------------------------------------------
def render_process(sipoc, out_base):
    steps = (sipoc or {}).get("process") or []
    if not steps:
        return None
    try:
        from graphviz import Digraph
    except Exception:
        return None
    g = Digraph("process", format="png")
    g.attr(rankdir="LR", nodesep="0.25", ranksep="0.5", dpi="150")
    g.attr("node", shape="box", style="rounded,filled", fontname="Helvetica",
           fontsize="11", fillcolor="#4472C4", fontcolor="#ffffff", margin="0.14,0.09")
    prev = None
    start = (sipoc or {}).get("start")
    end = (sipoc or {}).get("end")
    if start:
        g.node("START", f"START\\n{start}", shape="oval", fillcolor="#2E7D32")
        prev = "START"
    for i, s in enumerate(steps):
        nid = f"s{i}"
        g.node(nid, f"{i+1}. {s}")
        if prev is not None:
            g.edge(prev, nid, color="#5b6472")
        prev = nid
    if end:
        g.node("END", f"END\\n{end}", shape="oval", fillcolor="#7A4F01")
        g.edge(prev, "END", color="#5b6472")
    try:
        return g.render(filename=out_base, cleanup=True)
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, val, process_png):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = spec.get("meta", {}) or {}
    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="C9CED6")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment("left", "center", wrap_text=True)
    CENTER = Alignment("center", "center", wrap_text=True)

    wb = Workbook()

    def head(ws, row, c1, c2):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=c)
            cell.font = HEAD; cell.fill = HEAD_FILL; cell.alignment = CENTER; cell.border = BORDER

    # Read Me
    ws = wb.active; ws.title = "Read Me"
    ws["A1"] = meta.get("title", "RACI and SIPOC"); ws["A1"].font = TITLE
    r = 3
    for k, v in [("Owner:", meta.get("owner", "")), ("Date:", meta.get("date", "")),
                 ("RACI variant:", (val or {}).get("variant", "").upper() if val else "n/a")]:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v); r += 1
    r += 1
    for line in [
        "SIPOC scopes the process (Suppliers, Inputs, Process, Outputs, Customers).",
        "RACI Matrix assigns each activity a role code; it is validated automatically.",
        "Validation lists every issue. Errors (missing/duplicate Accountable, no "
        "Responsible) should be fixed before the matrix is used.",
    ]:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 26; r += 1
    ws.column_dimensions["A"].width = 16
    for c in "BCDEF":
        ws.column_dimensions[c].width = 15

    # SIPOC
    sipoc = spec.get("sipoc")
    if sipoc:
        ws = wb.create_sheet("SIPOC")
        ws["A1"] = f"SIPOC: {sipoc.get('process_name','')}"; ws["A1"].font = TITLE
        if sipoc.get("start") or sipoc.get("end"):
            ws["A2"] = f"Start: {sipoc.get('start','')}    End: {sipoc.get('end','')}"
            ws["A2"].font = Font(italic=True, color="595959")
        head(ws, 4, 1, 5)
        for i, h in enumerate(["Suppliers", "Inputs", "Process", "Outputs", "Customers"], 1):
            ws.cell(row=4, column=i, value=h)
        keys = ["suppliers", "inputs", "process", "outputs", "customers"]
        maxlen = max((len(sipoc.get(k, []) or []) for k in keys), default=0)
        for i in range(maxlen):
            for c, k in enumerate(keys, 1):
                lst = sipoc.get(k, []) or []
                val_ = (f"{i+1}. {lst[i]}" if k == "process" and i < len(lst)
                        else (lst[i] if i < len(lst) else ""))
                cell = ws.cell(row=5 + i, column=c, value=val_)
                cell.alignment = LEFT; cell.border = BORDER
        for c in range(1, 6):
            ws.column_dimensions[get_column_letter(c)].width = 24
        if process_png and os.path.exists(process_png):
            try:
                from openpyxl.drawing.image import Image as XLImage
                img = XLImage(process_png)
                img.anchor = f"A{7 + maxlen}"
                ws.add_image(img)
            except Exception:
                pass

    # RACI Matrix
    if val:
        variant = val["variant"]
        roles = val["roles"]
        acts = val["activities"]
        labels = VARIANTS[variant]["labels"]
        ws = wb.create_sheet("RACI Matrix")
        ws["A1"] = f"{variant.upper()} Matrix"; ws["A1"].font = TITLE
        # legend
        ws["A2"] = "Legend:"; ws["A2"].font = BOLD
        col = 2
        for code in VARIANTS[variant]["codes"]:
            cell = ws.cell(row=2, column=col, value=f"{code} = {labels[code]}")
            cell.fill = PatternFill("solid", fgColor=CODE_FILL[code])
            cell.font = Font(bold=True, color=CODE_FONT[code])
            cell.alignment = CENTER; cell.border = BORDER
            col += 1
        hr = 4
        ws.cell(row=hr, column=1, value="Activity")
        for j, role in enumerate(roles):
            ws.cell(row=hr, column=2 + j, value=role)
        ws.cell(row=hr, column=2 + len(roles), value="Status")
        head(ws, hr, 1, 2 + len(roles))
        for i, act in enumerate(acts):
            rr = hr + 1 + i
            name = act.get("name", "")
            ac = ws.cell(row=rr, column=1, value=name)
            ac.alignment = LEFT; ac.border = BORDER; ac.font = BOLD
            st = val["status"].get(name, {})
            cbr = st.get("codes_by_role", {})
            for j, role in enumerate(roles):
                codes = cbr.get(role, [])
                cell = ws.cell(row=rr, column=2 + j, value=",".join(codes))
                cell.alignment = CENTER; cell.border = BORDER
                tc = top_code(codes)
                if tc:
                    cell.fill = PatternFill("solid", fgColor=CODE_FILL[tc])
                    cell.font = Font(bold=True, color=CODE_FONT[tc])
            sev = st.get("severity", "ok")
            sc = ws.cell(row=rr, column=2 + len(roles),
                         value={"ok": "OK", "warning": "Review", "error": "Fix"}[sev])
            sc.alignment = CENTER; sc.border = BORDER
            sc.fill = PatternFill("solid", fgColor=SEV_FILL[sev])
            sc.font = Font(bold=True, color=SEV_FONT[sev])
        ws.column_dimensions["A"].width = 30
        for j in range(len(roles)):
            ws.column_dimensions[get_column_letter(2 + j)].width = 13
        ws.column_dimensions[get_column_letter(2 + len(roles))].width = 10
        ws.freeze_panes = ws.cell(row=hr + 1, column=2)

        # Validation
        ws = wb.create_sheet("Validation")
        ws["A1"] = "RACI Validation"; ws["A1"].font = TITLE
        summ = ws.cell(row=2, column=1,
                       value=f"{val['errors']} error(s), {val['warnings']} warning(s).")
        summ.font = Font(bold=True,
                         color="9C0006" if val["errors"] else ("9C6500" if val["warnings"] else "006100"))
        head(ws, 4, 1, 4)
        for i, h in enumerate(["Scope", "Item", "Severity", "Issue"], 1):
            ws.cell(row=4, column=i, value=h)
        if val["issues"]:
            order = {"error": 0, "warning": 1}
            for i, (scope, item, sev, msg) in enumerate(
                    sorted(val["issues"], key=lambda x: order.get(x[2], 2))):
                rr = 5 + i
                ws.cell(row=rr, column=1, value=scope).border = BORDER
                ws.cell(row=rr, column=2, value=item).border = BORDER
                sc = ws.cell(row=rr, column=3, value=sev.upper())
                sc.fill = PatternFill("solid", fgColor=SEV_FILL[sev])
                sc.font = Font(bold=True, color=SEV_FONT[sev])
                sc.alignment = CENTER; sc.border = BORDER
                ws.cell(row=rr, column=4, value=msg).alignment = LEFT
                ws.cell(row=rr, column=4).border = BORDER
        else:
            ws.cell(row=5, column=1, value="No issues found. Matrix is clean.").font = Font(bold=True, color="006100")
        for c, w in zip("ABCD", [12, 30, 12, 60]):
            ws.column_dimensions[c].width = w

    wb.save(path)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, val, process_png):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    meta = spec.get("meta", {}) or {}
    NAVY = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def shade(cell, hexcolor, font_hex=None, bold=False):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), hexcolor)
        tcPr.append(shd)
        if font_hex:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string(font_hex)
                    run.bold = bold

    def heading(text, size=14):
        p = doc.add_paragraph(); r = p.add_run(text)
        r.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(meta.get("title", "Operations: RACI and SIPOC"))
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(f"{meta.get('owner','')}   |   {meta.get('date','')}")
    sr.italic = True; sr.font.size = Pt(9); sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    sipoc = spec.get("sipoc")
    if sipoc:
        heading(f"SIPOC: {sipoc.get('process_name','')}", 14)
        if sipoc.get("start") or sipoc.get("end"):
            p = doc.add_paragraph()
            p.add_run("Scope: ").bold = True
            p.add_run(f"{sipoc.get('start','')} through {sipoc.get('end','')}")
        keys = ["suppliers", "inputs", "process", "outputs", "customers"]
        maxlen = max((len(sipoc.get(k, []) or []) for k in keys), default=0)
        t = doc.add_table(rows=1, cols=5); t.style = "Light Grid Accent 1"
        for i, h in enumerate(["Suppliers", "Inputs", "Process", "Outputs", "Customers"]):
            t.rows[0].cells[i].text = h
        for i in range(maxlen):
            cells = t.add_row().cells
            for c, k in enumerate(keys):
                lst = sipoc.get(k, []) or []
                cells[c].text = (f"{i+1}. {lst[i]}" if k == "process" and i < len(lst)
                                 else (lst[i] if i < len(lst) else ""))
        if process_png and os.path.exists(process_png):
            heading("Process flow", 12)
            doc.add_picture(process_png, width=Inches(6.3))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    if val:
        variant = val["variant"]
        roles = val["roles"]
        labels = VARIANTS[variant]["labels"]
        heading(f"{variant.upper()} matrix", 14)
        p = doc.add_paragraph(); p.add_run("Legend: ").bold = True
        p.add_run("; ".join(f"{c} = {labels[c]}" for c in VARIANTS[variant]["codes"]))
        t = doc.add_table(rows=1, cols=2 + len(roles)); t.style = "Table Grid"
        hdr = t.rows[0].cells
        hdr[0].text = "Activity"
        for j, role in enumerate(roles):
            hdr[j + 1].text = role
        hdr[1 + len(roles)].text = "Status"
        for c in hdr:
            shade(c, "1F3864", "FFFFFF", bold=True)
        for act in val["activities"]:
            name = act.get("name", "")
            st = val["status"].get(name, {})
            cbr = st.get("codes_by_role", {})
            cells = t.add_row().cells
            cells[0].text = name
            for j, role in enumerate(roles):
                codes = cbr.get(role, [])
                cells[j + 1].text = ",".join(codes)
                tc = top_code(codes)
                if tc:
                    shade(cells[j + 1], CODE_FILL[tc], CODE_FONT[tc], bold=True)
            sev = st.get("severity", "ok")
            cells[1 + len(roles)].text = {"ok": "OK", "warning": "Review", "error": "Fix"}[sev]
            shade(cells[1 + len(roles)], SEV_FILL[sev], SEV_FONT[sev], bold=True)

        heading("Validation", 13)
        summary = doc.add_paragraph()
        sr2 = summary.add_run(f"{val['errors']} error(s), {val['warnings']} warning(s).")
        sr2.bold = True
        sr2.font.color.rgb = (RGBColor(0x9C, 0, 0x06) if val["errors"]
                              else (RGBColor(0x9C, 0x65, 0) if val["warnings"]
                                    else RGBColor(0, 0x61, 0)))
        if val["issues"]:
            order = {"error": 0, "warning": 1}
            for scope, item, sev, msg in sorted(val["issues"], key=lambda x: order.get(x[2], 2)):
                doc.add_paragraph(f"[{sev.upper()}] {scope} \"{item}\": {msg}", style="List Bullet")
        else:
            doc.add_paragraph("No issues found. The matrix is clean.", style="List Bullet")

    heading("Next steps", 13)
    if val and val["errors"]:
        doc.add_paragraph("Resolve the errors above before using the matrix; an activity "
                          "with no single Accountable has no real owner.", style="List Bullet")
    doc.add_paragraph("Circulate the matrix to the named roles and confirm each accepts "
                      "its assignments, especially the Accountable owner per activity.",
                      style="List Bullet")
    doc.add_paragraph("Revisit when the process or team changes; re-run to re-validate.",
                      style="List Bullet")
    doc.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def build_html(path, spec, val, process_png):
    meta = spec.get("meta", {}) or {}

    def esc(x):
        return html.escape(str(x)) if x is not None else ""

    proc_img = ""
    if process_png and os.path.exists(process_png):
        with open(process_png, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        proc_img = f'<img class="proc" src="data:image/png;base64,{b64}" alt="process flow"/>'

    sipoc_html = ""
    sipoc = spec.get("sipoc")
    if sipoc:
        cols = ""
        for k, lab in [("suppliers", "Suppliers"), ("inputs", "Inputs"), ("process", "Process"),
                       ("outputs", "Outputs"), ("customers", "Customers")]:
            items = sipoc.get(k, []) or []
            lis = "".join(
                f"<li>{esc((str(i+1)+'. ') if k=='process' else '')}{esc(v)}</li>"
                for i, v in enumerate(items))
            cols += f'<div class="sc"><h4>{lab}</h4><ul>{lis}</ul></div>'
        scope = ""
        if sipoc.get("start") or sipoc.get("end"):
            scope = f'<div class="scope">Scope: {esc(sipoc.get("start",""))} through {esc(sipoc.get("end",""))}</div>'
        sipoc_html = (f'<section class="block"><h2>SIPOC — {esc(sipoc.get("process_name",""))}</h2>'
                      f'{scope}<div class="sipoc">{cols}</div>'
                      + (f'<h3>Process flow</h3>{proc_img}' if proc_img else "") + '</section>')

    raci_html = ""
    if val:
        variant = val["variant"]
        roles = val["roles"]
        labels = VARIANTS[variant]["labels"]
        legend = "".join(
            f'<span class="lg" style="background:{CODE_HEX[c]};'
            f'color:{"#fff" if c=="A" else "#1a1a1a"}">{c} = {esc(labels[c])}</span>'
            for c in VARIANTS[variant]["codes"])
        header = "<th>Activity</th>" + "".join(f"<th>{esc(r)}</th>" for r in roles) + "<th>Status</th>"
        body = ""
        for act in val["activities"]:
            name = act.get("name", "")
            st = val["status"].get(name, {})
            cbr = st.get("codes_by_role", {})
            cells = f'<td class="act">{esc(name)}</td>'
            for role in roles:
                codes = cbr.get(role, [])
                tc = top_code(codes)
                style = (f'background:{CODE_HEX[tc]};color:{"#fff" if tc=="A" else "#1a1a1a"};'
                         'font-weight:700' if tc else "")
                cells += f'<td style="{style}">{esc(",".join(codes))}</td>'
            sev = st.get("severity", "ok")
            lab = {"ok": "OK", "warning": "Review", "error": "Fix"}[sev]
            cells += (f'<td><span class="sev" style="background:{SEV_HEX[sev]}">{lab}</span></td>')
            body += f"<tr>{cells}</tr>"
        # validation panel
        vitems = ""
        order = {"error": 0, "warning": 1}
        for scope, item, sev, msg in sorted(val["issues"], key=lambda x: order.get(x[2], 2)):
            vitems += (f'<li><span class="sev" style="background:{SEV_HEX[sev]}">{sev.upper()}</span> '
                       f'<b>{esc(item)}</b> — {esc(msg)}</li>')
        if not val["issues"]:
            vitems = '<li><span class="sev" style="background:#2e7d32">OK</span> No issues found. Matrix is clean.</li>'
        vsummary = f"{val['errors']} error(s), {val['warnings']} warning(s)"
        raci_html = (f'<section class="block"><h2>{variant.upper()} matrix</h2>'
                     f'<div class="legend">{legend}</div>'
                     f'<div class="tablewrap"><table class="raci"><thead><tr>{header}</tr></thead>'
                     f'<tbody>{body}</tbody></table></div>'
                     f'<h3>Validation — {vsummary}</h3><ul class="vlist">{vitems}</ul></section>')

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get('title','RACI and SIPOC'))}</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:20px 28px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:21px}}
  header .meta{{font-size:13px;opacity:.9;margin-top:4px}}
  .block{{background:#fff;margin:18px 28px;padding:16px 22px;border-radius:10px;
          box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  h2{{font-size:16px;color:#1F3864;margin:0 0 10px}}
  h3{{font-size:13px;color:#1F3864;margin:16px 0 6px;text-transform:uppercase;letter-spacing:.04em}}
  .scope{{font-style:italic;color:#555;margin-bottom:10px}}
  .sipoc{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}
  .sc h4{{margin:0 0 4px;font-size:12px;color:#1F3864;text-transform:uppercase;letter-spacing:.04em}}
  .sc ul{{margin:0 0 0 16px;font-size:13px;padding:0}}
  .sc li{{margin:3px 0}}
  .proc{{max-width:100%;border:1px solid #e3e6ec;border-radius:8px;margin-top:6px}}
  .legend{{margin-bottom:10px;display:flex;flex-wrap:wrap;gap:6px}}
  .lg{{font-size:11px;font-weight:700;padding:2px 9px;border-radius:10px}}
  .tablewrap{{overflow-x:auto}}
  table.raci{{border-collapse:collapse;width:100%;font-size:13px}}
  table.raci th,table.raci td{{border:1px solid #dfe3ea;padding:6px 9px;text-align:center}}
  table.raci th{{background:#1F3864;color:#fff}}
  table.raci td.act{{text-align:left;font-weight:600;background:#f2f4f8}}
  .sev{{color:#fff;font-weight:700;font-size:11px;padding:1px 8px;border-radius:9px}}
  .vlist{{list-style:none;padding:0;margin:0}}
  .vlist li{{padding:7px 0;border-top:1px solid #eee;font-size:13px}}
</style></head><body>
<header>
  <div class="kicker">Responsibility and process mapping</div>
  <h1>{esc(meta.get('title','RACI and SIPOC'))}</h1>
  <div class="meta">{esc(meta.get('owner',''))} · {esc(meta.get('date',''))}</div>
</header>
{sipoc_html}
{raci_html}
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build RACI/SIPOC operations outputs.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    val = validate(spec["raci"]) if spec.get("raci") else None

    meta = spec.get("meta", {}) or {}
    base = meta.get("title") or "raci_sipoc"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "raci_sipoc"
    os.makedirs(args.outdir, exist_ok=True)

    process_png = render_process(spec.get("sipoc"),
                                 os.path.join(args.outdir, f"{slug}_process")) if spec.get("sipoc") else None
    xlsx_path = os.path.join(args.outdir, f"{slug}_raci_sipoc.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_operations.docx")
    html_path = os.path.join(args.outdir, f"{slug}_raci_sipoc.html")

    build_xlsx(xlsx_path, spec, val, process_png)
    build_docx(docx_path, spec, val, process_png)
    build_html(html_path, spec, val, process_png)

    print("Wrote:")
    for p in (xlsx_path, docx_path, html_path):
        print("  " + p)
    if process_png:
        print("  " + process_png + " (embedded in xlsx/docx/html)")
    if val:
        print(f"\n{val['variant'].upper()} matrix: {len(val['activities'])} activities, "
              f"{len(val['roles'])} roles | {val['errors']} error(s), {val['warnings']} warning(s)")
        for scope, item, sev, msg in val["issues"]:
            if sev == "error":
                print(f"  ERROR  {item}: {msg}")


if __name__ == "__main__":
    main()
