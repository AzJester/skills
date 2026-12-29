#!/usr/bin/env python3
"""
build_value_chain.py - Porter Value Chain generator.

Reads a JSON spec describing a business's primary and support activities
and produces:
  1. <slug>_value_chain.xlsx   - Read Me, Primary Activities table, Support
     Activities table (color-coded strength), and a Summary/margin sheet.
  2. <slug>_value_chain.html   - self-contained interactive page.
  3. <slug>_value_chain_memo.docx - a short written analysis.
  4. <slug>_value_chain_diagram.png - a Porter-style value chain diagram,
     embedded in the xlsx, html, and docx.

Usage:
    python3 build_value_chain.py spec.json --outdir ./out

See references/frameworks.md for the scoring rubric, the priority-flag
logic, the JSON schema, and a fully worked example.
"""

import argparse
import base64
import html
import json
import os
import re

# ----------------------------------------------------------------------------
# Framework constants
# ----------------------------------------------------------------------------
CANON_PRIMARY = [
    "Inbound Logistics",
    "Operations",
    "Outbound Logistics",
    "Marketing & Sales",
    "Service",
]
CANON_SUPPORT = [
    "Firm Infrastructure",
    "Human Resource Management",
    "Technology Development",
    "Procurement",
]

# Priority-flag thresholds. Strength and differentiation are both 1-5 scales.
LOW_STRENGTH_MAX = 2       # strength at or below this is "weak"
HIGH_DIFF_MIN = 4          # differentiation at or above this is "high"
COST_SUM_TOLERANCE = 3.0   # points away from 100 before we flag the total

STRENGTH_COLORS = {
    # bucket: (fill_hex, font_hex, label)
    "strong": ("C6EFCE", "006100", "Strong"),
    "moderate": ("FFEB9C", "9C6500", "Moderate"),
    "weak": ("FFC7CE", "9C0006", "Weak"),
    "unscored": ("E7E6E6", "595959", "Not scored"),
}


def strength_bucket(value):
    """Map a 1-5 strength score to a color bucket."""
    if value is None:
        return "unscored"
    if value >= 4:
        return "strong"
    if value == 3:
        return "moderate"
    return "weak"


def fmt_num(n):
    try:
        if float(n).is_integer():
            return f"{int(n):,}"
        return f"{n:,.2f}"
    except (TypeError, ValueError):
        return str(n)


def normalize_name(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


# ----------------------------------------------------------------------------
# Merge spec activities onto the canonical Porter list
# ----------------------------------------------------------------------------
def merge_activities(spec_list, canon_list):
    lookup = {}
    for item in (spec_list or []):
        key = normalize_name(item.get("name", ""))
        if key:
            lookup[key] = item

    out = []
    used_keys = set()
    for canon_name in canon_list:
        key = normalize_name(canon_name)
        item = lookup.get(key)
        used_keys.add(key)
        if item:
            out.append({
                "name": canon_name,
                "description": item.get("description") or "",
                "cost_pct": item.get("cost_pct"),
                "strength": item.get("strength"),
                "differentiation": item.get("differentiation"),
                "opportunities": list(item.get("opportunities") or []),
            })
        else:
            out.append({
                "name": canon_name,
                "description": "",
                "cost_pct": None,
                "strength": None,
                "differentiation": None,
                "opportunities": [],
            })

    # Preserve any activity the caller supplied that did not match a
    # canonical name, so extra detail is never silently dropped.
    for key, item in lookup.items():
        if key in used_keys:
            continue
        out.append({
            "name": item.get("name") or "Unnamed activity",
            "description": item.get("description") or "",
            "cost_pct": item.get("cost_pct"),
            "strength": item.get("strength"),
            "differentiation": item.get("differentiation"),
            "opportunities": list(item.get("opportunities") or []),
        })
    return out


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def compute(spec):
    meta = spec.get("meta", {}) or {}
    value_total = spec.get("value_total")

    primary = merge_activities(spec.get("primary"), CANON_PRIMARY)
    support = merge_activities(spec.get("support"), CANON_SUPPORT)
    all_acts = primary + support

    cost_vals = [a["cost_pct"] for a in all_acts if isinstance(a["cost_pct"], (int, float))]
    total_cost_pct = sum(cost_vals) if cost_vals else 0.0
    mean_cost = (total_cost_pct / len(cost_vals)) if cost_vals else None

    if not cost_vals:
        cost_note = "No cost_pct values were supplied, so cost-based prioritization is skipped."
    elif abs(total_cost_pct - 100.0) > COST_SUM_TOLERANCE:
        cost_note = (
            f"Cost shares sum to {total_cost_pct:.1f}% across {len(cost_vals)} "
            f"activities, not 100%. Treat the shares as directional until the gap is reconciled."
        )
    else:
        cost_note = (
            f"Cost shares sum to {total_cost_pct:.1f}% across {len(cost_vals)} activities."
        )

    # Priority flags
    for a in all_acts:
        a["priority_types"] = []
        s = a["strength"]
        c = a["cost_pct"]
        d = a["differentiation"]
        is_weak = isinstance(s, (int, float)) and s <= LOW_STRENGTH_MAX
        if is_weak and isinstance(c, (int, float)) and mean_cost is not None and c >= mean_cost:
            a["priority_types"].append("cost")
        if is_weak and isinstance(d, (int, float)) and d >= HIGH_DIFF_MIN:
            a["priority_types"].append("differentiation")

    cost_priority = [a for a in all_acts if "cost" in a["priority_types"]]
    diff_priority = [a for a in all_acts if "differentiation" in a["priority_types"]]

    # Margin narrative
    margin_lines = []
    if value_total is not None:
        currency = meta.get("currency", "")
        margin_lines.append(
            f"Value delivered (value_total): {fmt_num(value_total)}"
            + (f" {currency}" if currency else "") + "."
        )
        margin_lines.append(
            "Cost here is only expressed as a share of the cost base (cost_pct), not an "
            "absolute figure, so margin is read qualitatively: value_total is what the "
            "chain captures from the market, while the cost_pct profile shows where the "
            "underlying spending concentrates."
        )
        if cost_priority or diff_priority:
            margin_lines.append(
                "Margin moves in two places. Cost-reduction priority activities are "
                "consuming a disproportionate share of cost for the strength they deliver "
                "(margin pressure). Differentiation-improvement priority activities are "
                "strong potential differentiators that are under-executed relative to that "
                "potential (upside not yet captured in value_total)."
            )
        else:
            margin_lines.append(
                "No activity currently triggers a priority flag. Cost share and strength "
                "are reasonably aligned across the chain."
            )
    else:
        margin_lines.append(
            "No value_total was supplied. Margin cannot be quantified here; use the cost "
            "share and strength/differentiation profile below to reason about it qualitatively."
        )

    return {
        "meta": meta,
        "value_total": value_total,
        "primary": primary,
        "support": support,
        "all": all_acts,
        "total_cost_pct": total_cost_pct,
        "mean_cost": mean_cost,
        "cost_note": cost_note,
        "cost_priority": cost_priority,
        "diff_priority": diff_priority,
        "margin_lines": margin_lines,
    }


def priority_label(a):
    types = a.get("priority_types") or []
    if "cost" in types and "differentiation" in types:
        return "Cost and differentiation priority"
    if "cost" in types:
        return "Cost-reduction priority"
    if "differentiation" in types:
        return "Differentiation-improvement priority"
    return ""


def priority_reason(a, mean_cost):
    types = a.get("priority_types") or []
    parts = []
    if "cost" in types:
        parts.append(
            f"Cost share {a['cost_pct']:.1f}% is at or above the "
            f"{mean_cost:.1f}% cross-activity average while strength is rated "
            f"{a['strength']}/5. Look for consolidation, automation, or renegotiation "
            "to bring cost in line with the value the activity contributes."
        )
    if "differentiation" in types:
        parts.append(
            f"Differentiation contribution is rated {a['differentiation']}/5 but "
            f"strength is only {a['strength']}/5, so the potential is not being fully "
            "executed. Investment here should show up as higher perceived value rather "
            "than lower cost."
        )
    return " ".join(parts)


# ----------------------------------------------------------------------------
# Diagram (graphviz), guarded so the rest of the build still succeeds
# ----------------------------------------------------------------------------
def render_diagram(primary, support, out_base):
    try:
        from graphviz import Digraph
    except Exception:
        return None

    try:
        g = Digraph("value_chain", format="png")
        g.attr(rankdir="TB", nodesep="0.35", ranksep="0.6", dpi="150", fontname="Helvetica")
        g.attr("node", fontname="Helvetica", fontsize="11", style="filled,rounded",
               shape="box", margin="0.18,0.12")
        g.attr("edge", color="#5b6472", fontname="Helvetica", fontsize="9")

        # Support activities: a row of boxes clustered on top.
        with g.subgraph(name="cluster_support") as c:
            c.attr(label="Support Activities", fontname="Helvetica", fontsize="12",
                   fontcolor="#1F3864", style="rounded,filled", color="#9fb3d1",
                   fillcolor="#EAF0FA")
            c.attr(rank="same")
            sup_ids = []
            for i, a in enumerate(support):
                sid = f"sup{i}"
                sup_ids.append(sid)
                c.node(sid, a["name"], fillcolor="#D9E1F2", color="#1F3864",
                       fontcolor="#1F3864")
            for a, b in zip(sup_ids, sup_ids[1:]):
                # constraint stays true (the default) so the chain also fixes
                # left-to-right order within the shared rank; constraint=false
                # here would leave the order to graphviz's internal heuristics.
                c.edge(a, b, style="invis")

        # Primary activities: a left-to-right sequence below, colored by strength.
        with g.subgraph(name="primary_row") as p:
            p.attr(rank="same")
            pri_ids = []
            for i, a in enumerate(primary):
                pid = f"pri{i}"
                pri_ids.append(pid)
                bucket = strength_bucket(a.get("strength"))
                fill, font, label = STRENGTH_COLORS[bucket]
                strength_txt = f"Strength {a['strength']}/5" if a.get("strength") is not None else "Not scored"
                node_label = f"{a['name']}\\n{strength_txt}"
                p.node(pid, node_label, fillcolor=f"#{fill}", fontcolor=f"#{font}",
                       color="#1F3864")
            for a, b in zip(pri_ids, pri_ids[1:]):
                p.edge(a, b, constraint="false")

            # Margin node at the end of the primary chain, declared inside the
            # same rank so it lines up with the primary row instead of
            # floating above or below it.
            p.node("MARGIN", "MARGIN", shape="oval", style="filled",
                   fillcolor="#1F3864", fontcolor="#FFFFFF")
            if pri_ids:
                p.edge(pri_ids[-1], "MARGIN", constraint="false")

        # A single invisible edge pins the support cluster above the primary
        # row. Connecting every support node (rather than just the last one)
        # confuses graphviz's left-to-right ordering within the cluster, so
        # only one anchor edge is used here.
        if pri_ids and sup_ids:
            g.edge(sup_ids[-1], pri_ids[0], style="invis")

        return g.render(filename=out_base, cleanup=True)
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, computed, png_path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = computed["meta"]
    company = meta.get("company") or meta.get("title") or "Value Chain"

    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="C9CED6")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

    wb = Workbook()

    def head_row(ws, row, c1, c2):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=c)
            cell.font = HEAD
            cell.fill = HEAD_FILL
            cell.alignment = CENTER
            cell.border = BORDER

    # ---- Read Me ----
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = f"{company}: Value Chain Analysis"
    ws["A1"].font = TITLE
    r = 3
    for k, v in [
        ("Title:", meta.get("title", "")),
        ("Author:", meta.get("author", "")),
        ("Date:", meta.get("date", "")),
    ]:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="How to read this workbook").font = SUB
    r += 1
    notes = [
        "Primary Activities and Support Activities lay out the Porter value chain: the five "
        "activities that create the product or service, and the four that make the primary "
        "activities possible.",
        "Each activity carries a cost share (cost_pct), a strength score (1-5, execution "
        "quality), and a differentiation score (1-5, contribution to what makes the offer "
        "distinct).",
        "Strength is color-coded: green is strong (4-5), amber is moderate (3), red is weak "
        "(1-2), gray means not scored.",
        "Summary lists the priority activities the scoring flags, plus the margin read.",
        computed["cost_note"],
        f"Priority-flag rule: cost-reduction priority is cost share at or above the "
        f"cross-activity average combined with strength {LOW_STRENGTH_MAX} or below; "
        f"differentiation-improvement priority is differentiation {HIGH_DIFF_MIN} or above "
        f"combined with strength {LOW_STRENGTH_MAX} or below.",
    ]
    for n in notes:
        ws.cell(row=r, column=1, value=n)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30
        r += 1
    ws.column_dimensions["A"].width = 18
    for c in "BCDEF":
        ws.column_dimensions[c].width = 16

    # ---- Activity table builder (shared by Primary and Support sheets) ----
    def activity_sheet(title_text, activities):
        sh = wb.create_sheet(title_text)
        sh.cell(row=1, column=1, value=title_text).font = TITLE
        hh = 3
        cols = ["Activity", "Description", "Cost % of Total", "Strength (1-5)",
                "Differentiation (1-5)", "Priority Flag", "Opportunities"]
        for i, c in enumerate(cols, 1):
            sh.cell(row=hh, column=i, value=c)
        head_row(sh, hh, 1, len(cols))
        for i, a in enumerate(activities):
            rr = hh + 1 + i
            sh.cell(row=rr, column=1, value=a["name"]).font = BOLD
            sh.cell(row=rr, column=1).border = BORDER
            sh.cell(row=rr, column=1).alignment = LEFT
            dc = sh.cell(row=rr, column=2, value=a["description"])
            dc.alignment = LEFT
            dc.border = BORDER
            cc = sh.cell(row=rr, column=3,
                         value=a["cost_pct"] if a["cost_pct"] is not None else None)
            if a["cost_pct"] is not None:
                cc.number_format = '0.0"%"'
            cc.alignment = CENTER
            cc.border = BORDER
            sc = sh.cell(row=rr, column=4, value=a["strength"])
            sc.alignment = CENTER
            sc.border = BORDER
            bucket = strength_bucket(a["strength"])
            fill, font, _ = STRENGTH_COLORS[bucket]
            sc.fill = PatternFill("solid", fgColor=fill)
            sc.font = Font(bold=True, color=font)
            dfc = sh.cell(row=rr, column=5, value=a["differentiation"])
            dfc.alignment = CENTER
            dfc.border = BORDER
            pflag = priority_label(a)
            pc = sh.cell(row=rr, column=6, value=pflag)
            pc.alignment = CENTER
            pc.border = BORDER
            if pflag:
                pc.font = Font(bold=True, color="9C0006")
                pc.fill = PatternFill("solid", fgColor="FFEB9C")
            opp_txt = "\n".join(f"- {o}" for o in a["opportunities"]) if a["opportunities"] else ""
            oc = sh.cell(row=rr, column=7, value=opp_txt)
            oc.alignment = LEFT
            oc.border = BORDER
            sh.row_dimensions[rr].height = max(30, 15 * max(1, len(a["opportunities"])))
        widths = [22, 42, 14, 13, 16, 24, 46]
        for i, w in enumerate(widths, 1):
            sh.column_dimensions[get_column_letter(i)].width = w
        sh.freeze_panes = sh.cell(row=hh + 1, column=2)
        return sh

    activity_sheet("Primary Activities", computed["primary"])
    activity_sheet("Support Activities", computed["support"])

    # ---- Summary ----
    ws = wb.create_sheet("Summary")
    ws.cell(row=1, column=1, value=f"{company}: Summary and Margin").font = TITLE
    r = 3
    ws.cell(row=r, column=1, value=computed["cost_note"])
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    ws.cell(row=r, column=1).alignment = LEFT
    r += 2
    ws.cell(row=r, column=1, value="Margin read").font = SUB
    r += 1
    for line in computed["margin_lines"]:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1

    def priority_table(label, activities):
        nonlocal r
        ws.cell(row=r, column=1, value=label).font = SUB
        r += 1
        if not activities:
            ws.cell(row=r, column=1, value="None flagged.")
            r += 2
            return
        hh = r
        for i, c in enumerate(["Activity", "Cost %", "Strength", "Differentiation", "Why it is flagged"], 1):
            ws.cell(row=hh, column=i, value=c)
        head_row(ws, hh, 1, 5)
        for i, a in enumerate(activities):
            rr = hh + 1 + i
            ws.cell(row=rr, column=1, value=a["name"]).border = BORDER
            cc = ws.cell(row=rr, column=2, value=a["cost_pct"])
            if a["cost_pct"] is not None:
                cc.number_format = '0.0"%"'
            cc.border = BORDER
            cc.alignment = CENTER
            ws.cell(row=rr, column=3, value=a["strength"]).border = BORDER
            ws.cell(row=rr, column=3).alignment = CENTER
            ws.cell(row=rr, column=4, value=a["differentiation"]).border = BORDER
            ws.cell(row=rr, column=4).alignment = CENTER
            rc = ws.cell(row=rr, column=5, value=priority_reason(a, computed["mean_cost"] or 0))
            rc.alignment = LEFT
            rc.border = BORDER
            ws.row_dimensions[rr].height = 45
        r = hh + 1 + len(activities) + 1

    priority_table("Cost-reduction priority activities", computed["cost_priority"])
    priority_table("Differentiation-improvement priority activities", computed["diff_priority"])

    for c, w in zip("ABCDEF", [24, 12, 12, 16, 60, 14]):
        ws.column_dimensions[c].width = w

    if png_path and os.path.exists(png_path):
        try:
            from openpyxl.drawing.image import Image as XLImage
            img = XLImage(png_path)
            scale = 480 / img.width if img.width else 1
            img.width = int(img.width * scale)
            img.height = int(img.height * scale)
            img.anchor = f"A{r + 1}"
            ws.add_image(img)
        except Exception:
            pass

    wb.save(path)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, computed, png_path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    meta = computed["meta"]
    company = meta.get("company") or meta.get("title") or "Value Chain"
    NAVY = RGBColor(0x1F, 0x38, 0x64)

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def shade(cell, hexcolor, font_hex=None, bold=False):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), hexcolor)
        tcPr.append(shd)
        if font_hex:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string(font_hex)
                    run.bold = bold

    def heading(text, size=14):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(f"{company}: Value Chain Analysis")
    tr.bold = True
    tr.font.size = Pt(20)
    tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(f"{meta.get('author', '')}   |   {meta.get('date', '')}")
    sr.italic = True
    sr.font.size = Pt(9)
    sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    heading("Methodology")
    doc.add_paragraph(
        "Each activity in the chain is rated on cost share (percent of total cost), "
        "strength (1-5, how well the activity is executed), and differentiation (1-5, how "
        "much the activity contributes to what makes the offer distinct). "
        f"{computed['cost_note']} Activities are flagged as priorities when cost share is at "
        f"or above the cross-activity average with strength {LOW_STRENGTH_MAX} or below "
        f"(cost-reduction priority), or when differentiation is {HIGH_DIFF_MIN} or above with "
        f"strength {LOW_STRENGTH_MAX} or below (differentiation-improvement priority)."
    )

    def activity_table(title_text, activities):
        heading(title_text, 13)
        t = doc.add_table(rows=1, cols=6)
        t.style = "Light Grid Accent 1"
        hdr = t.rows[0].cells
        for i, h in enumerate(["Activity", "Description", "Cost %", "Strength", "Differentiation", "Priority"]):
            hdr[i].text = h
            shade(hdr[i], "1F3864", "FFFFFF", bold=True)
        for a in activities:
            row = t.add_row().cells
            row[0].text = a["name"]
            row[1].text = a["description"] or ""
            row[2].text = f"{a['cost_pct']:.1f}%" if a["cost_pct"] is not None else ""
            row[3].text = str(a["strength"]) if a["strength"] is not None else ""
            bucket = strength_bucket(a["strength"])
            fill, font, _ = STRENGTH_COLORS[bucket]
            shade(row[3], fill, font, bold=True)
            row[4].text = str(a["differentiation"]) if a["differentiation"] is not None else ""
            plabel = priority_label(a)
            row[5].text = plabel
            if plabel:
                shade(row[5], "FFEB9C", "9C0006", bold=True)
        for a in activities:
            if a["opportunities"]:
                p = doc.add_paragraph()
                p.add_run(f"{a['name']} opportunities: ").bold = True
                p.add_run("; ".join(a["opportunities"]))

    activity_table("Primary activities", computed["primary"])
    activity_table("Support activities", computed["support"])

    if png_path and os.path.exists(png_path):
        heading("Value chain diagram", 13)
        doc.add_picture(png_path, width=Inches(6.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    heading("Priorities and margin", 13)
    for line in computed["margin_lines"]:
        doc.add_paragraph(line)

    if computed["cost_priority"]:
        p = doc.add_paragraph()
        p.add_run("Cost-reduction priority activities").bold = True
        for a in computed["cost_priority"]:
            doc.add_paragraph(f"{a['name']}: {priority_reason(a, computed['mean_cost'] or 0)}",
                               style="List Bullet")
    if computed["diff_priority"]:
        p = doc.add_paragraph()
        p.add_run("Differentiation-improvement priority activities").bold = True
        for a in computed["diff_priority"]:
            doc.add_paragraph(f"{a['name']}: {priority_reason(a, computed['mean_cost'] or 0)}",
                               style="List Bullet")
    if not computed["cost_priority"] and not computed["diff_priority"]:
        doc.add_paragraph("No activity currently meets the priority-flag thresholds.")

    heading("Next steps", 13)
    doc.add_paragraph(
        "Validate the cost shares against actual cost accounting where possible; "
        "self-reported percentages are a starting point, not a substitute for the ledger.",
        style="List Bullet")
    doc.add_paragraph(
        "Work the priority activities first. A cost-reduction target compresses margin "
        "every period it stays unaddressed; a differentiation target is value already "
        "possible but not yet captured.",
        style="List Bullet")
    doc.add_paragraph(
        "Revisit the scores when the business or its market changes; the chain shifts as "
        "competitors, technology, or customer expectations move.",
        style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def build_html(path, computed, png_path):
    meta = computed["meta"]
    company = meta.get("company") or meta.get("title") or "Value Chain"

    def esc(x):
        return html.escape(str(x)) if x is not None else ""

    diagram_html = '<p class="missing">Diagram unavailable (graphviz was not installed at build time).</p>'
    if png_path and os.path.exists(png_path):
        with open(png_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        diagram_html = f'<img class="diagram" src="data:image/png;base64,{b64}" alt="value chain diagram"/>'

    def activity_table(title_text, activities):
        header = ("<th>Activity</th><th>Description</th><th>Cost %</th>"
                   "<th>Strength</th><th>Differentiation</th><th>Priority</th>")
        body = ""
        for a in activities:
            bucket = strength_bucket(a["strength"])
            fill, font, label = STRENGTH_COLORS[bucket]
            cost_txt = f"{a['cost_pct']:.1f}%" if a["cost_pct"] is not None else "-"
            strength_txt = str(a["strength"]) if a["strength"] is not None else "-"
            diff_txt = str(a["differentiation"]) if a["differentiation"] is not None else "-"
            plabel = priority_label(a)
            opp = ""
            if a["opportunities"]:
                opp = "<ul class='opp'>" + "".join(f"<li>{esc(o)}</li>" for o in a["opportunities"]) + "</ul>"
            flag_cell = f"<span class='flag'>{esc(plabel)}</span>" if plabel else ""
            badge_style = f"background:#{fill};color:#{font}"
            body += (
                f"<tr><td class='act'>{esc(a['name'])}"
                f"{opp}</td><td>{esc(a['description'])}</td>"
                f"<td class='num'>{cost_txt}</td>"
                f"<td class='num'><span class='badge' style='{badge_style}'>"
                f"{strength_txt} ({esc(label)})</span></td>"
                f"<td class='num'>{diff_txt}</td>"
                f"<td>{flag_cell}</td></tr>"
            )
        return (f'<section class="block"><h2>{esc(title_text)}</h2>'
                f'<div class="tablewrap"><table><thead><tr>{header}</tr></thead>'
                f'<tbody>{body}</tbody></table></div></section>')

    def priority_list(title_text, activities):
        if not activities:
            return f'<section class="block"><h2>{esc(title_text)}</h2><p>None flagged.</p></section>'
        items = ""
        for a in activities:
            items += (f'<li><b>{esc(a["name"])}</b>: '
                      f'{esc(priority_reason(a, computed["mean_cost"] or 0))}</li>')
        return f'<section class="block"><h2>{esc(title_text)}</h2><ul class="plist">{items}</ul></section>'

    margin_html = "".join(f"<p>{esc(line)}</p>" for line in computed["margin_lines"])

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(company)} Value Chain Analysis</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:22px 28px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:22px}}
  header .meta{{font-size:13px;opacity:.9;margin-top:4px}}
  .block{{background:#fff;margin:18px 28px;padding:16px 22px;border-radius:10px;
          box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  h2{{font-size:16px;color:#1F3864;margin:0 0 10px}}
  .tablewrap{{overflow-x:auto}}
  table{{border-collapse:collapse;width:100%;font-size:13px}}
  th,td{{border:1px solid #dfe3ea;padding:8px 10px;text-align:left;vertical-align:top}}
  th{{background:#1F3864;color:#fff}}
  td.num{{text-align:center;white-space:nowrap}}
  td.act{{font-weight:700;background:#f2f4f8;min-width:150px}}
  ul.opp{{margin:6px 0 0 16px;padding:0;font-weight:400;font-size:12px;color:#444}}
  ul.opp li{{margin:2px 0}}
  .badge{{font-weight:700;padding:2px 8px;border-radius:9px;font-size:12px}}
  .flag{{background:#FFEB9C;color:#9C6500;font-weight:700;padding:2px 8px;border-radius:9px;
         font-size:12px;white-space:nowrap}}
  .diagram{{max-width:100%;border:1px solid #e3e6ec;border-radius:8px;display:block;margin:0 auto}}
  .missing{{color:#9C0006;font-style:italic}}
  ul.plist{{margin:0;padding-left:20px}}
  ul.plist li{{margin:6px 0}}
</style></head><body>
<header>
  <div class="kicker">Porter Value Chain Analysis</div>
  <h1>{esc(company)}</h1>
  <div class="meta">{esc(meta.get('title', ''))} &middot; {esc(meta.get('author', ''))} &middot; {esc(meta.get('date', ''))}</div>
</header>
<section class="block"><h2>Value chain diagram</h2>{diagram_html}</section>
{activity_table("Primary activities", computed["primary"])}
{activity_table("Support activities", computed["support"])}
<section class="block"><h2>Margin read</h2>{margin_html}</section>
{priority_list("Cost-reduction priority activities", computed["cost_priority"])}
{priority_list("Differentiation-improvement priority activities", computed["diff_priority"])}
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build Porter value chain outputs.")
    ap.add_argument("spec", help="Path to the JSON spec.")
    ap.add_argument("--outdir", default=".", help="Output directory.")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    computed = compute(spec)
    meta = computed["meta"]
    base = meta.get("company") or meta.get("title") or "value_chain"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "value_chain"
    os.makedirs(args.outdir, exist_ok=True)

    diagram_base = os.path.join(args.outdir, f"{slug}_value_chain_diagram")
    png_path = render_diagram(computed["primary"], computed["support"], diagram_base)

    xlsx_path = os.path.join(args.outdir, f"{slug}_value_chain.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_value_chain_memo.docx")
    html_path = os.path.join(args.outdir, f"{slug}_value_chain.html")

    build_xlsx(xlsx_path, computed, png_path)
    build_docx(docx_path, computed, png_path)
    build_html(html_path, computed, png_path)

    print("Wrote:")
    print("  " + xlsx_path)
    print("  " + docx_path)
    print("  " + html_path)
    if png_path and os.path.exists(png_path):
        print("  " + png_path + " (embedded in xlsx, docx, and html)")
    else:
        print("  (no diagram: graphviz or the dot binary was not available)")

    print()
    print(computed["cost_note"])
    print()
    print(f"{'Activity':<28}{'Cost %':>8}{'Strength':>10}{'Diff.':>7}  {'Priority':<32}")
    for a in computed["all"]:
        cost_txt = f"{a['cost_pct']:.1f}" if a["cost_pct"] is not None else "-"
        s_txt = str(a["strength"]) if a["strength"] is not None else "-"
        d_txt = str(a["differentiation"]) if a["differentiation"] is not None else "-"
        print(f"{a['name'][:27]:<28}{cost_txt:>8}{s_txt:>10}{d_txt:>7}  {priority_label(a):<32}")

    print()
    print(f"Cost-reduction priority: {len(computed['cost_priority'])} activity(ies)")
    print(f"Differentiation-improvement priority: {len(computed['diff_priority'])} activity(ies)")


if __name__ == "__main__":
    main()
